"""S04 whole-file and grid grouping with a native-coordinate veto."""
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
FS = grid['FS']
modes = ('inclusive','veto')


def groups(x,y,t,local):
    calls = {mode:[] for mode in modes}
    audit = Counter(attempts=0,near_limit=0)
    # Independent veto check: flag original peak IDs using full-file coordinates.
    bad = set()
    for i,p in enumerate(t):
        left = max(0,p-144)
        refined = left+np.argmax(abs(y[left:p+145]))
        center = round(int(refined)*60000/FS)
        if center<30 or center+90>len(x) or np.any(abs(x[center-30:center+90])>=.999):
            bad.add(i)
    for k in (range(0,len(y),FS) if local else [None]):
        lo,hi = ((0,len(t)) if k is None else np.searchsorted(t,[k-FS,k+2*FS]))
        if hi-lo<2:
            continue
        # Absolute 96 kHz samples, whole filtered and native signals.
        sets,stats = m['proposals'](y,t[lo:hi],x)
        inc = sets['inclusive','level']
        veto = sets['veto','level']
        raw = sets['inclusive','gap']
        expected = set()
        j = 0
        for parent in raw:
            if len(inc[j])==len(parent):
                expected.add(frozenset(parent))
                j+=1
                continue
            audit['attempts']+=1
            if not bad.isdisjoint(parent+lo):
                expected.add(frozenset(parent))
                audit['near_limit']+=1
            else:
                expected.update(map(frozenset,inc[j:j+2]))
            j+=2
        assert j==len(inc) and expected==set(map(frozenset,veto))
        for mode in modes:
            for ix in sets[mode,'level']:
                if len(ix)<2:
                    continue
                ids = ix+lo
                twice = int(t[ids[0]])+int(t[ids[-1]])
                if k is None or 2*k<=twice<2*(k+FS):
                    calls[mode].append(frozenset(ids))
    for seq in calls.values():
        assert len(seq)==len(set(seq))
    return {mode:set(seq) for mode,seq in calls.items()},audit


def process(files):
    x,fs = m['sf'].read(files['.flac'])
    assert fs==60000 and x.ndim==1 and m['sf'].info(files['.flac']).subtype=='PCM_16'
    y = m['sosfiltfilt'](m['sos'],m['resample_poly'](x,8,5))
    t = m['detect'](y,24,960)
    arms = {}
    meta = {}
    for method in ('full','grid'):
        modesets,stats = groups(x,y,t,method=='grid')
        for mode,raw in modesets.items():
            conflicts,shared,_ = grid['conflicts'](raw)
            screened = {v for v in raw if grid['screen'](t,v)}
            arms[method,mode,'rms'] = raw
            arms[method,mode,'screen'] = screened
            arms[method,mode,'reject_then_screen'] = screened-conflicts
            meta[method,mode] = dict(**stats,raw=len(raw),conflicting=len(conflicts),
                                     shared_peaks=shared)
    marks,rows = m['references'](files['.xls'],True)
    match = m['align'](t,marks)
    truth = {i:frozenset(match[j] for j in v) for i,v in enumerate(rows)
             if v<=match.keys()}
    hits = {key:{i for i,v in truth.items() if v in calls} for key,calls in arms.items()}
    for key,calls in arms.items():
        method,mode,policy = key
        ids = hits[key]
        full = hits['full',mode,policy]
        inc = hits[method,'inclusive',policy]
        yield key,Counter(files=1,rows=len(rows),peaks=len(t),complete=len(truth),
                          **meta[method,mode],proposals=len(calls),
                          hits=len(calls.intersection(truth.values())),exact=len(ids),
                          gain_vs_full=len(ids-full),loss_vs_full=len(full-ids),
                          gain_vs_inclusive=len(ids-inc),loss_vs_inclusive=len(inc-ids))


totals = defaultdict(Counter)
for label,files in m['inventory']('S04'):
    for key,c in process(files):
        for day in ('all',label):
            totals[day,*key].update(c)
out = []
for (day,method,mode,policy),c in totals.items():
    assert c['exact']==totals[day,'full',mode,policy]['exact']+c['gain_vs_full']-c['loss_vs_full']
    assert c['exact']==totals[day,method,'inclusive',policy]['exact']+c['gain_vs_inclusive']-c['loss_vs_inclusive']
    out.append(dict(day=day,method=method,mode=mode,policy=policy,**c,
                    precision=c['hits']/c['proposals'],coverage=c['proposals']/c['raw'],
                    recall=c['exact']/c['rows']))
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    w.writeheader()
    w.writerows(out)
