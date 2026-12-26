"""Remote transfer of the frozen S04 crop grid and peak rejection order."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np


source = Path(sys.argv[3]).read_bytes()
if sha256(source).hexdigest()!='bdaf89a73a040b914f8aee003b17d16261a7828e372a7a93d23de2b70b9f3ad5':
    raise ValueError('Expected the original #3306 cropgrid script')
grid = {}
exec(compile(source.split(b'\ndef process(files):')[0],sys.argv[3],'exec'),grid)
m = grid['m']
conflicts = grid['conflicts']


def process(files):
    x,fs = m['sf'].read(files['.WAV'],always_2d=True)
    assert fs==96000
    y = m['sosfiltfilt'](m['sos'],np.ascontiguousarray(x[:,0]))
    t = m['detect'](y,24,960)
    arms = {}
    for method in ('full','grid'):
        raw = grid['group'](y,t,method=='grid')
        gated = {v for v in raw if grid['screen'](t,v)}
        clean = raw-conflicts(raw)[0]
        arms[method,'rms','keep'] = raw
        arms[method,'rms','reject'] = clean
        arms[method,'screen','keep'] = gated
        arms[method,'screen','reject'] = gated-conflicts(gated)[0]
        arms[method,'screen','reject_before_screen'] = clean & gated
        # Independently check the primary policy by frequency and elapsed time.
        freq = Counter(j for v in raw for j in v)
        check = set()
        for v in raw:
            times = [int(t[j]) for j in sorted(v)]
            if (all(freq[j]==1 for j in v) and len(v) in (4,5,6,7)
                and times[-1]-times[0]<=2*fs and
                all(60*96<=b-a<=450*96 for a,b in zip(times,times[1:]))):
                check.add(v)
        assert check==clean & gated

    marks,rows = m['references'](files['.xls'],False)
    match = m['align'](t,marks)
    truth = Counter(frozenset(match[j] for j in v) for v in rows if v<=match.keys())
    result = {}
    for key,calls in arms.items():
        method,stage,policy = key
        hits = calls & truth.keys()
        base = arms['full',stage,'keep'] & truth.keys()
        rejected,shared,pairs = conflicts(calls)
        assert not rejected or (policy=='keep' and method=='grid')
        removed = arms[method,stage,'keep']-calls
        def credit(sets):
            return sum(truth[v] for v in sets)
        result[key] = Counter(files=1,rows=len(rows),unique=len(set(rows)),peaks=len(t),
                              complete=sum(truth.values()),proposals=len(calls),
                              hits=len(hits),exact=credit(hits),gain=credit(hits-base),
                              lost=credit(base-hits),gain_hits=len(hits-base),
                              lost_hits=len(base-hits),shared_peaks=shared,
                              conflicting=len(rejected),conflict_pairs=pairs,
                              conflicting_hits=len(rejected & truth.keys()),
                              removed=len(removed),removed_hits=len(removed & truth.keys()))
    return result


by = defaultdict(lambda:defaultdict(Counter))
for label,files in m['inventory']('Remote'):
    for key,stats in process(files).items():
        by[label][key].update(stats)
labels = sorted(by)
assert len(labels)==9
panels = {'all':labels}
for label in labels:
    panels['only_'+label] = [label]
    panels['omit_'+label] = [v for v in labels if v!=label]
panels['omit_groups_March13'] = [v for v in labels if
                                 set(v.split('+')).isdisjoint({'205','221','225'})]
out = []
for panel,subset in panels.items():
    totals = defaultdict(Counter)
    for label in subset:
        for key,c in by[label].items():
            totals[key].update(c)
    for (method,stage,policy),c in totals.items():
        base = totals['full',stage,'keep']
        assert c['exact']==base['exact']+c['gain']-c['lost']
        assert c['hits']==base['hits']+c['gain_hits']-c['lost_hits']
        if panel=='all':
            assert (c['files'],c['rows'],c['unique'])==(18,925,847)
            assert (base['proposals'],base['hits'],base['exact'])==(
                (866,118,132) if stage=='rms' else (226,106,119))
        out.append(dict(panel=panel,method=method,stage=stage,policy=policy,**c,
                        precision=c['hits']/c['proposals'] if c['proposals'] else '',
                        recall=c['exact']/c['rows'],unique_recall=c['hits']/c['unique']))
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    w.writeheader()
    w.writerows(out)
