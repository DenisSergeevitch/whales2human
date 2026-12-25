"""Does A identify which of B's templates to trust? See dialogue-plan.md."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import sys
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import masked


def records(root):
    dev = masked.data(root, False)
    extra = defaultdict(list)
    for rec, call in masked.read_table(root, 'Assayag/roles.csv', 'retag', ['103'], 40):
        if rec.startswith('sw103a'):
            extra['103', rec].append(call)
    return dev, {k: sorted(v, key=lambda a: a.start) for k,v in extra.items()}


def openings(blocks):
    counts = Counter()
    for (day, rec), seq in blocks.items():
        freq = Counter(c.start for c in seq)
        for i, a in enumerate(seq):
            if not i or a.role == seq[i-1].role:
                counts['no switch'] += 1
                continue
            b = seq[i-1]
            old = next((c for c in reversed(seq[:i-1]) if c.role == b.role), None)
            if not old or a.start-old.start > 30_000_000:
                counts['history'] += 1
                continue
            if i+1 == len(seq) or seq[i+1].role != b.role:
                counts['no next B'] += 1
                continue
            target = seq[i+1]
            calls = old, b, a, target
            if any(freq[c.start] != 1 or not c.good or len(c.us)<3 for c in calls):
                counts['ambiguous or short'] += 1
                continue
            if max(old.us[2], b.us[2]) >= a.start or a.us[2]-a.start > 900_000:
                counts['prefix'] += 1
                continue
            if target.start-a.us[2] < 300_000 or target.start-a.start > 10_000_000:
                counts['return time'] += 1
                continue
            counts['kept'] += 1
            yield day, rec, b.role, calls
    print(counts)


def evaluate(rows, feature, detail):
    used = set()
    rows_out = []
    for day, rec, role, calls in rows:
        keys = [c.key for c in calls]
        fresh = used.isdisjoint(keys)
        if fresh:
            used.update(keys)
        values = []
        for c in calls:
            u, v, w = c.us[:3]
            values.append(np.log((w-u)/1e6) if feature == 'span' else (v-u)/(w-u))
        rows_out.append([day,rec,role,fresh,*keys,*values])
    if not rows_out:
        print('No cases')
        return
    f = pd.DataFrame(rows_out, columns='day rec role fresh old_id recent_id cue_id target_id old recent cue y'.split())
    f['move'] = abs(f.cue-f.old) < abs(f.cue-f.recent)
    d = f.old-f.recent
    r = f.y-f.recent
    f['repeat'] = r**2
    f['half'] = (r-d*.5)**2
    f['loss'] = np.where(f.move, f.half, f.repeat)
    f['gain'] = f['repeat']-f.loss
    weights = 1/(f.groupby('day').y.transform('size')*f.day.nunique())
    u = d*f.move
    a, b = weights @ (r*u), weights @ (u*u)
    best = np.clip(a/b, 0, 1) if b else 0
    print(feature, len(f), 'moves wins losses', f.move.sum(), sum(f.gain>0), sum(f.gain<0))
    print(f.groupby('day').agg(n=('y','size'), moves=('move','sum'), repeat=('repeat','mean'),
                               half=('half','mean'), rule=('loss','mean'), gain=('gain','mean')))
    print('repeat half rule', weights.values @ f[['repeat','half','loss']].values,
          'oracle weight gain', best, 2*a*best-b*best**2)
    by = f.groupby('day').gain.mean()
    if len(by)>1:
        print('omit', (by.sum()-by.values)/(len(by)-1))
    for label, keep in [('disjoint', f.fresh), ('role1', f.role==1)]:
        print(label, keep.sum(), f[keep].groupby('day').gain.mean().mean())
    rng = np.random.default_rng(662)
    null = np.zeros(999)
    for idx in f.groupby('rec').indices.values():
        idx = np.array(idx)
        cue = f.cue.values[idx[(np.arange(len(idx))+rng.integers(len(idx),size=(999,1)))%len(idx)]]
        pick = abs(cue-f.old.values[idx]) < abs(cue-f.recent.values[idx])
        null += pick @ ((f['repeat']-f.half)*weights).values[idx]
    print('rotations >=', sum(null >= weights @ f.gain-1e-14), 'worst',
          f.loc[f.gain.idxmin(), ['old_id','recent_id','cue_id','target_id','gain']].tolist())
    if detail:
        f.to_csv(detail, index=False)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('folder', type=Path)
    p.add_argument('--details', type=Path)
    args = p.parse_args()
    for name, part in zip(['dev','extra'], records(args.folder)):
        rows = list(openings(part))
        print(name, 'distinct calls', len({c.key for *_, calls in rows for c in calls}))
        for key in ('span','position'):
            evaluate(rows, key, args.details and args.details / f'{name}-{key}.csv')
