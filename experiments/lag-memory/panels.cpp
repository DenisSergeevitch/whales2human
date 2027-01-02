// T-3674. O(window length squared) forward sum over hidden assignments.
// Within each state the current history ends at i. j-1 is the last index
// of the other history, with zero encoding "never visited".
#include <algorithm>
#include <array>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <map>
#include <random>
#include <string>
#include <vector>
using namespace std;
using Gains = array<double,5>;
using Window = array<int,7>;
struct Block {
    string date;
    vector<double> lag;
    vector<Window> windows;
};
double kernel(double d,double s){
    double z=d/s, a=1+z*z/3;
    return 1/(s*a*a); // common t normalizer cancels in ratios
}
Gains score(const double *y){
    double sum[2][4]={};
    for(double s=.25;s<=16;s*=2){
        double f[7][7]={}, broad[7]={}, one=1,alt=1;
        for(int i=1;i<=6;i++){
            for(int j=0;j<i;j++) f[i][j]=kernel(y[i]-y[j],s);
            broad[i]=kernel(y[i]-y[i-1],8*s);
            one*=f[i][i-1];
            alt*=i==1?broad[i]:f[i][i-2];
            if(i>=5){
                sum[i-5][0]+=one;
                sum[i-5][1]+=alt;
            }
        }
        for(double p:{.25,.5,.75,.9}){
            double w[7]={1},reset=1;
            for(int i=1;i<=6;i++){
                double change=w[0]*broad[i], stay=(1-p)*f[i][i-1];
                for(int j=1;j<i;j++) change+=w[j]*f[i][j-1];
                for(int j=0;j<i;j++) w[j]*=stay;
                w[i]=p*change;
                reset*=stay+p*broad[i];
                if(i>=5){
                    sum[i-5][2]+=reset/4;
                    for(int j=0;j<=i;j++) sum[i-5][3]+=w[j]/4;
                }
            }
        }
    }
    double *a=sum[0],*b=sum[1], flex=b[3]/a[3];
    Gains g;
    for(int k=0;k<3;k++) g[k]=log(flex*a[k]/b[k]);
    for(int k=2;k<=3;k++){
        double x=0,z=0;
        for(int j=0;j<k;j++){x+=a[j];z+=b[j];}
        g[k+1]=log(flex*x/z);
    }
    return g;
}
struct Result { Gains mean{}; bool full=true,omit=true,major=true; };
Result panel(const vector<Block>& blocks,bool print){
    map<string,Gains> by;
    map<string,int> n;
    int id=0;
    for(auto &b:blocks){
        for(auto &w:b.windows){
            double y[7];
            for(int i=0;i<7;i++) y[i]=b.lag[w[i]];
            auto g=score(y);
            if(print) cout<<b.date<<" "<<id<<" "<<w[6];
            for(int j=0;j<5;j++){
                by[b.date][j]+=g[j];
                if(print) cout<<" "<<g[j];
            }
            n[b.date]++;
            if(print) cout<<"\n";
        }
        id++;
    }
    Result r;
    for(int j=0;j<5;j++){
        int pos=0;
        double total=0,largest=-1e100;
        for(auto &entry:by){
            double z=entry.second[j]/n[entry.first];
            total+=z; largest=max(largest,z);
            pos+=z>1e-9;
        }
        r.mean[j]=total/by.size();
        r.full &= r.mean[j]>1e-9;
        r.omit &= total-largest>1e-9*(by.size()-1);
        r.major &= 2*pos>int(by.size());
    }
    return r;
}
#ifndef DIAGNOSTIC
int main(int argc,char **argv){
    cout<<setprecision(15);
    vector<Block> blocks;
    int n,m;
    string date;
    while(cin>>date>>n>>m){
        Block b{date,vector<double>(n),vector<Window>(m)};
        int a,c;
        for(auto &v:b.lag) cin>>a>>c>>v;
        for(auto &w:b.windows) for(auto &i:w) cin>>i;
        blocks.push_back(b);
    }
    if(blocks.empty()) return 1;
    if(argc==1){panel(blocks,true);return 0;}
    // A batch shares neither random streams nor latent states with any other.
    int first=stoi(argv[1]),last=stoi(argv[2]),size=stoi(argv[3]);
    for(int batch=first;batch<last;batch++){
        for(int model=0;model<13;model++){
            seed_seq seed{3674,batch,model};
            mt19937_64 rng(seed);
            student_t_distribution<double> t(3);
            normal_distribution<double> normal;
            double prob[]={.25,.5,.75,.9};
            double p=model==1?1:(model>=2 && model<10?prob[(model-2)%4]:0);
            bernoulli_distribution change(p);
            int all=0,full=0,failedOmit=0,major=0;
            Gains sums{};
            for(int rep=0;rep<size;rep++){
                for(auto &b:blocks){
                    double current=0,other=0;
                    bool visited=false;
                    for(size_t i=0;i<b.lag.size();i++){
                        if(i){
                            if(change(rng)){
                                double old=current;
                                if(!visited || (model>=2 && model<6)) current+=8*t(rng);
                                else current=other+t(rng);
                                other=old;
                                visited=true;
                            }else current+=t(rng);
                        }
                        b.lag[i]=current+(model>=10?(1<<(model-10))*normal(rng):0);
                    }
                }
                auto r=panel(blocks,false);
                all+=r.full&&r.omit&&r.major;
                full+=r.full;
                failedOmit+=r.full&&!r.omit;
                major+=r.full&&r.major;
                for(int j=0;j<5;j++) sums[j]+=r.mean[j];
            }
            cout<<batch<<" "<<model<<" "<<size<<" "<<all<<" "<<full<<" "<<failedOmit<<" "<<major;
            for(double v:sums) cout<<" "<<v/size;
            cout<<endl;
        }
    }
}
#endif
