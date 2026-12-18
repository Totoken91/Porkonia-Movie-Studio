// L'intro « Canal Pork 2004 » en 3D (rendu digicam de Canal Pork, 18 déc. 2026) : un générique de chaîne du début des années 2000.
// Un studio sans fin bleu nuit, un sol de laque noire-bordeaux qui reflète tout. Au centre, un podium-médaillon en OR, gravé de la
// pastille de la chaîne, qui tourne comme un plateau ; dessus, le cochon standard en CHROME, couronne d'or. De part et d'autre,
// « Canal » et « Pork » en volume : faces en laque bordeaux, arêtes arrondies et flancs en or (le logo de la chaîne, en 3D), qui
// sortent du sol par paires. Derrière, un ANNEAU géant en chrome, à moitié enfoncé dans le sol, cerclé d'un néon cyan : avec son
// reflet, il dessine un cercle complet autour du logo. Le studio : panneaux de lumière derrière la caméra (ce que reflètent le
// chrome, l'or et la laque), deux traits de contre-jour sur les côtés, un halo derrière le logo, un trait de lumière qui balaie.
// Toute l'animation (caméra, plateau, lettres, lumières, néon) est calculée par habillage-canal-pork-digicam/intro3d_anim.py et lue,
// image par image, dans params_2004.txt ; les lettres dans lettres_2004.bin / .h (intro3d_lettres.py), la pastille dans emb.rgb.
//   ./intro2004 F0 F1 [ÉCHANTILLONS] > images.rgb        (W x H fixés à la compilation : -DIW=1440 -DIH=1080)
#include "p3d_core.h"
#include "lettres_2004.h"

enum { M_FLOOR = M_USER, M_COIN, M_LETC, M_LETP, M_RING, M_NEON };
static float *LBIN; static unsigned char *EMB;
static V CAMP, TGTP; static float FOC, PANG, PPH, PAMP, KEY, SWEEP, SWI, LY[NL], ENV, NEON, CHASE, PULSE;
// tailles : lettres (WS, profondeur, rayon des arêtes), écart au centre, angle des mots, podium (rayon, hauteur), cochon, anneau
static const float WS = 1.18f, DEP = 0.22f, BV = 0.065f, GAP = 1.70f, YAW = 0.16f, CR = 1.40f, CH = 0.28f, PS = 0.95f;
static const float RZ = 7.0f, RY = 0.0f, RR = 4.25f, RT = 0.21f;

static inline V roty(V p, float a) { float c = cosf(a), s = sinf(a); return VV(c * p.x + s * p.z, p.y, -s * p.x + c * p.z); }

// distance 2D d'une lettre, dans le repère du mot (unités : hauteur des capitales)
static float lsd(int i, float x, float y) {
    const Lettre *L = &LET[i];
    float w = L->w * L->sx, h = L->h * L->sy, cx = L->x0 + w * 0.5f, cy = L->y1 - h * 0.5f;
    float bx = fabsf(x - cx) - w * 0.5f, by = fabsf(y - cy) - h * 0.5f;
    float db = fminf(fmaxf(bx, by), 0) + sqrtf(sq(fmaxf(bx, 0)) + sq(fmaxf(by, 0)));
    if (db > 0.25f) return db;                                                    // loin de la lettre : la boîte suffit
    float u = clampf((x - L->x0) / L->sx - 0.5f, 0, L->w - 1.001f), v = clampf((L->y1 - y) / L->sy - 0.5f, 0, L->h - 1.001f);
    int iu = (int)u, iv = (int)v; float fu = u - iu, fv = v - iv;
    const float *r = LBIN + L->off + iv * L->w + iu;
    float val = mixf(mixf(r[0], r[1], fu), mixf(r[L->w], r[L->w + 1], fu), fv);
    return db > 0 ? fmaxf(db, val - db) : val;
}
// une lettre en volume : extrudée, arêtes arrondies (l'or qui cerne la laque)
static float letter3(int i, V q) {
    float d2 = lsd(i, q.x, q.y) + BV, dz = fabsf(q.z) - (DEP - BV);
    return fminf(fmaxf(d2, dz), 0) + sqrtf(sq(fmaxf(d2, 0)) + sq(fmaxf(dz, 0))) - BV;
}
// le mot : pivot au bout intérieur (près du podium), les bouts extérieurs viennent vers la caméra ; les lettres montent du sol
static float word(V p, int w, int *m) {
    float sg = w == 0 ? -1.0f : 1.0f;
    V q = sub(p, VV(sg * GAP, 0, 0)); q = roty(q, sg * YAW);
    q = mul(q, 1.0f / WS);
    float x0 = w == 0 ? q.x + ADV_CANAL : q.x;                                      // « Canal » finit au pivot, « Pork » y commence
    float bx = w == 0 ? ADV_CANAL : ADV_PORK;
    float bb = box(VV(x0 - bx * 0.5f, q.y - 0.4f, q.z), VV(bx * 0.5f + 0.4f, 1.4f, DEP + 0.2f));
    if (bb > 0.3f) return bb * WS;
    float d = 1e9f;
    for (int i = 0; i < NL; i++) {
        if (LET[i].word != w || LY[i] < -1.9f) continue;
        float e = letter3(i, VV(x0, q.y - LY[i] / WS, q.z));
        if (e < d) d = e;
    }
    *m = w == 0 ? M_LETC : M_LETP;
    return d * WS;
}

static float map(V p, int *m) {
    float d = p.y; *m = M_FLOOR; int mm; float e;
    // le podium-médaillon (tourne avec le cochon)
    V q = roty(p, -PANG);
    e = box2(len2(q.x, q.z) - (CR - 0.05f), fabsf(p.y - CH * 0.5f) - (CH * 0.5f - 0.05f)) - 0.05f;
    if (e < d) { d = e; *m = M_COIN; }
    // le cochon chrome sur le podium
    float bp = len(sub(p, VV(0, 1.15f, 0))) - 1.65f;
    if (bp < d) {
        V pq = mul(sub(q, VV(0, CH, 0)), 1.0f / PS);
        e = p4_sdf(pq, PPH, PAMP, M_CHROME, M_BLACK, M_CROWN, &mm) * PS;
        if (e < d) { d = e; *m = mm; }
    }
    e = word(p, 0, &mm); if (e < d) { d = e; *m = mm; }
    e = word(p, 1, &mm); if (e < d) { d = e; *m = mm; }
    // l'anneau géant derrière le logo, et son néon sur la tranche intérieure
    V r = sub(p, VV(0, RY, RZ));
    float rc = len2(r.x, r.y);
    e = len2(rc - RR, r.z) - RT;
    if (e < d) { d = e; *m = M_RING; }
    e = len2(rc - RR, r.z + RT * 0.80f) - 0.075f;                                   // le néon : une bande lumineuse sur la face avant
    if (e < d) { d = e; *m = M_NEON; }
    return d;
}

static V sky(V rd) {
    float v = rd.y, az = atan2f(rd.x, rd.z);                                         // az = 0 : derrière le logo ; ±pi : derrière la caméra
    float a2 = az > 0 ? az - 3.14159f : az + 3.14159f;                              // angle depuis l'axe de la caméra
    V c;
    if (v >= 0) {
        c = mixv(VV(0.030f, 0.065f, 0.180f), VV(0.003f, 0.005f, 0.022f), powf(sstep(0.0f, 0.55f, v), 0.6f));      // bleu nuit → noir
        c = mul(c, 0.15f + 0.85f * ENV);
        c = add(c, mul(VV(0.035f, 0.090f, 0.260f), ENV * expf(-(sq(az) / 0.12f + sq(v - 0.10f) / 0.03f))));          // halo derrière le logo
        c = add(c, mul(VV(0.16f, 0.17f, 0.20f), ENV * sstep(0.0f, 0.30f, v) * expf(-sq(a2 / 0.9f))));               // grand mur doux derrière la caméra (la laque y brille)
        float key = sstep(-1.25f, -1.05f, a2) * (1 - sstep(-0.45f, -0.30f, a2)) * sstep(0.22f, 0.30f, v) * (1 - sstep(0.70f, 0.80f, v));
        c = add(c, mul(VV(2.1f, 2.0f, 1.85f), key * ENV));                                                         // grand panneau, en haut à gauche de la caméra
        float fill = expf(-sq((a2 - 0.62f) / 0.05f)) * sstep(0.02f, 0.08f, v) * (1 - sstep(0.55f, 0.65f, v));
        c = add(c, mul(VV(1.1f, 1.3f, 1.6f), fill * ENV));                                                         // bande verticale à droite
        c = add(c, mul(VV(0.9f, 0.95f, 1.0f), sstep(0.80f, 0.92f, v) * ENV));                                      // plafonnier
        float rim = expf(-sq((fabsf(az) - 1.38f) / 0.06f)) * sstep(0.0f, 0.06f, v) * (1 - sstep(0.50f, 0.60f, v));
        c = add(c, mul(VV(0.7f, 1.5f, 2.4f), rim * ENV));                                                          // contre-jours cyan, derrière sur les côtés
    } else {                                                                         // sous l'horizon (seulement vu par l'or) : rebond chaud du sol
        float u = -v;
        c = mixv(VV(1.00f, 0.80f, 0.55f), VV(0.06f, 0.006f, 0.014f), sstep(0.0f, 0.30f, u));
        c = mul(c, 0.25f + 0.75f * ENV);
    }
    c = add(c, mul(VV(0.05f, 0.11f, 0.24f), expf(-sq(v / 0.008f)) * (0.4f + 0.6f * ENV)));                      // la ligne d'horizon, discrète
    c = add(c, mul(VV(6.0f, 6.0f, 6.2f), SWI * expf(-sq((a2 - SWEEP) / 0.045f)) * sstep(-0.20f, -0.05f, v) * (1 - sstep(0.65f, 0.85f, v))));   // le trait qui balaie (la laque des lettres le reflète)
    return c;
}

static void material(int m, V p, V n, Mat *o) {
    if (m == M_FLOOR) {
        float pool = expf(-(sq(p.x * 0.8f) + sq(p.z + 0.5f)) / 10.0f);              // la flaque de lumière sous le logo
        o->alb = mul(VV(0.012f, 0.0018f, 0.004f), 1.0f + 5.0f * pool * KEY);
        o->f0 = 0.12f; o->rfl = 0.35f; o->rtrace = 1; o->shin = 600;
    } else if (m == M_COIN) {
        V q = roty(p, -PANG); V nq = roty(n, -PANG);
        V gold = VV(1.0f, 0.70f, 0.26f);
        if (nq.y > 0.85f) {                                                          // le dessus : la pastille gravée
            float u = 0.5f + q.x / (2 * CR * 0.96f), v = 0.5f - q.z / (2 * CR * 0.96f);
            V t = texel(EMB, 512, 512, u, v);
            if (t.y > 0.16f) { o->alb = mul(t, 1.15f); o->metal = 1; o->shin = 110; }
            else { o->alb = mul(t, 1.1f); o->f0 = 0.08f; o->rfl = 1; o->rtrace = 1; o->shin = 180; }
        } else {                                                                     // la tranche crénelée
            o->alb = mul(gold, 0.90f + 0.10f * (sinf(atan2f(q.z, q.x) * 140.0f) > 0)); o->metal = 1; o->shin = 100; o->skyenv = 1;
        }
    } else if (m == M_LETC || m == M_LETP) {
        float sg = m == M_LETC ? -1.0f : 1.0f;
        V nl = roty(n, sg * YAW);
        if (fabsf(nl.z) > 0.82f) {                                                         // la face : laque bordeaux, plus claire en haut
            float g = clampf(p.y / (1.25f * WS), 0, 1);
            o->alb = mixv(VV(0.10f, 0.004f, 0.018f), VV(0.40f, 0.022f, 0.060f), g);
            o->f0 = 0.06f; o->rfl = 1; o->rtrace = 1; o->shin = 260;
        } else { o->alb = VV(1.0f, 0.70f, 0.26f); o->metal = 1; o->shin = 120; o->skyenv = 1; }   // les arêtes et les flancs : or
    } else if (m == M_RING) {
        o->alb = VV(0.80f, 0.84f, 0.92f); o->metal = 1; o->shin = 160; o->skyenv = 1;
    } else if (m == M_NEON) {                                                        // le néon : un fond cyan, et une impulsion qui fait le tour
        V r = sub(p, VV(0, RY, RZ)); float a = atan2f(r.x, r.y);                    // 0 en haut, ±pi en bas
        float d = fabsf(remainderf(a - CHASE, 6.28318f));
        float pulse = expf(-sq(d / 0.30f)) * PULSE;
        o->unlit = 1; o->emi = mul(VV(0.35f, 0.85f, 1.6f), NEON * (1.0f + pulse));
    }
}

static FILE *PF;
static void scene_init(void) {
    LBIN = slurp("lettres_2004.bin", LBIN_FLOATS * sizeof(float)); EMB = slurp("emb.rgb", 512 * 512 * 3);
    LDIR = norm(VV(-0.45f, 0.80f, -0.50f));
    AMBC = VV(0.010f, 0.010f, 0.018f);
    RIMD = norm(VV(0.25f, 0.40f, 1.0f));
    FOGC = VV(0.030f, 0.065f, 0.180f); FOGD = 0.010f; MAXD = 90; STEPS = 170;
    EXPO = 1.15f; CONTRAST = 0.45f; METAL_LIT = 0.30f; METAL_ENV = 1.0f;
    P3D_GROUND = 1;
    PF = fopen("params_2004.txt", "r"); if (!PF) { fprintf(stderr, "params_2004.txt manquant\n"); exit(1); }
}
static void frame_params(int f) {
    char line[4096]; rewind(PF); int i = 0;
    while (fgets(line, sizeof line, PF)) { if (i++ == f) break; }
    float a[40] = {0}; int n = 0; char *s = line, *e;
    while (n < 40) { float x = strtof(s, &e); if (e == s) break; a[n++] = x; s = e; }
    CAMP = VV(a[1], a[2], a[3]); TGTP = VV(a[4], a[5], a[6]); FOC = a[7]; PANG = a[8]; PPH = a[9]; PAMP = a[10];
    KEY = a[11]; SWEEP = a[12]; SWI = a[13];
    for (int k = 0; k < NL; k++) LY[k] = a[14 + k];
    ENV = a[23]; NEON = a[24]; CHASE = a[25]; PULSE = a[26];
    SUNC = mul(VV(1.50f, 1.40f, 1.28f), KEY);
    AMBU = mul(VV(0.040f, 0.065f, 0.150f), 0.3f + 0.7f * ENV); AMBD = mul(VV(0.030f, 0.008f, 0.015f), 0.3f + 0.7f * ENV);
    RIMC = mul(VV(0.20f, 0.45f, 0.95f), 0.3f + 0.7f * ENV);
    FOGC = mul(VV(0.030f, 0.065f, 0.180f), 0.35f + 0.65f * ENV);
}
static void frame_setup(V *cam, V *tgt, float *focal) { *cam = CAMP; *tgt = TGTP; *focal = FOC; }

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "usage: %s F0 F1 [ÉCHANTILLONS] > images.rgb\n", argv[0]); return 1; }
    int F0 = atoi(argv[1]), F1 = atoi(argv[2]), SPP = argc > 3 ? atoi(argv[3]) : 4;
    if (SPP < 1) SPP = 1; if (SPP > 8) SPP = 8;
    scene_init();
    unsigned char *buf = malloc(W * H * 3);
    for (int f = F0; f < F1; f++) {
        frame_params(f); T = f / 50.0f;
        V cam, tgt; float focal; frame_setup(&cam, &tgt, &focal);
        V fw = norm(sub(tgt, cam)), rt = norm(cross(VV(0, 1, 0), fw)), up = cross(fw, rt);
        #pragma omp parallel for schedule(dynamic, 2)
        for (int y = 0; y < H; y++)
            for (int x = 0; x < W; x++) {
                V acc = VV(0, 0, 0);
                for (int s = 0; s < SPP; s++) {
                    float jx = SPP == 1 ? 0.5f : fmodf(0.5f + s * 0.618034f, 1.0f), jy = SPP == 1 ? 0.5f : (s + 0.5f) / SPP;   // échantillons répartis dans le pixel
                    float px = (x + jx) / W * 2 - 1, py = 1 - (y + jy) / H * 2;
                    V rdir = norm(add(mul(fw, focal), add(mul(rt, px * (float)W / H), mul(up, py))));
                    V c = trace(cam, rdir, 0);
                    acc = add(acc, VV(tone(c.x), tone(c.y), tone(c.z)));
                }
                unsigned char *o = buf + (y * W + x) * 3; float k = 255.0f / SPP;
                o[0] = (unsigned char)fminf(acc.x * k, 255); o[1] = (unsigned char)fminf(acc.y * k, 255); o[2] = (unsigned char)fminf(acc.z * k, 255);
            }
        fwrite(buf, 1, W * H * 3, stdout); fflush(stdout);
        fprintf(stderr, "%d\n", f);
    }
    return 0;
}
