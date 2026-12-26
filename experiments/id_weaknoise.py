"""Rank existing #2327 calls by unaligned peak amplitude and local contrast."""
import csv
from pathlib import Path
import sys
import numpy as np

here = Path(__file__).resolve().parent
src = Path(sys.argv[2]) if len(sys.argv)>2 else here
sys.path.insert(0,str(src.resolve()))
from id_weakmask import waves, read, blocks, fs, band, corr, key, counts

models = 'winner peakA peakB snrA snrB minimum'.split()


def replay(panel):
    files = read(panel)
    current = None
    data = 'weakrecover' if panel=='transfer' else 'weakmask'
    with (src/f'id-{data}-calls.csv').open() as f:
        ref = {key(v):v for v in csv.DictReader(f)}
    for b in blocks:
        if b['sample']!=panel:
            continue
        name = b['first']
        if name!=current:
            a,y = waves(panel,files[name])
            current = name
        lags = {v[0]:v[2]*16 for v in b['seeds']}
        for event in b['queries']:
            q = round(event[0]*fs)+b['block']*20*fs
            r = ref.pop((name,q))
            assert int(r['target'])==event[1]
            row = dict(panel=panel,day=r['day'],file=name,block=b['block'],sample=q,
                       target=event[1],call=r['call'],hit=int(r['hit']),outsider=int(r['outsider']))
            if r['call']:
                x = band(a,q)
                z = band(y,q+b['offset']*fs+lags[int(r['call'])])
                for role,w,cut in [('A',x,x[768:928]),('B',z,z[608:1088])]:
                    noise = np.sqrt(np.mean(np.r_[w[160:480],w[1120:1440]]**2))
                    peak = np.max(abs(cut))
                    row['peak'+role] = peak
                    row['noise'+role] = noise
                    row['snr'+role] = peak/noise if noise else 0
                row['minimum'] = min(row['snrA'],row['snrB'])
                u = x[768:928]
                row['winner'] = corr(u-u.mean(),z[608:1088])
                assert abs(row['winner']-float(r['winner']))<1e-8
                row['kept'] = int(r['keep_winner'])
            yield row
    assert not ref


print('panel unit model known outside initial_known_refused initial_out_refused calls retained hits outside_error represented_error common_with_winner lost_hits gained_hits')
rows = []
for panel in ('transfer','interior'):
    sub = list(replay(panel))
    names = sorted({r['file'] for r in sub})
    days = sorted({v.split('.')[1][:8] for v in read(panel)})
    for name in names:
        calls = [r for r in sub if r['file']==name and r['call']]
        for m in models:
            for i,r in enumerate(sorted(calls,key=lambda v:(-v[m],v['sample']))):
                r['keep_'+m] = int(i<len(calls)//2)
                assert r['keep_winner']==r['kept']
    print(panel,'zero_rms',sum(r['noise'+c]==0 for r in sub if r['call'] for c in 'AB'))
    for unit in ['all'] + days + ['-'+d for d in days] + names:
        part = [r for r in sub if unit in ('all',r['day'],r['file']) or
                (unit.startswith('-') and r['day']!=unit[1:])]
        calls = [r for r in part if r['call']]
        outside = counts(part)[1]
        dropped = outside-counts(calls)[1]
        for m in models:
            kept = [r for r in calls if r['keep_'+m]]
            print(panel,unit,m,len(part)-outside,outside,len(part)-len(calls)-dropped,dropped,
                  len(calls),len(kept),*counts(kept),sum(r['kept'] for r in kept),
                  sum(r['hit'] and r['kept'] and not r['keep_'+m] for r in calls),
                  sum(r['hit'] and not r['kept'] for r in kept))
    rows.extend(sub)
with (here/'id-weaknoise-calls.csv').open('w',newline='') as f:
    w = csv.DictWriter(f, fieldnames=max(rows,key=len).keys(),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
