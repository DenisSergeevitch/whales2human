"""12 loud, isolated pilot calls, at most 2 a file, for the planted-call test"""
import sys;sys.path.insert(0,'work')
import finder as F,numpy as np,glob,csv,os
o=[]
for f in sorted(g for g in glob.glob('data/pilot/*.npz') if 'tmp' not in g):
    x=np.load(f)['x'].astype(float)
    if x.std()==0:continue
    d,T,E,Fk,N=F.find(x,15.5);R=[(c,F.measure(x,c,T,N)) for c in d];st=[m[0] for _,m in R];k=0
    for c,m in sorted(R,key=lambda q:-q[1][1]):
        if k<2 and m[13]==1 and m[2]<3 and m[11]<0.25 and min([abs(m[0]-s) for s in st if s!=m[0]]+[99])>18 and 2.2<m[9]<4.5 and abs(m[4]-(m[3]-0.8))<0.8:
            cc,A,tau=c[5][:3];o.append([os.path.basename(f)[:-4],m[0],cc,A,tau,m[0]-T[c[0]],m[4],m[14],m[1]]);k+=1
o=sorted(o,key=lambda q:-q[-1]);y={};p=[]
for q in o:
    if y.get(q[0][:4],0)<3:y[q[0][:4]]=y.get(q[0][:4],0)+1;p.append(q)
w=csv.writer(open('work/bank.csv','w'));w.writerow(['file','start_s','c','A','tau','on_off','chirp_hz','mid_hz','score']);w.writerows([[q[0]]+[round(float(v),4) for v in q[1:]] for q in p[:15]])
for q in p[:15]:print(q[0],np.round(q[1:],2))
