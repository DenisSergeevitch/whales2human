"""Independent XDR decoder, dictionary-based re-enumeration, augmented least squares."""
import argparse, bisect, csv, gzip, hashlib, json, struct
from collections import defaultdict, Counter
from pathlib import Path
import numpy as np
import score

class Decoder:
    # Implements only primitive RDX2/RDX3 workspace types, no evaluation.
    # Based on the repository's inert buzz_rdx.py reader.
    def __init__(self,path):
        self.raw=gzip.decompress(path.read_bytes()); self.i=7; self.refs=[]
        assert self.raw[:7] in (b"RDX2\nX\n",b"RDX3\nX\n")
        version=self.integer(); self.integer(); self.integer()
        self.encoding=self.take(self.integer()).decode() if version==3 else "utf-8"
    def take(self,n):
        b=self.raw[self.i:self.i+n]; assert len(b)==n; self.i+=n; return b
    def integer(self): return struct.unpack(">i",self.take(4))[0]
    def obj(self):
        flag=self.integer(); k=flag&255
        if k==254: return (k,None,{})
        if k==255: return self.refs[(flag>>8 or self.integer())-1]
        if k==1:
            val=(k,self.obj()[1],{}); self.refs.append(val); return val
        if k==2:
            attrs=self.obj() if flag&512 else None
            name=self.obj()[1] if flag&1024 else None
            return k,(name,self.obj(),self.obj()),self.pairs(attrs) if attrs else {}
        if k==9:
            n=self.integer(); return k,None if n==-1 else self.take(n).decode(self.encoding),{}
        if k in (10,13,14):
            n=self.integer(); dtype=">f8" if k==14 else ">i4"
            value=np.frombuffer(self.take(n*(8 if k==14 else 4)),dtype=dtype)
        elif k in (16,19):
            value=[self.obj() for _ in range(self.integer())]
        else: raise ValueError(f"type {k} at {self.i}")
        return k,value,self.pairs(self.obj()) if flag&512 else {}
    @staticmethod
    def pairs(o):
        result={}
        while o[0]==2:
            key,val,o=o[1]; assert key not in result; result[key]=val
        assert o[0]==254; return result
    def root(self):
        result=self.pairs(self.obj()); assert self.i==len(self.raw); return result
def vals(o):
    k,v,a=o
    if k==16: return np.array([x[1] for x in v],object)
    if "levels" in a:
        levels=vals(a["levels"]); return np.array([levels[j-1] if 1<=j<=len(levels) else None for j in v],object)
    return np.asarray(v,float)
def independent(root):
    tables={}
    for file,h in score.FILES.items(): assert hashlib.sha256((root/file).read_bytes()).hexdigest()==h
    for name in ("Manuscript_mtab_etab.Rd","Supplementary_data.Rdata"):
        roots=Decoder(root/name).root(); frame=roots["mtab"]; cols={k[1]:v for k,v in zip(frame[2]["names"][1],frame[1])}
        if name.startswith("Manuscript"):
            tags=vals(cols["Tag_ID"]); times=vals(cols["Start_UTC"]); dep=vals(cols["depth_first"]); counts=vals(cols["nBUZZ"])
            flag=np.where(np.isfinite(counts)&(counts>=0),(counts>0).astype(float),np.nan); base=vals(cols["Session"])=="Baseline"
            assert len(tags)==26165
        else:
            tags=vals(cols["ind"]); times=vals(cols["datetime"]); dep=vals(cols["depth_first"]); flag=vals(cols["BUZZ_pres"]).copy(); flag[~np.isin(flag,[0.,1.])]=np.nan
            base=vals(roots["fitBool_baseline"])==1
            assert len(tags)==17710
            for record in csv.DictReader((root/"reference.csv").open()):
                if int(record["add_starts_per_row"])>0:
                    l,r=int(record["first_row"])-1,int(record["last_row"])
                    assert np.all(flag[l:r]==0) and np.all(tags[l:r]==record["deployment"]); flag[l:r]=1
        for tag,time,depth,mark,eligible in zip(tags,times,dep,flag,base):
            if tag is None or not np.isfinite(time): continue
            t=round(float(time)*1000)
            tables.setdefault(str(tag),defaultdict(list))[t].append((float(depth),float(mark),bool(eligible)))
    return tables
def enumerate_cases(tables):
    out={}
    for g,(_,prefix,shorts) in enumerate(score.GROUPS):
        for sa in shorts:
            a=tables[prefix+sa]; at=sorted(a)
            for sb in shorts:
                if sa==sb: continue
                b=tables[prefix+sb]; bt=sorted(b); direction=prefix+sa+">"+prefix+sb
                def get(tab,ts,desired):
                    hits=ts[bisect.bisect_left(ts,desired-500):bisect.bisect_right(ts,desired+500)]
                    if len(hits)!=1 or len(tab[hits[0]])!=1: raise KeyError
                    return tab[hits[0]][0]
                for t in bt:
                    try:
                        bs=[get(b,bt,t-60000*j) for j in (4,3,2,1,0)]
                        ix=bisect.bisect_right(at,t-120000)-1
                        if ix<0 or at[ix]<=t-180000: continue
                        s=at[ix]; aa=[get(a,at,s+60000*j) for j in (-4,-3,-2,-1,0,1)]
                    except KeyError: continue
                    if not all(x[2] and np.isfinite(x[0]) and x[0]>=0 for x in bs+aa): continue
                    if not all(np.isfinite(x[1]) for x in bs+aa[:-1]):continue
                    if bs[-1][0]<100 or aa[-1][0]<100 or aa[-3][1]!=0:continue
                    B=[x[0] for x in bs]; A=[x[0] for x in aa]; bm=[x[1] for x in bs]; am=[x[1] for x in aa[:-1]]
                    I=int(bm[2]==bm[3]==0)
                    x=[np.log1p(B[4]),(B[4]-B[3])/100,(B[4]-B[0])/100,sum(abs(B[i+1]-B[i]) for i in range(4))/400,bm[3],sum(bm[:4])/4,I,
                       np.log1p(A[5]),(A[5]-A[4])/100,(A[5]-A[1])/100,sum(abs(A[i+1]-A[i]) for i in range(5))/500,(A[5]-B[4])/100,abs(A[5]-B[4])/100,sum(am[:3])/3,am[2],(t-s-60000)/60000]
                    out[(g,direction,t)]=(np.array(x),am[4],bm[4])
    return out
def independent_predictions(data):
    keys=list(data); g=np.array([k[0] for k in keys]); dirs=np.array([k[1] for k in keys])
    X=np.stack([data[k][0] for k in keys]); C=np.array([data[k][1] for k in keys]); Y=np.array([data[k][2] for k in keys]); I=X[:,6]
    pred={k:np.full(len(keys),np.nan) for k in "PRJCG"}
    for group in sorted(set(g)):
        train=g!=group; test=~train; gs=g[train]; ds=dirs[train]
        counts=Counter(zip(gs,ds)); pergroup=defaultdict(set)
        for gg,dd in counts: pergroup[gg].add(dd)
        w=np.array([1/(len(pergroup)*len(pergroup[gg])*counts[(gg,dd)]) for gg,dd in zip(gs,ds)])
        pred["P"][test]=sum(w*Y[train])
        for name in "RJCG":
            raw=X[:,:7] if name=="R" else X
            mu=np.average(raw[train],axis=0,weights=w)
            sd=np.sqrt(np.average((raw[train]-mu)**2,axis=0,weights=w)); sd[sd<1e-12]=1; z=(raw-mu)/sd
            features=[np.ones(len(X)),*z.T,*(z**2).T,*[I*z[:,j] for j in range(z.shape[1]) if j!=6]]
            if name in "CG":
                for val in ([C] if name=="C" else [C,C*I]):
                    m=np.average(val[train],weights=w); s=np.sqrt(np.average((val[train]-m)**2,weights=w)); features.append((val-m)/(s if s>=1e-12 else 1))
            matrix=np.stack(features,axis=1)
            regularizer=np.eye(matrix.shape[1])*np.sqrt(.1); regularizer[0,0]=0
            m=np.vstack([matrix[train]*np.sqrt(w[:,None]),regularizer])
            target=np.r_[Y[train]*np.sqrt(w),np.zeros(matrix.shape[1])]
            beta=np.linalg.lstsq(m,target,rcond=None)[0]; pred[name][test]=np.clip(np.sum(matrix[test]*beta,axis=1),0,1)
    return dict(zip(keys,zip(*(pred[k] for k in "PRJCG"))))
def run(root):
    tables=score.load(root); primary,_=score.extract(tables)
    independent_cases=enumerate_cases(independent(root)); keys=list(zip(primary["g"],primary["direction"],primary["t"]))
    assert len(set(keys))==len(keys)==len(independent_cases) and set(keys)==set(independent_cases)
    maxfeat=max(float(np.max(abs(primary["X"][i]-independent_cases[k][0]))) for i,k in enumerate(keys))
    assert maxfeat<1e-10
    assert all((primary["C"][i],primary["y"][i])==independent_cases[k][1:] for i,k in enumerate(keys))
    ind=independent_predictions(independent_cases); result,pred=score.score(primary,return_predictions=True)
    maxpred={name:float(max(abs(pred[name][i]-ind[k][j]) for i,k in enumerate(keys))) for j,name in enumerate("PRJCG")}
    assert max(maxpred.values())<1e-9
    # Mutate only a single held target flag; verify the corresponding input features
    # are invariant. Other later forecasts are allowed to use that minute as history.
    row=keys[len(keys)//2]; _,direction,t=row; tag=direction.split(">")[1]
    T=tables[tag]; idx=np.flatnonzero(T["t"]==t); assert len(idx)==1
    T["flag"][idx]=1-T["flag"][idx]
    changed,_=score.extract(tables); loc=np.flatnonzero((changed["direction"]==direction)&(changed["t"]==t))
    assert len(loc)==1; x=loc[0]; old=len(keys)//2
    assert np.array_equal(changed["X"][x],primary["X"][old]) and changed["C"][x]==primary["C"][old] and changed["y"][x]==1-primary["y"][old]
    return {"matched_keys":len(keys),"matched_cue_target":len(keys),"max_feature_difference":maxfeat,"max_prediction_difference":maxpred,"target_mutation_test":True,"independent_xdr_versions":[2,3],"primary_brier":result["brier"]}
if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("input_dir"); p.add_argument("--output",required=True); a=p.parse_args()
    Path(a.output).write_text(json.dumps(run(Path(a.input_dir)),indent=2,sort_keys=True)+"\n")
