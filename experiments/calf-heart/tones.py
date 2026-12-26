"""unplanned look at mn247a: vibration above the band of the vote, averaged around the jolts. Odd against even beats, and moments shifted by half a period"""
import sys,json; from heart import *; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
t=sys.argv[1]; r=json.load(open('results/%s.json'%t)); BD=[(3,12),(12,25),(25,50),(50,100),(100,200),(200,300)]; Q=50; acc={b:[] for b in BD}; HB=[]
for n in sorted({w[0] for w in r['W']}):
    z=np.load('sens/'+n+'.npz'); x=z['x'].view('u2').reshape(-1,10,8); tt=z['t'][:,0]; fs=round(10*len(x)/(np.median(np.diff(tt))*len(tt)),-0); a=x[:,:,2:5].reshape(-1,3).astype(float)-32768; a/=np.median(np.linalg.norm(a,axis=1)); fs=min((200,250,625),key=lambda v:abs(v-fs)); L={}
    for lo,hi in BD:
        if hi>=fs/2: continue
        y=sg.sosfiltfilt(sg.butter(3,(lo,hi),'band',fs=fs,output='sos'),a,axis=0); q=(y**2).sum(1); c=np.r_[0,np.cumsum(q)]; e=(np.arange(int(len(q)/fs*Q)+1)*fs/Q).astype(int); L[(lo,hi)]=np.log(np.diff(c[e])+1e-13)
    for w in r['W']:
        if w[0]!=n or not(w[3] and is_heart(w[2],w[3])): continue
        i=int(w[1]*Q); m=WIN*Q; s=sg.sosfiltfilt(sg.butter(2,1.2,fs=Q,output='sos'),L[(3,12)][i:i+m]); pk,_=sg.find_peaks(s,distance=int(.7*w[3]*Q),prominence=.3)
        for k in pk:
            if 75<k<m-75: 
                for b in L: v=L[b][i:i+m]; acc[b].append(v[k-75:k+75]-np.median(v))
x=(np.arange(150)-75)/Q; f,ax=plt.subplots(1,6,figsize=(26,4.5))
for a,b in zip(ax,BD):
    if not acc[b]: continue
    V=np.array(acc[b]); o,e=V[::2].mean(0),V[1::2].mean(0); se=V.std(0)/np.sqrt(len(V)); m=V.mean(0); a.plot(x,o); a.plot(x,e); a.axhline(0,c='k',lw=.5); a.grid(); a.set_title('%d-%d Hz'%b); print(b,'beats',len(V),'odd-even r %.2f'%np.corrcoef(o,e)[0,1],'largest rise %.2f at %.2f s, z %.1f'%(m.max()-np.median(m),x[m.argmax()],(m.max()-np.median(m))/se[m.argmax()]))
plt.tight_layout(); plt.savefig('tones_%s.png'%t,dpi=50)
