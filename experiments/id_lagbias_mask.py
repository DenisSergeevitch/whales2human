"""Apply frozen cutoffs to represented queries without their true timing seed."""
import csv
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from id_lagbias import HERE, METHODS, verify, key, replay, write

path = HERE/'id-lagbias-cuts.json'
verify(path,'00331d394e2c666eb69980461dc755be991093af91a068a14b2f255e685d07a6')
cuts = json.loads(path.read_text())
with (HERE/'id-lagbias-natural.csv').open() as f:
    natural = list(csv.DictReader(f))
for r in natural:
    for m in ['sample','index','called','hit','conflict']:
        r[m] = int(r[m] or 0)
    if r['called']:
        for m in METHODS:
            r[m] = float(r[m])
masked = list(replay(Path(sys.argv[1]),True))
if (len(masked),sum(r['called'] for r in masked),sum(r.get('conflict',0) for r in masked))!=(286,33,7):
    raise ValueError('mask replay')
write('masked',masked)


def passed(r, m, available=False):
    col = m+'_avail' if available else m
    if col not in r:
        return False
    return key(r,col)>=tuple(cuts[r['file']][m])


def report(label, rows):
    for scope in ('all','clear'):
        calls = [r for r in rows if r['called'] and (scope=='all' or not r['conflict'])]
        nat = [r for r in calls if r['kind']!='mask']
        masks = [r for r in calls if r['kind']=='mask']
        for m in ['original']+METHODS:
            kept = [r for r in nat if m=='original' or passed(r,m)]
            false = [r for r in masks if m=='original' or passed(r,m)]
            hits = sum(r['hit'] for r in kept)
            out = sum(r['kind']=='outside' for r in kept)
            stats = []
            if m in ('margin','minus_m','plus_m'):
                missing = sum(m+'_avail' not in r for r in masks)
                lower = sum(passed(r,m,True) for r in masks)
                stats = [missing,lower,lower+missing]
            print(label,scope,m,len(kept),hits,out,len(kept)-hits-out,len(false),
                  sum(r['original_hit_count']==1 for r in false),*stats)


allrows = natural+masked
print('sample conflict_filter method kept hits outsiders wrong_known mask_false already_called [no_margin lower upper]')
report('all',allrows)
for day in sorted({r['day'] for r in allrows}):
    report(day,[r for r in allrows if r['day']==day])
    report('-'+day,[r for r in allrows if r['day']!=day])
for file in sorted(cuts):
    report(file,[r for r in allrows if r['file']==file])
