/* The slow part of panda_solid.py: down each pixel's ray to the first surface of a group of melted solids.
   panda_solid.py compiles it for itself where there is a C compiler, and does the same sums in numpy where there is not.

   A solid is 24 floats: 0 kind (0 ball, 1 rod), 1-3 centre or first end, 4-6 1/radii or (second end - first), 7 ra,
   8 rb - ra, 9 1/len^2, 10 k, 11 label, 12-20 the ball's axes (row by row), 21 reach across x, 22 across y, 23 its top (z). */
#include <math.h>
#include <string.h>
#ifdef _WIN32
#define API __declspec(dllexport)
#else
#define API
#endif
#define MAXP 128

static float one(const float *q, float x, float y, float z, float *t) {
    float dx = x - q[1], dy = y - q[2], dz = z - q[3];
    if (q[0] < 0.5f) {
        const float *R = q + 12;
        float u = (dx * R[0] + dy * R[3] + dz * R[6]) * q[4], v = (dx * R[1] + dy * R[4] + dz * R[7]) * q[5],
              w = (dx * R[2] + dy * R[5] + dz * R[8]) * q[6];
        float k0 = sqrtf(u * u + v * v + w * w) + 1e-6f;
        u *= q[4]; v *= q[5]; w *= q[6];
        *t = 0;
        return k0 * (k0 - 1) / (sqrtf(u * u + v * v + w * w) + 1e-9f);
    }
    float a = (dx * q[4] + dy * q[5] + dz * q[6]) * q[9];
    a = a < 0 ? 0 : a > 1 ? 1 : a;
    dx -= a * q[4]; dy -= a * q[5]; dz -= a * q[6];
    *t = a;
    return sqrtf(dx * dx + dy * dy + dz * dz) - (q[7] + a * q[8]);
}

static float all(const float **p, int n, float x, float y, float z, int *lab, float *al) {
    float d = 1e9f, best = 1e9f, t;
    for (int i = 0; i < n; i++) {
        float e = one(p[i], x, y, z, &t), k = p[i][10];
        if (e < best) { best = e; if (lab) { *lab = (int)p[i][11]; *al = t; } }
        float h = k > 0 ? (k - fabsf(d - e)) / k : 0;
        if (h < 0) h = 0;
        d = (e < d ? e : d) - h * h * k * 0.25f;
    }
    return d;
}

/* The window [a, b) x [c, d) of pixels. z: in, the nearest so far; out, this group's where it is nearer.
   lab: -1 where this group is not the nearest. nrm: 3 a pixel. */
API void trace(const float *q, int n, float px, float x0, float y1, int a, int b, int c, int d, float zlo,
               float *z, short *lab, float *al, float *nrm) {
    const float *row[MAXP], *act[MAXP];
    int W = b - a;
    for (int j = c; j < d; j++) {
        float y = y1 - (j + 0.5f) / px;
        int m = 0;
        for (int i = 0; i < n && m < MAXP; i++)
            if (fabsf(y - (q[i * 24 + 0] < 0.5f ? q[i * 24 + 2] : q[i * 24 + 2] + 0.5f * q[i * 24 + 5])) < q[i * 24 + 22]) row[m++] = q + i * 24;
        for (int i = a; i < b; i++) {
            int o = (j - c) * W + (i - a), k = 0;
            lab[o] = -1;
            if (!m) continue;
            float x = x0 + (i + 0.5f) / px, top = -1e9f;
            for (int s = 0; s < m; s++)
                if (fabsf(x - (row[s][0] < 0.5f ? row[s][1] : row[s][1] + 0.5f * row[s][4])) < row[s][21]) {
                    act[k++] = row[s];
                    if (row[s][23] > top) top = row[s][23];
                }
            if (!k) continue;
            float zz = top;
            int hit = 0;
            for (int s = 0; s < 40; s++) {
                float e = all(act, k, x, y, zz, 0, 0);
                if (e < 0.05f) { hit = 1; zz -= e; break; }
                zz -= e * 0.94f;
                if (zz < zlo || zz < z[o]) break;
            }
            if (!hit || zz <= z[o]) continue;
            int lb; float t;
            const float e = 0.35f;
            all(act, k, x, y, zz, &lb, &t);
            float d0 = all(act, k, x + e, y - e, zz - e, 0, 0), d1 = all(act, k, x - e, y - e, zz + e, 0, 0),
                  d2 = all(act, k, x - e, y + e, zz - e, 0, 0), d3 = all(act, k, x + e, y + e, zz + e, 0, 0);
            float nx = d0 - d1 - d2 + d3, ny = -d0 - d1 + d2 + d3, nz = -d0 + d1 - d2 + d3;
            float l = sqrtf(nx * nx + ny * ny + nz * nz) + 1e-9f;
            z[o] = zz; lab[o] = (short)lb; al[o] = t;
            nrm[o * 3] = nx / l; nrm[o * 3 + 1] = ny / l; nrm[o * 3 + 2] = nz / l;
        }
    }
}

/* Everything within r pixels of the marked ones, added to out. */
API void grow(const unsigned char *m, unsigned char *out, int w, int h, float r) {
    int n = (int)r, half[64];
    if (n > 63) n = 63;
    for (int k = 0; k <= n; k++) half[k] = (int)sqrtf(r * r - (float)(k * k));
    for (int y = 0; y < h; y++)
        for (int x = 0; x < w; x++) {
            if (!m[y * w + x]) continue;
            for (int k = -n; k <= n; k++) {
                int yy = y + k, f = half[k < 0 ? -k : k];
                if (yy < 0 || yy >= h) continue;
                int p = x - f < 0 ? 0 : x - f, e = x + f >= w ? w - 1 : x + f;
                memset(out + yy * w + p, 1, (size_t)(e - p + 1));
            }
        }
}

/* The ink line, and the shadow a near form throws on a far one. gap: how far each group must stand clear to get a line. */
API void ink(const float *z, const short *gid, const float *slope, const float *gap, const float *cross, int w, int h, float px, float r,
             const int *off, unsigned char *out, float *cast, unsigned char *tmp) {
    static const int D[8][2] = {{0, 1}, {0, -1}, {1, 0}, {-1, 0}, {1, 1}, {-1, -1}, {1, -1}, {-1, 1}};
    const float far_[3] = {1.0f, 1.7f, 2.6f}, rad[3] = {0.55f, 0.8f, 1.0f};
    unsigned char *cls = tmp, *one_ = tmp + (size_t)w * h;
    for (int y = 0; y < h; y++)
        for (int x = 0; x < w; x++) {
            int o = y * w + x;
            cls[o] = 0; cast[o] = 0;
            if (gid[o] < 0) continue;
            float allow = slope[o] / px * 1.6f, m = 0;
            int rim = 0;
            for (int k = 0; k < 8; k++) {
                int yy = y + D[k][0], xx = x + D[k][1];
                if (yy < 0 || xx < 0 || yy >= h || xx >= w || gid[yy * w + xx] < 0) { if (k < 4 && !(yy < 0 || xx < 0 || yy >= h || xx >= w)) rim = 1; continue; }
                int q = yy * w + xx;
                float g = gap[gid[q]], j = z[q] - z[o] - allow;
                if (j > g && j / g > m) m = j / g;
                if (gid[q] != gid[o] && cross[gid[q]] > 0 && cross[gid[o]] >= 0 && z[q] > z[o] && m < 3) m = 3;   /* a form that always has its line */
            }
            cls[o] = rim ? 4 : m > far_[2] ? 3 : m > far_[1] ? 2 : m > far_[0] ? 1 : 0;
            float b = z[o];
            for (int k = 0; k < 3; k++) {
                int yy = y - off[k * 2 + 1], xx = x - off[k * 2];
                if (yy >= 0 && xx >= 0 && gid[yy * w + xx] >= 0 && z[yy * w + xx] > b) b = z[yy * w + xx];
            }
            b = (b - z[o] - 9.0f) / 5.0f;
            cast[o] = b < 0 ? 0 : b > 1 ? 1 : b;
        }
    for (int k = 1; k <= 3; k++) {
        for (size_t o = 0; o < (size_t)w * h; o++) one_[o] = k == 3 ? cls[o] >= 3 : cls[o] == k;
        grow(one_, out, w, h, r * rad[k - 1]);
    }
}

/* Colour it and shrink it: ss x ss pixels to one. out: RGBA bytes, not premultiplied. */
API void colour(const short *col, const short *gid, const float *lam, const float *cast, const unsigned char *inked,
                const float *pal, const float *dark, const float *ol, int w, int h, int ss, unsigned char *out) {
    int W = w / ss, H = h / ss;
    for (int Y = 0; Y < H; Y++)
        for (int X = 0; X < W; X++) {
            float r = 0, g = 0, b = 0, n = 0;
            for (int y = Y * ss; y < Y * ss + ss; y++)
                for (int x = X * ss; x < X * ss + ss; x++) {
                    int o = y * w + x;
                    if (inked[o]) { r += ol[0]; g += ol[1]; b += ol[2]; n += 1; continue; }
                    if (gid[o] < 0) continue;
                    float s = (0.02f - lam[o]) * 5 + 0.5f;
                    s = s < 0 ? 0 : s > 1 ? 1 : s;
                    if (cast[o] * 0.9f > s) s = cast[o] * 0.9f;
                    const float *p = pal + col[o] * 3, *q = dark + col[o] * 3;
                    r += p[0] + (q[0] - p[0]) * s; g += p[1] + (q[1] - p[1]) * s; b += p[2] + (q[2] - p[2]) * s;
                    n += 1;
                }
            unsigned char *u = out + (Y * W + X) * 4;
            if (n == 0) { u[0] = u[1] = u[2] = u[3] = 0; continue; }
            u[0] = (unsigned char)(r / n + 0.5f); u[1] = (unsigned char)(g / n + 0.5f); u[2] = (unsigned char)(b / n + 0.5f);
            u[3] = (unsigned char)(255 * n / (ss * ss) + 0.5f);
        }
}
