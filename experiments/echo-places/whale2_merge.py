"""whale2_merge.py OUT KIND : the locked rule again with tracks merged that are probably one whale (60 s, 200 m)."""
import sys,pickle;from post_test import *
CD=__import__('os').environ.get('ECHO_DATA','data')+'/'
def groups(Tr):
    P=[np.array([(e[0],*e[2][:2]) for e in t],float) for t in Tr];g=list(range(len(P)))
    for i in range(len(P)):
        for j in range(i):
            dt=np.abs(P[i][:,0][:,None]-P[j][:,0]);d=np.hypot(P[i][:,1][:,None]-P[j][:,1],P[i][:,2][:,None]-P[j][:,2])
            if ((dt<=60)&(d<200)).any():a,b=g[i],g[j];g=[b if x==a else x for x in g]
    return np.array(g)
if __name__=='__main__':
    out,files,kind=sys.argv[1:4];g=groups(pickle.load(open(CD+out+'_truth.pkl','rb'))['Tr']);O=np.array(pickle.load(open(CD+f'{out}_{files}.pkl','rb'))['o'][kind],float);print('tracks',len(g),'merged',len(set(g)),g.tolist());O[:,0]=g[O[:,0].astype(int)];rule(O,True)
