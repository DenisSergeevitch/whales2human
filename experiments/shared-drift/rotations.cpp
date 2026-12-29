// T-1566. Only the depths rotate. The adjacent dives remain those of the case calendar.
#include <algorithm>
#include <cmath>
#include <vector>

extern "C" void rotated(int draws, int m, int k, int n, int cases, const int *length,
                        const int *xy, const double *depth, const int *shift, double *out) {
    std::vector<double> z(n), r(n);
    std::vector<int> left(n), right(n);
    for (int w=0, a=0; w<k; a+=length[w++]) {
        for (int j=0; j<length[w]; ++j) {
            left[a+j] = j>0;
            right[a+j] = j+1<length[w];
        }
    }
    for (int i=0; i<draws; ++i, depth+=n) {
        for (int b=0; b<m; ++b, shift+=k, out+=2) {
            for (int w=0, a=0; w<k; a+=length[w++]) {
                int h=shift[w], t=length[w];
                std::copy_n(depth+a+t-h, h, z.data()+a);
                std::copy_n(depth+a, t-h, z.data()+a+h);
                for (int j=a+1; j<a+t-1; ++j)
                    r[j]=std::clamp(z[j]-.5*(z[j-1]+z[j+1]), -1., 1.);
            }
            double score=0., xx=0., yy=0., cross=0.;
            for (int j=0; j<cases; ++j) {
                int x=xy[2*j], y=xy[2*j+1];
                int valid=left[x]+left[y]+right[x]+right[y];
                double near=0.;
                if (left[x]) near+=std::abs(z[x-1]-z[y]);
                if (right[x]) near+=std::abs(z[x+1]-z[y]);
                if (left[y]) near+=std::abs(z[x]-z[y-1]);
                if (right[y]) near+=std::abs(z[x]-z[y+1]);
                score+=std::abs(z[x]-z[y])-near/valid;
                if (valid==4) {
                    cross+=r[x]*r[y];
                    xx+=r[x]*r[x];
                    yy+=r[y]*r[y];
                }
            }
            out[0]=score/cases;
            out[1]=cross/std::sqrt(xx*yy);
        }
    }
}
