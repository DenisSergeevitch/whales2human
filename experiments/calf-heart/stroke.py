"""rival: slow strokes of the flukes. In every beating window, does the body itself sway at the period of the beat? And how large is sway when the same calf swims?"""
import sys,json; from heart import *; import heart
t=sys.argv[1]; r=json.load(open('results/%s.json'%t)); H=[w for w in r['W'] if w[3] and is_heart(w[2],w[3])]; C={}; rng=np.random.default_rng(3); R=[]; SW=[]
def amp(x,f):  # rms at f, mg, three axes, 30 s
    n=len(x); tt=np.arange(n)/FS; h=np.hanning(n); x=(sg.detrend(x,axis=0))*h[:,None]; return 1000*np.sqrt((abs((x*np.exp(-2j*np.pi*f*tt)[:,None]).sum(0))**2).sum())/h.sum()*np.sqrt(2)
for n in sorted({w[0] for w in r['W']}):
    a,p,_=load('sens/'+n+'.npz'); e=envelope(a); d=depth(p,len(e)); k=WIN*FS
    for w in H:
        if w[0]!=n: continue
        i=int(round(w[1]*FS)); x=a[i:i+k]; f=1/w[3]; at=amp(x,f); nb=[amp(x,f*q) for q in (.6,.7,.8,1.25,1.4,1.6)]; R.append((at,np.median(nb),at/np.median(nb),amp(x,2*f)/np.median([amp(x,2*f*q) for q in (.85,.9,1.1,1.15)])))
    # swimming: submerged windows of 30 s, the liveliest quarter by 3-12 Hz
    und=[i for i in range(0,len(e)-WIN*E,WIN*E) if (d[i:i+WIN*E]>DEEP).all()]; lv=[e[i:i+WIN*E].mean() for i in und]
    for i,l in zip(und,lv):
        if l>np.quantile(lv,.75): x=a[i*FS//E:i*FS//E+k]; SW.append(max(amp(x,f) for f in np.arange(.2,.7,.034)))
R=np.array(R); g=lambda v:'%.2f (%.2f-%.2f)'%tuple(np.quantile(v,[.5,.25,.75])); print(t,'beating',len(R),'| sway at the beat, mg',g(R[:,0]),'| beside it',g(R[:,1]),'| ratio',g(R[:,2]),'| ratio at the double',g(R[:,3]),'| swimming, mg',g(SW),len(SW))
