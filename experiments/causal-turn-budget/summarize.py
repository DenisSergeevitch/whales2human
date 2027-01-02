"""Summarize issue-time decisions. All resampling units are full scene IDs."""
import csv
import json
from pathlib import Path
import numpy as np
import pandas as pd
from generate import METHODS, PATHS, rng


def ppv(sensitivity, plant_alarm, sham_alarm, prev):
    den = prev*plant_alarm + (1.-prev)*sham_alarm
    return float(prev*sensitivity / den) if den else None


def wilson_up(k,n):
    z=1.6448536269514722
    p=k/n
    return (p+.5*z*z/n+z*np.sqrt(p*(1-p)/n+.25*z*z/(n*n)))/(1+z*z/n)


def ci(arr, ib):
    return [float(x) for x in np.percentile(arr[ib].mean(axis=1),[2.5,97.5])]


def write(out):
    data=pd.concat([pd.read_csv(out/f'held-{r}.csv.gz') for r in (0,1)],ignore_index=True)
    assert len(data)==2*900*7*4*3
    rows=[]; diffs=[]; primary={}
    for (r,method,path),cell in data.groupby(['regime','method','path'],sort=True):
        sham=cell[cell.duration==0].sort_values('scene')
        plants=cell[cell.duration!=0]
        for cutoff,key in [('own','outcome'),('MS','common_outcome')]:
            fp=(sham[key]=='false').to_numpy()
            for d in (15,30,60):
                for sign in (-1,0,1):
                    sub=plants[(plants.duration==d)&(True if sign==0 else plants.direction==sign)]
                    counts={k:int((sub[key]==k).sum()) for k in ('hit','early','wrong','late','miss','abstain')}
                    assert sum(counts.values())==len(sub)
                    valid=(sub.in_event>0)
                    h=counts['hit']/len(sub)
                    emitted=1.-(counts['abstain']+counts['miss'])/len(sub)
                    et='emitted_t' if cutoff=='own' else 'common_t'
                    a=(sub[et]>=0).to_numpy()
                    q=fp[sub.scene.to_numpy()]
                    latency=(sub[et]-sub.s)[sub[key]=='hit']
                    ret={'regime':r,'method':method,'path':path,'cutoff':cutoff,
                         'D':d,'sign':sign,'shams':len(sham),'false':int(fp.sum()),
                         'null_no_valid':int((sham.valid==0).sum()),'plants':len(sub),
                         **counts, 'on_time_unconditional':h,
                         'covered_plants':int(valid.sum()),'hits_per_covered':h*len(sub)/valid.sum() if valid.any() else None,
                         'valid_ticks':int(sub.valid.sum()),'scheduled_ticks':int(sub.nticks.sum()),
                         'PPV_50':ppv(h,emitted,fp.mean(),.5),'PPV_10':ppv(h,emitted,fp.mean(),.1),
                         'latency_median_s':float(latency.median()) if len(latency) else None,
                         'latency_p90_s':float(latency.quantile(.9)) if len(latency) else None,
                         'median_observed_abs_peak':float(sub.maxabs_deg.median()),
                         'median_signed_paired_peak_during_event':float(sub.peak_paired_deg.median()),
                         'peak_pairs_available':int(sub.peak_paired_deg.notna().sum()),
                         'both_alert':int(np.sum(q&a)), 'plant_only':int(np.sum(~q&a)),
                         'sham_only':int(np.sum(q&~a)), 'neither':int(np.sum(~q&~a))}
                    rows.append(ret)
    cols=list(rows[0]); pd.DataFrame(rows,columns=cols).to_csv(out/'metrics.csv',index=False,float_format='%.9g')
    for r in (0,1):
        ib=rng(2,r,0,9).integers(0,900,(2000,900))
        c=data[(data.regime==r)&(data.path=='MS')]
        for d in (15,30,60):
            def vectors(m):
                null=c[(c.method==m)&(c.duration==0)].sort_values('scene')
                plant=c[(c.method==m)&(c.duration==d)].sort_values(['scene','direction'])
                assert (null.scene.to_numpy()==np.arange(900)).all()
                assert (plant.scene.to_numpy()==np.repeat(np.arange(900),2)).all()
                return ((plant.outcome=='hit').to_numpy().reshape(900,2).mean(axis=1),
                        (null.outcome=='false').to_numpy().astype(float),
                        (plant.in_event>0).to_numpy().reshape(900,2).mean(axis=1))
            for m1,m2 in [('A','B'),('B','C')]:
                h1,f1,k1=vectors(m1);h2,f2,k2=vectors(m2)
                hdiff=h1-h2; fdiff=f1-f2; hlo,hhi=ci(hdiff,ib); flo,fhi=ci(fdiff,ib)
                diff={'regime':r,'D':d,'contrast':m1+'-'+m2,
                      'sensitivity_diff':hdiff.mean(),'sens_lo':hlo,'sens_hi':hhi,
                      'sham_diff':fdiff.mean(),'sham_lo':flo,'sham_hi':fhi}
                diffs.append(diff)
                if (r,d,m1)==(0,30,'A'):
                    gates={'gain':bool(hdiff.mean()>=.15 and hlo>0),'absolute_sensitivity':bool(h1.mean()>=.70),
                           'sham_upper':bool(max(wilson_up(f.sum(),900) for f in [f1,f2])<=.075),
                           'sham_diff':bool(abs(fdiff.mean())<=.025),'event_coverage':bool(min(k1.mean(),k2.mean())>=.95)}
                    primary={'gates':gates,'supported':all(gates.values()), 'diff':diff,
                             'on_time':[float(h1.mean()),float(h2.mean())],
                             'sham_false':[int(f1.sum()),int(f2.sum())],
                             'sham_wilson_upper':[float(wilson_up(f.sum(),900)) for f in [f1,f2]],
                             'event_coverage':[float(k1.mean()),float(k2.mean())],
                             'halves':[{'sensitivity_A':float(h1[sl].mean()),'sensitivity_B':float(h2[sl].mean()),
                                        'sham_A':float(f1[sl].mean()),'sham_B':float(f2[sl].mean())}
                                       for sl in [slice(None,450),slice(450,None)]]}
    pd.DataFrame(diffs).to_csv(out/'paired.csv',index=False,float_format='%.9g')
    (out/'decision.json').write_text(json.dumps(primary,indent=2,allow_nan=False)+'\n')
    print(json.dumps(primary, indent=2),flush=True)


if __name__=='__main__':
    import sys
    write(Path(sys.argv[1]))
