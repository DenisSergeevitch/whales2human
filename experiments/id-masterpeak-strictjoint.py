"""Added review burden of a second gap pass before the fixed timing screen."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

source = Path(sys.argv[2] if len(sys.argv)>2 else
              Path(__file__).with_name('id-centre-strictagree.py')).read_bytes()
if sha256(source).hexdigest() != '4db0549fe2c6046b6d36512122398828ec721da251b170c6453508216248f9cb':
    raise ValueError('Use the published T-3306 parent named in the plan')
parent = {}
exec(compile(source.split(b'\nexpected = ')[0],'id-centre-strictagree.py','exec'),parent)


def screen(t,v):
    a = t[sorted(v)]
    return (4<=len(v)<=7 and a[-1]-a[0]<=192000 and
            all(5760<=x<=43200 for x in np.diff(a)))


def score(t,calls,truth,rows):
    before = {frozenset(ix) for ix in calls if len(ix)>=2}
    after = {frozenset(piece) for ix in calls
             for piece in np.split(ix,np.flatnonzero(np.diff(t[ix])>52800)+1)
             if len(piece)>=2}
    old = {v for v in before if screen(t,v)}
    joint = {v for v in after if screen(t,v)}
    # Independent single pass using elapsed samples since the previous peak.
    check = set()
    for ix in calls:
        run = []
        for j in [*ix,None]:
            if run and (j is None or t[j]-t[run[-1]]>52800):
                stamps = [int(t[k]) for k in run]
                if (len(run) in (4,5,6,7) and stamps[-1]-stamps[0]<=2*96000
                    and all(60*96<=b-a<=450*96 for a,b in zip(stamps,stamps[1:]))):
                    check.add(frozenset(run))
                run = []
            if j is not None:
                run.append(j)
    assert check==joint and old<=joint
    new = joint-old
    assert new<=after-before
    c = Counter(files=1,rows=rows,lost=len(old-joint))
    for label,sets in [('before',before),('after',after),('old',old),
                       ('fragments',after-before),('new',new),('joint',joint)]:
        c[label] = len(sets)
        c[label+'_hits'] = len(sets & truth.keys())
        c[label+'_rows'] = sum(truth[v] for v in sets)
    c['new_unmatched'] = c['new']-c['new_hits']
    return c


def process(files,may):
    data,fs = parent['sf'].read(files['.flac' if may else '.WAV'],always_2d=True)
    assert fs==(60000 if may else 96000)
    x = np.ascontiguousarray(data[:,0])
    y = parent['sosfiltfilt'](parent['sos'],parent['resample_poly'](x,8,5) if may else x)
    t = parent['detect'](y,24,960)
    groups,_ = parent['proposals'](y,t,x if may else None)
    marks,rows = parent['references'](files['.xls'],may)
    match = parent['align'](t,marks)
    truth = Counter(frozenset(match[j] for j in v) for v in rows if v<=match.keys())
    return {mode:score(t,calls,truth,len(rows))
            for (mode,method),calls in groups.items() if method=='level'}


def panels(dataset,labels):
    yield 'all',labels
    for g in labels:
        yield 'only_'+g,[g]
        yield 'omit_'+g,[l for l in labels if l!=g]
    if dataset=='Remote':
        yield 'omit_groups_March13',[g for g in labels if
                                    set(g.split('+')).isdisjoint({'205','221','225'})]


known = {('Remote','inclusive'):(226,106,119,1232,154,179),
         ('S04','inclusive'):(167,88,88,1492,170,170),
         ('S04','veto'):(121,52,52,1147,90,90)}
out = []
for dataset in ('Remote','S04'):
    by = defaultdict(lambda:defaultdict(Counter))
    for label,files in parent['inventory'](dataset):
        for mode,stats in process(files,dataset=='S04').items():
            by[mode][label].update(stats)
    for mode,cells in by.items():
        for panel,labels in panels(dataset,sorted(cells)):
            c = Counter()
            for g in labels:
                c.update(cells[g])
            if panel=='all':
                assert tuple(c[k] for k in ('old','old_hits','old_rows','after',
                                            'after_hits','after_rows'))==known[dataset,mode]
            r = dict(dataset=dataset,mode=mode,panel=panel,**c)
            for k in ('old','new','joint'):
                r[k+'_precision'] = c[k+'_hits']/c[k] if c[k] else ''
                r[k+'_recall'] = c[k+'_rows']/c['rows']
            for k,d in [('old','before'),('new','fragments'),('joint','after')]:
                r[k+'_coverage'] = c[k]/c[d] if c[d] else ''
            out.append(r)
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    w.writeheader()
    w.writerows(out)
