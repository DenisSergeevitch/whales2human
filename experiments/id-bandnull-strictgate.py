"""A fixed post-proposal timing screen. Only aggregate outputs."""
from collections import Counter,defaultdict
import csv
from hashlib import sha256
from pathlib import Path
from statistics import mean
import subprocess
import sys
import numpy as np

def load(suffix,digest):
    name = 'id-centre-strictagree.'+suffix
    if len(sys.argv)>2:
        content = Path(sys.argv[2]).with_name(name).read_bytes()
    else:
        content = subprocess.check_output(['git','show',
                 'df756b02454c8374e69d5b9a6292fbcef3889285:experiments/'+name])
    if sha256(content).hexdigest()!=digest:
        raise ValueError(name)
    return content

source = load('py','4db0549fe2c6046b6d36512122398828ec721da251b170c6453508216248f9cb')
published = load('csv','c68c1e9e5cb5f04678b0863b9e1396f2c28a853a5cf15802cc11e06cd4361320')
# Load the verified parent functions without its output loop.
parent = {}
exec(compile(source.split(b'\nexpected = ')[0],'id-centre-strictagree.py','exec'),parent)
reference = {(r['dataset'],r['mode'],r['panel']):tuple(int(r[k]) for k in ('rms','rms_hits','rms_rows'))
             for r in csv.DictReader(published.decode().splitlines()) if r['part']=='all'}
arms = ['none','count','spacing','count_spacing','duration','count_duration','spacing_duration','all']


def screen(t,ix):
    v = t[ix]
    assert np.all(np.diff(v)>960)
    gaps = np.diff(v)
    return (int(4<=len(v)<=7) + 2*int(gaps.min()>=5760 and gaps.max()<=43200)
            +4*int(v[-1]-v[0]<=192000))


def prepare(files,may):
    data,fs = parent['sf'].read(files['.flac' if may else '.WAV'],always_2d=True)
    assert fs==(60000 if may else 96000)
    x = np.ascontiguousarray(data[:,0])
    y = parent['sosfiltfilt'](parent['sos'],parent['resample_poly'](x,8,5) if may else x)
    t = parent['detect'](y,24,960)
    groups,_ = parent['proposals'](y,t,x if may else None)
    proposals = {mode:{frozenset(ix):screen(t,ix) for ix in sets if len(ix)>=2}
                 for (mode,method),sets in groups.items() if method=='level'}
    # Cross-check the primary decision directly from the published millisecond limits.
    for candidates in proposals.values():
        for key,bits in candidates.items():
            ordered = [int(t[j]) for j in sorted(key)]
            valid = (len(ordered) in (4,5,6,7) and ordered[-1]-ordered[0]<=2*96000 and
                     all(60*96<=b-a<=450*96 for a,b in zip(ordered,ordered[1:])))
            assert valid==(bits==7)
    marks,rows = parent['references'](files['.xls'],may)
    match = parent['align'](t,marks)
    truth = Counter(frozenset(match[j] for j in v) for v in rows if v<=match.keys())
    return proposals,truth,len(rows)


def ratio(num,den):
    return num/den if den else ''


def panels(dataset,labels):
    yield 'all',labels
    for g in labels:
        yield 'only_'+g,[g]
        yield 'omit_'+g,[l for l in labels if l!=g]
    if dataset=='Remote':
        for name,ids in [('March13','205 221 225'),('shared','116 184'),
                         ('shared_inferred','116 184 205 221 225'),
                         ('shared_possible','116 184 205 221 225 086 104')]:
            yield 'omit_groups_'+name,[g for g in labels if set(g.split('+')).isdisjoint(ids.split())]


output = []
for dataset in ('Remote','S04'):
    by = defaultdict(list)
    for label,files in parent['inventory'](dataset):
        by[label].append(prepare(files,dataset=='S04'))
    for mode in (['inclusive','veto'] if dataset=='S04' else ['inclusive']):
        for label,items in by.items():
            n,h,r = 0,0,0
            for proposals,truth,_ in items:
                n+=len(proposals[mode])
                h+=len(proposals[mode].keys() & truth.keys())
                r+=sum(truth[p] for p in proposals[mode])
            assert (n,h,r)==reference[dataset,mode,label]
        print('Reproduced',dataset,mode,flush=True)
        for mask,gate in enumerate(arms):
            stats = {}
            for label,items in by.items():
                c = Counter()
                for proposals,truth,total in items:
                    issued = proposals[mode]
                    kept = {p for p,v in issued.items() if v&mask==mask}
                    c.update(rows=total,original=len(issued),original_hits=len(issued.keys()&truth.keys()),
                             original_rows=sum(truth[p] for p in issued),kept=len(kept),
                             hits=len(kept&truth.keys()),matched_rows=sum(truth[p] for p in kept))
                c['random_hits'] = c['kept']*c['original_hits']/c['original'] if c['original'] else 0
                stats[label] = c
            for panel,labels in panels(dataset,sorted(by)):
                cells = [stats[l] for l in labels]
                c = Counter()
                for s in cells:
                    c.update(s)
                row = dict(dataset=dataset,mode=mode,gate=gate,panel=panel,groups=len(cells),**c,
                           dropped=c['original']-c['kept'],lost_hits=c['original_hits']-c['hits'],
                           lost_rows=c['original_rows']-c['matched_rows'],wrong=c['kept']-c['hits'])
                for metric,num,den in [('precision','hits','kept'),('coverage','kept','original'),
                                       ('hit_retention','hits','original_hits'),('recall','matched_rows','rows')]:
                    scores = [s[num]/s[den] for s in cells if s[den]]
                    row[metric] = ratio(c[num],c[den])
                    row['mean_'+metric] = mean(scores) if scores else ''
                    row[metric+'_groups'] = len(scores)
                output.append(row)

with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=output[0],lineterminator='\n')
    w.writeheader()
    w.writerows(output)
