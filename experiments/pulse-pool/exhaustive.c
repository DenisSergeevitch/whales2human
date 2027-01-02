/* Independent full enumeration for a real array of shape (3,6,6,513).
 * Edge order 01, 02, 12. Each grid point has four sign possibilities.
 * Two absolute values maximize over the signs without omitting any delay. */
#include <float.h>
#include <math.h>

#define H 256
#define N (2 * H + 1)

static double full(const double *a, const double *b, const double *c) {
    double best = -DBL_MAX;
    for (int i = 0; i < N; ++i) {
        const double x = a[i];
        const int lo = i > H ? i - H : 0;
        const int hi = i < H ? i + H + 1 : N;
        double top = -DBL_MAX;
        for (int j = lo; j < hi; ++j) {
            const double z = c[j - i + H];
            const double same = fabs(x + b[j]) + z;
            const double opposite = fabs(x - b[j]) - z;
            top = fmax(top, fmax(same, opposite));
        }
        best = fmax(best, top);
    }
    return best / 3.0;
}

void exhaustive(const double r[3][6][6][N], double out[120]) {
    int m = 0;
    for (int i = 0; i < 6; ++i) {
        for (int j = 0; j < 6; ++j) {
            if (i == j) continue;
            for (int k = 0; k < 6; ++k) {
                if (k == i || k == j) continue;
                out[m++] = full(r[0][i][j], r[1][i][k], r[2][j][k]);
            }
        }
    }
}
