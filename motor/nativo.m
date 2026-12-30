// Las cuentas pesadas de pintar un fotograma, en C y para el chip del Mac. Lo compila solo `nativo.py` la primera vez (un segundo) y lo guarda.
// Cada función da EXACTAMENTE lo mismo que la de OpenCV que sustituye (mismas tablas de enteros, mismo redondeo). Si algo falla, `persona.py` y `monta.py` hacen la cuenta de siempre.
#import <AVFoundation/AVFoundation.h>
#include <arm_fp16.h>
#include <arm_neon.h>
#include <compression.h>
#include <math.h>
#include <pthread.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#define EXP __attribute__((visibility("default")))
typedef uint8_t u8;
typedef int16_t s16;
typedef uint16_t u16;
typedef uint32_t u32;
#define MIN2(a, b) ((a) < (b) ? (a) : (b))
#define MAX2(a, b) ((a) > (b) ? (a) : (b))
static inline int entre(int v, int a, int b) { return v < a ? a : v > b ? b : v; }

// ── la Lanczos de OpenCV: 32 posiciones por píxel y pesos de 15 bits, con su mismo reparto del redondeo ──
static s16 LAN[32][32][64];
static float L1[32][8];

static void lan1(float x, float *c) {
    static const double s45 = 0.70710678118654752440084436210485;
    static const double cs[][2] = {{1, 0}, {-s45, -s45}, {0, 1}, {s45, -s45}, {-1, 0}, {s45, s45}, {0, -1}, {-s45, s45}};
    float sum = 0;
    double y0 = -(x + 3) * M_PI * 0.25, s0 = sin(y0), c0 = cos(y0);
    for (int i = 0; i < 8; i++) {
        float d = x + 3 - i;
        if (fabsf(d) >= 1e-6f) {
            double y = -d * M_PI * 0.25;
            c[i] = (float)((cs[i][0] * s0 + cs[i][1] * c0) / (y * y));
        } else
            c[i] = 1e30f;
        sum += c[i];
    }
    sum = 1.f / sum;
    for (int i = 0; i < 8; i++) c[i] *= sum;
}
static void tabla2(s16 *it, int k, const float *t1) {
    for (int i = 0; i < 32; i++)
        for (int j = 0; j < 32; j++, it += k * k) {
            int s = 0;
            for (int a = 0; a < k; a++)
                for (int b = 0; b < k; b++) {
                    float v = t1[i * k + a] * t1[j * k + b];
                    s += it[a * k + b] = (s16)entre((int)lrintf(v * 32768.f), -32768, 32767);
                }
            if (s != 32768) {
                int d = s - 32768, h = k / 2, Ma = h, Mb = h, ma = h, mb = h;
                for (int a = h; a < h + 2; a++)
                    for (int b = h; b < h + 2; b++) {
                        if (it[a * k + b] < it[ma * k + mb]) ma = a, mb = b;
                        else if (it[a * k + b] > it[Ma * k + Mb]) Ma = a, Mb = b;
                    }
                if (d < 0) it[Ma * k + Mb] = (s16)(it[Ma * k + Mb] - d);
                else it[ma * k + mb] = (s16)(it[ma * k + mb] - d);
            }
        }
}
__attribute__((constructor)) static void tablas(void) {
    for (int i = 0; i < 32; i++) lan1(i * (1.f / 32), L1[i]);
    tabla2(&LAN[0][0][0], 8, &L1[0][0]);
}

// Del cuadro al original, como lo cuenta warpAffine: para cada columna (o fila), su punto entero y su fracción de 32
static void eje(double a, double b, int n, int *p, u8 *f) {
    for (int i = 0; i < n; i++) {
        int X = ((int)lrint(a * i * 1024) + (int)lrint(b * 1024) + 16) >> 5;
        p[i] = X >> 5, f[i] = X & 31;
    }
}
static void ejey(double a, double b, int n, int *p, u8 *f) {
    for (int i = 0; i < n; i++) {
        int Y = ((int)lrint((a * i + b) * 1024) + 16) >> 5;
        p[i] = Y >> 5, f[i] = Y & 31;
    }
}
static void inversa(const double *m, double *i4) {  // {ax, bx, ay, by}
    double D = m[0] * m[4] - m[1] * m[3];
    D = D != 0 ? 1. / D : 0;
    double A11 = m[4] * D, A22 = m[0] * D;
    i4[0] = A11, i4[1] = -A11 * m[2], i4[2] = A22, i4[3] = -A22 * m[5];
}

// ── de dónde salen las filas del original ──────────────────────────────────────────────────────
typedef struct {
    int w, h, x0, x1, ancho;         // tamaño del original y columnas que hacen falta (con margen)
    int repite;                      // fuera del original: 1 se repite el borde, 0 negro
    const u8 *bgr; size_t pbgr;      // en BGR seguido…
    const u8 *Y, *C; size_t pY, pC;  // …o tal como sale del chip de vídeo (luz, y color a media resolución)
} Fuente;

// Los pasos enteros con los que OpenCV pasa el bruto a BGR. Usa los pesos de BT.601 aunque el vídeo diga BT.709; el color de la casa (`Look`) está afinado sobre eso, así que aquí igual
static s16 tRV[256], tGU[256], tGV[256], tBU[256];
static int32_t YC;
__attribute__((constructor)) static void colores(void) {
    int64_t cy = ((int64_t)65536 * 255) / 219, q[4] = {104597, 132201, -25675, -53279};
    for (int i = 0; i < 4; i++) q[i] = (q[i] * 65536 + 0x8000) / cy;
    for (int i = 0; i < 256; i++) {
        tRV[i] = (s16)(-(q[0] >> 9) + ((i * q[0]) >> 16));
        tBU[i] = (s16)(-(q[1] >> 9) + ((i * q[1]) >> 16));
        tGU[i] = (s16)(-(q[2] >> 9) + ((i * q[2]) >> 16));
        tGV[i] = (s16)(-(q[3] >> 9) + ((i * q[3]) >> 16));
    }
    YC = (int32_t)(-((int64_t)384 << 16) - 512 * cy - ((int64_t)16 << 16) + 0x8000 + 838 * cy);
}

static int recorta(Fuente *f, int k, const int *px, int W) {  // qué columnas del original hacen falta para esas de destino
    int a = 1 << 30, b = -(1 << 30);
    for (int x = 0; x < W; x++) a = MIN2(a, px[x]), b = MAX2(b, px[x]);
    a = a - k / 2 + 1, b = b + k / 2 + 1;
    if (a < -64 || b > f->w + 64) return 0;  // el cuadro se sale del original: que lo haga OpenCV
    f->x0 = a & ~1, f->x1 = b, f->ancho = (b - f->x0 + 32 + 15) & ~15;
    return 1;
}
// la fila `y` del original separada en B, G y R (cada una de `ancho`), con sus márgenes. Fuera por arriba o por abajo no se llama
static void separa(const Fuente *f, int y, s16 *o) {
    int a = MAX2(0, f->x0), b = MIN2(f->w, f->x1), n = b - a;
    s16 *B = o + (a - f->x0), *G = B + f->ancho, *R = G + f->ancho;
    if (f->bgr) {
        const u8 *s = f->bgr + f->pbgr * y + 3 * a;
        int x = 0;
        for (; x + 16 <= n; x += 16) {
            uint8x16x3_t v = vld3q_u8(s + 3 * x);
            vst1q_s16(B + x, vreinterpretq_s16_u16(vmovl_u8(vget_low_u8(v.val[0])))), vst1q_s16(B + x + 8, vreinterpretq_s16_u16(vmovl_high_u8(v.val[0])));
            vst1q_s16(G + x, vreinterpretq_s16_u16(vmovl_u8(vget_low_u8(v.val[1])))), vst1q_s16(G + x + 8, vreinterpretq_s16_u16(vmovl_high_u8(v.val[1])));
            vst1q_s16(R + x, vreinterpretq_s16_u16(vmovl_u8(vget_low_u8(v.val[2])))), vst1q_s16(R + x + 8, vreinterpretq_s16_u16(vmovl_high_u8(v.val[2])));
        }
        for (; x < n; x++) B[x] = s[3 * x], G[x] = s[3 * x + 1], R[x] = s[3 * x + 2];
    } else {  // `a` es par. Lo que se escribe de más cae en el margen y se tapa luego
        const u8 *Y = f->Y + f->pY * y, *C = f->C + f->pC * (y >> 1);
        const int16x8_t m = vdupq_n_s16(255), z = vdupq_n_s16(0);
        const int32x4_t yc = vdupq_n_s32(YC);
        for (int x = a; x < b; x += 8) {
            s16 r[8], g[8], u[8];
            u8 yy[8] = {0};
            int q = MIN2(8, f->w - x);
            for (int i = 0; 2 * i < q; i++) {
                int U = C[x + 2 * i], V = C[x + 2 * i + 1];
                r[2 * i] = r[2 * i + 1] = tRV[V], g[2 * i] = g[2 * i + 1] = (s16)(tGU[U] + tGV[V]), u[2 * i] = u[2 * i + 1] = tBU[U];
            }
            if (q < 8) memcpy(yy, Y + x, q);
            int16x8_t l = vreinterpretq_s16_u16(vmovl_u8(vld1_u8(q < 8 ? yy : Y + x)));
#define CANAL(q, d) { int16x8_t i = vaddq_s16(l, vld1q_s16(q)); \
            int16x8_t h = vcombine_s16(vshrn_n_s32(vmlal_n_s16(yc, vget_low_s16(i), 10773), 16), vshrn_n_s32(vmlal_n_s16(yc, vget_high_s16(i), 10773), 16)); \
            vst1q_s16(d + (x - a), vminq_s16(vmaxq_s16(vaddq_s16(i, h), z), m)); }
            CANAL(u, B) CANAL(g, G) CANAL(r, R)
#undef CANAL
        }
    }
    for (int c = 0; c < 3; c++) {
        s16 *q = o + c * f->ancho, i = f->repite ? q[a - f->x0] : 0, d = f->repite ? q[b - 1 - f->x0] : 0;
        for (int x = 0; x < a - f->x0; x++) q[x] = i;
        for (int x = b - f->x0; x < f->ancho; x++) q[x] = d;
    }
}

// ── la cúbica de OpenCV 5: en media precisión, primero a lo ancho y luego a lo alto ─────────────
typedef float16_t f16;
static void ejecub(double a, double b, int n, int *p, f16 *c) {  // c: cuatro pesos seguidos por punto
    const f16 A = -.75f, A2 = 1.25f, A3 = 2.25f, U = 1;
    for (int i = 0; i < n; i++) {
        float X = fmaf((float)a, (float)i, (float)b), e = floorf(X);
        p[i] = (int)e;
        f16 t = (f16)(X - e), v = vsubh_f16(U, t), t2 = vmulh_f16(t, t), v2 = vmulh_f16(v, v);
        f16 c0 = vmulh_f16(A, vmulh_f16(t, v2)), c3 = vmulh_f16(A, vmulh_f16(t2, v));
        f16 c1 = vfmah_f16(U, vfmah_f16(-A3, A2, t), t2);
        c[4 * i] = c0, c[4 * i + 1] = c1, c[4 * i + 2] = vsubh_f16(vsubh_f16(vsubh_f16(U, c0), c1), c3), c[4 * i + 3] = c3;
    }
}
static inline float16x8x4_t cuatro(const f16 *a, const f16 *b, const f16 *c, const f16 *d, const f16 *e, const f16 *f, const f16 *g, const f16 *h) {  // ocho grupos de cuatro, girados
    float16x8_t q0 = vcombine_f16(vld1_f16(a), vld1_f16(e)), q1 = vcombine_f16(vld1_f16(b), vld1_f16(f)), q2 = vcombine_f16(vld1_f16(c), vld1_f16(g)), q3 = vcombine_f16(vld1_f16(d), vld1_f16(h));
    float32x4_t t0 = vreinterpretq_f32_f16(vtrn1q_f16(q0, q1)), t1 = vreinterpretq_f32_f16(vtrn2q_f16(q0, q1)), t2 = vreinterpretq_f32_f16(vtrn1q_f16(q2, q3)), t3 = vreinterpretq_f32_f16(vtrn2q_f16(q2, q3));
    return (float16x8x4_t){{vreinterpretq_f16_f32(vtrn1q_f32(t0, t2)), vreinterpretq_f16_f32(vtrn1q_f32(t1, t3)), vreinterpretq_f16_f32(vtrn2q_f32(t0, t2)), vreinterpretq_f16_f32(vtrn2q_f32(t1, t3))}};
}
static void gira4(f16 *c, int W) {  // los pesos de cada ocho puntos, girados de una vez para todas las filas
    for (int x = 0; x < W; x += 8, c += 32) vst1q_f16_x4(c, *(float16x8x4_t[]){cuatro(c, c + 4, c + 8, c + 12, c + 16, c + 20, c + 24, c + 28)});
}
static void ancho4(const f16 *s, const int *p, const f16 *c, int W, f16 *o) {  // W, múltiplo de 8. `s` ya corrido: s[p-1] es el primer vecino
    for (int x = 0; x < W; x += 8, p += 8, c += 32) {
        float16x8x4_t v = cuatro(s + p[0], s + p[1], s + p[2], s + p[3], s + p[4], s + p[5], s + p[6], s + p[7]);
        float16x8x4_t w = vld1q_f16_x4(c);
        vst1q_f16(o + x, vfmaq_f16(vfmaq_f16(vfmaq_f16(vmulq_f16(v.val[0], w.val[0]), v.val[1], w.val[1]), v.val[2], w.val[2]), v.val[3], w.val[3]));
    }
}
static void alto4(f16 *const r[4], const f16 *c, int n, u8 *o) {
    for (int x = 0; x < n; x += 8) {
        float16x8_t s = vmulq_n_f16(vld1q_f16(r[0] + x), c[0]);
        s = vfmaq_n_f16(s, vld1q_f16(r[1] + x), c[1]), s = vfmaq_n_f16(s, vld1q_f16(r[2] + x), c[2]), s = vfmaq_n_f16(s, vld1q_f16(r[3] + x), c[3]);
        vst1_u8(o + x, vqmovn_u16(vcvtnq_u16_f16(s)));
    }
}
typedef struct {  // lo que hace falta para ir sacando filas en orden
    Fuente f;
    int W, *px, *py, cual[4];
    f16 *cx, *cy, *fila[4], *crudo;
    s16 *sep;
} Cubica;
static void suelta4(Cubica *q) { free(q->px), free(q->cx), free(q->crudo), free(q->sep); }
static int prepara4(Cubica *q, const double *m, int W, int H) {
    double i[4];
    inversa(m, i);
    q->W = W;
    q->px = malloc(sizeof(int) * (W + H)), q->py = q->px + W;
    q->cx = malloc(sizeof(f16) * 4 * (W + H)), q->cy = q->cx + 4 * W;
    ejecub(i[0], i[1], W, q->px, q->cx), ejecub(i[2], i[3], H, q->py, q->cy);
    q->crudo = NULL, q->sep = NULL;
    if (W % 8 || !recorta(&q->f, 4, q->px, W)) return 0;
    gira4(q->cx, W);
    q->sep = malloc(sizeof(s16) * 3 * q->f.ancho + 64);
    q->crudo = malloc(sizeof(f16) * (3 * q->f.ancho + 32 + 4 * 3 * W + 64));
    for (int k = 0; k < 4; k++) q->fila[k] = q->crudo + 3 * q->f.ancho + 32 + 3 * W * k, q->cual[k] = -(1 << 30);
    return 1;
}
static void saca4(Cubica *q, int y, u8 *o) {  // la fila `y` del cuadro: B, G y R, una detrás de otra
    f16 *r[4];
    for (int k = 0; k < 4; k++) {
        int s = q->py[y] - 1 + k, t = q->f.repite ? entre(s, 0, q->f.h - 1) : entre(s, -1, q->f.h), h = t & 3;
        if (q->f.repite && t != s) h = t & 3;
        if (q->cual[h] != t) {
            q->cual[h] = t;
            if (t < 0 || t >= q->f.h) memset(q->fila[h], 0, sizeof(f16) * 3 * q->W);
            else {
                int n = 3 * q->f.ancho;
                separa(&q->f, t, q->sep);
                for (int x = 0; x < n; x += 8) vst1q_f16(q->crudo + x, vcvtq_f16_s16(vld1q_s16(q->sep + x)));
                for (int c = 0; c < 3; c++) ancho4(q->crudo + c * q->f.ancho - 1 - q->f.x0, q->px, q->cx, q->W, q->fila[h] + c * q->W);
            }
        }
        r[k] = q->fila[h];
    }
    alto4(r, q->cy + 4 * y, 3 * q->W, o);
}

// ── la Lanczos ─────────────────────────────────────────────────────────────────────────────────
// OpenCV suma 64 vecinos por punto con pesos enteros. Aquí se hace en dos pasadas de 8 con decimales, que cuesta la cuarta parte y se separa de aquella menos de 0,03 niveles;
// los puntos que caen tan cerca del medio que el redondeo podría cambiar se vuelven a sumar con sus 64 pesos enteros. Sale lo mismo, punto por punto.
typedef struct {
    Fuente f;
    int W, *px, *py, cual[8];
    u8 *fx, *fy, *o;
    s16 *fila[8], *todo;       // las filas del original
    float *larga[8], *crudo;   // y ya estiradas a lo ancho
} Lanczos;
static void suelta8(Lanczos *q) { free(q->px), free(q->fx), free(q->todo), free(q->crudo); }
static int prepara8(Lanczos *q, const double *m, int W, int H) {
    double i[4];
    inversa(m, i);
    q->W = W, q->px = malloc(sizeof(int) * (W + H)), q->py = q->px + W, q->fx = malloc(W + H + 3 * W + 32), q->fy = q->fx + W, q->o = q->fy + H, q->todo = NULL, q->crudo = NULL;
    eje(i[0], i[1], W, q->px, q->fx), ejey(i[2], i[3], H, q->py, q->fy);
    if (W % 8 || !q->f.repite || !recorta(&q->f, 8, q->px, W)) return 0;
    int n = 3 * q->f.ancho;
    q->todo = malloc(sizeof(s16) * n * 8 + 64), q->crudo = malloc(sizeof(float) * (n + 16 + 8 * 3 * W));
    for (int k = 0; k < 8; k++) q->cual[k] = -1, q->fila[k] = q->todo + n * k, q->larga[k] = q->crudo + n + 16 + 3 * W * k;
    return 1;
}
static u8 entera(const s16 *const *r, const s16 *w) {  // los 64 vecinos de un punto, con sus pesos enteros
    int32x4_t s = vdupq_n_s32(0);
    for (int k = 0; k < 8; k++) {
        int16x8_t a = vld1q_s16(r[k]), b = vld1q_s16(w + 8 * k);
        s = vmlal_high_s16(vmlal_s16(s, vget_low_s16(a), vget_low_s16(b)), a, b);
    }
    return (u8)entre((vaddvq_s32(s) + (1 << 14)) >> 15, 0, 255);
}
static void saca8(Lanczos *q, int y, u8 *d) {  // la fila `y` del cuadro, BGR seguido
    int W = q->W, A = q->f.ancho, h[8];
    for (int i = 0; i < 8; i++) {
        int t = entre(q->py[y] - 3 + i, 0, q->f.h - 1);
        h[i] = t & 7;
        if (q->cual[h[i]] == t) continue;
        q->cual[h[i]] = t;
        s16 *s = q->fila[h[i]];
        separa(&q->f, t, s);
        for (int x = 0; x < 3 * A; x += 8) {
            int16x8_t v = vld1q_s16(s + x);
            vst1q_f32(q->crudo + x, vcvtq_f32_s32(vmovl_s16(vget_low_s16(v)))), vst1q_f32(q->crudo + x + 4, vcvtq_f32_s32(vmovl_high_s16(v)));
        }
        for (int c = 0; c < 3; c++) {
            const float *g = q->crudo + c * A - 3 - q->f.x0;
            float *o = q->larga[h[i]] + c * W;
            for (int x = 0; x < W; x += 4) {
                float32x4_t v[4];
                for (int j = 0; j < 4; j++) {
                    const float *e = g + q->px[x + j], *w = L1[q->fx[x + j]];
                    v[j] = vfmaq_f32(vmulq_f32(vld1q_f32(e), vld1q_f32(w)), vld1q_f32(e + 4), vld1q_f32(w + 4));
                }
                vst1q_f32(o + x, vpaddq_f32(vpaddq_f32(v[0], v[1]), vpaddq_f32(v[2], v[3])));
            }
        }
    }
    const float *w = L1[q->fy[y]];
    const float32x4_t w0 = vld1q_f32(w), w1 = vld1q_f32(w + 4), medio = vdupq_n_f32(.5f), poco = vdupq_n_f32(.03f), casi = vdupq_n_f32(.97f);
    for (int c = 0; c < 3; c++) {
        const float *r[8];
        for (int i = 0; i < 8; i++) r[i] = q->larga[h[i]] + c * W;
        for (int x = 0; x < W; x += 8) {
            int32x4_t e[2];
            uint32x4_t duda[2];
            for (int j = 0; j < 2; j++) {
                int z = x + 4 * j;
                float32x4_t v = vfmaq_laneq_f32(medio, vld1q_f32(r[0] + z), w0, 0);
                v = vfmaq_laneq_f32(v, vld1q_f32(r[1] + z), w0, 1), v = vfmaq_laneq_f32(v, vld1q_f32(r[2] + z), w0, 2), v = vfmaq_laneq_f32(v, vld1q_f32(r[3] + z), w0, 3);
                v = vfmaq_laneq_f32(v, vld1q_f32(r[4] + z), w1, 0), v = vfmaq_laneq_f32(v, vld1q_f32(r[5] + z), w1, 1), v = vfmaq_laneq_f32(v, vld1q_f32(r[6] + z), w1, 2), v = vfmaq_laneq_f32(v, vld1q_f32(r[7] + z), w1, 3);
                e[j] = vcvtmq_s32_f32(v);
                float32x4_t p = vsubq_f32(v, vcvtq_f32_s32(e[j]));
                duda[j] = vorrq_u32(vcltq_f32(p, poco), vcgtq_f32(p, casi));
            }
            vst1_u8(q->o + c * W + x, vqmovun_s16(vcombine_s16(vqmovn_s32(e[0]), vqmovn_s32(e[1]))));
            uint64_t m = vget_lane_u64(vreinterpret_u64_u8(vmovn_u16(vcombine_u16(vmovn_u32(duda[0]), vmovn_u32(duda[1])))), 0);
            while (m) {
                int j = __builtin_ctzll(m) >> 3, z = x + j;
                m &= ~(0xffull << (8 * j));
                const s16 *f[8];
                for (int i = 0; i < 8; i++) f[i] = q->fila[h[i]] + c * A - 3 - q->f.x0 + q->px[z];
                q->o[c * W + z] = entera(f, LAN[q->fy[y]][q->fx[z]]);
            }
        }
    }
    for (int x = 0; x < W; x += 8) vst3_u8(d + 3 * x, ((uint8x8x3_t){{vld1_u8(q->o + x), vld1_u8(q->o + W + x), vld1_u8(q->o + 2 * W + x)}}));
}

// warpAffine de una imagen BGR, sin giro. k: 4 cúbica, 8 Lanczos (con el borde repetido)
EXP int lleva(const u8 *s, int w, int h, long paso, const double *m, int k, int repite, u8 *d, int W, int H) {
    Fuente f = {.w = w, .h = h, .repite = repite, .bgr = s, .pbgr = paso};
    int bien;
    if (k == 4) {
        Cubica q = {.f = f};
        if ((bien = prepara4(&q, m, W, H))) {
            u8 *o = malloc(3 * W + 16);
            for (int y = 0; y < H; y++) {
                saca4(&q, y, o);
                u8 *e = d + (size_t)3 * W * y;
                for (int x = 0; x < W; x += 8) vst3_u8(e + 3 * x, ((uint8x8x3_t){{vld1_u8(o + x), vld1_u8(o + W + x), vld1_u8(o + 2 * W + x)}}));
            }
            free(o);
        }
        suelta4(&q);
    } else {
        Lanczos q = {.f = f};
        if ((bien = prepara8(&q, m, W, H)))
            for (int y = 0; y < H; y++) saca8(&q, y, d + (size_t)3 * W * y);
        suelta8(&q);
    }
    return bien;
}

// ── el bruto, descodificado por el chip de vídeo ───────────────────────────────────────────────
typedef struct {
    void *lee, *sale;     // AVAssetReader y su salida
    CMSampleBufferRef b;  // el fotograma de ahora
    int n;                // cuál es
    int w, h;
    double cero, fps;     // el segundo del primer fotograma
} Lector;

EXP void cierra(Lector *l) {
    if (!l) return;
    @autoreleasepool {
        if (l->b) CFRelease(l->b);
        if (l->sale) CFBridgingRelease(l->sale);
        if (l->lee) [(AVAssetReader *)CFBridgingRelease(l->lee) cancelReading];
    }
    free(l);
}
static CMFormatDescriptionRef formato(AVAssetTrack *t) { return t.formatDescriptions.count == 1 ? (__bridge CMFormatDescriptionRef)t.formatDescriptions[0] : NULL; }
static int mismo(CMFormatDescriptionRef f, CFStringRef k, CFStringRef v) {
    CFTypeRef x = CMFormatDescriptionGetExtension(f, k);
    return x && CFEqual(x, v);
}
// Abre el vídeo listo para dar el fotograma `n` y los que siguen. NULL si no es como los que hace el corte (8 bits, BT.709, 30 por segundo, sin girar): entonces lo lee OpenCV
EXP Lector *abre(const char *ruta, int n) {
    @autoreleasepool {
        AVURLAsset *a = [AVURLAsset URLAssetWithURL:[NSURL fileURLWithPath:@(ruta)] options:@{AVURLAssetPreferPreciseDurationAndTimingKey : @YES}];
        NSArray<AVAssetTrack *> *ts = [a tracksWithMediaType:AVMediaTypeVideo];
        if (ts.count != 1) return NULL;
        AVAssetTrack *t = ts[0];
        CMFormatDescriptionRef f = formato(t);
        if (!f || !CGAffineTransformIsIdentity(t.preferredTransform)) return NULL;
        CMVideoDimensions d = CMVideoFormatDescriptionGetDimensions(f);
        FourCharCode c = CMFormatDescriptionGetMediaSubType(f);
        CFNumberRef bits = CMFormatDescriptionGetExtension(f, CFSTR("BitsPerComponent"));
        int q = 8;
        if (bits) CFNumberGetValue(bits, kCFNumberIntType, &q);
        if ((c != 'hvc1' && c != 'hev1' && c != 'avc1') || q != 8 || (d.width | d.height) & 1 || !mismo(f, kCMFormatDescriptionExtension_YCbCrMatrix, kCMFormatDescriptionYCbCrMatrix_ITU_R_709_2)) return NULL;
        CFTypeRef todo = CMFormatDescriptionGetExtension(f, kCMFormatDescriptionExtension_FullRangeVideo);
        if (todo && CFEqual(todo, kCFBooleanTrue)) return NULL;
        double fps = t.nominalFrameRate;
        if (fabs(fps - 30) > .02) return NULL;
        AVSampleCursor *k = [t makeSampleCursorAtFirstSampleInDecodeOrder];
        if (!k) return NULL;
        AVAssetTrackSegment *g = nil;  // algunos planos empiezan con un hueco de un fotograma (su lista de edición): el primero es el primero que hay, como en OpenCV
        for (AVAssetTrackSegment *s in t.segments)
            if (!s.empty) {
                if (g) return NULL;
                g = s;
            }
        if (!g) return NULL;
        Lector *l = calloc(1, sizeof(Lector));
        l->n = -1, l->w = d.width, l->h = d.height, l->fps = 30;
        l->cero = CMTimeGetSeconds(g.timeMapping.target.start) + CMTimeGetSeconds(k.presentationTimeStamp) - CMTimeGetSeconds(g.timeMapping.source.start);
        NSError *e = nil;
        AVAssetReader *r = [[AVAssetReader alloc] initWithAsset:a error:&e];
        AVAssetReaderTrackOutput *o = [[AVAssetReaderTrackOutput alloc] initWithTrack:t outputSettings:@{(id)kCVPixelBufferPixelFormatTypeKey : @(kCVPixelFormatType_420YpCbCr8BiPlanarVideoRange)}];
        o.alwaysCopiesSampleData = NO;
        if (!r || e || ![r canAddOutput:o]) { free(l); return NULL; }
        [r addOutput:o];
        if (n > 0) r.timeRange = CMTimeRangeMake(CMTimeMakeWithSeconds(l->cero + (n + .25) / 30, 90000), kCMTimePositiveInfinity);  // dentro ya del fotograma `n`: el primero que sale es él
        l->lee = (void *)CFBridgingRetain(r), l->sale = (void *)CFBridgingRetain(o);
        if (![r startReading]) { cierra(l); return NULL; }
        return l;
    }
}
EXP int cuadro(Lector *l, int n) {  // avanza hasta el fotograma `n`. 1 si lo tiene
    @autoreleasepool {
        AVAssetReaderTrackOutput *o = (__bridge AVAssetReaderTrackOutput *)l->sale;
        while (l->n < n) {
            CMSampleBufferRef b = [o copyNextSampleBuffer];
            if (!b) return 0;
            if (!CMSampleBufferGetImageBuffer(b)) { CFRelease(b); continue; }
            if (l->b) CFRelease(l->b);
            l->b = b;
            l->n = (int)lrint((CMTimeGetSeconds(CMSampleBufferGetPresentationTimeStamp(b)) - l->cero) * l->fps);
        }
        return l->n == n;
    }
}
EXP double cero(Lector *l) { return l->cero; }
static CVPixelBufferRef toma(Lector *l, Fuente *f) {
    CVPixelBufferRef p = CMSampleBufferGetImageBuffer(l->b);
    if (CVPixelBufferGetPixelFormatType(p) != kCVPixelFormatType_420YpCbCr8BiPlanarVideoRange || CVPixelBufferLockBaseAddress(p, kCVPixelBufferLock_ReadOnly)) return NULL;
    f->w = l->w, f->h = l->h;
    f->Y = CVPixelBufferGetBaseAddressOfPlane(p, 0), f->pY = CVPixelBufferGetBytesPerRowOfPlane(p, 0);
    f->C = CVPixelBufferGetBaseAddressOfPlane(p, 1), f->pC = CVPixelBufferGetBytesPerRowOfPlane(p, 1);
    return p;
}
EXP int entero(Lector *l, u8 *d) {  // el fotograma tal cual, en BGR (para comprobar)
    Fuente f = {0};
    CVPixelBufferRef p = toma(l, &f);
    if (!p) return 0;
    f.x0 = 0, f.x1 = f.w, f.ancho = (f.w + 47) & ~15;
    s16 *o = malloc(6 * f.ancho + 64);
    for (int y = 0; y < f.h; y++) {
        separa(&f, y, o);
        for (int x = 0; x < f.w; x++) for (int c = 0; c < 3; c++) d[((size_t)y * f.w + x) * 3 + c] = (u8)o[c * f.ancho + x];
    }
    free(o);
    CVPixelBufferUnlockBaseAddress(p, kCVPixelBufferLock_ReadOnly);
    return 1;
}

// ── su cara ────────────────────────────────────────────────────────────────────────────────────
// Del bruto (`l`, o `bgr` si lo ha leído OpenCV) al cuadro, ya con su color (`tabla`, los 16,7 millones): `im` en BGRA de 8 bits y `p`, lo mismo a un cuarto (media de 4x4)
EXP int cara(Lector *l, const u8 *bgr, int w, int h, long paso, const double *m, const u32 *tabla, int W, int H, u32 *im, float *p) {
    CVPixelBufferRef b = NULL;
    Cubica q = {.f = {.w = w, .h = h, .bgr = bgr, .pbgr = paso}};
    if (!bgr && !(b = toma(l, &q.f))) return 0;
    int bien = W % 8 == 0 && H % 4 == 0 && prepara4(&q, m, W, H);
    if (bien) {
        u8 *o = malloc(3 * W + 16);
        u16 *s = malloc(sizeof(u16) * 3 * (W / 4));
        for (int y = 0; y < H; y++) {
            u32 *d = im + (size_t)W * y;
            saca4(&q, y, o);
            for (int x = 0; x < W; x += 8) vst4_u8((u8 *)(d + x), ((uint8x8x4_t){{vld1_u8(o + x), vld1_u8(o + W + x), vld1_u8(o + 2 * W + x), vdup_n_u8(0)}}));
            for (int x = 0; x < W; x++) d[x] = tabla[d[x]];
            if (y % 4 == 0) memset(s, 0, sizeof(u16) * 3 * (W / 4));
            for (int x = 0, k = 0; x < W; x += 4, k += 3) {
                uint8x16_t v = vreinterpretq_u8_u32(vld1q_u32(d + x));
                uint16x8_t t = vaddl_u8(vget_low_u8(v), vget_high_u8(v));
                uint16x4_t u = vadd_u16(vget_low_u16(t), vget_high_u16(t));
                s[k] += vget_lane_u16(u, 0), s[k + 1] += vget_lane_u16(u, 1), s[k + 2] += vget_lane_u16(u, 2);
            }
            if (y % 4 == 3) {
                float *e = p + (size_t)3 * (W / 4) * (y / 4);
                for (int x = 0; x < 3 * (W / 4); x++) e[x] = rintf(s[x] * .0625f);
            }
        }
        free(o), free(s);
    }
    suelta4(&q);
    if (b) CVPixelBufferUnlockBaseAddress(b, kCVPixelBufferLock_ReadOnly);
    return bien;
}

// El desenfoque de OpenCV para 8 bits (pesos enteros que suman 256), de un canal. `r`: cuántos pesos a cada lado. Con los bordes en espejo
static void suave1(const u8 *s, int W, int H, const u16 *k, int r, u8 *d) {
    int n = 2 * r + 1, P = (W + 15) & ~15;
    u16 *A = malloc(sizeof(u16) * P * n + 64);
    u8 *t = malloc(W + 2 * r + 32);
    int cual[33];
    for (int i = 0; i < n; i++) cual[i] = -1;
    for (int y = 0; y < H; y++) {
        const u16 *f[33];
        for (int i = 0; i < n; i++) {
            int q = y - r + i, h;
            q = q < 0 ? -q : q >= H ? 2 * H - 2 - q : q;
            h = q % n;
            // en los bordes, el espejo pide filas que ya están: caben, porque son las n más cercanas
            if (cual[h] != q) {
                cual[h] = q;
                const u8 *e = s + (size_t)W * q;
                memcpy(t + r, e, W);
                for (int x = 0; x < r; x++) t[x] = e[r - x], t[r + W + x] = e[W - 2 - x];
                u16 *a = A + (size_t)P * h;
                for (int x = 0; x < W; x++) a[x] = t[x + r] * k[r];
                for (int j = 0; j < r; j++) {
                    const u8 *u = t + j, *v = t + 2 * r - j;
                    const u16 w = k[j];
                    if (w) for (int x = 0; x < W; x++) a[x] += (u16)((u16)(u[x] + v[x]) * w);
                }
            }
            f[i] = A + (size_t)P * h;
        }
        u8 *o = d + (size_t)W * y;
        int x = 0;
        for (; x + 8 <= W; x += 8) {
            uint16x8_t c = vld1q_u16(f[r] + x);
            uint32x4_t l = vmull_n_u16(vget_low_u16(c), k[r]), g = vmull_high_n_u16(c, k[r]);
            for (int j = 0; j < r; j++) {
                if (!k[j]) continue;
                uint16x8_t u = vld1q_u16(f[j] + x), v = vld1q_u16(f[2 * r - j] + x);
                l = vmlal_n_u16(vmlal_n_u16(l, vget_low_u16(u), k[j]), vget_low_u16(v), k[j]), g = vmlal_high_n_u16(vmlal_high_n_u16(g, u, k[j]), v, k[j]);
            }
            vst1_u8(o + x, vmovn_u16(vcombine_u16(vrshrn_n_u32(l, 16), vrshrn_n_u32(g, 16))));
        }
        for (; x < W; x++) {
            u32 v = 1 << 15;
            for (int j = 0; j < n; j++) v += (u32)f[j][x] * k[j];
            o[x] = v >> 16;
        }
    }
    free(A), free(t);
}

// La silueta (540x960) al cuadro: `a` tal cual, `s` a un cuarto y de 0 a 1, y `ab` con el borde ablandado
EXP int silueta(const u8 *f, int w, int h, long paso, const double *m, int W, int H, const u16 *k, int r, u8 *a, float *s, u8 *ab) {
    double i[4];
    inversa(m, i);
    int *px = malloc(sizeof(int) * (W + H)), *py = px + W, bien = W % 8 == 0 && H % 4 == 0, lo = 1 << 30, hi = -(1 << 30);
    f16 *cx = malloc(sizeof(f16) * 4 * (W + H)), *cy = cx + 4 * W;
    ejecub(i[0], i[1], W, px, cx), ejecub(i[2], i[3], H, py, cy);
    for (int x = 0; x < W; x++) lo = MIN2(lo, px[x]), hi = MAX2(hi, px[x]);
    if (lo < -30 || hi > w + 30) bien = 0;
    if (bien) {
        gira4(cx, W);
        f16 *c = calloc(w + 80 + 4 * W, sizeof(f16)), *q[4];
        int cual[4];
        for (int j = 0; j < 4; j++) q[j] = c + w + 80 + W * j, cual[j] = -(1 << 30);
        for (int y = 0; y < H; y++) {
            f16 *t[4];
            for (int j = 0; j < 4; j++) {
                int v = entre(py[y] - 1 + j, -1, h), g = v & 3;
                if (cual[g] != v) {
                    cual[g] = v;
                    if (v < 0 || v >= h) memset(q[g], 0, sizeof(f16) * W);
                    else {
                        const u8 *e = f + (size_t)paso * v;
                        for (int x = 0; x < w; x++) c[40 + x] = e[x];
                        ancho4(c + 40 - 1, px, cx, W, q[g]);
                    }
                }
                t[j] = q[g];
            }
            alto4(t, cy + 4 * y, W, a + (size_t)W * y);
        }
        free(c);
        for (int y = 0; y < H / 4; y++) {
            const u8 *e = a + (size_t)4 * W * y;
            float *o = s + (size_t)(W / 4) * y;
            for (int x = 0; x < W / 4; x++) {
                u32 v = 0;
                for (int j = 0; j < 4; j++) for (int l = 0; l < 4; l++) v += e[4 * x + l + (size_t)W * j];
                o[x] = rintf(v * .0625f) / 255;
            }
        }
        suave1(a, W, H, k, r, ab);
    }
    free(px), free(cx);
    return bien;
}

// El desenfoque de OpenCV con decimales, a un cuarto de tamaño (270x480, uno o tres canales): los mismos pesos y los bordes en espejo. `k`: los de un lado y el del centro (r + 1).
static inline int espejo101(int i, int n) { i = i < 0 ? -i : i; return i >= n ? 2 * n - 2 - i : i; }
static inline void dieciseis(const float *const *f, const float *g, int paso, const float *k, int r, int x, float *o) {  // a lo alto (f: las filas) o a lo ancho (g: la fila, con margen)
    float32x4_t a[4];
    for (int i = 0; i < 4; i++) a[i] = vmulq_n_f32(vld1q_f32((f ? f[r] : g) + x + 4 * i), k[r]);
    for (int j = 0; j < r; j++) {
        const float *u = f ? f[j] + x : g + x - (r - j) * paso, *v = f ? f[2 * r - j] + x : g + x + (r - j) * paso;
        for (int i = 0; i < 4; i++) a[i] = vfmaq_n_f32(a[i], vaddq_f32(vld1q_f32(u + 4 * i), vld1q_f32(v + 4 * i)), k[j]);
    }
    for (int i = 0; i < 4; i++) vst1q_f32(o + 4 * i, a[i]);
}
static void suavef(const float *s, int W, int H, int cn, const float *k, int r, float *d) {
    int L = W * cn, P = (L + 15) & ~15, m = r * cn;
    float *t = malloc(sizeof(float) * (P + 2 * m + 32)), *g = t + m, *q = malloc(sizeof(float) * (P + 16));
    float *S = calloc((size_t)P * H, sizeof(float));  // con las filas de un largo múltiplo de 16
    const float **f = malloc(sizeof(float *) * (2 * r + 1));
    for (int y = 0; y < H; y++) memcpy(S + (size_t)P * y, s + (size_t)L * y, sizeof(float) * L);
    for (int y = 0; y < H; y++) {
        for (int j = 0; j <= 2 * r; j++) f[j] = S + (size_t)P * espejo101(y - r + j, H);
        for (int x = 0; x < L; x += 16) dieciseis(f, NULL, 0, k, r, x, g + x);
        for (int x = 1; x <= r; x++)
            for (int c = 0; c < cn; c++) g[-x * cn + c] = g[x * cn + c], g[L + (x - 1) * cn + c] = g[(W - 1 - x) * cn + c];
        for (int x = 0; x < L; x += 16) dieciseis(NULL, g, cn, k, r, x, q + x);
        memcpy(d + (size_t)L * y, q, sizeof(float) * L);
    }
    free(t), free(q), free(S), free(f);
}
// Un desenfoque muy ancho, hecho en pequeño (cada K puntos, uno) y estirado. Los pesos `k` ya descuentan lo que ensanchan el encoger y el estirar: se queda a centésimas del entero
static void ancha(const float *s, int W, int H, int cn, int K, const float *k, int r, const u8 *solo, float *d) {
    int w = W / K, h = H / K, b = r + 1, w2 = w + 2 * b, h2 = h + 2 * b, L = w2 * cn, P = (L + 15) & ~15, m = r * cn;
    float *S = calloc((size_t)P * h2, sizeof(float)), *t = calloc(P + 2 * m + 32, sizeof(float)), *g = t + m, *R = malloc(sizeof(float) * (size_t)P * (h + 2));
    const float **f = malloc(sizeof(float *) * (2 * r + 1)), e = 1.f / (K * K);
    for (int y = 0; y < h2; y++) {
        float *o = S + (size_t)P * y;
        for (int j = 0; j < K; j++) {
            const float *q = s + (size_t)W * cn * espejo101((y - b) * K + j, H);
            for (int x = 0; x < w2; x++) {
                int a = (x - b) * K;
                if (a >= 0 && a + K <= W) for (int i = 0; i < K; i++) for (int c = 0; c < cn; c++) o[x * cn + c] += q[(a + i) * cn + c];
                else for (int i = 0; i < K; i++) for (int c = 0; c < cn; c++) o[x * cn + c] += q[espejo101(a + i, W) * cn + c];
            }
        }
        for (int x = 0; x < L; x++) o[x] *= e;
    }
    for (int y = -1; y <= h; y++) {  // la fila `y` del pequeño, y una más por cada lado para estirar
        for (int j = 0; j <= 2 * r; j++) f[j] = S + (size_t)P * (y + b - r + j);
        for (int x = 0; x < L; x += 16) dieciseis(f, NULL, 0, k, r, x, g + x);
        for (int x = (r * cn) & ~15; x < (b + w + 1) * cn; x += 16) dieciseis(NULL, g, cn, k, r, x, R + (size_t)P * (y + 1) + x);
    }
    for (int y = 0; y < H; y++) {
        const u8 *z = solo ? solo + (size_t)W * y : NULL;
        if (z && !memchr(z, 1, W)) continue;
        float py = (y + .5f) / K - .5f, fy = py - floorf(py);
        const float *u = R + (size_t)P * ((int)floorf(py) + 1), *v = u + P;
        for (int x = 0; x < W; x++) {
            if (z && !z[x]) continue;
            float px = (x + .5f) / K - .5f, fx = px - floorf(px);
            int i = ((int)floorf(px) + b) * cn;
            for (int c = 0; c < cn; c++) {
                float p0 = u[i + c] * (1 - fy) + v[i + c] * fy, p1 = u[i + cn + c] * (1 - fy) + v[i + cn + c] * fy;
                d[((size_t)W * y + x) * cn + c] = p0 * (1 - fx) + p1 * fx;
            }
        }
    }
    free(S), free(t), free(R), free(f);
}
// Todo lo suave de su cara, a un cuarto de tamaño (`persona.luces` dice qué es cada cosa). Entran `p` (la imagen), `s` (la silueta, de 0 a 1), `ab` (la silueta ablandada, a tamaño entero) y `vin` (la viñeta);
// salen `v` (la luz de la persona), `k` (la del fondo de cerca) y `f` (el fondo desenfocado, ya apagado). `n`: los pesos de los cuatro desenfoques (fondo, 14, 22 y 3.2) uno detrás de otro, y `r`, cuántos a cada lado.
// `t`: oscuro, si hay borde de mesa, su altura en la primera columna y lo que cambia en cada una, o `cerca`; `ty`: la altura de cada fila
EXP int luces(const float *p, const float *s, const u8 *ab, const float *vin, int w, int h, const float *n, const int *r, const float *t, const float *ty, float *v, float *k, float *f) {
    size_t N = (size_t)w * h;
    float *fu = malloc(sizeof(float) * N * 6), *hu = fu + N, *pf = hu + N, *an = pf + 3 * N, *A = malloc(sizeof(float) * (w + 8));
    u8 *falta = calloc(N, 1);
    const float *n0 = n, *n1 = n0 + r[0] + 1, *n2 = n1 + r[1] + 1, *n3 = n2 + r[2] + 1;
    // el hueco: 1 menos la silueta engordada dos puntos
    for (int y = 0; y < h; y++)
        for (int x = 0; x < w; x++) {
            float m = 0;
            for (int j = MAX2(0, x - 2); j <= MIN2(w - 1, x + 2); j++) m = fmaxf(m, s[(size_t)w * y + j]);
            an[(size_t)w * y + x] = m;
        }
    for (int y = 0; y < h; y++) {
        for (int x = 0; x < w; x++) A[x] = 0;
        for (int j = MAX2(0, y - 2); j <= MIN2(h - 1, y + 2); j++)
            for (int x = 0; x < w; x++) A[x] = fmaxf(A[x], an[(size_t)w * j + x]);
        for (int x = 0; x < w; x++) {
            float q = 1 - A[x];
            size_t i = (size_t)w * y + x;
            fu[i] = q, pf[3 * i] = p[3 * i] * q, pf[3 * i + 1] = p[3 * i + 1] * q, pf[3 * i + 2] = p[3 * i + 2] * q;
        }
    }
    suavef(fu, w, h, 1, n0, r[0], hu);
    suavef(pf, w, h, 3, n0, r[0], f);
    for (size_t i = 0; i < N; i++)
        if (hu[i] > .04f) {
            float q = 1 / (hu[i] + 1e-3f);
            f[3 * i] *= q, f[3 * i + 1] *= q, f[3 * i + 2] *= q;
        } else f[3 * i] = f[3 * i + 1] = f[3 * i + 2] = 0;
    // muy dentro de la persona no llega el fondo: se rellena con un desenfoque muy ancho, pero solo hace falta donde la silueta deja ver algo
    int W = 4 * w, H = 4 * h;
    for (int y = 0; y < h; y++)
        for (int x = 0; x < w; x++)
            if (hu[(size_t)w * y + x] <= .04f) {
                int m = 255;
                for (int b = MAX2(0, 4 * y - 4); b < MIN2(H, 4 * y + 8) && m > 249; b++) {
                    const u8 *e = ab + (size_t)W * b;
                    for (int a = MAX2(0, 4 * x - 4); a < MIN2(W, 4 * x + 8); a++) m = MIN2(m, e[a]);
                }
                falta[(size_t)w * y + x] = m <= 249;  // de 249,9 para arriba es persona del todo
            }
    ancha(p, w, h, 3, 2, n1, r[1], falta, f);
    ancha(s, w, h, 1, 3, n2, r[2], NULL, hu);
    for (size_t i = 0; i < N; i++) an[i] = 1 - s[i];
    suavef(an, w, h, 1, n3, r[3], fu);
    for (int y = 0; y < h; y++)
        for (int x = 0; x < w; x++) {
            size_t i = (size_t)w * y + x;
            float le = t[1] ? .5f - (ty[y] - (t[2] + t[3] * x)) / .012f : 1 - fminf(1, fmaxf(0, (ty[y] - t[2]) / .12f));
            le = fminf(1, fmaxf(0, le));
            float q = (1 - t[0]) * (1 + .35f * (1 - le)) * vin[i] * (1 + .35f * hu[i]);
            v[i] = (1 - (1 - vin[i]) * .7f) * (1 - .28f * fminf(1, fmaxf(0, fu[i] * 1.4f)) * t[0]);
            k[i] = q * (1 - le);
            f[3 * i] *= q * le, f[3 * i + 1] *= q * le, f[3 * i + 2] *= q * le;
        }
    free(fu), free(falta), free(A);
    return 1;
}

// una fila de un mapa hecho a un cuarto (o al tamaño que sea), estirada a lo ancho como lo hace resize
static void estira(const float *s, int w, int cn, int c, const int *ix, const float *fx, int W, float *o) {
    for (int x = 0; x < W; x++) {
        const float *q = s + ix[x] * cn + c;
        float a = q[0], b = ix[x] + 1 < w ? q[cn] : a;
        o[x] = a * (1 - fx[x]) + b * fx[x];
    }
}
static void lineal(int w, int W, int *ix, float *fx) {
    double e = (double)w / W;
    for (int x = 0; x < W; x++) {
        float f = (float)((x + .5) * e - .5);
        int i = (int)floorf(f);
        f -= i;
        if (i < 0) i = 0, f = 0;
        if (i >= w - 1) i = w - 1, f = 0;
        ix[x] = i, fx[x] = f;
    }
}
// tres filas (B, G, R) por la matriz de color, si la hay, y al cuadro: al derecho o en espejo
static void deja(float *b, float *g, float *r, int W, const float *M, int tope, int espejo, float *o) {
    if (M)
        for (int x = 0; x < W; x++) {
            float p = b[x], q = g[x], s = r[x];
            b[x] = p * M[0] + q * M[1] + s * M[2], g[x] = p * M[3] + q * M[4] + s * M[5], r[x] = p * M[6] + q * M[7] + s * M[8];
        }
    if (tope)
        for (int x = 0; x < W; x++) b[x] = fminf(fmaxf(b[x], 0), 255), g[x] = fminf(fmaxf(g[x], 0), 255), r[x] = fminf(fmaxf(r[x], 0), 255);
    if (!espejo)
        for (int x = 0; x < W; x += 4) vst3q_f32(o + 3 * x, ((float32x4x3_t){{vld1q_f32(b + x), vld1q_f32(g + x), vld1q_f32(r + x)}}));
    else
        for (int x = 0; x < W; x += 4) {
#define GIRA(p) ({ float32x4_t v = vrev64q_f32(vld1q_f32((p) + W - 4 - x)); vextq_f32(v, v, 2); })
            vst3q_f32(o + 3 * x, ((float32x4x3_t){{GIRA(b), GIRA(g), GIRA(r)}}));
#undef GIRA
        }
}
// La persona y su fondo: imagen * peso + fondo * peso. `v`, `k` y `f` vienen a un cuarto (la luz de la persona, la del fondo cercano y el fondo desenfocado ya con la suya)
EXP int compone(const u32 *im, const u8 *ab, const float *v, const float *k, const float *f, int W, int H, float luz, const float *M, int tope, int espejo, float *o) {
    if (W % 8) return 0;
    int w = W / 4, h = H / 4, *ix = malloc(sizeof(int) * (W + H)), *iy = ix + W;
    float *fx = malloc(sizeof(float) * (W + H + 13 * W)), *fy = fx + W, *R = fy + H, *b = R + 10 * W, *g = b + W, *r = g + W;
    int cual[2] = {-1, -1};
    lineal(w, W, ix, fx), lineal(h, H, iy, fy);
    const float32x4_t uno = vdupq_n_f32(1), cero4 = vdupq_n_f32(0), t255 = vdupq_n_f32(255), l4 = vdupq_n_f32(luz), a0 = vdupq_n_f32((float)(.12 * 255)), a1 = vdupq_n_f32((float)(1 / (.86 * 255)));
    for (int y = 0; y < H; y++) {
        const float *q[2];
        for (int j = 0; j < 2; j++) {
            int s = MIN2(iy[y] + j, h - 1), e = s & 1;
            if (cual[e] != s) {
                cual[e] = s;
                float *d = R + 5 * W * e;
                estira(v + (size_t)w * s, w, 1, 0, ix, fx, W, d), estira(k + (size_t)w * s, w, 1, 0, ix, fx, W, d + W);
                for (int c = 0; c < 3; c++) estira(f + (size_t)3 * w * s, w, 3, c, ix, fx, W, d + (2 + c) * W);
            }
            q[j] = R + 5 * W * e;
        }
        const float32x4_t y1 = vdupq_n_f32(fy[y]), y0 = vdupq_n_f32(1 - fy[y]);
        const u8 *p = (const u8 *)(im + (size_t)W * y), *e = ab + (size_t)W * y;
        for (int x = 0; x < W; x += 8) {
            uint8x8x4_t c = vld4_u8(p + 4 * x);
            uint16x8_t a8 = vmovl_u8(vld1_u8(e + x)), c8[3] = {vmovl_u8(c.val[0]), vmovl_u8(c.val[1]), vmovl_u8(c.val[2])};
            for (int j = 0; j < 2; j++) {
                int z = x + 4 * j;
#define MITAD(t) vcvtq_f32_u32(j ? vmovl_high_u16(t) : vmovl_u16(vget_low_u16(t)))
#define ALTO(i) vfmaq_f32(vmulq_f32(vld1q_f32(q[0] + (i) * W + z), y0), vld1q_f32(q[1] + (i) * W + z), y1)
                float32x4_t al = vminq_f32(vmaxq_f32(vmulq_f32(vsubq_f32(MITAD(a8), a0), a1), cero4), uno), no = vsubq_f32(uno, al);
                float32x4_t pi = vmulq_f32(vfmaq_f32(vmulq_f32(ALTO(0), al), ALTO(1), no), l4), nl = vmulq_f32(no, l4);
                vst1q_f32(b + z, vminq_f32(vfmaq_f32(vmulq_f32(MITAD(c8[0]), pi), ALTO(2), nl), t255));
                vst1q_f32(g + z, vminq_f32(vfmaq_f32(vmulq_f32(MITAD(c8[1]), pi), ALTO(3), nl), t255));
                vst1q_f32(r + z, vminq_f32(vfmaq_f32(vmulq_f32(MITAD(c8[2]), pi), ALTO(4), nl), t255));
            }
        }
        deja(b, g, r, W, M, tope, espejo, o + (size_t)3 * W * y);
    }
    free(ix), free(fx);
    return 1;
}

// ── las escenas ────────────────────────────────────────────────────────────────────────────────
// El encuadre (Lanczos, `m`; NULL si la imagen ya mide lo que el cuadro) y, en la misma pasada, la nitidez: imagen * 1.35 - desenfocada * .35. `k`: los pesos del desenfoque
EXP int nitida(const u8 *s, int w, int h, long paso, const double *m, const u16 *k, int r, float mas, float menos, u8 *d, int W, int H) {
    Lanczos q = {.f = {.w = w, .h = h, .repite = 1, .bgr = s, .pbgr = paso}};
    int n = 2 * r + 1, L = 3 * W, P = L + 64;
    if (m && !prepara8(&q, m, W, H)) { suelta8(&q); return 0; }
    if (!m && (w != W || h != H)) return 0;
    u8 *F = malloc((size_t)P * n), *t = malloc(L + 6 * r + 64);
    u16 *A = malloc(sizeof(u16) * P * n);
    int hecha = 0;  // cuántas filas del encuadre hay ya
    const float32x4_t v1 = vdupq_n_f32(mas), v2 = vdupq_n_f32(menos);
    for (int y = 0; y < H; y++) {
        for (; hecha < MIN2(H, y + r + 1); hecha++) {
            u8 *e = F + (size_t)P * (hecha % n);
            u16 *a = A + (size_t)P * (hecha % n);
            if (m) saca8(&q, hecha, e);
            else memcpy(e, s + (size_t)paso * hecha, L);
            memcpy(t + 3 * r, e, L);
            for (int x = 0; x < r; x++)
                for (int c = 0; c < 3; c++) t[3 * x + c] = e[3 * (r - x) + c], t[3 * r + L + 3 * x + c] = e[3 * (W - 2 - x) + c];
            for (int x = 0; x < L; x++) a[x] = t[x + 3 * r] * k[r];
            for (int j = 0; j < r; j++) {
                const u8 *u = t + 3 * j, *v = t + 6 * r - 3 * j;
                const u16 z = k[j];
                for (int x = 0; x < L; x++) a[x] += (u16)((u16)(u[x] + v[x]) * z);
            }
        }
        const u16 *f[33];
        for (int j = 0; j < n; j++) {
            int i = y - r + j;
            f[j] = A + (size_t)P * ((i < 0 ? -i : i >= H ? 2 * H - 2 - i : i) % n);
        }
        const u8 *e = F + (size_t)P * (y % n);
        u8 *o = d + (size_t)L * y;
        for (int x = 0; x < L; x += 8) {
            uint16x8_t c = vld1q_u16(f[r] + x);
            uint32x4_t l = vmull_n_u16(vget_low_u16(c), k[r]), g = vmull_high_n_u16(c, k[r]);
            for (int j = 0; j < r; j++) {
                uint16x8_t u = vld1q_u16(f[j] + x), v = vld1q_u16(f[2 * r - j] + x);
                l = vmlal_n_u16(vmlal_n_u16(l, vget_low_u16(u), k[j]), vget_low_u16(v), k[j]), g = vmlal_high_n_u16(vmlal_high_n_u16(g, u, k[j]), v, k[j]);
            }
            uint16x8_t i = vmovl_u8(vld1_u8(e + x));
            int32x4_t a = vcvtnq_s32_f32(vfmaq_f32(vmulq_f32(vcvtq_f32_u32(vmovl_u16(vget_low_u16(i))), v1), vcvtq_f32_u32(vrshrq_n_u32(l, 16)), v2));
            int32x4_t b = vcvtnq_s32_f32(vfmaq_f32(vmulq_f32(vcvtq_f32_u32(vmovl_high_u16(i)), v1), vcvtq_f32_u32(vrshrq_n_u32(g, 16)), v2));
            vst1_u8(o + x, vqmovun_s16(vcombine_s16(vqmovn_s32(a), vqmovn_s32(b))));
        }
    }
    free(F), free(t), free(A);
    if (m) suelta8(&q);
    return 1;
}
// De 8 bits a decimales, con su curva (`lut`, 256 valores, o NULL), su matriz de color y su espejo
EXP int vuelca(const u8 *s, int W, int H, const float *lut, const float *M, int tope, int espejo, float *o) {
    if (W % 8) return 0;
    float *b = malloc(sizeof(float) * 3 * W), *g = b + W, *r = g + W;
    for (int y = 0; y < H; y++, s += 3 * W) {
        if (lut) for (int x = 0; x < W; x++) b[x] = lut[s[3 * x]], g[x] = lut[s[3 * x + 1]], r[x] = lut[s[3 * x + 2]];
        else for (int x = 0; x < W; x++) b[x] = s[3 * x], g[x] = s[3 * x + 1], r[x] = s[3 * x + 2];
        deja(b, g, r, W, M, tope, espejo, o + (size_t)3 * W * y);
    }
    free(b);
    return 1;
}
// El grano: más en los medios tonos que en los negros y los blancos. `n`: el ruido, `paso` decimales por fila
EXP int grano(const float *s, const float *n, long paso, int W, int H, u8 *d) {
    if (W % 4) return 0;
    const float32x4_t c = vdupq_n_f32((float)(1. / 765)), a = vdupq_n_f32(1.1f), m = vdupq_n_f32(6.8f), uno = vdupq_n_f32(1);
    for (int y = 0; y < H; y++, s += 3 * W, d += 3 * W, n += paso)
        for (int x = 0; x < W; x += 8) {
            uint16x4_t q[2][3];
            for (int j = 0; j < 2; j++) {
                float32x4x3_t v = vld3q_f32(s + 3 * (x + 4 * j));
                float32x4_t l = vaddq_f32(vaddq_f32(vmulq_f32(v.val[0], c), vmulq_f32(v.val[1], c)), vmulq_f32(v.val[2], c));
                float32x4_t g = vmulq_f32(vld1q_f32(n + x + 4 * j), vaddq_f32(a, vmulq_f32(vmulq_f32(m, l), vsubq_f32(uno, l))));
                for (int k = 0; k < 3; k++) q[j][k] = vqmovun_s32(vcvtnq_s32_f32(vaddq_f32(v.val[k], g)));
            }
            uint8x8x3_t o;
            for (int k = 0; k < 3; k++) o.val[k] = vqmovn_u16(vcombine_u16(q[0][k], q[1][k]));
            vst3_u8(d + 3 * x, o);
        }
    return 1;
}
// Un PNG de los que salen del rodaje (8 bits, RGB, sin entrelazar) a BGR. 0 si es de otra clase: que lo abra OpenCV
static inline u32 be(const u8 *p) { return (u32)p[0] << 24 | p[1] << 16 | p[2] << 8 | p[3]; }
EXP int png_mide(const u8 *f, long n, int *w, int *h) {
    static const u8 firma[8] = {137, 80, 78, 71, 13, 10, 26, 10};
    if (n < 45 || memcmp(f, firma, 8) || memcmp(f + 12, "IHDR", 4) || f[24] != 8 || f[25] != 2 || f[26] || f[27] || f[28]) return 0;
    *w = be(f + 16), *h = be(f + 20);
    return *w > 0 && *h > 0 && *w < 16384 && *h < 16384;
}
EXP int png(const u8 *f, long n, u8 *d) {
    int w, h;
    if (!png_mide(f, n, &w, &h)) return 0;
    u8 *z = malloc(n);
    size_t m = 0, L = 3 * (size_t)w, T = (L + 1) * h;
    long i = 8;
    int fin = 0;
    while (i + 12 <= n) {
        u32 k = be(f + i);
        if (i + 12 + (long)k > n) break;
        if (!memcmp(f + i + 4, "IDAT", 4)) memcpy(z + m, f + i + 8, k), m += k;
        else if (!memcmp(f + i + 4, "tRNS", 4)) break;
        else if (!memcmp(f + i + 4, "IEND", 4)) { fin = 1; break; }
        i += 12 + k;
    }
    u8 *q = malloc(T + 16);
    int bien = fin && m > 6 && (z[0] & 15) == 8 && !(z[1] & 32) && compression_decode_buffer(q, T + 1, z + 2, m - 2, NULL, COMPRESSION_ZLIB) == T;
    if (bien) {  // la suma de control del final, por si el fichero está a medias
        u32 a = 1, b = 0;
        for (size_t x = 0; x < T;) {
            size_t e = MIN2(T, x + 5552);
            for (; x + 16 <= e; x += 16) {
                static const u16 K[8] = {16, 15, 14, 13, 12, 11, 10, 9}, J[8] = {8, 7, 6, 5, 4, 3, 2, 1};
                uint8x16_t v = vld1q_u8(q + x);
                uint32x4_t s = vmull_u16(vget_low_u16(vmovl_u8(vget_low_u8(v))), vld1_u16(K));
                uint16x8_t lo = vmovl_u8(vget_low_u8(v)), hi = vmovl_high_u8(v);
                s = vmlal_high_u16(s, lo, vld1q_u16(K)), s = vmlal_u16(s, vget_low_u16(hi), vld1_u16(J)), s = vmlal_high_u16(s, hi, vld1q_u16(J));
                b += 16 * a + vaddvq_u32(s), a += vaddlvq_u8(v);
            }
            for (; x < e; x++) a += q[x], b += a;
            a %= 65521, b %= 65521;
        }
        bien = be(z + m - 4) == (b << 16 | a);
    }
    u8 *nada = calloc(L + 16, 1);
    for (int y = 0; bien && y < h; y++) {
        u8 *c = q + (L + 1) * y, t = *c++, *p = y ? c - (L + 1) : nada;
        if (t == 1) for (size_t x = 3; x < L; x++) c[x] += c[x - 3];
        else if (t == 2) for (size_t x = 0; x < L; x++) c[x] += p[x];
        else if (t == 3) for (size_t x = 0; x < L; x++) c[x] += (u8)(((x > 2 ? c[x - 3] : 0) + p[x]) >> 1);
        else if (t == 4) {
            int16x8_t a = vdupq_n_s16(0), e = a;  // izquierda y arriba a la izquierda
            for (size_t x = 0; x < L; x += 3) {
                u32 u, v;
                memcpy(&u, p + x, 4), memcpy(&v, c + x, 4);
                int16x8_t b = vreinterpretq_s16_u16(vmovl_u8(vreinterpret_u8_u32(vdup_n_u32(u))));
                int16x8_t pa = vabdq_s16(b, e), pb = vabdq_s16(a, e), pc = vabsq_s16(vsubq_s16(vaddq_s16(a, b), vaddq_s16(e, e)));
                uint16x8_t A = vandq_u16(vcleq_s16(pa, pb), vcleq_s16(pa, pc)), B = vcleq_s16(pb, pc);
                int16x8_t g = vbslq_s16(A, a, vbslq_s16(B, b, e));
                uint8x8_t r = vadd_u8(vreinterpret_u8_u32(vdup_n_u32(v)), vmovn_u16(vreinterpretq_u16_s16(g)));
                u32 s = vget_lane_u32(vreinterpret_u32_u8(r), 0);
                c[x] = s, c[x + 1] = s >> 8, c[x + 2] = s >> 16;
                a = vreinterpretq_s16_u16(vmovl_u8(r)), e = b;
            }
        } else if (t) bien = 0;
    }
    for (int y = 0; bien && y < h; y++) {
        const u8 *c = q + (L + 1) * y + 1;
        u8 *o = d + L * y;
        int x = 0;
        for (; x + 16 <= w; x += 16) {
            uint8x16x3_t v = vld3q_u8(c + 3 * x);
            uint8x16_t t = v.val[0];
            v.val[0] = v.val[2], v.val[2] = t;
            vst3q_u8(o + 3 * x, v);
        }
        for (; x < w; x++) o[3 * x] = c[3 * x + 2], o[3 * x + 1] = c[3 * x + 1], o[3 * x + 2] = c[3 * x];
    }
    free(nada), free(q), free(z);
    return bien;
}
