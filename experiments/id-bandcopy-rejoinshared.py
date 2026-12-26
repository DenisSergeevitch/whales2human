"""Equal budgets and paired, shared decisions on the #3398 timing replay."""
from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256
import csv
import runpy
import sys

here = Path(__file__).resolve().parent
directory = Path(sys.argv[1]) if len(sys.argv)>1 else here
helper = Path(sys.argv[2]) if len(sys.argv)>2 else here/'id-centre-rejoinnoise.py'
assert sha256(helper.read_bytes()).hexdigest()=='548e84480a1e5d6905bd827fc970cb47beddac94d64e1eb4abeac40529a7d427'
noise = runpy.run_path(str(helper))
turn,g,mid = noise['load'](directory)
cuts = noise['cutoffs'](turn,g,mid)
methods = ('late','mid')
data = defaultdict(lambda: {k:{} for k in methods})
for run,index,pre,post in noise['scenes'](g,noisy=True):
    assert run in (4,5,6)
    costs = mid['costs'](turn,pre,post)
    for name in methods:
        for missing,ids,matrix in turn['variants'](costs[name]):
            condition = 'intact' if missing is None else 'turnover'
            selected = turn['choose'](matrix,cuts[name])['both']
            roster = tuple(sorted(tuple(post[j].ravel()) for j in ids))
            bank = data[run,condition][name]
            for i,j in enumerate(selected):
                if j>=0:
                    key = (index,missing,i)
                    rank = (float(matrix[i,j]/cuts[name]),tuple(pre[i].ravel()),roster)
                    assert key not in bank
                    bank[key] = rank,int(ids[j])


def choose(bank,mode,omit):
    selected = {}
    split = {}
    for m in methods:
        v = bank[m]
        selected[m] = sorted((q for q in v if q[0]!=omit),key=lambda q:v[q][0])
        assert len({v[q][0] for q in selected[m]})==len(selected[m])
    k = min(map(len,selected.values()))
    for m in methods:
        v = bank[m]
        r = selected[m]
        split[m] = int(mode=='equal' and 0<k<len(r) and v[r[k-1]][0][0]==v[r[k]][0][0])
        selected[m] = {q:v[q][1] for q in (r[:k] if mode=='equal' else r)}
    return selected,split


def summarize(bank,mode,omit=None):
    picks,ties = choose(bank,mode,omit)
    shared = set(picks['late'])&set(picks['mid'])
    a,b = (picks[k] for k in methods)
    counts = Counter(shared=len(shared),same=sum(a[q]==b[q] for q in shared),
                     shared_wrong=sum(q[2]!=a[q] and q[2]!=b[q] for q in shared),
                     same_wrong=sum(q[2]!=a[q]==b[q] for q in shared),
                     late_wrong_only=sum(a[q]!=q[2]==b[q] for q in shared),
                     mid_wrong_only=sum(b[q]!=q[2]==a[q] for q in shared))
    counts['disagree'] = len(shared)-counts['same']
    assert counts['disagree']==counts['shared_wrong']-counts['same_wrong']+counts['late_wrong_only']+counts['mid_wrong_only']
    for name in methods:
        counts[name+'_split'] = ties[name]
    for scope in ('all','shared'):
        per = Counter()
        for name,sign in [('late',1),('mid',-1)]:
            keys = shared if scope=='shared' else picks[name].keys()
            stats = Counter(issued=len(keys),wrong=0,departed=0,entrant=0,departed_entrant=0)
            for q in keys:
                index,lost,i = q
                j = picks[name][q]
                per[index] += sign*(i!=j)
                stats['wrong'] += i!=j
                stats['departed'] += i==lost
                stats['entrant'] += j==5
                stats['departed_entrant'] += i==lost and j==5
            stats['correct'] = len(keys)-stats['wrong']
            for field,value in stats.items():
                counts[f'{scope}_{name}_{field}'] = value
        diff = counts[scope+'_late_wrong']-counts[scope+'_mid_wrong']
        assert diff==sum(per.values())
        counts[scope+'_saved'] = diff
        for direction in ('fewer','same','more'):
            counts[scope+'_scenes_'+direction] = sum(
                ('fewer' if per[i]>0 else 'more' if per[i]<0 else 'same')==direction
                for i in range(31) if i!=omit)
    assert counts['shared_saved']==counts['late_wrong_only']-counts['mid_wrong_only']
    if mode=='equal':
        assert counts['all_late_issued']==counts['all_mid_issued']
    return counts


out = []
for condition in ('intact','turnover'):
    for mode in ('raw','equal'):
        pooled = Counter()
        ranges = defaultdict(list)
        for run in (4,5,6):
            bank = data[run,condition]
            c = summarize(bank,mode)
            pooled.update(c)
            omitted = [summarize(bank,mode,i) for i in range(31)]
            row = dict(condition=condition,mode=mode,run=run,**c)
            for scope in ('all','shared'):
                metric = scope+'_saved'
                vals = [v[metric] for v in omitted]
                row[scope+'_omit_min'] = min(vals)
                row[scope+'_omit_max'] = max(vals)
                ranges[scope].extend(v-c[metric] for v in vals)
            out.append(row)
        row = dict(condition=condition,mode=mode,run='held',**pooled)
        for scope in ('all','shared'):
            row[scope+'_omit_min'] = pooled[scope+'_saved']+min(ranges[scope])
            row[scope+'_omit_max'] = pooled[scope+'_saved']+max(ranges[scope])
        out.append(row)
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    w.writeheader()
    w.writerows(out)
