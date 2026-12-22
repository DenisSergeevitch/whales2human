"""Cross-recorder guard. Use receiver-tag intervals to classify one paired date."""
import numpy as np
from pathlib import Path
from statistics import median
import sys
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parent))
import contact_signals as signals  # noqa: E402

S = signals.S


def same(x,y):
    return (3 <= x.n == y.n <= 41 and
            max(abs(a-b) for a,b in zip(x.g,y.g)) <= signals.TOL)


def shape(a):
    g = np.array(a.g,dtype=float)
    return np.r_[np.log(g/g.sum()), np.log(g.sum()/S)]


def eligible(a):
    return a.ok and a.n == 5 and a.kind == "5R1"


def outcome(block,b):
    k = block.index(b)
    if k+1 >= len(block) or any(c.end >= b.t for c in block[:k]):
        return None
    z = block[k+1]
    if z.rec == b.rec and z.ok and .4 < (z.t-b.end)/S <= 6.4:
        return int(z.wear)
    return None


def main(root,out):
    stream = signals.streams(root/signals.TIMES)
    a,b = stream["091a"],stream["091b"]
    dt = np.sort([y.t-x.t for x in a for y in b if same(x,y)])
    blocks = [dt[(dt >= t) & (dt <= t+3*S)] for t in dt]
    tight = max(blocks,key=len)
    lag = median(tight)
    print("b minus a seconds",lag/S,len(tight),"links",np.ptp(tight)/S)
    rows = []
    for left,right,shift in [(a,b,lag),(b,a,-lag)]:
        for x in left:
            if not x.wear or not eligible(x):
                continue
            hits = [y for y in right if abs(y.t-x.t-shift)<=.5*S and same(x,y)]
            if len(hits)!=1:
                continue
            y = hits[0]
            if y.wear or not eligible(y) or sum(same(v,y) and abs(y.t-v.t-shift)<=.5*S
                                                for v in left)!=1:
                continue
            r = dict(caller=x.name,partner=y.name,source=x.code,other=y.code,
                     max_gap_error_ms=max(abs(i-j) for i,j in zip(x.g,y.g))/1e6,
                     switched=outcome(right,y))
            for mode in ["both","earlier","elsewhere"]:
                refs = []
                for block,anchor in [(left,x),(right,y)]:
                    hist = [c for c in block if eligible(c) and c.wear and
                            (c.end <= anchor.t-30*S or (mode!="earlier" and c.t>=anchor.end+30*S))
                            and (mode!="elsewhere" or c.rec!=anchor.rec)]
                    refs.append(hist)
                r[mode+"_counts"] = "/".join(str(len(v)) for v in refs)
                if min(map(len,refs))<3:
                    continue
                own,partner = [np.mean([shape(p) for p in v],axis=0) for v in refs]
                for key,call,ix in [("second",y,[1]),("shape",y,[0,1,2,3]),
                                    ("duration",y,[4]),("source",x,[1])]:
                    z = shape(call)[ix]
                    d = np.linalg.norm(partner[ix]-z) - np.linalg.norm(own[ix]-z)
                    r[mode+"_"+key] = signals.vote(d)
            rows.append(r)
    table = pd.DataFrame(rows)
    table.to_csv(out/"duet.csv",index=False)
    print("unique matches",table.groupby("caller").size().to_dict())
    for col in table.select_dtypes(include=np.number):
        if "_" not in col or col=="max_gap_error_ms":
            continue
        t = table.groupby("caller")[col].agg(["sum","count","mean"])
        print(col,t.to_dict("index"),"balanced", t["mean"].mean())
    print(pd.crosstab(table.both_second,table.switched))
    print(pd.crosstab(table.earlier_second,table.switched))


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
