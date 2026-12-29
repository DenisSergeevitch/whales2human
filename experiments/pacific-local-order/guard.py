"""Post-result conditional end-before-start clock guard; no perception claim."""
import argparse,json
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
import score
def cases(raw,s):
    t,tab,roster=raw;idx={k:i for i,k in enumerate(roster)}
    dur=defaultdict(float)
    for x in t:
        row=tab[int(x['row'])-1];d,h=x['time'].split();H,M,S=map(int,h.split(':'));sec=H*3600+M*60+S
        ty=idx.get(row['coda_type'],-1);q=float(row['duration']);assert np.isfinite(q) and q>=0
        key=d,sec,ty;dur[key]=max(dur[key],q)
    by=defaultdict(list);exc=Counter()
    for d,g in s:
        for i in range(len(g)-1):
            t,a=g[i];u,b=g[i+1]
            if not 1<=u-t<=10:exc['gap']+=1;continue
            if len(a)!=1 or len(b)!=1:exc['tie']+=1;continue
            if min(a+b)<0:exc['untyped']+=1;continue
            if not u-t>dur[d,t,a[0]]+1:exc['uncertain_current_end_before_target']+=1;continue
            hist=Counter()
            for v,lst in g[:i]:
                if not t-60<=v<t:continue
                for k in lst:
                    if k<0:continue
                    if t-v>dur[d,v,k]+1:hist[k]+=1
                    else:exc['history_marks_removed']+=1
            by[d].append((a[0],b[0],np.array([hist[j] for j in range(100)],dtype=int)))
    exc['below_floor_days']=sum(len(v)<20 for v in by.values());exc['below_floor_cases']=sum(len(v) for v in by.values() if len(v)<20)
    rows=[(d,*v) for d,l in sorted(by.items()) if len(l)>=20 for v in l]
    return np.array([x[0] for x in rows]),np.array([x[1] for x in rows]),np.array([x[2] for x in rows]),np.array([x[3] for x in rows]),dict(exc)
def run(root):
    raw=score.load(root);s,_=score.sessions(raw)
    return score.task_b(s,case_arrays=cases(raw,s))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('input_dir');p.add_argument('--output',required=True);a=p.parse_args()
    Path(a.output).write_text(json.dumps(run(a.input_dir),sort_keys=True,indent=2,allow_nan=False)+'\n')
