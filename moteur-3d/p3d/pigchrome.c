// Le cochon CHROME des titrages Y2K (rendu Canal Pork digicam, 17 déc. 2026) : le cochon standard n° 2 (porc4.h) tel quel,
// corps en chrome miroir (groin compris : une seule matière), couronne d'or, yeux noirs. Il tourne sur lui-même en trottinant,
// sur fond transparent (RGBA 256 x 256), même cadrage que pigspin.c (le cochon rose des titrages VHS).
// Le chrome ne vaut que par ce qu'il reflète : un ciel « studio années 2000 » (zénith bleu nuit, horizon blanc éclatant,
// bande de lumière et grande boîte à lumière en haut à gauche) au-dessus d'un sol sombre bordeaux, avec une ligne d'horizon nette.
// ./pigchrome NFR [focale] > pig_chrome.rgba   (NFR vues pour un tour complet, 4 foulées par tour ; focale 2.3 par défaut)
#include "p3d_core.h"
static float ANG, PH;
static inline V roty(V p, float c, float s) { return VV(p.x * c - p.z * s, p.y, p.z * c + p.x * s); }
static float map(V p, int *m) {
    V q = roty(p, cosf(ANG), sinf(ANG)); q.z += 0.25f; q.y -= 0.10f * fabsf(sinf(PH));
    return pig(q, PH, M_CHROME, m);
}
static V sky(V rd) {
    float y = rd.y, az = atan2f(rd.x, rd.z);
    if (y >= 0) {
        float h = sstep(0.0f, 0.10f, y);
        V c = mixv(VV(1.55f, 1.58f, 1.65f), VV(0.10f, 0.22f, 0.70f), powf(h, 0.8f));                  // horizon blanc éclatant, fin
        c = mixv(c, VV(0.015f, 0.04f, 0.22f), sstep(0.12f, 0.75f, y));                                   // zénith bleu nuit
        float band = expf(-sq((y - 0.34f) / 0.035f)) * (0.6f + 0.4f * cosf(az * 2.0f));                  // bande de lumière studio
        c = add(c, mul(VV(1.6f, 1.65f, 1.75f), band));
        V box = norm(VV(-0.55f, 0.62f, -0.55f));                                                          // grande boîte à lumière en haut à gauche
        c = add(c, mul(VV(2.6f, 2.6f, 2.7f), sstep(0.92f, 0.96f, dot(rd, box))));
        float rim = expf(-sq((az - 2.4f) / 0.16f)) * sstep(0.04f, 0.2f, y) * (1 - sstep(0.45f, 0.65f, y)); // filet cyan derrière, à droite
        c = add(c, mul(VV(0.2f, 0.9f, 1.6f), rim));
        return c;
    }
    float g = powf(sstep(0.0f, 0.80f, -y), 0.85f);                                                         // le sol du chrome classique : sombre
    V c = mixv(VV(0.09f, 0.015f, 0.035f), VV(1.05f, 0.52f, 0.20f), g);                                      // et bordeaux juste sous l'horizon,
    c = add(c, mul(VV(1.1f, 1.05f, 1.0f), expf(-sq((-y - 0.42f) / 0.07f))));                             // une bande claire dans le sol : du reflet argenté en bas aussi
    return mixv(c, VV(1.30f, 0.95f, 0.55f), sstep(0.75f, 1.0f, -y));                                       // puis chaud et doré vers le bas
}
static void material(int m, V p, V n, Mat *o) {}
static void scene_init(void) {
    LDIR = norm(VV(-0.5f, 0.75f, -0.6f)); SUNC = VV(1.6f, 1.55f, 1.5f);
    AMBU = VV(0.30f, 0.32f, 0.40f); AMBD = VV(0.10f, 0.05f, 0.06f); AMBC = VV(0.03f, 0.03f, 0.03f);
    RIMC = VV(0.30f, 0.55f, 0.75f); RIMD = norm(VV(0.6f, 0.3f, 1.0f));
    FOGC = VV(0, 0, 0); FOGD = 0.0f; MAXD = 30; STEPS = 140; EXPO = 1.0f; CONTRAST = 0.7f; METAL_LIT = 0.08f; METAL_ENV = 1.0f;
}
static void frame_setup(V *cam, V *tgt, float *focal) {}
static int hitp(V ro, V rd) {
    float t = 0.02f; int m;
    for (int i = 0; i < STEPS; i++) { float d = map(add(ro, mul(rd, t)), &m); if (d < 0.0012f * t + 0.0008f) return 1; t += d * 0.92f; if (t > MAXD) break; }
    return 0;
}
int main(int argc, char **argv) {
    int NFR = atoi(argv[1]);
    scene_init();
    V cam = VV(0, 2.5f, -6.4f), tgt = VV(0, 0.9f, 0); float focal = argc > 2 ? atof(argv[2]) : 2.3f;   // 2e argument : focale (5.6 pour l'intro HD)
    V fw = norm(sub(tgt, cam)), rt = norm(cross(VV(0, 1, 0), fw)), up = cross(fw, rt);
    unsigned char *buf = malloc(W * H * 4);
    for (int f = 0; f < NFR; f++) {
        ANG = 6.2832f * f / NFR; PH = 4 * ANG;
        #pragma omp parallel for schedule(dynamic, 4)
        for (int y = 0; y < H; y++)
            for (int x = 0; x < W; x++) {
                V acc = VV(0, 0, 0); float a = 0;
                for (int s = 0; s < 9; s++) {
                    float px = (x + (s % 3 + 0.5f) / 3) / W * 2 - 1, py = 1 - (y + (s / 3 + 0.5f) / 3) / H * 2;
                    V rd = norm(add(mul(fw, focal), add(mul(rt, px), mul(up, py))));
                    if (!hitp(cam, rd)) continue;
                    V c = trace(cam, rd, 0); acc = add(acc, VV(tone(c.x), tone(c.y), tone(c.z))); a += 1;
                }
                unsigned char *o = buf + (y * W + x) * 4;
                float k = a > 0 ? 255.0f / a : 0;
                o[0] = (unsigned char)fminf(acc.x * k, 255); o[1] = (unsigned char)fminf(acc.y * k, 255); o[2] = (unsigned char)fminf(acc.z * k, 255);
                o[3] = (unsigned char)(a * 255.0f / 9);
            }
        fwrite(buf, 1, W * H * 4, stdout);
    }
    return 0;
}
