// LE PONT : le moteur maison (filmclip.c) compilé en bibliothèque, pour en sortir les modèles en maillages. Voir ../outils/README.md
//   gcc -O3 -march=native -fopenmp -shared -fPIC -Dmain=film_main pont.c -o pont.so -lm      (moteur.c : filmclip.c préparé par compiler.sh)
// Un « modèle » est choisi (pont_cz, pont_dn, pont_simple, pont_scene) puis on l'interroge point par point : distance, matière, couleur, os.
#include "moteur.c"
#define E __attribute__((visibility("default")))
enum { G_CZ, G_DN, G_PORC, G_CHOPE, G_SCENE };
#define NB 19       // racine bassin buste tete oreille.L oreille.R queue puis, par côté, bras avant_bras main cuisse tibia pied
static int G, GSUB; static float GSC = 1; static cz_t GC; static pose_t GP; static rig_t GR; static dn_look_t GL; static dn_pose_t GDP; static dn_rig_t GDR; static chope_t GCH;
static float WB[6]; static int GBL; static float BQ, BZ, BT; static int WNOT[64], WNNOT, WONLY[64], WNONLY;

E int pont_init(void) {
    TX = malloc(sizeof(float) * TXW * TXH); FILE *f = fopen("txt.bin", "rb"); if (!f || fread(TX, sizeof(float), TXW * TXH, f) != TXW * TXH) return 1; fclose(f);
    setup(300); setup(200); setup(901);       // chaque séquence remplit ses personnages et ses décors
    return 0;
}
// ---------------------------------------------------------------- les citoyens
static void ga_pose(void) { cz_rest(&GC, &GP); GP.hand[0] = V(0.525f, 0.295f, 0.03f); GP.hand[1] = V(-0.525f, 0.295f, 0.03f); cz_rig(&GC, &GP, &GR); }
static void bling_ou(void) {       // où pendent la chaîne et la médaille de DJ Viteau : posées sur le ventre, comme dans cl_dj
    int mm; float qy = 0.30f; GBL = 0; for (int k = 0; k < 2; k++) { float z = 0.7f; for (int it = 0; it < 80; it++) { float e = cz_sdf(&GC, &GR, &GP, add(GR.ot, add(mul(GR.ty, qy), mul(GR.tz, z))), &mm); if (e < 0.002f) break; z -= fmaxf(e * 0.8f, 0.002f); } if (k == 0) { BQ = 0.24f; qy = BQ; } BZ = z; }
    BT = 0.47f; GBL = 1;
}
E void pont_cz(int tab, int i, int paillettes) {       // 0 CZA, 1 CZC, 2 RBZ, 3 CLZ, 4 CLV
    G = G_CZ; const cz_t *t = tab == 0 ? CZA : tab == 1 ? CZC : tab == 2 ? RBZ : tab == 3 ? CLZ : CLV; GC = t[i]; GC.prop = PROP_NONE; GSC = GC.sc; GBL = 0;
    if (paillettes) { static const v3 RBC[7] = {{0.95f, 0.60f, 0.10f}, {0.95f, 0.14f, 0.42f}, {0.50f, 0.72f, 0.98f}, {0.08f, 0.72f, 0.42f}, {0.52f, 0.22f, 0.95f}, {0.90f, 0.10f, 0.13f}, {0.92f, 0.88f, 0.98f}}; GC.cjack = GC.cbot = RBC[i]; GC.flags |= F_SEQUIN; }
    T = 0; ga_pose(); if (tab == 3 && i == 0) bling_ou();
}
E void pont_cz_libre(const float *c, const int *e) {       // un citoyen sur mesure : c = sc fat head leg snout ear eye, puis 13 couleurs ; e = top hat flags ptop pbot pdress papron
    G = G_CZ; cz_base(&GC); memcpy(&GC.sc, c, 7 * sizeof(float)); GC.skin = V(c[7], c[8], c[9]); memcpy(&GC.ctop, c + 10, 12 * 3 * sizeof(float));
    GC.top = e[0]; GC.hat = e[1]; GC.flags = e[2]; GC.ptop = e[3]; GC.pbot = e[4]; GC.pdress = e[5]; GC.papron = e[6]; GSC = GC.sc; T = 0; ga_pose();
}
E void pont_cz_lire(float *c, int *e) { memcpy(c, &GC.sc, 28); c[7] = GC.skin.x; c[8] = GC.skin.y; c[9] = GC.skin.z; memcpy(c + 10, &GC.ctop, 144); e[0] = GC.top; e[1] = GC.hat; e[2] = GC.flags; e[3] = GC.ptop; e[4] = GC.pbot; e[5] = GC.pdress; e[6] = GC.papron; }
// ---------------------------------------------------------------- le squelette du Danseur
static void gd_pose(void) { dn_rest(&GDP); GDP.pel.y = 1.0f; GDP.hand[0] = V(0.60f, 1.06f, 0.0f); GDP.hand[1] = V(-0.60f, 1.06f, 0.0f); GDP.fyaw[0] = GDP.fyaw[1] = 0; GDP.foot[0].x = 0.185f; GDP.foot[1].x = -0.185f; GDR.L = GL; dn_rig(&GDP, &GDR); }
E void pont_dn(int corps, const float *peau, const float *tissu, const float *cheveux, int coupe) {       // corps -1 : Martin Plaisir ; 0 à 7 : la bibliothèque de corps
    G = G_DN; if (corps < 0) { GL = DN_MARTIN; GSC = 1; }
    else { const float *q = DNBODY[corps]; v3 h = V(cheveux[0], cheveux[1], cheveux[2]); GL = (dn_look_t){V(peau[0], peau[1], peau[2]), h, add(mul(h, 1.25f), V(0.03f, 0.03f, 0.03f)), 1, coupe, q[0], q[1], q[2], q[3], q[4], 0, V(tissu[0], tissu[1], tissu[2]), (int)q[5], q[6], q[7]}; GSC = q[8] * 0.92f; }
    T = 0; gd_pose(); DNN = 0; DNLOOK = GL; dn_place(&GDP, V(0, 0, 0), 0, 1); DNLOOK = DN_MARTIN;
}
// ---------------------------------------------------------------- le porc de marche, la chope, les décors
E void pont_porc(int skin) { G = G_PORC; GSUB = skin; GSC = 1; T = 0; }
E void pont_chope(int part, float fill, float foam, float lace, float drip) { G = G_CHOPE; GSUB = part; GSC = 1; GCH = (chope_t){fill, foam, 0, lace, drip, 0, 0}; }       // part : 0 verre, 1 bière, 2 mousse, 3 sous-bock
E void pont_scene(float tb, const float *boite, int nnot, const int *notm, int nonly, const int *only) {       // le décor au temps tb, sans personnage ; boite : x0 y0 z0 x1 y1 z1 ; notm : matières ôtées ; only : seules matières gardées
    G = G_SCENE; GSC = 1; setup(tb); WN = 0; CDJ = -1; NOCZ = 1; NCH = 0; DNN = 0; DNON = 0; WLAMP = 1; memcpy(WB, boite, 24); WNNOT = nnot; memcpy(WNOT, notm, 4 * nnot); WNONLY = nonly; memcpy(WONLY, only, 4 * nonly);
}
E float pont_tram(void) { return TRZ; }      // où roule le tram de Douzi City
E void pont_t(float t) { T = t; }
E int pont_garde(int m) { for (int i = 0; i < WNNOT; i++) if (WNOT[i] == m) return 0; if (!WNONLY) return 1; for (int i = 0; i < WNONLY; i++) if (WONLY[i] == m) return 1; return 0; }

static float gsdf(v3 p, int *m) {
    p = mul(p, 1 / GSC); float d;
    switch (G) {
    case G_CZ: d = cz_sdf(&GC, &GR, &GP, p, m); if (GBL) { v3 q = CZ_Q, h = CZ_H; float hs = GR.HS;
            UN(fmaxf(len2(fabsf(h.x) - 0.160f, h.y - 0.318f) - 0.097f, fabsf(h.z - 0.326f) - 0.007f) * hs, W_CLENS)
            UN(fmaxf(len2(q.x, q.y - BQ) - 0.062f, fabsf(q.z - BZ - 0.014f) - 0.011f), W_PGOLD)
            if (q.z > 0) for (int s = 0; s < 2; s++) { float sg = s ? -1.0f : 1.0f; v3 a = V(sg * 0.035f, BQ + 0.055f, BZ + 0.006f), b = V(sg * 0.105f, 0.40f, 0.215f), c = V(sg * 0.15f, 0.47f, 0.12f); UN((fminf(sdCap(q, a, b, 0.014f), sdCap(q, b, c, 0.014f)) - 0.004f * sinf(q.y * 150.0f)) * 0.75f, W_PGOLD) } } break;
    case G_DN: d = dn_sdf(&GDR, p, m); break;
    case G_PORC: d = p4_sdf(p, 0, 0, W_PPINK, W_PEYE, W_PGOLD, m); break;
    case G_CHOPE: *m = GSUB;
        d = GSUB == 0 ? ch_glass(p) : GSUB == 1 ? fmaxf(ch_inner(p) + 0.0002f, p.y - ch_yb(&GCH)) : GSUB == 3 ? ch_coaster(p) : fminf(fmaxf(fmaxf(ch_inner(p) + 0.0002f, p.y - ch_yf(&GCH)), ch_yb(&GCH) + 0.0002f - p.y), ch_foamout(&GCH, p)); break;
    default: d = map(p, m); break;
    }
    return d * GSC;
}
E void pont_eval(int n, const float *p, float *d, int *m) {
    #pragma omp parallel for schedule(dynamic, 512)
    for (int i = 0; i < n; i++) { int mm = 0; float e = gsdf(V(p[3 * i], p[3 * i + 1], p[3 * i + 2]), &mm);
        d[i] = e; m[i] = mm; }
}
static v3 gnorm(v3 p, float e) { int m; float a = gsdf(V(p.x + e, p.y - e, p.z - e), &m), b = gsdf(V(p.x - e, p.y - e, p.z + e), &m), c = gsdf(V(p.x - e, p.y + e, p.z - e), &m), d = gsdf(V(p.x + e, p.y + e, p.z + e), &m); return mul(V(a - b - c + d, -a - b + c + d, -a + b - c + d), 0.25f / e); }
E void pont_projeter(int n, float *p, float *nr, int *m, float e, int it, float maxd) {       // ramène les points sur la vraie surface ; sort la normale et la matière
    #pragma omp parallel for schedule(dynamic, 256)
    for (int i = 0; i < n; i++) { v3 p0 = V(p[3 * i], p[3 * i + 1], p[3 * i + 2]), q = p0; int mm = 0;
        for (int k = 0; k < it; k++) { float d = gsdf(q, &mm); if (fabsf(d) < 0.02f * e) break; v3 g = gnorm(q, e); float g2 = fmaxf(dot(g, g), 0.15f); v3 r = sub(q, mul(g, clampf(d, -maxd, maxd) / g2)); if (len(sub(r, p0)) > maxd) break; q = r; }
        v3 g = nrm(gnorm(q, e)); gsdf(q, &mm); p[3 * i] = q.x; p[3 * i + 1] = q.y; p[3 * i + 2] = q.z; nr[3 * i] = g.x; nr[3 * i + 1] = g.y; nr[3 * i + 2] = g.z; m[i] = mm; }
}
S float rug(float spec, float gloss) { float r = powf(2.0f / (gloss + 2.0f), 0.25f); return clampf(mixf(0.92f, r, clampf(spec * 2.2f, 0, 1)), 0.05f, 1); }
E void pont_matiere(int n, const float *p, const float *nr, float *o) {       // o : couleur (3, linéaire), rugosité, métal, translucidité de la peau, lumière propre (3)
    #pragma omp parallel for schedule(dynamic, 256)
    for (int i = 0; i < n; i++) { v3 q = V(p[3 * i], p[3 * i + 1], p[3 * i + 2]), nn = V(nr[3 * i], nr[3 * i + 1], nr[3 * i + 2]), a = V(0.5f, 0.5f, 0.5f), em = V(0, 0, 0); float sp = 0.2f, gl = 20, ss = 0, me = 0; int m; float *r = o + 9 * i;
        if (G == G_CZ) { cmat_t M; gsdf(q, &m); cz_mat(&GC, &GP, m, &M); if (m == W_CLENS) { M.alb = V(0.015f, 0.012f, 0.02f); M.spec = 1.5f; M.gloss = 300; } if (m == W_PGOLD) { M.alb = V(1.0f, 0.74f, 0.30f); M.metal = 1; M.spec = 1.6f; M.gloss = 260; } a = M.alb; em = M.emis; sp = M.spec; gl = M.gloss; ss = clampf(M.sss, 0, 1); me = M.metal > 0; if (M.flat > 0) sp = 0.1f; if (GC.flags & F_SEQUIN) em = mul(em, 0.12f); }
        else if (G == G_DN) { mat_t M; memset(&M, 0, sizeof M); gsdf(q, &m); dn_material(mul(q, 1 / GSC), m, &M); a = M.alb; em = mul(M.emis, 0.12f); sp = M.spec; gl = M.gloss; ss = clampf(M.sss, 0, 1); me = m == D_GOLD; }
        else if (G == G_PORC) { gsdf(q, &m); if (m == W_PEYE) { a = V(0.02f, 0.02f, 0.02f); sp = 1.5f; gl = 200; } else if (m == W_PGOLD) { a = V(1.0f, 0.74f, 0.30f); me = 1; sp = 1.6f; gl = 260; }
            else if (GSUB == 0) { a = V(0.95f, 0.47f, 0.52f); sp = 0.5f; gl = 40; ss = 0.6f; } else if (GSUB == 1) { a = V(1.0f, 0.74f, 0.30f); me = 1; sp = 1.6f; gl = 260; } else { a = V(0.92f, 0.93f, 0.96f); me = 1; sp = 1.6f; gl = 1500; } }
        else if (G == G_CHOPE) { if (GSUB == 2) { float an = atan2f(q.z, q.x); a = mul(CH_FOAMC, 1.0f - 0.07f * vnoise(an * 64.0f + q.y * 210.0f, q.y * 760.0f) - 0.06f * vnoise(an * 21.0f, q.y * 240.0f + an * 5.0f)); sp = 0.1f; ss = 0.8f; }
            else if (GSUB == 3) { float d = len2(q.x, q.z); a = d > 0.057f ? V(0.80f, 0.60f, 0.22f) : (d > 0.041f && d < 0.053f) ? V(0.36f, 0.03f, 0.07f) : fabsf(d - 0.038f) < 0.0012f ? V(0.80f, 0.60f, 0.22f) : V(0.86f, 0.83f, 0.74f); sp = 0.05f; } }
        else { mat_t M; memset(&M, 0, sizeof M); M.alb = V(0.5f, 0.5f, 0.5f); M.spec = 0.15f; M.gloss = 30; map(q, &m);
            if (SHOT == 21) wmaterial(q, nn, m, 3.0f, &M); else if (SHOT == 20) cmaterial(q, nn, m, 3.0f, &M); else if (SHOT == 10) pmaterial(q, nn, m, 3.0f, &M); else material(q, nn, m, 3.0f, &M);
            a = M.alb; em = M.emis; sp = M.spec; gl = M.gloss; ss = clampf(M.sss, 0, 1); me = M.env > 0.55f; if (M.env > 0.9f) gl = fmaxf(gl, 260); }
        r[0] = a.x; r[1] = a.y; r[2] = a.z; r[3] = rug(sp, gl); r[4] = me; r[5] = ss; r[6] = em.x; r[7] = em.y; r[8] = em.z; }
}
// ---------------------------------------------------------------- les os : douze nombres chacun (origine, x, y = le long de l'os, z), dans le repère du modèle
static void os(float *o, int k, v3 a, v3 x, v3 y, v3 z) { float *r = o + 12 * k; a = mul(a, GSC); v3 v[4] = {a, x, y, z}; for (int i = 0; i < 4; i++) { r[3 * i] = v[i].x; r[3 * i + 1] = v[i].y; r[3 * i + 2] = v[i].z; } }
static void osd(float *o, int k, v3 a, v3 dir, v3 nx) { v3 y = nrm(dir), x = nrm(sub(nx, mul(y, dot(nx, y)))); os(o, k, a, x, y, cross(x, y)); }
static v3 pli(v3 a, v3 b, v3 c, v3 pole) { v3 n = nrm(cross(sub(c, a), pole)), k = cross(sub(b, a), sub(c, b)); float L = len(sub(b, a)) * len(sub(c, b)); if (len(k) > 0.12f * L) { k = nrm(k); return dot(k, n) < 0 ? mul(k, -1) : k; } return n; }
static void os_cz(const cz_t *C, const pose_t *P, const rig_t *R, float *o) {
    v3 tx = R->tx, ty = R->ty, tz = R->tz;
    #define TW(q) add(R->ot, add(add(mul(tx, (q).x), mul(ty, (q).y)), mul(tz, (q).z)))
    #define TD(q) add(add(mul(tx, (q).x), mul(ty, (q).y)), mul(tz, (q).z))
    #define HD(q) TD(add(add(mul(R->hx, (q).x), mul(R->hy, (q).y)), mul(R->hz, (q).z)))
    os(o, 0, V(0, 0, 0), V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)); os(o, 1, R->ot, tx, ty, tz); os(o, 2, TW(V(0, 0.22f, 0)), tx, ty, tz);
    v3 hp = TW(R->nk); os(o, 3, hp, TD(R->hx), TD(R->hy), TD(R->hz));
    for (int s = 0; s < 2; s++) { float sg = s ? -1.0f : 1.0f, a = 0.5f * (P->earflop[s] - 0.55f), c = cosf(a), n = sinf(a); v3 b = mul(V(sg * 0.245f, 0.400f, -0.015f), R->HS), y = V(sg * 0.492f, 0.818f, 0.296f), z = nrm(V(sg * 0.60f, -0.10f, 0.79f)); z = nrm(sub(z, mul(y, dot(y, z))));
        v3 y2 = add(mul(y, c), mul(z, n)); v3 z2 = sub(mul(z, c), mul(y, n)); y2 = HD(y2); z2 = HD(z2); os(o, 4 + s, add(hp, HD(b)), cross(y2, z2), y2, z2); }
    { v3 y = TD(R->ta), z = TD(R->tw); osd(o, 6, TW(R->tb), y, cross(y, z)); }
    for (int s = 0; s < 2; s++) { float sg = s ? -1.0f : 1.0f; int k = 7 + 6 * s; v3 n = pli(R->sh[s], R->el[s], R->ha[s], V(sg * 0.7f, -0.25f, -0.65f));
        osd(o, k, TW(R->sh[s]), TD(sub(R->el[s], R->sh[s])), TD(n)); osd(o, k + 1, TW(R->el[s]), TD(sub(R->ha[s], R->el[s])), TD(n)); osd(o, k + 2, TW(R->ha[s]), TD(R->fd[s]), TD(R->hn[s]));
        n = pli(R->hip[s], R->knee[s], R->foot[s], V(sg * 0.15f, 0, 1)); osd(o, k + 3, R->hip[s], sub(R->knee[s], R->hip[s]), n); osd(o, k + 4, R->knee[s], sub(R->foot[s], R->knee[s]), n);
        os(o, k + 5, R->foot[s], V(1, 0, 0), V(0, -R->fs[s], R->fc[s]), V(0, -R->fc[s], -R->fs[s])); }
}
static void os_dn(const dn_rig_t *R, float *o) {
    float hk = R->L.head; os(o, 0, V(0, 0, 0), V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)); os(o, 1, R->pel, R->px, R->py, R->pz); os(o, 2, sub(R->ch, mul(R->cy, 0.10f)), R->cx, R->cy, R->cz); os(o, 3, sub(R->hc, mul(R->hy, 0.16f * hk)), R->hx, R->hy, R->hz);
    for (int s = 0; s < 2; s++) { float sg = s ? -1.0f : 1.0f; v3 b = V(sg * 0.165f * hk, 0.13f * hk, -0.01f), y = nrm(V(sg * 0.5f, 0.86f, -0.1f)); v3 yw = add(add(mul(R->hx, y.x), mul(R->hy, y.y)), mul(R->hz, y.z)); osd(o, 4 + s, add(R->hc, add(add(mul(R->hx, b.x), mul(R->hy, b.y)), mul(R->hz, b.z))), yw, cross(yw, R->hz)); }
    { float a = 0.35f * sinf(R->P.tail); v3 y = add(mul(R->pz, -cosf(a)), mul(R->px, sinf(a))); osd(o, 6, add(R->pel, add(mul(R->py, 0.03f), mul(R->pz, -0.12f * R->L.bulk))), y, cross(y, R->py)); }
    for (int s = 0; s < 2; s++) { int k = 7 + 6 * s; v3 n = pli(R->sh[s], R->el[s], R->ha[s], R->P.epole[s]), d = sub(R->ha[s], R->el[s]);
        osd(o, k, R->sh[s], sub(R->el[s], R->sh[s]), n); osd(o, k + 1, R->el[s], d, n); osd(o, k + 2, R->ha[s], d, n);
        n = pli(R->hip[s], R->kn[s], R->an[s], R->P.kpole[s]); osd(o, k + 3, R->hip[s], sub(R->kn[s], R->hip[s]), n); osd(o, k + 4, R->kn[s], sub(R->an[s], R->kn[s]), n);
        float hl = 0.36f * R->P.heel[s]; v3 f = V(R->fs[s], 0, R->fc[s]), y = add(mul(f, cosf(hl)), V(0, -sinf(hl), 0)); osd(o, k + 5, add(R->ft[s], V(0, 0.075f + 0.045f * R->P.heel[s], 0)), y, V(R->fc[s], 0, -R->fs[s])); }
}
E void pont_os(float *o) { if (G == G_CZ) os_cz(&GC, &GP, &GR, o); else os_dn(&GDR, o); }
E void pont_poids(int n, const float *p, float *w) {       // à quels os tient chaque point, dans la pose de repos
    #pragma omp parallel for schedule(dynamic, 256)
    for (int i = 0; i < n; i++) { v3 q0 = mul(V(p[3 * i], p[3 * i + 1], p[3 * i + 2]), 1 / GSC); float *r = w + NB * i, d[NB]; for (int k = 0; k < NB; k++) { r[k] = 0; d[k] = 1e3f; } int m;
        if (G == G_CZ) { cz_sdf(&GC, &GR, &GP, q0, &m); int part = CZ_PART; v3 q = CZ_Q, h = CZ_H; float ey = CZ_EAR.y; const rig_t *R = &GR;
            if (m == C_HAT || m == C_GLASSES || m == C_BROW || m == C_MOUTH || m == C_TONGUE || m == C_EYE || part == 1 || part == 2) { r[3] = 1; continue; }
            if (m == W_CLENS) { r[3] = 1; continue; } if (m == W_PGOLD) { r[2] = 1; continue; }
            if (part == 3) { float e = sstep(0.0f, 0.14f, ey); r[h.x > 0 ? 4 : 5] = e; r[3] = 1 - e; continue; }
            if (part == 4) { float e = sstep(0.0f, 0.05f, dot(sub(q, R->tb), R->ta)); r[6] = e; r[1] = 1 - e; continue; }
            if (m == C_HOOF || m == C_SHOE) { r[q0.x > 0 ? 12 : 18] = 1; continue; }
            float jupe = m == C_DRESS || m == C_APRON || ((GC.flags & F_COAT) && m == C_JACKET) ? 1 : 0, to = cz_torso(R, q) - (jupe ? 0.10f : 0.0f), b = sstep(0.12f, 0.36f, q.y);
            d[1] = to + 0.05f * b; d[2] = to + 0.05f * (1 - b); if (m == C_SKIN) d[3] = sdEll(sub(h, CZ_HEADC), CZ_HEADR) * R->HS + 0.004f;
            for (int s = 0; s < 2; s++) { int k = 7 + 6 * s; if ((s == 0) != (q0.x > 0)) continue; v3 wr = sub(R->ha[s], mul(R->fd[s], 0.045f));
                d[k] = sdCap(q, R->sh[s], R->el[s], 0.075f); d[k + 1] = sdCap(q, R->el[s], wr, 0.070f); d[k + 2] = sdCap(q, add(wr, mul(R->fd[s], 0.02f)), add(R->ha[s], mul(R->fd[s], 0.10f)), 0.062f); if (m == C_NAIL) d[k + 2] = -1;
                d[k + 3] = sdCap(q0, R->hip[s], R->knee[s], 0.105f) + 0.12f * jupe; d[k + 4] = sdCap(q0, R->knee[s], add(R->foot[s], V(0, 0.03f, 0)), 0.095f) + 0.12f * jupe; d[k + 5] = sdCap(q0, add(R->foot[s], V(0, -0.01f, -0.02f)), add(R->foot[s], V(0, -0.01f, 0.12f)), 0.055f) + 0.2f * jupe; } }
        else if (G == G_DN) { dn_sdf(&GDR, q0, &m); const dn_rig_t *R = &GDR; v3 lh = DN_H, lp = cz_loc(sub(q0, R->pel), R->px, R->py, R->pz); float bk = R->L.bulk, bl = bk * (R->L.limb > 0 ? R->L.limb : 1), hk = R->L.head, H = len(sub(R->ch, R->pel));
            float ax = fabsf(lh.x), eo = (lh.y - 0.15f) * 0.86f + (ax - 0.165f) * 0.5f;
            if (m == D_EYE || m == D_SNOUT || m == D_HAIR) { r[3] = 1; continue; } if (m == D_BOOT) { r[q0.x > 0 ? 12 : 18] = 1; continue; } if (m == D_GOLD) { r[2] = 1; continue; }
            float dhd = sdEll(lh, V(0.235f, 0.21f, 0.215f)); if (m == D_SKIN && (dhd < 0.02f || (lh.y > 0.1f && ax < 0.4f))) { float e = lh.y > 0.12f ? sstep(0.0f, 0.10f, eo) * (ax > 0.13f) : 0; r[lh.x > 0 ? 4 : 5] = e; r[3] = 1 - e; continue; }
            if (m == D_SKIN && lp.z < -0.13f * bk && lp.y < 0.12f && lp.y > -0.08f && fabsf(lp.x) < 0.05f) { r[6] = 1; continue; }
            float bw = 0.18f * bk, u = clampf(lp.y / fmaxf(H, 0.1f), 0, 1.3f), b = sstep(0.25f, 0.85f, u); float tor = sdCap(q0, R->pel, R->ch, bw); d[1] = tor + 0.06f * b; d[2] = tor + 0.06f * (1 - b); if (m == D_SKIN) d[3] = dhd * hk + 0.03f;
            for (int s = 0; s < 2; s++) { int k = 7 + 6 * s; if ((s == 0) != (q0.x > 0)) continue; v3 fd = nrm(sub(R->ha[s], R->el[s]));
                d[k] = sdCap(q0, R->sh[s], R->el[s], 0.052f * bl); d[k + 1] = sdCap(q0, R->el[s], R->ha[s], 0.048f * bl); d[k + 2] = sdCap(q0, add(R->ha[s], mul(fd, 0.03f)), add(R->ha[s], mul(fd, 0.1f)), 0.05f); if (m == D_SKIN && dot(sub(q0, R->ha[s]), fd) > -0.02f) d[k + 2] = -1;
                d[k + 3] = sdCap(q0, R->hip[s], R->kn[s], 0.085f * bl); d[k + 4] = sdCap(q0, R->kn[s], R->ft[s], 0.075f * bl); } }
        else { r[0] = 1; continue; }
        float mn = 1e3f, su = 0; for (int k = 0; k < NB; k++) mn = fminf(mn, d[k]); for (int k = 0; k < NB; k++) { r[k] = d[k] > 900 ? 0 : expf(-(d[k] - mn) / 0.014f); if (r[k] < 0.02f) r[k] = 0; su += r[k]; } for (int k = 0; k < NB; k++) r[k] /= su; }
}
// ---------------------------------------------------------------- les mouvements : la pose du moteur au temps t, en os ; vis : sourire, bouche ouverte, paupière
E void pont_anim(int a, int var, float t, float *o, float *vis) {
    if (G == G_CZ && a < 10) { pose_t P; rig_t R; cz_rest(&GC, &P); float w = 6.2831853f * t;       // t : de 0 à 1 sur la boucle, sauf mention
        if (a == 1) cz_walk(&P, w, 1);
        else if (a >= 2 && a <= 4) { float k = sstep(0, 0.25f, t) * sstep(1, 0.75f, t); if (a == 2) cz_wave(&P, t * 6.2831853f * 4 / 9.5f, k); else if (a == 3) cz_salute(&P, k); else cz_cheers(&P, k); P.bob += 0.004f * sinf(w); }
        else if (a == 5) cl_dance(&P, 2 * w, var, 1);
        else { P.bob += 0.005f * sinf(2 * w); P.lean += 0.015f * sinf(w); P.hyaw += 0.10f * sinf(w + var); P.hroll += 0.035f * sinf(w + 2.1f * var); P.hpitch += 0.03f * sinf(2 * w + var); P.earflop[0] += 0.05f * sinf(2 * w); P.earflop[1] += 0.05f * sinf(2 * w + 1); P.earflop[var & 1] += 0.28f * sinf(PI * clampf((t - 0.4f) / 0.12f, 0, 1)) * sinf(t * 160); P.tail += 0.5f * sinf(t * 70) * sstep(0.55f, 0.6f, t) * sstep(0.85f, 0.75f, t); for (int s = 0; s < 2; s++) { P.hand[s].y += 0.004f * sinf(2 * w + 1.5f); P.hand[s].z += 0.012f * sinf(w + s); } }
        cz_rig(&GC, &P, &R); os_cz(&GC, &P, &R, o); vis[0] = P.smile; vis[1] = P.open; vis[2] = P.blink; }
    else if (G == G_CZ) { WN = 0; rb_dancer(var, t, 0, 0, 0); const pose_t *P = &WPP[0]; rig_t R; cz_rig(&GC, P, &R); os_cz(&GC, P, &R, o); vis[0] = P->smile; vis[1] = P->open; vis[2] = P->blink;       // la chorégraphie des Ranga Boyz : t en temps de la musique
        float c = WPC[0], s = WPS[0]; for (int k = 0; k < NB; k++) for (int j = 0; j < 4; j++) { float *r = o + 12 * k + 3 * j, x = r[0], z = r[2]; r[0] = c * x + s * z + (j ? 0 : WPX[0]); r[2] = -s * x + c * z + (j ? 0 : WPZ[0]); } }
    else { dn_pose_t P; float yw = 0; if (a == 10) ml_dance(t, &P, &yw); else { dn_rest(&P); float w = 6.2831853f * t; P.pel.y = 1.0f + 0.004f * sinf(2 * w); P.pel.x = 0.012f * sinf(w); P.proll = -0.03f * sinf(w); P.croll = 0.03f * sinf(w - 0.6f); P.hyaw = 0.10f * sinf(w + 1); P.hroll = -0.03f * sinf(w - 1.2f); P.tail = 2 * w; }
        dn_rig_t R; R.L = GL; dn_rig(&P, &R); os_dn(&R, o); vis[0] = P.smile; vis[1] = 0; vis[2] = P.lid; float c = cosf(yw), s = sinf(yw); for (int k = 0; k < NB; k++) for (int j = 0; j < 4; j++) { float *r = o + 12 * k + 3 * j, x = r[0], z = r[2]; r[0] = c * x + s * z; r[2] = -s * x + c * z; } }
}
// ---------------------------------------------------------------- les yeux (faits à part : ils bougent et clignent) : centre, rayons, dans le repère de la tête (os 3), en mètres
E void pont_yeux(float *o) { float es = 1 + 0.25f * GC.eye, k = GSC * GR.HS;
    if (G == G_CZ) { float v[6] = {0.160f * k, 0.318f * k, 0.250f * k, 0.078f * es * k, 0.092f * es * k, 0.062f * es * k}; memcpy(o, v, 24); }
    else { float h = GSC * GL.head, y0 = 0.16f * h; float v[6] = {0.088f * h, 0.060f * h + y0, 0.158f * h, 0.056f * h, 0.056f * h, 0.056f * h}; memcpy(o, v, 24); } }
E void pont_oeil_tex(int n, const float *e, int cote, float *rgb) {       // e : point de la sphère unité ; cote : +1 / -1
    for (int i = 0; i < n; i++) { v3 a = V(e[3 * i], e[3 * i + 1], e[3 * i + 2]), c;
        if (G == G_CZ) { float es = 1 + 0.25f * GC.eye; pose_t P = GP; P.blink = 0; P.happy = 0; P.looky = 0.05f; CZ_H = V(cote * (0.160f + 0.078f * es * a.x * cote), 0.318f + 0.092f * es * a.y, 0.250f + 0.062f * es * a.z); CZ_Q = V(0, 0, 0); CZ_PART = 1; cmat_t M; cz_mat(&(cz_t){.eye = GC.eye, .skin = V(0.93f, 0.93f, 0.90f)}, &P, C_EYE, &M); c = M.alb; if (a.y > 0.85f || a.z < 0.1f) c = V(0.93f, 0.93f, 0.90f); if (M.emis.x > 0) c = mix3(c, V(1, 1, 1), clampf(M.emis.x / 1.6f, 0, 1)); }
        else { float x = a.x * 0.056f * cote + 0.088f, y = a.y * 0.056f; c = V(0.95f, 0.94f, 0.90f); if (a.z > 0) { if (len2(x - 0.092f, y + 0.004f) < 0.026f) c = V(0.03f, 0.02f, 0.02f); if (len2(x - 0.100f, y - 0.008f) < 0.007f) c = V(1, 1, 1); } }
        rgb[3 * i] = c.x; rgb[3 * i + 1] = c.y; rgb[3 * i + 2] = c.z; }
}
E void pont_tete(int n, float *p) {       // du repère de l'os de la tête vers le modèle, en ramenant sur la surface suivant +z (pour la bouche) ; z sort corrigé
    float o[12 * NB]; pont_os(o); const float *r = o + 36; v3 O = V(r[0], r[1], r[2]), X = V(r[3], r[4], r[5]), Y = V(r[6], r[7], r[8]), Z = V(r[9], r[10], r[11]);
    for (int i = 0; i < n; i++) { float z = 0.5f * GSC; int m; for (int k = 0; k < 90; k++) { v3 w = add(O, add(add(mul(X, p[3 * i]), mul(Y, p[3 * i + 1])), mul(Z, z))); float d = gsdf(w, &m); if (d < 0.0004f) break; z -= fmaxf(d * 0.8f, 0.0005f); } p[3 * i + 2] = z; }
}
E void pont_info(float *o) { o[0] = GSC; if (G == G_CZ) { o[1] = GC.skin.x; o[2] = GC.skin.y; o[3] = GC.skin.z; o[4] = (GC.flags & F_LASH) != 0; } else { o[1] = GL.skin.x; o[2] = GL.skin.y; o[3] = GL.skin.z; o[4] = 0; } }
E void pont_rayon(const float *ro, const float *rd, float *o) {       // un rayon d'inspection : distance et matière touchée
    int m = -1; float t = 0; v3 a = V(ro[0], ro[1], ro[2]), b = nrm(V(rd[0], rd[1], rd[2]));
    for (int i = 0; i < 400 && t < 400; i++) { float d = gsdf(add(a, mul(b, t)), &m); if (d < 0.001f) break; t += d; } o[0] = t; o[1] = (float)m;
}
E void pont_trame(int nf, const float *uv, int N, int *tri, float *bar) {       // quel triangle couvre chaque pixel de la texture, et où (coordonnées barycentriques)
    for (int i = 0; i < N * N; i++) tri[i] = -1;
    for (int f = 0; f < nf; f++) { const float *u = uv + 6 * f; float x0 = u[0] * N - 0.5f, y0 = u[1] * N - 0.5f, x1 = u[2] * N - 0.5f, y1 = u[3] * N - 0.5f, x2 = u[4] * N - 0.5f, y2 = u[5] * N - 0.5f, D = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0); if (fabsf(D) < 1e-9f) continue;
        int ax = (int)clampf(floorf(fminf(x0, fminf(x1, x2)) - 0.5f), 0, N - 1), bx = (int)clampf(ceilf(fmaxf(x0, fmaxf(x1, x2)) + 0.5f), 0, N - 1), ay = (int)clampf(floorf(fminf(y0, fminf(y1, y2)) - 0.5f), 0, N - 1), by = (int)clampf(ceilf(fmaxf(y0, fmaxf(y1, y2)) + 0.5f), 0, N - 1);
        for (int y = ay; y <= by; y++) for (int x = ax; x <= bx; x++) { float b1 = ((x - x0) * (y2 - y0) - (x2 - x0) * (y - y0)) / D, b2 = ((x1 - x0) * (y - y0) - (x - x0) * (y1 - y0)) / D, b0 = 1 - b1 - b2;
            if (b0 < -1e-4f || b1 < -1e-4f || b2 < -1e-4f) continue; int i = y * N + x; tri[i] = f; bar[2 * i] = b1; bar[2 * i + 1] = b2; } }
}
E void pont_bottines(int k) { PBOT = k; }
