"""Independent inert XDR2/3 decoder adapted from T-4473; exact dictionary joins, augmented WLS."""
import argparse,csv,gzip,hashlib,json,math,struct
from collections import Counter,defaultdict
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
def read_direct(root):
    for f,h in score.FILES.items():assert hashlib.sha256((root/f).read_bytes()).hexdigest()==h
    objects=Decoder(root/"Supplementary_data.Rdata").root()
    mt=objects["mtab"];cols={k[1]:v for k,v in zip(mt[2]["names"][1],mt[1])}
    names=["ind","datetime","SEL_max_incr","SL_hrange_min","NS","TS","depth_first","BUZZ_pres","fluken","solarnoon","Bathy_First"]
    c={k:vals(cols[k]) for k in names};c["fit"]=vals(objects["fitBool_exposures"]);n=len(c["ind"]);assert n==17710
    buzz=c["BUZZ_pres"].copy()
    for row in csv.DictReader((root/"reference.csv").open()):
        if int(row["add_starts_per_row"])>0:
            lo,hi=int(row["first_row"])-1,int(row["last_row"])
            assert all(c["ind"][i]==row["deployment"] and buzz[i]==0 for i in range(lo,hi))
            buzz[lo:hi]=1
    c["BUZZ_pres"]=buzz
    return c
def independent_cases(root):
    c=read_direct(root);tables=defaultdict(lambda:defaultdict(list))
    for i,tag in enumerate(c["ind"]):
        if tag not in score.MAP7:continue
        t=round(float(c["datetime"][i])*1000);tables[tag][t].append(i)
    out={}
    for tag,table in tables.items():
        intervals={};index=0;last=None;start=None
        for t in sorted(table):
            ix=table[t];valid=len(ix)==1
            if valid:
                j=ix[0]; valid=(c["fit"][j]==1 and math.isfinite(c["SEL_max_incr"][j]) and c["SEL_max_incr"][j]>0 and c["NS"][j]==c["TS"][j]==0)
            if not valid:last=None;continue
            if last is None or t-last!=60000:index+=1;start=t
            intervals[t]=(index,start,j);last=t
        for t,(number,start,_) in intervals.items():
            required=[intervals.get(t+n*60000) for n in range(-5,3)]
            if any(x is None or x[0]!=number for x in required):continue
            ids=[x[2] for x in required]
            b=[float(c["BUZZ_pres"][i]) for i in ids]
            if any(x not in (0.,1.) for x in b):continue
            depth=[float(c["depth_first"][i]) for i in ids[:6]]
            if any(not math.isfinite(x) or x< -10 for x in depth):continue
            depth=[max(0.,x) for x in depth]
            if depth[-1]<100:continue
            fl=[float(c["fluken"][i]) for i in ids[:5]]
            hr=float(c["solarnoon"][ids[4]]);ba=float(c["Bathy_First"][ids[4]])
            if any(not math.isfinite(x) or x<0 for x in fl) or not math.isfinite(hr) or not math.isfinite(ba) or ba>=0:continue
            rangeold=float(c["SL_hrange_min"][ids[0]]);rangeat=float(c["SL_hrange_min"][ids[3]])
            if not (0<rangeold<=25 and 0<rangeat<=25):continue
            dose=float(c["SEL_max_incr"][ids[3]])
            x=[math.log1p(depth[5]),(depth[5]-depth[4])/100,(depth[5]-depth[0])/100,sum(abs(depth[i]-depth[i-1]) for i in range(1,6))/500,b[4],sum(b[:5])/5,fl[4],sum(fl)/5,math.sin(2*math.pi*hr/24),math.cos(2*math.pi*hr/24),math.log1p(abs(ba)),(t-start)//60000-2,number,rangeat,rangeat-rangeold]
            out[(score.MAP7[tag],tag,f"{tag}/{number}",t)]=(np.array(x),dose,np.array(b[5:]))
    return out
def independent_predictions(cases):
    keys=list(cases);g=np.array([k[0] for k in keys]);tag=np.array([k[1] for k in keys]);runs=np.array([k[2] for k in keys])
    X=np.stack([cases[k][0] for k in keys]);D=np.array([cases[k][1] for k in keys]);Y=np.stack([cases[k][2] for k in keys]);y=Y.mean(axis=1)
    pred={k:np.full(len(keys),np.nan) for k in ["P","R","J","D"]}
    for held in sorted(set(g)):
        tr=g!=held;te=~tr;groups=g[tr];tags=tag[tr];rs=runs[tr]
        nrows=Counter(zip(groups,tags,rs));group_tags=defaultdict(set);tag_runs=defaultdict(set)
        for gg,tt,rr in nrows:group_tags[gg].add(tt);tag_runs[gg,tt].add(rr)
        w=np.array([1/(len(group_tags)*len(group_tags[gg])*len(tag_runs[gg,tt])*nrows[gg,tt,rr]) for gg,tt,rr in zip(groups,tags,rs)])
        pred["P"][te]=sum(w*y[tr])
        for name in ["R","J","D"]:
            raw=X[:,:11] if name=="R" else X
            mu=np.average(raw[tr],axis=0,weights=w);sd=np.sqrt(np.average((raw[tr]-mu)**2,axis=0,weights=w));sd[sd<1e-12]=1
            z=(raw-mu)/sd
            features=[np.ones(len(keys)),*z.T,*(z*z).T]
            if name=="D":
                dm=np.average(D[tr],weights=w);ds=np.sqrt(np.average((D[tr]-dm)**2,weights=w));features.append((D-dm)/(ds if ds>=1e-12 else 1))
            matrix=np.stack(features,axis=1);reg=np.eye(matrix.shape[1])*math.sqrt(.1);reg[0,0]=0
            aug=np.vstack([matrix[tr]*np.sqrt(w[:,None]),reg]);target=np.r_[y[tr]*np.sqrt(w),np.zeros(len(reg))]
            beta=np.linalg.lstsq(aug,target,rcond=None)[0]
            pred[name][te]=np.clip(np.sum(matrix[te]*beta,axis=1),0,1)
    return dict(zip(keys,zip(*(pred[k] for k in ["P","R","J","D"]))))
def run(root):
    A=score.load(root);d,_,_=score.extract(A);keys=list(zip(d["g"],d["tag"],d["run"],d["t"]))
    ind=independent_cases(root);assert len(set(keys))==len(keys)==len(ind) and set(keys)==set(ind)
    maxfeature=max(float(np.max(abs(d["X"][i]-ind[k][0]))) for i,k in enumerate(keys));assert maxfeature<1e-10
    assert all(d["dose"][i]==ind[k][1] and np.array_equal(d["Y"][i],ind[k][2]) for i,k in enumerate(keys))
    estimates=independent_predictions(ind);out,p=score.score(d,return_predictions=True)
    maxpred={name:float(max(abs(p[name][i]-estimates[k][j]) for i,k in enumerate(keys))) for j,name in enumerate(["P","R","J","D"])}
    assert max(maxpred.values())<1e-9
    i=len(keys)//2;g,tag,run,t=keys[i];idx=np.flatnonzero((A["tag"]==tag)&(A["t"]==t));assert len(idx)==1
    A["BUZZ_pres"][idx]=1-A["BUZZ_pres"][idx]
    changed,_,_=score.extract(A);j=np.flatnonzero((changed["tag"]==tag)&(changed["t"]==t));assert len(j)==1;j=j[0]
    assert np.array_equal(d["X"][i],changed["X"][j]) and d["dose"][i]==changed["dose"][j]
    assert d["Y"][i,0]==1-changed["Y"][j,0] and np.array_equal(d["Y"][i,1:],changed["Y"][j,1:])
    return {"matched_keys":len(keys),"matched_dose_and_marks":len(keys),"max_feature_diff":maxfeature,"max_prediction_diff":maxpred,"primary_brier":out["brier"],"target_mutation_test":True}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("input_dir");p.add_argument("--output",required=True);a=p.parse_args()
    Path(a.output).write_text(json.dumps(run(Path(a.input_dir)),indent=2,sort_keys=True)+"\n")
