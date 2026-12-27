/* kit.py's _march, one ray at a time: the same sums in the same order in 32-bit floats, so the same answer to the last bit.
   No library is used and nothing is imported. */
#include <xmmintrin.h>
int _fltused = 1;
typedef struct { const float *a; float b, k; } Cut;
typedef struct { int kind, ncut; const float *c0, *c1, *c2, *c3; float s0, s1, tan, iL, L, ra, dr, flat; const Cut *cut; } Form;
typedef struct { int nform, nbite, into, pad; float k, kin, reach, rz; const float *rr; const Form *form; } Group;
typedef struct { int n, ngroup, most, pad; float lo, eps, *z, *d; const Group *group; } Job;
static __forceinline float root(float x) { return _mm_cvtss_f32(_mm_sqrt_ss(_mm_set_ss(x))); }
static __forceinline float mx(float a, float b) { return a > b ? a : b; }
static __forceinline float mn(float a, float b) { return a < b ? a : b; }
static __forceinline float ab(float a) { return a < 0 ? -a : a; }
static __forceinline float smin(float a, float b, float k) { float h = mx(k - ab(a - b), 0.0f); return mn(a, b) - h * h / (4.0f * k + 1e-6f); }

static __forceinline float one(const Form *f, int i, float z) {
    if (f->kind == 0) {
        float k0 = root(mx(f->c0[i] + z * (f->c1[i] + z * f->s0), 1e-9f));
        float k1 = root(mx(f->c2[i] + z * (f->c3[i] + z * f->s1), 1e-12f));
        float d = k0 * (k0 - 1.0f) / k1;
        for (int j = 0; j < f->ncut; j++) d = -smin(-d, -(f->cut[j].a[i] + z * f->cut[j].b), f->cut[j].k);
        return d;
    } else {
        float y = f->c0[i] + z * f->s0;
        float rad = root(mx(f->c1[i] + z * (f->c2[i] + z * f->s1), 0.0f));
        float t = mn(mx((y - rad * f->tan) * f->iL, 0.0f), 1.0f);
        float q = y - t * f->L;
        return (root(rad * rad + q * q) - (f->ra + f->dr * t)) * f->flat;
    }
}

static float at(const Job *J, int i, float z) {
    float own_[64], best = 0.0f;
    for (int g = 0; g < J->ngroup; g++) {
        const Group *G = J->group + g;
        const Form *f = G->form;
        float d = one(f, i, z), own;
        for (int j = 1; j < G->nform; j++) d = smin(d, one(f + j, i, z), G->k);
        own = d;
        if (G->into >= 0) {
            float a = z - G->rz, q = root(G->rr[i] + a * a), x = mn(mx(1.35f - q / G->reach, 0.0f), 1.0f);
            d = smin(d, own_[G->into], G->kin * (x * x * (3.0f - 2.0f * x)) + 1e-3f);
        }
        for (int j = 0; j < G->nbite; j++) { float e = -one(f + G->nform + j, i, z); own = mx(own, e); d = mx(d, e); }
        own_[g] = own;
        best = g ? mn(best, d) : d;
    }
    return best;
}

__declspec(dllexport) void march(const Job *J) {
    for (int i = 0; i < J->n; i++) {
        float z = J->z[i], d = at(J, i, z), s = 1.05f;
        for (int m = 0; m < J->most; m++) {
            if (!(ab(d) > J->eps && z > J->lo)) break;
            float step = d * s, d2 = at(J, i, z - step), fall = (d - d2) / (ab(step) > 1e-6f ? step : 1.0f);
            s = fall > 0.15f && d2 < 3.0f ? mn(mx(1.0f / mx(fall, 0.15f), 1.0f), 3.0f) : 1.0f;
            z = z - step; d = d2;
        }
        J->z[i] = z; J->d[i] = d;
    }
}
