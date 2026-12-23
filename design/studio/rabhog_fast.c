/* The slow loops of rabhog_draw.py: tracing soft solids, standing spikes on them, and finding the ink lines.
   Built on first use by rabhog_draw.py with the compiler the native layer uses; nothing here ships. */
#include <math.h>
#include <string.h>
#define API __declspec(dllexport)
#define MAXP 256

/* A solid is nine axes and three radii (an ellipsoid), or, with E[0] > 0, a tapering round-ended limb: R is half its
   length and the radius at each end, E how much its section is squashed along its second and third axes. */
static float one(const float *c, const float *a, const float *r, const float *e, float x, float y, float z, float *g) {
    float px = x - c[0], py = y - c[1], pz = z - c[2];
    float q0 = px * a[0] + py * a[3] + pz * a[6], q1 = px * a[1] + py * a[4] + pz * a[7], q2 = px * a[2] + py * a[5] + pz * a[8];
    float n0, n1, n2, d;
    if (e[0] > 0) {
        float h = r[0], ra = r[1], rb = r[2], y1 = q1 / e[0], y2 = q2 / e[1];
        float q = sqrtf(y1 * y1 + y2 * y2) + 1e-6f, X = q0 + h, L = 2 * h;
        float b = (ra - rb) / L, aa = sqrtf(1 - b * b), k = aa * X - b * q, nx, nq, l;
        if (k < 0) { l = sqrtf(q * q + X * X) + 1e-6f; d = l - ra; nx = X / l; nq = q / l; }
        else if (k > aa * L) { l = sqrtf(q * q + (X - L) * (X - L)) + 1e-6f; d = l - rb; nx = (X - L) / l; nq = q / l; }
        else { d = q * aa + X * b - ra; nx = b; nq = aa; }
        n0 = nx; n1 = nq * y1 / q / e[0]; n2 = nq * y2 / q / e[1];
        l = sqrtf(n0 * n0 + n1 * n1 + n2 * n2) + 1e-6f;
        d /= l; n0 /= l; n1 /= l; n2 /= l;
    } else {
        float u0 = q0 / r[0], u1 = q1 / r[1], u2 = q2 / r[2];
        float k0 = sqrtf(u0 * u0 + u1 * u1 + u2 * u2) + 1e-6f;
        u0 /= r[0]; u1 /= r[1]; u2 /= r[2];
        float k1 = sqrtf(u0 * u0 + u1 * u1 + u2 * u2) + 1e-6f;
        d = k0 * (k0 - 1.0f) / k1;
        n0 = u0 / k1; n1 = u1 / k1; n2 = u2 / k1;
    }
    if (g) {
        g[0] = a[0] * n0 + a[1] * n1 + a[2] * n2;
        g[1] = a[3] * n0 + a[4] * n1 + a[5] * n2;
        g[2] = a[6] * n0 + a[7] * n1 + a[8] * n2;
    }
    return d;
}

static float field(int n, const int *ix, const float *C, const float *A, const float *R, const float *E, float k,
                   float x, float y, float z, float *G, int *who) {
    float d[MAXP], g[MAXP][3], lo = 1e9f;
    int best = 0;
    for (int j = 0; j < n; j++) {
        int i = ix[j];
        d[j] = one(C + 3 * i, A + 9 * i, R + 3 * i, E + 2 * i, x, y, z, G ? g[j] : 0);
        if (d[j] < lo) { lo = d[j]; best = i; }
    }
    if (who) *who = best;
    float s = 0, gx = 0, gy = 0, gz = 0;
    for (int j = 0; j < n; j++) {
        float e = (d[j] - lo) / k;
        if (e > 12.0f) continue;
        float w = expf(-e);
        s += w;
        if (G) { gx += w * g[j][0]; gy += w * g[j][1]; gz += w * g[j][2]; }
    }
    if (G) {
        float l = sqrtf(gx * gx + gy * gy + gz * gz) + 1e-6f;
        G[0] = gx / l; G[1] = gy / l; G[2] = gz / l;
    }
    return lo - k * logf(s);
}

/* The group's front surface. Zb: what is already there (h x w). Fills z, normal and form for each hit, and returns
   how many, with their pixel index in at[]. */
API int trace(int m, const float *C, const float *A, const float *R, const float *E, float k, float s, float ox, float oy, int w, int h,
              float bias, const float *Zb, int *at, float *P, float *N, int *who) {
    float ex[MAXP][3];
    int cnt = 0;
    float X0 = 1e9f, X1 = -1e9f, Y0 = 1e9f, Y1 = -1e9f;
    if (m > MAXP) m = MAXP;
    for (int i = 0; i < m; i++) {
        for (int c = 0; c < 3; c++) {
            float t = 0;
            const float *e = E + 2 * i, *r = R + 3 * i, *a = A + 9 * i + 3 * c;
            if (e[0] > 0) {
                float q = r[1] > r[2] ? r[1] : r[2], u = a[1] * q * e[0], v = a[2] * q * e[1], w0 = a[0] * q;
                t = sqrtf(u * u + v * v + w0 * w0) + fabsf(a[0]) * r[0];
            } else {
                for (int j = 0; j < 3; j++) { float v = a[j] * r[j]; t += v * v; }
                t = sqrtf(t);
            }
            ex[i][c] = t + k * 1.6f + 0.5f;
        }
        const float *c = C + 3 * i;
        if (c[0] - ex[i][0] < X0) X0 = c[0] - ex[i][0];
        if (c[0] + ex[i][0] > X1) X1 = c[0] + ex[i][0];
        if (c[1] - ex[i][1] < Y0) Y0 = c[1] - ex[i][1];
        if (c[1] + ex[i][1] > Y1) Y1 = c[1] + ex[i][1];
    }
    int x0 = (int)((X0 - ox) * s), x1 = (int)((X1 - ox) * s) + 2, y0 = (int)((oy - Y1) * s), y1 = (int)((oy - Y0) * s) + 2;
    if (x0 < 0) x0 = 0; if (y0 < 0) y0 = 0; if (x1 > w) x1 = w; if (y1 > h) y1 = h;
    for (int yy = y0; yy < y1; yy++) {
        float y = oy - (yy + 0.5f) / s;
        for (int xx = x0; xx < x1; xx++) {
            float x = ox + (xx + 0.5f) / s;
            int ix[MAXP], n = 0;
            float hi = -1e9f, lo = 1e9f;
            for (int i = 0; i < m; i++) {
                const float *c = C + 3 * i;
                if (fabsf(x - c[0]) < ex[i][0] && fabsf(y - c[1]) < ex[i][1]) {
                    ix[n++] = i;
                    if (c[2] + ex[i][2] > hi) hi = c[2] + ex[i][2];
                    if (c[2] - ex[i][2] < lo) lo = c[2] - ex[i][2];
                }
            }
            if (!n) continue;
            /* where the plain solids are hit, which is exact: the melted surface is that or just in front */
            float front = -1e9f;
            int first = 0, limbs = 0;
            for (int j = 0; j < n; j++) limbs += E[2 * ix[j]] > 0;
            for (int j = 0; j < n && !limbs; j++) {
                const float *c = C + 3 * ix[j], *a = A + 9 * ix[j], *r = R + 3 * ix[j];
                float px = x - c[0], py = y - c[1], qa = 0, qb = 0, qc = -1;
                for (int e = 0; e < 3; e++) {
                    float o = (px * a[e] + py * a[3 + e]) / r[e], v = a[6 + e] / r[e];
                    qa += v * v; qb += o * v; qc += o * o;
                }
                float D = qb * qb - qa * qc;
                if (D < 0) continue;
                float zz = c[2] + (-qb + sqrtf(D)) / qa;
                if (zz > front) { front = zz; first = 1; }
            }
            if (first) {
                if (n == 1) hi = front;
                else if (front + k * 1.6f < hi) hi = front + k * 1.6f;
            } else if (n == 1 && !limbs) continue;
            float z = hi, behind = Zb[yy * w + xx] - bias;
            int hit = first && n == 1;
            for (int it = 0; !hit && it < 60; it++) {
                float d = field(n, ix, C, A, R, E, k, x, y, z, 0, 0);
                if (d < 0.05f) { hit = 1; break; }
                z -= d * 0.92f + 0.02f;
                if (z < lo || z < behind) break;
            }
            if (!hit || z <= behind) continue;
            int i = yy * w + xx;
            at[cnt] = i;
            P[3 * cnt] = x; P[3 * cnt + 1] = y; P[3 * cnt + 2] = z;
            field(n, ix, C, A, R, E, k, x, y, z, N + 3 * cnt, who + cnt);
            cnt++;
        }
    }
    return cnt;
}

/* Spikes: B is n rows of root(3) tip(3) half bend colours: body(3) tip(3) edge(3) edgeOn. */
API void blades(int n, const float *B, float s, float ox, float oy, int w, int h, float bias, int gid,
                float *Z, float *RGB, short *ID, float *LAM, unsigned char *SP) {
    for (int q = 0; q < n; q++) {
        const float *b = B + 18 * q;
        float ax = (b[0] - ox) * s, ay = (oy - b[1]) * s, bx = (b[3] - ox) * s, by = (oy - b[4]) * s;
        float dx = bx - ax, dy = by - ay, L = sqrtf(dx * dx + dy * dy), hw = b[6] * s, bend = b[7] * s;
        if (L < 0.5f) continue;
        float pad = hw + fabsf(bend) + 2;
        int x0 = (int)((ax < bx ? ax : bx) - pad), x1 = (int)((ax > bx ? ax : bx) + pad) + 1;
        int y0 = (int)((ay < by ? ay : by) - pad), y1 = (int)((ay > by ? ay : by) + pad) + 1;
        if (x0 < 0) x0 = 0; if (y0 < 0) y0 = 0; if (x1 > w) x1 = w; if (y1 > h) y1 = h;
        for (int yy = y0; yy < y1; yy++) for (int xx = x0; xx < x1; xx++) {
            float X = xx + 0.5f - ax, Y = yy + 0.5f - ay;
            float u = (X * dx + Y * dy) / (L * L), v = (-X * dy + Y * dx) / L;
            if (u < -0.1f || u > 1) continue;
            float uu = u < 0 ? 0 : u;
            v -= bend * 4 * uu * (1 - uu);
            float wide = hw * powf(1 - uu, 0.75f);
            if (fabsf(v) > wide) continue;
            float z = b[2] + (b[5] - b[2]) * u + bias + 0.4f * (1 - fabsf(v) / (hw + 0.01f));
            int i = yy * w + xx;
            if (z <= Z[i]) continue;
            const float *c = u > 0.5f ? b + 11 : b + 8;
            if (b[17] > 0 && fabsf(v) > wide - b[17] * s && u > 0.05f) c = b + 14;
            Z[i] = z; ID[i] = (short)gid; LAM[i] = 1; SP[i] = 1;
            RGB[3 * i] = c[0]; RGB[3 * i + 1] = c[1]; RGB[3 * i + 2] = c[2];
        }
    }
}

/* Ink. Where two classes meet, how far the near one stands off the far one is felt a line's width to each side, and
   a pen of that weight is put down there: a line that fades does it by thinning out. cls, weight and soft go by group
   id + 1 (0 is nothing there). */
static void dab(float *INK, int w, int h, int x, int y, float r) {
    int R = (int)ceilf(r) + 1;
    for (int j = -R; j <= R; j++) for (int i = -R; i <= R; i++) {
        int X = x + i, Y = y + j;
        if (X < 0 || Y < 0 || X >= w || Y >= h) continue;
        float v = r + 0.5f - sqrtf((float)(i * i + j * j));
        if (v <= 0) continue;
        if (v > 1) v = 1;
        if (v > INK[Y * w + X]) INK[Y * w + X] = v;
    }
}

API void lines(int w, int h, const float *Z, const short *ID, const short *cls, const float *weight, const short *soft,
               float r, float t0, float t1, float same, float inner, float *INK) {
    int m = (int)ceilf(r);
    for (int y = m + 1; y < h - m - 2; y++) for (int x = m + 1; x < w - m - 2; x++) {
        int i = y * w + x;
        for (int p = 0; p < 2; p++) {
            int st = p ? w : 1, j = i + st;
            short a = cls[ID[i] + 1], b = cls[ID[j] + 1];
            if (a == b && fabsf(Z[i] - Z[j]) < same) continue;
            float za = Z[i], zb = Z[j], k = 1;
            int near = za > zb ? i : j;
            if (za > -5e3f && zb > -5e3f) {
                k = inner;
                if (a != b && soft[ID[i] + 1] && soft[ID[j] + 1]) {
                    float d = 0;
                    for (int q = 1; q <= m + 1; q += 1) {
                        float u = Z[i - q * st], v = Z[j + q * st];
                        if (cls[ID[i - q * st] + 1] != a) u = za;
                        if (cls[ID[j + q * st] + 1] != b) v = zb;
                        if (u < -5e3f) u = za;
                        if (v < -5e3f) v = zb;
                        float g = fabsf(u - v);
                        if (g > d) d = g;
                    }
                    d = (d - t0) / (t1 - t0);
                    if (d <= 0) continue;
                    if (d > 1) d = 1;
                    k *= d;
                }
            }
            k *= weight[ID[near] + 1];
            if (k * r < 0.35f) continue;
            dab(INK, w, h, x, y, r * k);
        }
    }
}
