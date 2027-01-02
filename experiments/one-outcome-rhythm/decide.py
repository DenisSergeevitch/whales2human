"""Blinded decisions first, then open the simulator key to score operating characteristics."""
from pathlib import Path
import numpy as np
from scipy.stats import beta, binom
import csv, json
D=Path(__file__).resolve().parent


def passive(held_gain):
    return dict(predictive=bool(held_gain>.005),
                finding='prediction_only' if held_gain>.005 else 'insufficient',
                rival='common_cause_compatible',cause='unresolved')


def decisions(columns):
    # No world ID, hidden state, received sign or outcome from a different arm.
    estimates=columns[...,::2]
    errors=columns[...,1::2]
    assert estimates.shape[-1]==2 and np.isfinite(columns).all() and (errors>=0).all()
    reject=(np.abs(estimates)>3*errors)&(errors>0)
    signs=(reject*np.sign(estimates)).astype(int)
    excluded=((np.abs(estimates)+3*errors<.12)&(errors>0)).all(axis=-1)
    result=np.where(reject.any(axis=-1),'assigned_effect',
                    np.where(excluded,'excludes_0.12','insufficient'))
    return result,signs


def limit(k,n,lower,alpha):
    if lower:
        return float(beta.ppf(alpha,k,n-k+1)) if k else 0.
    return float(beta.ppf(1-alpha,k+1,n-k)) if k<n else 1.


def main():
    with (D/'observational.csv').open() as f:
        passive_rows=[passive(float(r['held_gain'])) for r in csv.DictReader(f)]
    assert passive_rows[1]==passive_rows[3] and passive_rows[1]['cause']=='unresolved'
    data=np.load(D/'moments.npy')
    assert data.shape==(20,2000,12)
    out,signs=decisions(data[:,:,:4])
    assert np.array_equal(decisions(data[::-1,::-1,:4])[1],signs[::-1,::-1])
    rows=[]
    for j in range(len(data)):
        w,s=j%10+1,j//10
        counts=[int(np.sum(out[j]==k)) for k in ('assigned_effect','excludes_0.12','insufficient')]
        assert sum(counts)==2000
        row=[w,s,*counts]
        for c,active in enumerate([w in (1,3),w in (2,10)]):
            pos=int((signs[j,:,c]>0).sum())
            neg=int((signs[j,:,c]<0).sum())
            k=pos if active else pos+neg
            edge=limit(k,2000,active,.05/40)
            passed=(edge>=.80 if active else edge<=.05)
            # independent binomial tail at required threshold
            prob=binom.sf(k-1,2000,.80) if active else binom.cdf(k,2000,.05)
            assert bool(passed)==bool(prob<=.05/40)
            row.extend([pos,neg,edge,int(passed)])
        union=w not in (1,2,3,10)
        ub=limit(counts[0],2000,False,.05/12) if union else None
        row.extend([ub,int(ub<=.05) if union else None])
        rows.append(row)
    with (D/'decisions.csv').open('w',newline='') as f:
        out_csv=csv.writer(f,lineterminator='\n')
        out_csv.writerow('world stress detects excludes inconclusive P_plus P_minus P_bound P_pass Q_plus Q_minus Q_bound Q_pass false_union_upper union_pass'.split())
        out_csv.writerows(rows)
    truth={'passive':passive_rows,'gates':[]}
    for st in (0,1):
        block=rows[10*st:10*(st+1)]
        power=[r[5] if r[0] in (1,3) else r[9] for r in block if r[0] in (1,2,3,10)]
        nulls=[r for r in block if r[-1]!=None]
        verdict=all(r[8] and r[12] and r[-1]!=0 for r in block)
        truth['gates'].append(dict(stress=st,passed=verdict,
            min_correct=min(power),max_null=max(r[2] for r in nulls),
            largest_union_bound=max(r[-2] for r in nulls)))
    (D/'verdict.json').write_text(json.dumps(truth,indent=2)+'\n')
    print(truth['gates'])

if __name__=='__main__':main()
