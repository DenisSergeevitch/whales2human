#define DIAGNOSTIC
#include "panels.cpp"
bool pass(Result r){return r.full && r.omit && r.major;}
int main(int argc,char **argv){
    vector<Block> original;
    int n,m;
    string date;
    while(cin>>date>>n>>m){
        Block b{date,vector<double>(n),vector<Window>(m)};
        int a,c;
        for(auto &v:b.lag) cin>>a>>c>>v;
        for(auto &w:b.windows) for(auto &i:w) cin>>i;
        original.push_back(b);
    }
    if(original.empty()||argc!=3) return 1;
    auto consecutive=original;
    for(auto &b:consecutive) for(auto &w:b.windows)
        for(int j=0;j<6;j++) w[j]=w[6]-6+j;
    for(int batch=stoi(argv[1]);batch<stoi(argv[2]);batch++){
        for(int k=0;k<3;k++){
            seed_seq seed{3674,27,batch,k};
            mt19937_64 rng(seed);
            student_t_distribution<double> t(3);
            normal_distribution<double> normal;
            bernoulli_distribution coin;
            int counts[4]={};
            for(int rep=0;rep<2000;rep++){
                for(size_t j=0;j<original.size();j++){
                    double x=0,z=0;
                    for(size_t i=0;i<original[j].lag.size();i++){
                        double y;
                        if(k==0){
                            if(i){swap(x,z);x+=(i==1?8:1)*t(rng);}
                            y=x;
                        }else if(k==1)y=normal(rng);
                        else{
                            if(i)x+=t(rng);
                            y=x+(coin(rng)?4:-4);
                        }
                        original[j].lag[i]=consecutive[j].lag[i]=y;
                    }
                }
                int index=2*pass(panel(original,false))+pass(panel(consecutive,false));
                counts[index]++;
            }
            cout<<batch<<" "<<k;
            for(int count:counts) cout<<" "<<count;
            cout<<endl;
        }
    }
}
