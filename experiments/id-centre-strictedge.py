"""Stereo boundary sensitivity. Reuse verified inventory without running output writers."""
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np
import soundfile as sf


def inventory():
    root,stereo,driver = sys.argv[1:]
    raw = Path(stereo).read_bytes()
    if sha256(raw).hexdigest()!='a0f00305e5e2d7f9e5cd8505b677b4923c68d1433ec166efb2042345e13bea1e':
        raise ValueError('Expected strictstereo at ce60a7cb2')
    prefix = raw.split(b'\nfor c in valid:')[0]
    prefix = prefix.replace(b"save('-support',support)",b"assert len(inventory)==218")
    env = {}
    original = sys.argv
    try:
        sys.argv = [stereo,root,driver]
        exec(compile(prefix,stereo,'exec'),env)
    finally:
        sys.argv = original
    assert len(env['valid'])==215
    return env


s = inventory()
m = s['m']


def evaluate(c,y,trim):
    raw = m['detect'](y,24,960)
    def edge(t):
        return (t<=960)|(len(y)-1-t<=960)
    t = raw[~edge(raw)] if trim else raw
    groups,stats = m['proposals'](y,t,None)
    matched = m['align'](t,c['target'])
    cuts = stats['inclusive','level']['accepted']
    count = Counter(n=1,edge_before=int(edge(raw).sum()),edge_after=int(edge(t).sum()),
                    both_edges=int(any(t<=960) and any(t>=len(y)-961)),
                    peaks=len(t),matched=len(matched),complete=int(len(matched)==len(c['target'])),
                    groups=len(groups['inclusive','gap']),eligible=0,incomplete=0,cuts=cuts)
    for ix in groups['inclusive','gap']:
        if len(ix)<8:
            continue
        count['eligible']+=1
        loc = []
        for p in t[ix]:
            start = max(0,p-144)
            loc.append(start+np.argmax(abs(y[start:p+145])))
        count['incomplete']+=int(min(loc)<48 or max(loc)+144>len(y))
    calls = groups['inclusive','level']
    assert len(calls)==count['groups']+cuts
    assert cuts<=count['eligible']-count['incomplete']
    for label in ('all','gate'):
        sets = [t[ix] for ix in calls if len(ix)>=2 and
                (label=='all' or s['screen'](t[ix]))]
        count[label+'_proposals'] = len(sets)
        count[label+'_issued'] = int(bool(sets))
        for key in ('target','decoy'):
            hits = sum(s['exact'](v,c[key]) for v in sets)
            assert hits<=1
            count[label+'_'+key] = hits
            count[label+'_solo_'+key] = hits*int(len(sets)==1)
    return count


results = defaultdict(Counter)
for c in s['valid']:
    x,_ = sf.read(s['files'][c['k']])
    for ch in range(2):
        for method in ('original','trim','line'):
            pad = {'padtype':'line'} if method=='line' else {}
            y = m['sosfiltfilt'](m['sos'],m['resample_poly'](x[:,ch],4,5,**pad))
            counts = evaluate(c,y,method=='trim')
            for unit in (['all','first'] if c['first'] else ['all']):
                for comp in (['all','separated'] if c['separated'] else ['all']):
                    results[unit,comp,ch+1,method].update(counts)
rows = []
for (unit,comparison,channel,method),counts in results.items():
    rows.append(dict(unit=unit,comparison=comparison,channel=channel,method=method,**counts))
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
