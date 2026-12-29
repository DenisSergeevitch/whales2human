"""Does the search lose loud clicks? Table clicks within 6 degrees in the loud minute, by loudness: share that is in the train"""
import pickle, sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
import numpy as np, second as S
T=S.click_table()
for h in ("even","odd"):
    B=pickle.loads((S.OUT/f"raw-{h}.pkl").read_bytes())["beginnings"]; L=[];K=[];near=[]
    for b in B:
        t,u,loud,_=T[b["recording"]]; v=S.unit(b["bearing"],b["height"]); k=(u@v>=np.cos(np.radians(4)))&(t>=b["begin"]-.005)&(t<=b["begin"]+49)
        tr=b["loud_train"]["t"]+b["begin"]-1
        L+=loud[k].tolist(); K+=[len(tr)>0 and np.min(abs(tr-z))<.01 for z in t[k]]
    L,K=np.array(L),np.array(K)
    print(h,[(lo,int(((L>=lo)&(L<lo+4)).sum()),K[(L>=lo)&(L<lo+4)].mean().round(2)) for lo in (10,14,18,22,26,30,34)])
