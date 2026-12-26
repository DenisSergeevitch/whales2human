"""Cross-day bearing retrieval with and without the catalogue partner."""
from collections import defaultdict
import csv
from datetime import datetime, timezone
from decimal import Decimal
import gzip
from hashlib import sha256
from math import atan2, cos, degrees, fsum, hypot, radians, sin
from pathlib import Path
import sys


def direction(angles):
    x = fsum(cos(radians(a)) for a in angles)
    y = fsum(sin(radians(a)) for a in angles)
    return degrees(atan2(y, x)) if hypot(x,y) > 1e-12 else None


def predict(bearing, rotation, candidates):
    if rotation is None or not candidates:
        return None
    ranked = sorted((abs((r['b']-bearing-rotation+180)%360-180), k)
                    for k, r in candidates.items())
    if ranked[0][0] > 15 or len(ranked)>1 and ranked[1][0]-ranked[0][0] <= 1e-10:
        return None
    return ranked[0][1]


def audit(path):
    assert sha256(path.read_bytes()).hexdigest() == 'c101b6e0cea2dc9645c29068ff99f4c38128a36f69cceda8656d5d32f3f692ee'
    tracks, pairs = defaultdict(list), defaultdict(list)
    with gzip.open(path,'rt',newline='') as f:
        for i, r in enumerate(csv.DictReader(f)):
            t = Decimal(r['time'])
            day = datetime.fromtimestamp(int(t),timezone.utc).date().isoformat()
            files = (r['recording_384'], r['recording_705'])
            key = files, r['whale']
            row = dict(day=day,t=t,i=i,key=key,a=float(r['bearing_384']),b=float(r['bearing_705']))
            tracks[key].append(row)
            pairs[files].append(row)
    assert len(tracks)==len({k[1] for k in tracks})==235 and len(pairs)==98
    assert all(len({r['day'] for r in group})==1 for group in pairs.values())
    offsets = {k: direction([r['b']-r['a'] for r in rows]) for k, rows in tracks.items()}
    daily = {}
    for day in sorted({v[0]['day'] for v in tracks.values()}):
        test = [k for k in tracks if tracks[k][0]['day']==day]
        exclude = {name for files, _ in test for name in files}
        train = [off for k, off in offsets.items() if exclude.isdisjoint(k[0])]
        rotation = direction(train) if None not in train else None
        decisions = []
        for k in test:
            for r in sorted(tracks[k],key=lambda z:(z['t'],z['i'])):
                choices = {}
                for other in sorted(pairs[k[0]],key=lambda z:(abs(z['t']-r['t']),z['i'])):
                    if abs(other['t']-r['t']) <= 30:
                        choices.setdefault(other['key'], other)
                if len(choices) < 2:
                    continue
                intact = predict(r['a'],rotation,choices)
                del choices[k]
                removed = predict(r['a'],rotation,choices)
                decisions.append((len(choices),intact==k,intact is not None,removed is not None))
                break
        daily[day] = len(test),len(train),rotation,decisions
    return daily


def rate(a,b):
    return f'{a/b:.6f}' if b else ''


def summary(daily, subset, label):
    days = [[d for d in v[-1] if subset=='all' or (d[0]==1)==(subset=='single')]
            for v in daily.values()]
    rows = [r for day in days for r in day]
    n = len(rows)
    correct = sum(r[1] for r in rows)
    issued = sum(r[2] for r in rows)
    false = sum(r[3] for r in rows)
    valid = [day for day in days if day]
    def macro(i):
        return rate(fsum(sum(r[i] for r in day)/len(day) for day in valid),len(valid))
    one = daily.get(label)
    return dict(subset=subset, sample=label, dates=len(valid),
                source_tracks=sum(v[0] for v in daily.values()), train=one[1] if one else '',
                rotation=f'{one[2]:.6f}' if one and one[2] is not None else '',
                queries=n, correct=correct, wrong=issued-correct, held=n-issued,
                precision=rate(correct,issued), coverage=rate(issued,n),
                removed_false=false, removed_held=n-false,
                correct_to_false=sum(r[1] and r[3] for r in rows),
                wrong_to_false=sum(r[2] and not r[1] and r[3] for r in rows),
                held_to_false=sum(not r[2] and r[3] for r in rows),
                correct_rate=rate(correct,n), false_rate=rate(false,n),
                macro_correct=macro(1), macro_false=macro(3))


if __name__ == '__main__':
    data = audit(Path(sys.argv[1]))
    out = []
    for subset in ('all','single','multiple'):
        out.append(summary(data,subset,'pooled'))
        for day in data:
            out.append(summary({day:data[day]},subset,day))
            out.append(summary({d:v for d,v in data.items() if d!=day},subset,'omit-'+day))
    with Path(__file__).with_name('id-landnull.csv').open('w',newline='') as f:
        w = csv.DictWriter(f, fieldnames=out[0], lineterminator='\n')
        w.writeheader()
        w.writerows(out)
