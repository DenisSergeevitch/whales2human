"""First buzz depth. See plan.md. Read only the pinned tables."""
import argparse
import hashlib
from collections import Counter
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from statistics import median, mean

import numpy as np
import rdata


S148 = '966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb'
S160 = 'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8'
GROUPS = ('05_199a 05_199b 05_199c', '17_182a 17_182b', '17_186a 17_186b',
          '19_241a 19_241b', '19_244a 19_245a', '19_255b 19_255c', '19_259a 19_259b')
MIN = 600  # integer deciseconds


@dataclass
class Wearer:
    name: str
    time: np.ndarray
    depth: np.ndarray
    flag: np.ndarray
    baseline: np.ndarray


def read_tables(early, later):
    classes = {**rdata.conversion.DEFAULT_CLASS_MAP, 'POSIXct': lambda x, attrs: x}
    out = {}
    for path, digest in [(early, S148), (later, S160)]:
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f'Checksum failed for {path.name}')
        old = digest == S148
        obj = rdata.read_rda(path, constructor_dict=classes)
        m = obj['mtab']
        m['baseline'] = (m.Session == 'Baseline' if old else obj['fitBool_baseline'])
        for name in ' '.join(GROUPS).split():
            if old == name.startswith('19'):
                continue
            tag = 'sw' + name
            clock = 'Start_UTC' if old else 'datetime'
            g = m.loc[(m.Tag_ID if old else m.ind) == tag].sort_values(clock)
            t = np.rint(g[clock].to_numpy(dtype=float)*10).astype(np.int64)
            if not len(t) or not np.all(np.diff(t) == MIN):
                raise ValueError(f'Irregular clock {name}')

            def field(key):
                return g[key].to_numpy(dtype=float, na_value=np.nan)

            z = field('nBUZZ' if old else 'BUZZ_pres')
            flag = np.where(np.isfinite(z), (z > 0).astype(float), np.nan)
            out[name] = Wearer(name, t, field('depth_first'), flag, g.baseline.to_numpy(bool))
    return [[out[k] for k in group.split()] for group in GROUPS]


def excursions(b, flow):
    """Output complete B dives with a usable first start. Skip unobserved visits."""
    armed = False
    for i, d in enumerate(b.depth):
        if d <= 10:
            armed = True
        if not (armed and d >= 30):
            continue
        armed = False
        ret = np.flatnonzero(b.depth[i+1:i+121] <= 10)
        if not len(ret):
            flow['incomplete'] += 1
            continue
        end = i + 1 + ret[0]
        if max(b.depth[i:end]) < 100:
            flow['shallow'] += 1
            continue
        hits = np.flatnonzero(b.flag[i:end] == 1)
        stop = i + hits[0] + 1 if len(hits) else end
        if not np.all(b.baseline[i:stop]):
            flow['outside baseline'] += 1
        elif not np.isfinite(b.flag[i:stop] + b.depth[i:stop]).all():
            flow['unknown'] += 1
        elif not len(hits):
            flow['unmarked'] += 1
        else:
            flow['usable first buzz'] += 1
            yield i, stop-1


def layers(a, decision, flow, minimum):
    j = np.searchsorted(a.time, decision-MIN, side='right')
    if j < 20 or decision-a.time[j-1] >= 2*MIN or not a.baseline[j-20:j].all():
        flow['window'] += 1
        return
    d = a.depth[j-20:j]
    z = a.flag[j-20:j][d >= 100]
    if not np.isfinite(d).all() or not np.isfinite(z).all():
        flow['missing'] += 1
        return
    k = (d[d >= 100] // 100).astype(int)
    eligible = {c: int(sum(k == c)) for c in sorted(set(k)) if sum(k == c) >= 2}
    if not eligible:
        flow['no layers'] += 1
        return
    if len(eligible) == 1:
        flow['one layer'] += 1
        if minimum == 2:
            return
    if not any(z[k == c].sum() for c in eligible):
        flow['no marks in layers'] += 1
        return

    def choose(flags):
        # Even if the rotated marks miss eligible layers, retain the
        # comparison using the planned occupancy, then shallow tie-break.
        best = max(eligible, key=lambda c: (flags[k == c].mean(), eligible[c], -c))
        return 100*int(best) + 50

    flow['usable'] += 1
    return choose(z), choose(np.zeros(len(z))), [choose(np.roll(z, r))
                                                for r in range(1, len(z))]


def weighted(rows, key, omit=None):
    return mean(mean(float(r[key]) for r in rows if r['group'] == g)
                for g in sorted({r['group'] for r in rows} - {omit}))


def h1(groups, shift=0, details=False, minimum=2):
    rows, flow, donors = [], Counter(), Counter()
    for no, group in enumerate(groups, 1):
        for b in group:
            past = []
            for i, hit in excursions(b, flow):
                y = b.depth[hit]
                if not past:
                    flow['first history'] += 1
                else:
                    hist = median(past[-3:])
                    aa = [layers(a, b.time[i]-MIN*shift, donors, minimum)
                          for a in group if a is not b]
                    choices = [x for x in aa if x is not None]
                    if choices:
                        buzz, occ, rots = zip(*choices)
                        pred = .75*hist + .25*mean(buzz)
                        ctx = .75*hist + .25*mean(occ)
                        sham = mean(abs(y-(.75*hist+.25*mean(v))) for v in product(*rots))
                        alt = b.depth[hit+1]
                        rows.append(dict(group=no, name=b.name, i=i, hit=hit,
                                         y=y, h=hist, buzz=mean(buzz), time=mean(occ),
                                         H=abs(y-hist), C=abs(y-ctx), A=abs(y-pred),
                                         last=abs(y-past[-1]), sham=sham, diff=pred != ctx,
                                         won=abs(y-pred)<abs(y-hist),
                                         Hnext=abs(alt-hist), Cnext=abs(alt-ctx),
                                         Anext=abs(alt-pred)))
                    else:
                        flow['no usable A'] += 1
                past.append(y)
    print('H1, earlier minutes', shift, 'minimum layers', minimum, 'B', dict(flow), 'A', dict(donors))
    keys = ('H', 'C', 'A', 'last', 'sham', 'Hnext', 'Cnext', 'Anext')
    print('group, count, disagreements, wins over H,', *keys)
    for label in [*range(1, 8), '2005/17', '2019', 'all', 'disagree']:
        s = [r for r in rows if label == r['group'] or label == 'all'
             or (label == '2005/17' and r['group'] <= 3)
             or (label == '2019' and r['group'] > 3)
             or (label == 'disagree' and r['diff'])]
        print(label, len(s), sum(r['diff'] for r in s), sum(r['won'] for r in s),
              *([round(weighted(s, k), 5) for k in keys] if s else []))
    if len({r['group'] for r in rows}) > 1:
        for i in sorted({r['group'] for r in rows}):
            print('omit', i, 'H-A and C-A',
                  *[round(weighted(rows, k, i)-weighted(rows, 'A', i), 5)
                    for k in ('H', 'C')])
    if details:
        for r in rows:
            print('H1 case', r['name'], 'zero-based bin', r['i'], 'hit', r['hit'],
                  'errors', *[round(r[k], 4) for k in keys[:5]])
    return rows


def compare_weights(rows):
    """Post hoc envelope of paired errors on these rows. No refitting or new test."""
    knots = {0., 1.}
    for r in rows:
        for k in ('buzz', 'time'):
            diff = r[k]-r['h']
            if diff and 0 < (w := (r['y']-r['h'])/diff) < 1:
                knots.add(float(w))

    def loss(w, k):
        return weighted([dict(group=r['group'], e=abs(r['y']-r['h']-w*(r[k]-r['h'])))
                         for r in rows], 'e')

    values = [(w, loss(w, 'buzz'), loss(w, 'time')) for w in sorted(knots)]
    print('Post hoc knots, smallest gap at a positive knot, minima buzz and time',
          len(values), min(a-c for w, a, c in values if w > 0),
          min(a for _, a, _ in values), min(c for _, _, c in values))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('early', type=Path)
    parser.add_argument('later', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    groups = read_tables(args.early, args.later)
    sample = h1(groups, details=args.details)
    compare_weights(sample)
    print("Excluding 2005, H C A last", *[round(weighted(sample, k, 1), 5)
                                         for k in ('H', 'C', 'A', 'last')])
    future = [r for r in sample if r['hit'] > r['i']]
    print("Post hoc, first mark after decision bin", len(future), "H C A last",
          *[round(weighted(future, k), 5) for k in ('H', 'C', 'A', 'last')])
    print("Same bin", [(r['name'], int(r['i'])) for r in sample if r['hit'] == r['i']])
    h1(groups, shift=1)
    h1(groups, minimum=1)
