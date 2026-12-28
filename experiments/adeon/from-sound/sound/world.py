"""Made-up seasons, heard click by click. The recordings are those of the list (start, length); whales, clicks, noise and the lean of the lander are made up.
kind: none (whales of a group scattered alike in all directions round its middle, own depths), rank (a rank: 1200 m sd across the course, 250 m along it; depths partly shared), file (scattered along the course)."""
import numpy as np,pandas as pd,re,bend,pipeline
C=1500.; H=868.; HYD=.5; CROWD=3.8; FAR=4500.; LOUD=33.; JUMP=1.2; MID=3500.   # JUMP: degrees at 2,500 m by which a sound may come from beside its true direction, on and off for 12 s on average
RS=np.r_[np.arange(60,1000,40.),np.arange(1000,5001,100.)]; ZS=np.arange(60,860,20.); T=None
def look(r,z):
    """delay of the echo and both heights for ranges and depths, paths bent (bilinear from a table)"""
    global T
    if T is None: T=bend.table(H,RS,ZS)
    r=np.clip(r,RS[0],RS[-1]); z=np.clip(z,ZS[0],ZS[-1]); i=np.clip(np.searchsorted(RS,r)-1,0,len(RS)-2); j=np.clip(np.searchsorted(ZS,z)-1,0,len(ZS)-2); a=(r-RS[i])/(RS[i+1]-RS[i]); b=(z-ZS[j])/(ZS[j+1]-ZS[j])
    return [(1-a)*(1-b)*t[i,j]+a*(1-b)*t[i+1,j]+(1-a)*b*t[i,j+1]+a*b*t[i+1,j+1] for t in T]
def days(names,durs):
    st=np.array([(pd.to_datetime(re.search(r'\d{8}T\d{6}',n)[0],format='%Y%m%dT%H%M%S')-pd.Timestamp('2018-01-01')).total_seconds() for n in names]); o=np.argsort(st); E=[]   # encounters: gaps under 3 h
    for i in o:
        if E and st[i]-st[E[-1][-1]]<3*3600: E[-1].append(i)          # a group goes on over midnight
        else: E.append([i])
    return st,E
SHAPE=dict(none=(900.,900.),rank=(1200.,250.),file=(250.,1200.))
def unit(az,el): a,e=np.radians(az),np.radians(el); return np.stack([np.cos(e)*np.cos(a),np.cos(e)*np.sin(a),np.sin(e)*np.ones_like(a)],-1)
def season(names,durs,kind,seed,stay=False):
    """yields name, click table (t,d,res,cor,snr), truth (list of whales: function of time -> x,y,z and velocity)"""
    rng=np.random.default_rng(seed); st,E=days(names,durs); night=pipeline.nights(names); out={}; across,along=SHAPE[kind]; share=.45 if kind=='rank' else 0.
    lean=rng.normal(0,np.radians(3.),2); up=np.array([1.,*lean]); up/=np.linalg.norm(up); x=np.array([0,1.,0]); x-=up*(x@up); x/=np.linalg.norm(x); M=np.stack([x,np.cross(up,x),up])   # rows: ground east, north, up in the axes of the array
    A=HYD*(np.eye(3)+rng.normal(0,.02,(3,3)))                       # hydrophones: three arms, 2% out of true
    way={}
    for e in E:
        day=night[names[e[0]][8:16]]
        if day not in way: way[day]=rng.normal(0,.43,2),rng.normal(370,120),CROWD*rng.gamma(.7)/.7
        G,zd,lam=way[day]; g=G/np.linalg.norm(G); f=np.array([-g[1],g[0]]); t0=st[e[0]]; mid=(st[e[0]]+st[e[-1]])/2
        for _ in range(200):                                       # the group passes near enough to be heard in half of the recordings
            a_=rng.uniform(0,2*np.pi); c=abs(rng.normal(MID,900))*np.array([np.cos(a_),np.sin(a_)])
            if np.mean([np.hypot(*(c+G*(st[i]-mid)))<FAR for i in e])>=.5: break
        n=1+rng.poisson(lam); off=rng.normal(0,across,n)[:,None]*f+rng.normal(0,along,n)[:,None]*g; dep=np.sqrt(share)*(zd-370)/120*170+370+np.sqrt(1-share)*rng.normal(0,170,n)
        for i in e:
            tr=[];t=[];u=[];sn=[];who=[];dur=durs[i]
            if stay and i!=e[0]:                                   # own motion lasts (one hour) and carries the whale through the group; the scatter of the group stays
                dt=min(st[i]-last,3600.); off=off*np.sqrt(max(1-(.40*dt/900)**2,0))+own*dt; own=own*np.exp(-dt/3600)+rng.normal(0,.40*np.sqrt(1-np.exp(-2*dt/3600)),(n,2))
            else: own=rng.normal(0,.40,(n,2)); off=off+rng.normal(0,100,(n,2))*(i!=e[0])
            last=st[i]
            for k in range(n):
                p0=c+G*(st[i]-mid)+off[k]; v=G+own[k]; z0=np.clip(dep[k]+rng.normal(0,60),90,820); vz=rng.normal(0,.25); wob=rng.normal(0,.25,2); ph=rng.uniform(0,6.3); q=lambda s,p0=p0,v=v,z0=z0,vz=vz,wob=wob,ph=ph:(p0[0]+v[0]*s+wob[0]*60*np.sin(s/60+ph),p0[1]+v[1]*s+wob[1]*60*np.sin(s/60+ph),np.clip(z0+vz*s,80,830))
                a0=rng.uniform(-200,.5*dur); a1=a0+rng.uniform(200,900); ici=rng.uniform(.5,1.2); s=np.cumsum(ici*rng.lognormal(0,.12,int(dur/ici*1.6))); s=s[(s<dur-4)&(s>a0)&(s<a1)]; on=np.sin(s/rng.uniform(8,25)+rng.uniform(0,6.3))>-.75; s=s[on]; tr.append((q,v))
                if len(s)<5: continue
                X,Y,Zz=q(s); r=np.hypot(X,Y); tau,e1,e2=look(r,Zz); ok=np.isfinite(tau)&np.isfinite(e1)&np.isfinite(e2)&(r<5000); s,X,Y,Zz,r,tau,e1,e2=(w[ok] for w in (s,X,Y,Zz,r,tau,e1,e2))
                if len(s)<5: continue
                az=np.degrees(np.arctan2(Y,X)); hd=np.degrees(np.arctan2(v[1],v[0]))+rng.normal(0,25)+30*np.sin(s/40+ph); pit=rng.uniform(-60,40)+20*np.sin(s/50); nose=unit(hd,pit)
                for el,ang,L,jit,add in ((e1,-1,0.,2.8,0.),(e2,1,-3.,4.3,tau)):     # direct sound (down to the lander), echo (up to the surface)
                    fl=JUMP*(r/2500)*rng.normal(0,1,2)[:,None]*(np.cumsum(rng.random(len(s))<np.r_[0,np.diff(s)]/12)%2); aa,ee=az+fl[0]/np.cos(np.radians(el)),el+fl[1]; ray=unit(az+180,ang*np.abs(el)); cosq=(ray*nose).sum(1); R=np.hypot(r,H-Zz if ang<0 else H+Zz); db=LOUD-20*np.log10(R/1000)-.35*R/1000+L-5*(1-cosq)+rng.normal(0,4,len(s)); h=db>9
                    U=unit(aa[h],ee[h])@M; w=s[h]+add[h]+rng.normal(0,.0005,h.sum()) if ang>0 else s[h]; t.append(w); u.append((U,np.full(h.sum(),jit))); sn.append(10**(db[h]/10)); who.append(np.full(h.sum(),k if ang<0 else -2))
                    x=rng.random(h.sum())<.35; t.append(w[x]+rng.uniform(.011,.06,x.sum())); u.append((unit(az[h][x]+rng.normal(0,3,x.sum()),el[h][x]+rng.normal(0,3,x.sum()))@M,np.full(x.sum(),5.))); sn.append(10**(db[h][x]/10)*.4); who.append(np.full(x.sum(),-3))   # reverberation
            m=rng.poisson(1.5*dur); t.append(rng.uniform(0,dur,m)); u.append((unit(rng.uniform(0,360,m),np.degrees(np.arcsin(rng.uniform(0,1,m))))@M,np.full(m,6.))); sn.append(rng.uniform(8,25,m)); who.append(np.full(m,-1))      # chance clicks from everywhere above
            t=np.concatenate(t); sn=np.concatenate(sn); who=np.concatenate(who); j=np.concatenate([w[1] for w in u]); U=np.concatenate([w[0] for w in u]); d=-(U@A.T)/C+rng.normal(0,1,(len(t),3))*j[:,None]*1e-6*np.where(rng.random(len(t))<.05,5,1)[:,None]
            o=np.argsort(t); keep=np.r_[True,np.diff(t[o])>.010]; o=o[keep]; t,d,sn,who=t[o],d[o],sn[o],who[o]; out[names[i]]=((t,d,np.zeros(len(t)),np.ones(len(t)),sn),tr,(G,c+G*(st[i]-mid)),who)
    return out,dict(up=up,A=A,M=M)
