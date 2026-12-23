/* The slow loops of rabhog_draw.py: tracing soft solids, standing spikes on them, and finding the ink lines.
   Built on first use by rabhog_draw.py with the compiler the native layer uses; nothing here ships. */
#include <math.h>
#include <string.h>
#define API __declspec(dllexport)
#define MAXP 256

static float field(int n, const int *ix, const float *C, const float *A, const float *R, float k,
                   float x, float y, float z, float *G, int *who) {
    float d[MAXP], g[MAXP][3], lo = 1e9f;
    int best = 0;
    for (int j = 0; j < n; j++) {
        int i = ix[j];
        const float *c = C + 3 * i, *a = A + 9 * i, *r = R + 3 * i;
        float px = x - c[0], py = y - c[1], pz = z - c[2];
        float q0 = (px * a[0] + py * a[3] + pz * a[6]) / r[0];
        float q1 = (px * a[1] + py * a[4] + pz * a[7]) / r[1];
        float q2 = (px * a[2] + py * a[5] + pz * a[8]) / r[2];
        float k0 = sqrtf(q0 * q0 + q1 * q1 + q2 * q2) + 1e-6f;
        float u0 = q0 / r[0], u1 = q1 / r[1], u2 = q2 / r[2];
        float k1 = sqrtf(u0 * u0 + u1 * u1 + u2 * u2) + 1e-6f;
        d[j] = k0 * (k0 - 1.0f) / k1;
        if (G) {
            g[j][0] = (a[0] * u0 + a[1] * u1 + a[2] * u2) / k1;
            g[j][1] = (a[3] * u0 + a[4] * u1 + a[5] * u2) / k1;
            g[j][2] = (a[6] * u0 + a[7] * u1 + a[8] * u2) / k1;
        }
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
API int trace(int m, const float *C, const float *A, const float *R, float k, float s, float ox, float oy, int w, int h,
              float bias, const float *Zb, int *at, float *P, float *N, int *who) {
    float ex[MAXP][3];
    int cnt = 0;
    float X0 = 1e9f, X1 = -1e9f, Y0 = 1e9f, Y1 = -1e9f;
    if (m > MAXP) m = MAXP;
    for (int i = 0; i < m; i++) {
        for (int c = 0; c < 3; c++) {
            float t = 0;
            for (int j = 0; j < 3; j++) { float v = A[9 * i + 3 * c + j] * R[3 * i + j]; t += v * v; }
            ex[i][c] = sqrtf(t) + k * 1.6f + 0.5f;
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
            int first = 0;
            for (int j = 0; j < n; j++) {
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
            } else if (n == 1) continue;
            float z = hi, behind = Zb[yy * w + xx] - bias;
            int hit = first && n == 1;
            for (int it = 0; !hit && it < 60; it++) {
                float d = field(n, ix, C, A, R, k, x, y, z, 0, 0);
                if (d < 0.05f) { hit = 1; break; }
                z -= d * 0.92f + 0.02f;
                if (z < lo || z < behind) break;
            }
            if (!hit || z <= behind) continue;
            int i = yy * w + xx;
            at[cnt] = i;
            P[3 * cnt] = x; P[3 * cnt + 1] = y; P[3 * cnt + 2] = z;
            field(n, ix, C, A, R, k, x, y, z, N + 3 * cnt, who + cnt);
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

/* Ink: how much line at each pixel. cls and ink by group id + 1 (0 is nothing there). */
API void lines(int w, int h, const float *Z, const short *ID, const short *cls, const float *inkOf, const short *soft, float r,
               float t0, float t1, float same, float *INK) {
    int R = (int)ceilf(r) + 1, no = 0, off[64];
    static const int NN[2] = {20, 10};
    for (int p = 0; p < 2; p++) for (int a = 0; a < NN[p]; a++) {
        float rr = p ? r * 0.5f : r, t = 6.2831853f * a / NN[p];
        off[no++] = (int)lroundf(rr * cosf(t)) + w * (int)lroundf(rr * sinf(t));
    }
    for (int y = R; y < h - R; y++) for (int x = R; x < w - R; x++) {
        int i = y * w + x;
        float zp = Z[i], ip = inkOf[ID[i] + 1], best = 0;
        short cp = cls[ID[i] + 1];
        for (int o = 0; o < no; o++) {
            int j = i + off[o];
            float zn = Z[j], jump = fabsf(zn - zp);
            short cn = cls[ID[j] + 1];
            float st;
            if (cp != cn) {
                if (zn < -5e3f || zp < -5e3f) { best = 1; break; }
                st = soft[ID[i] + 1] || soft[ID[j] + 1] ? (jump - t0) / (t1 - t0) : 1;
            } else {
                if (jump < same) continue;
                st = (jump - same) / 6.0f;
            }
            if (st <= 0) continue;
            if (st > 1) st = 1;
            st *= zn > zp ? inkOf[ID[j] + 1] : ip;
            if (st > best) best = st;
        }
        INK[i] = best;
    }
}
