// La mer de nuages du ciel « Frutiger Aero » du rendu digicam (intro, écran titre) : une image fixe, rendue une fois.
// Nuages en volume (densité fractale, lumière du soleil qui traverse, diffusion vers l'avant), ciel bleu, soleil juste
// hors champ en haut à gauche (son halo déborde dans l'image), brume vers l'horizon.
//   gcc -O3 -ffast-math -march=native -fopenmp nuages.c -o nuages -lm && ./nuages 1800 1350 > ciel.ppm
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
typedef struct { float x, y, z; } V;
static inline V v3(float x, float y, float z) { V r = {x, y, z}; return r; }
static inline V add(V a, V b) { return v3(a.x + b.x, a.y + b.y, a.z + b.z); }
static inline V mul(V a, float k) { return v3(a.x * k, a.y * k, a.z * k); }
static inline V mulv(V a, V b) { return v3(a.x * b.x, a.y * b.y, a.z * b.z); }
static inline float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline V norm(V a) { return mul(a, 1.0f / sqrtf(dot(a, a))); }
static inline float clampf(float x, float a, float b) { return x < a ? a : (x > b ? b : x); }
static inline float sstep(float a, float b, float x) { float t = clampf((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
static inline float mixf(float a, float b, float t) { return a + (b - a) * t; }
static inline V mixv(V a, V b, float t) { return add(mul(a, 1 - t), mul(b, t)); }

static inline float hash3(int x, int y, int z) {
    uint32_t h = (uint32_t)x * 374761393u + (uint32_t)y * 668265263u + (uint32_t)z * 2246822519u;
    h = (h ^ (h >> 13)) * 1274126177u; h ^= h >> 16; return h * (1.0f / 4294967295.0f);
}
static float vnoise(V p) {
    float fx = floorf(p.x), fy = floorf(p.y), fz = floorf(p.z); int ix = (int)fx, iy = (int)fy, iz = (int)fz;
    float ux = p.x - fx, uy = p.y - fy, uz = p.z - fz;
    ux = ux * ux * ux * (ux * (ux * 6 - 15) + 10); uy = uy * uy * uy * (uy * (uy * 6 - 15) + 10); uz = uz * uz * uz * (uz * (uz * 6 - 15) + 10);
    float a = mixf(hash3(ix, iy, iz), hash3(ix + 1, iy, iz), ux), b = mixf(hash3(ix, iy + 1, iz), hash3(ix + 1, iy + 1, iz), ux);
    float c = mixf(hash3(ix, iy, iz + 1), hash3(ix + 1, iy, iz + 1), ux), d = mixf(hash3(ix, iy + 1, iz + 1), hash3(ix + 1, iy + 1, iz + 1), ux);
    return mixf(mixf(a, b, uy), mixf(c, d, uy), uz);
}
static float fbm(V p, int oct) { float s = 0, a = 0.5f, n = 0; for (int i = 0; i < oct; i++) { s += a * vnoise(p); n += a; p = add(mul(p, 2.03f), v3(1.7f, 9.2f, 3.1f)); a *= 0.5f; } return s / n; }
static float billow(V p, int oct) { float s = 0, a = 0.5f, n = 0; for (int i = 0; i < oct; i++) { s += a * fabsf(2 * vnoise(p) - 1); n += a; p = add(mul(p, 2.11f), v3(5.3f, 1.1f, 7.7f)); a *= 0.5f; } return s / n; }

static const float YB = 0.0f, YT = 1.7f, COV = 0.57f;
static float density(V p, int detail) {
    float h = (p.y - YB) / (YT - YB); if (h <= 0 || h >= 1) return 0;
    float prof = sstep(0.0f, 0.10f, h) * sstep(1.0f, 0.45f, h);                       // dessous plats, sommets arrondis
    float b = fbm(mul(p, 0.20f), 4);
    float c = (b - (1.0f - COV)) / COV * prof * 1.6f - (h * 0.35f);
    if (c <= 0) return 0;
    if (detail) { float e = billow(mul(p, 1.9f), 3); c = (c - e * 0.32f) / (1 - e * 0.32f); }   // bords en chou-fleur
    return fmaxf(c, 0) * 3.0f;
}

static V SUN, SUNC, ZEN, HOR, HAZE;
static V sky(V d) {
    float v = fmaxf(d.y, 0);
    V c = mixv(HOR, ZEN, powf(sstep(0.0f, 0.75f, v), 0.62f));
    float s = fmaxf(dot(d, SUN), 0);
    c = add(c, mul(v3(1.0f, 0.95f, 0.84f), powf(s, 16) * 0.30f + powf(s, 70) * 1.0f + powf(s, 900) * 8.0f));
    return c;
}
static float hg(float c, float g) { float g2 = g * g; return (1 - g2) / (4 * 3.14159f * powf(1 + g2 - 2 * g * c, 1.5f)); }

int main(int argc, char **argv) {
    int W = argc > 1 ? atoi(argv[1]) : 1800, H = argc > 2 ? atoi(argv[2]) : 1350, SS = 2;
    SUN = norm(v3(-0.60f, 0.40f, 0.70f)); SUNC = v3(1.0f, 0.96f, 0.88f);
    ZEN = v3(0.02f, 0.15f, 1.10f); HOR = v3(0.45f, 0.86f, 1.9f); HAZE = v3(0.70f, 1.05f, 1.9f);
    V cam = v3(0.0f, 2.20f, 0.0f); float pitch = 6.0f * 3.14159f / 180, f = 2.14f;
    V fw = norm(v3(0, sinf(pitch), cosf(pitch))), rt = v3(1, 0, 0), up = v3(0, cosf(pitch), -sinf(pitch));
    unsigned char *img = malloc((size_t)W * H * 3);
    #pragma omp parallel for schedule(dynamic, 2)
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) {
        V acc = v3(0, 0, 0);
        for (int s = 0; s < SS * SS; s++) {
            float px = ((x + (s % SS + 0.5f) / SS) / W * 2 - 1) * (float)W / H, py = 1 - (y + (s / SS + 0.5f) / SS) / H * 2;
            V d = norm(add(mul(fw, f), add(mul(rt, px), mul(up, py))));
            V col;
            if (d.y >= -0.0005f) col = sky(d);
            else {
                float t0 = (YT - cam.y) / d.y, t1 = (YB - cam.y) / d.y; if (t1 > 70) t1 = 70;
                float T = 1, t = t0; V L = v3(0, 0, 0); float cth = dot(d, SUN);
                float ph = mixf(hg(cth, 0.55f), hg(cth, -0.25f), 0.35f) * 4 * 3.14159f;
                for (int i = 0; i < 110 && t < t1; i++) {
                    float dt = clampf(0.018f * t, 0.025f, 0.55f);
                    V p = add(cam, mul(d, t + dt * 0.5f));
                    float den = density(p, t < 30);
                    if (den > 0.001f) {
                        float sh = 0; V q = p;                                                       // la lumière du soleil jusqu'ici
                        for (int k = 0; k < 6; k++) { float st = 0.06f * (1 << k) * 0.55f; q = add(q, mul(SUN, st)); sh += density(q, 0) * st; }
                        float Tl = expf(-sh * 3.2f) + 0.22f * expf(-sh * 0.55f);                   // + diffusion multiple (approchée)
                        float hgt = clampf((p.y - YB) / (YT - YB), 0, 1);
                        V amb = mixv(v3(0.22f, 0.36f, 0.78f), v3(0.55f, 0.78f, 1.35f), hgt);
                        float powder = 1 - expf(-den * 2.4f);
                        V S = add(mul(SUNC, Tl * ph * 1.9f * (0.45f + 0.55f * powder)), mul(amb, 0.42f + 0.25f * hgt));
                        float se = den * 1.6f, dT = expf(-se * dt);
                        L = add(L, mul(S, T * (1 - dT)));
                        T *= dT; if (T < 0.01f) break;
                    }
                    t += dt;
                }
                V behind = mixv(v3(0.35f, 0.55f, 1.0f), HAZE, sstep(-0.25f, 0.0f, d.y));
                col = add(L, mul(behind, T));
                float fog = 1 - expf(-t0 * 0.040f); col = mixv(col, HAZE, fog * 0.92f);       // la brume vers l'horizon
                col = add(col, mul(v3(1.0f, 0.95f, 0.84f), powf(fmaxf(cth, 0), 12) * 0.20f)); // le halo du soleil sur la brume
            }
            V tm = v3(1 - expf(-col.x * 1.05f), 1 - expf(-col.y * 1.05f), 1 - expf(-col.z * 1.05f));
            acc = add(acc, v3(powf(tm.x, 0.4545f), powf(tm.y, 0.4545f), powf(tm.z, 0.4545f)));
        }
        unsigned char *o = img + ((size_t)y * W + x) * 3; acc = mul(acc, 255.0f / (SS * SS));
        o[0] = (unsigned char)fminf(acc.x, 255); o[1] = (unsigned char)fminf(acc.y, 255); o[2] = (unsigned char)fminf(acc.z, 255);
    }
    printf("P6\n%d %d\n255\n", W, H); fwrite(img, 1, (size_t)W * H * 3, stdout);
    return 0;
}
