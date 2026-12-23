/* The slow part of otter_solid.py: how far a point is from a group of soft shapes, and one ray per pixel.
   Built on first use by otter_solid.py (into the temp folder); without a compiler numpy does the same work.

   A group is `ns` shapes. type[i] 0: an ellipsoid, data: centre 3, half sizes 3, axes 9 (row major, columns
   are the axes). 1: a tube, data: count, fluff, period, then x y z r for each point.
*/
#include <math.h>
#include <string.h>
#include <stdlib.h>

#ifdef _WIN32
#define API __declspec(dllexport)
#else
#define API
#endif

static float ell(const float *q, const float *p) {
    float x = p[0] - q[0], y = p[1] - q[1], z = p[2] - q[2];
    const float *r = q + 3, *R = q + 6;
    float a = (x * R[0] + y * R[3] + z * R[6]) / r[0], b = (x * R[1] + y * R[4] + z * R[7]) / r[1],
          c = (x * R[2] + y * R[5] + z * R[8]) / r[2];
    float k = sqrtf(a * a + b * b + c * c);
    a /= r[0]; b /= r[1]; c /= r[2];
    float m = sqrtf(a * a + b * b + c * c);
    return k * (k - 1.0f) / (m > 1e-6f ? m : 1e-6f);
}

static float tube_near(const float *q, const float *p, float *arc, float *out) {
    int n = (int)q[0];
    const float *v = q + 3;
    float best = 1e9f, s0 = 0;
    for (int i = 0; i + 1 < n; i++, v += 4) {
        float bx = v[4] - v[0], by = v[5] - v[1], bz = v[6] - v[2];
        float L2 = bx * bx + by * by + bz * bz + 1e-9f, L = sqrtf(L2);
        float x = p[0] - v[0], y = p[1] - v[1], z = p[2] - v[2];
        float k = (v[3] - v[7]) / L;
        k = k < -0.95f ? -0.95f : k > 0.95f ? 0.95f : k;
        float t = (x * bx + y * by + z * bz) / L2;
        float h2 = x * x + y * y + z * z - t * t * L2;
        float h = h2 > 0 ? sqrtf(h2) : 0;
        t -= h * k / (sqrtf(1 - k * k) * L);
        t = t < 0 ? 0 : t > 1 ? 1 : t;
        x -= t * bx; y -= t * by; z -= t * bz;
        float d = sqrtf(x * x + y * y + z * z) - (v[3] + (v[7] - v[3]) * t);
        if (d < best) {
            best = d;
            if (arc) { *arc = s0 + t * L; out[0] = x; out[1] = y; out[2] = z; }
        }
        s0 += L;
    }
    return best;
}

static float tube(const float *q, const float *p) {
    if (q[1] <= 0) return tube_near(q, p, 0, 0);
    float s, o[3], d = tube_near(q, p, &s, o);
    if (d > q[1] * 3 + 4) return d - q[1];
    float l = sqrtf(o[0] * o[0] + o[1] * o[1] + o[2] * o[2]) + 1e-9f;
    float ph = s / q[2] + 0.5f * sinf(2.0f * atan2f(o[1] / l, (o[2] + 0.35f * o[0]) / l));
    return d - q[1] * (powf(fabsf(sinf(3.14159265f * ph)), 0.7f) - 0.6f);
}

typedef struct { int ns; const int *type, *at; const float *data; float k; } G;

static float dist(const G *g, const float *p) {
    float d = 0;
    for (int i = 0; i < g->ns; i++) {
        const float *q = g->data + g->at[i];
        float e = g->type[i] ? tube(q, p) : ell(q, p);
        if (!i) { d = e; continue; }
        float m = d < e ? d : e;
        if (g->k > 0) {
            float h = g->k - fabsf(d - e);
            if (h > 0) m -= h * h / g->k * 0.25f;
        }
        d = m;
    }
    return d;
}

API void group_dist(int ns, const int *type, const int *at, const float *data, float k, int n, const float *P, float *out) {
    G g = {ns, type, at, data, k};
    for (int i = 0; i < n; i++) out[i] = dist(&g, P + 3 * i);
}

API void near_tube(const float *q, int n, const float *P, float *d, float *arc, float *out) {
    for (int i = 0; i < n; i++) d[i] = tube_near(q, P + 3 * i, arc + i, out + 3 * i);
}

/* w x h pixels from pixel (i0, j0); V is world -> camera, row major. */
API void trace(int ns, const int *type, const int *at, const float *data, float k, const float *V, float left, float top,
               float px, int i0, int j0, int w, int h, float z1, float far_, float half, int block,
               unsigned char *hit, float *Z, float *near_, float *P) {
    G g = {ns, type, at, data, k};
    float D[3] = {-V[6], -V[7], -V[8]};
    float cone = block / px * 0.7072f + half * 2 + 0.3f;
    for (int bj = 0; bj < h; bj += block) for (int bi = 0; bi < w; bi += block) {
        float cx = left + (i0 + bi + block * 0.5f) / px, cy = top - (j0 + bj + block * 0.5f) / px, t = 0;
        float O[3], p[3];
        for (int c = 0; c < 3; c++) O[c] = cx * V[c] + cy * V[3 + c] + z1 * V[6 + c];
        int on = 0;
        for (int s = 0; s < 60 && t < far_; s++) {
            for (int c = 0; c < 3; c++) p[c] = O[c] + t * D[c];
            float d = dist(&g, p) + half;
            if (d < cone + 0.2f) { on = 1; break; }
            float st = (d - cone) * 0.95f;
            t += st > 0.4f ? st : 0.4f;
        }
        int je = bj + block < h ? bj + block : h, ie = bi + block < w ? bi + block : w;
        for (int j = bj; j < je; j++) for (int i = bi; i < ie; i++) {
            int q = j * w + i;
            hit[q] = 0; near_[q] = 1e9f; Z[q] = -1e9f;
            if (!on) continue;
            float x = left + (i0 + i + 0.5f) / px, y = top - (j0 + j + 0.5f) / px, u = t, best = 1e9f, atb = t;
            for (int c = 0; c < 3; c++) O[c] = x * V[c] + y * V[3 + c] + z1 * V[6 + c];
            for (int s = 0; s < 90 && u < far_; s++) {
                for (int c = 0; c < 3; c++) p[c] = O[c] + u * D[c];
                float d = dist(&g, p) + half;
                if (d < best) { best = d; atb = u; }
                if (d < 0.08f) { hit[q] = 1; break; }
                if (d > best + 14) break;
                u += d * 0.9f > 0.1f ? d * 0.9f : 0.1f;
            }
            near_[q] = best;
            Z[q] = z1 - (hit[q] ? u : atb);
            for (int c = 0; c < 3; c++) P[3 * q + c] = O[c] + (hit[q] ? u : atb) * D[c];
        }
    }
}
