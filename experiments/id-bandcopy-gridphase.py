"""Fixed-phase stress test on the published S04 peak inventory."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from itertools import product
import sys
import csv
import numpy as np

raw = Path(sys.argv[3]).read_bytes()
assert sha256(raw).hexdigest()=='bdaf89a73a040b914f8aee003b17d16261a7828e372a7a93d23de2b70b9f3ad5'
g = {}
exec(compile(raw.split(b'\ndef process(')[0],sys.argv[3],'exec'),g)
m = g['m']
fs = g['FS']
origins = (0,250,500,750)
stats = defaultdict(Counter)
patterns = defaultdict(Counter)


def shifted(y,t,ms):
    start = ms*96-(fs if ms else 0)
    assert start<=0<start+fs
    out = []
    cells = range(start,len(y),fs)
    assert cells[-1]<len(y)<=cells[-1]+fs
    for c in cells:
        lo,hi = t.searchsorted([c-fs,c+2*fs])
        if hi-lo<2:
            continue
        parts = m['proposals'](y,t[lo:hi],None)[0]['inclusive','level']
        for ix in parts:
            ids = ix+lo
            if len(ids)>=2 and 2*c<=int(t[ids[0]])+int(t[ids[-1]])<2*(c+fs):
                out.append(frozenset(ids))
    assert len(set(out))==len(out)
    return set(out)


for date,files in m['inventory']('S04'):
    x,rate = m['sf'].read(files['.flac'])
    assert rate==60000 and x.ndim==1 and m['sf'].info(files['.flac']).subtype=='PCM_16'
    y = m['sosfiltfilt'](m['sos'],m['resample_poly'](x,8,5))
    t = m['detect'](y,24,960)
    arms = {'file':g['group'](y,t,False)}
    for ms in origins:
        arms[ms] = shifted(y,t,ms)
    assert arms[0]==g['group'](y,t,True)
    clean,screened = {},{}
    for mode,calls in arms.items():
        bad = g['conflicts'](calls)[0]
        counts = Counter(j for v in calls for j in v)
        assert bad=={v for v in calls if any(counts[j]>1 for j in v)}
        screened[mode] = {v for v in calls if g['screen'](t,v)}
        clean[mode] = screened[mode]-bad
        assert not g['conflicts'](clean[mode])[0]
    assert clean['file']==screened['file']
    marks,rows = m['references'](files['.xls'],True)
    match = m['align'](t,marks)
    truth = {i:frozenset(match[j] for j in v) for i,v in enumerate(rows) if v<=match.keys()}
    ids = {mode:{i for i,v in truth.items() if v in calls} for mode,calls in clean.items()}
    for op,combine in [('intersection',set.intersection),('union',set.union)]:
        clean[op] = combine(*(clean[ms] for ms in origins))
        ids[op] = combine(*(ids[ms] for ms in origins))
    base = ids['file']
    for mode,calls in clean.items():
        exact = ids[mode]
        assert len(calls.intersection(truth.values()))==len(exact)
        row = Counter(files=1,rows=len(rows),covered=len(truth),proposals=len(calls),
                      exact=len(exact),common=len(base&exact),gain=len(exact-base),lost=len(base-exact))
        if mode in screened:
            removed = screened[mode]-calls
            row.update(raw_screened=len(screened[mode]),removed=len(removed),
                       removed_hits=len(removed.intersection(truth.values())))
        for panel in (date,'all'):
            stats[panel,mode].update(row)
    for i in range(len(rows)):
        pattern = ''.join(str(int(i in ids[ms])) for ms in origins)
        for panel in (date,'all'):
            patterns[panel,int(i in base)][pattern]+=1

for date,expected in [('May20',(586,120,58,126,66,8)),('May23',(172,47,30,48,33,3))]:
    a,b = stats[date,'file'],stats[date,0]
    assert (a['rows'],a['proposals'],a['exact'],b['proposals'],b['exact'],b['gain'])==expected
records = []
overlap = []
for panel in ('May20','May23','all'):
    baseline = stats[panel,'file']
    for flag in (0,1):
        p = patterns[panel,flag]
        assert sum(p.values())==(baseline['exact'] if flag else baseline['rows']-baseline['exact'])
        for bits in product('01',repeat=4):
            k = ''.join(bits)
            overlap.append(dict(date=panel,file_hit=flag,pattern='p'+k,rows=p[k]))
    for mode in ('file',*origins,'intersection','union'):
        v = stats[panel,mode]
        assert v['common']+v['lost']==baseline['exact']
        assert v['common']+v['gain']==v['exact']
        if mode in origins:
            assert v['exact']==sum(n for flag in (0,1) for bits,n in patterns[panel,flag].items()
                                   if bits[origins.index(mode)]=='1')
        if panel=='all':
            assert v==stats['May20',mode]+stats['May23',mode]
        records.append(dict(date=panel,origin_ms=mode,**v,
                            fraction=round(v['exact']/v['proposals'],6) if v['proposals'] else '',
                            recall=round(v['exact']/v['rows'],6)))
for suffix,data in [('',records),('-patterns',overlap)]:
    with Path(__file__).with_name('id-bandcopy-gridphase'+suffix+'.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=data[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)
