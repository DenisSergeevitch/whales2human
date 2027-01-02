"""T-1635 follow-up. Angles in each sensor's own coordinates."""
from collections import Counter
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from statistics import mean
import sys
import numpy as np
from scipy.io import loadmat

OLD = Path(__file__).resolve().parents[1] / 'pause-follow-through'
sys.path.insert(0, str(OLD))
import score as prev


def read(folder):
    prev.verify(OLD/'score.py', 'db30c3c7d403d64aa3edfcd0b8e6e0194dc13b5ae3d22b5dc35743d164d38aa8')
    prev.verify(prev.ROOT/'inputs.sha256', '81677e6153c6e27a910547470f4ef3c228019ffe962a2a65b9ff2c8b4681445f')
    tags = prev.read(folder)
    vec = {}
    for name in tags:
        d = loadmat(folder/'S06'/(name+'prh10.mat'), variable_names=['M', 'A'])
        vec[name] = np.stack((d['M'], d['A']), axis=1)
        assert vec[name].shape == (len(tags[name].p), 2, 3)
    return tags, vec


def unit(v):
    scale = np.linalg.norm(v, axis=-1, keepdims=True)
    if not (np.isfinite(scale).all() and (scale > 0).all()):
        raise ValueError('bad mean')
    return v/scale


def changes(vec, times):
    ends = np.floor(10*np.array(times)).astype(int)
    if ends[0] < 49 or ends[-1] >= len(vec):
        raise ValueError('short window')
    means = vec[ends[:, None] + np.arange(-49, 1)].mean(axis=1)
    v = unit(means)
    return np.degrees(np.arccos((v[1:]*v[0]).sum(axis=-1).clip(-1, 1)))


def angle(vec, end):
    return changes(vec, [end-d for d in range(30, -1, -5)]).max(axis=0)


def missing(tag, s):
    return tag.name == '119b' and any(s > a and s-180 < b
                                     for a, b in ((9653, 13086), (13650, 17300)))


@dataclass
class Row:
    day: str
    b: str
    tick: int
    start: int | None
    gap: bool
    copy: bool
    basic: np.ndarray
    turns: np.ndarray
    target: np.ndarray | None
    lag: float
    a_name: str
    b_name: str
    u: float
    v: float

    @property
    def key(self):
        return self.b, self.tick


def collect(tags, vec, shift=0):
    rows = []
    flow = {}
    for day, (left, right, lag, expected) in prev.PAIRS.items():
        c = Counter()
        offsets = {left: 0, right: lag+shift}
        end = min(tags[k].limit+d for k, d in offsets.items())
        for a, b in [(left, right), (right, left)]:
            x, y = tags[a], tags[b]
            da, db = offsets[a], offsets[b]
            hist, _ = prev.dives(y, db)
            for tick in range(180, int(end)+1, 30):
                u, v = tick-da, tick-db
                c['grid'] += 1
                if not (x.covered(u-180, u, False) and y.covered(v-180, v, False)):
                    c['history'] += 1
                    continue
                za, zb = x.depth(u), y.depth(v)
                if min(za, zb) < 150 or max(y.depth(v-30), y.depth(v-60))-zb > 5:
                    c['motion'] += 1
                    continue
                early, now, mx = prev.sound(x.marks, u, False)
                second, count, my = prev.sound(y.marks, v, False)
                if min(early, second) < 10 or count < 5:
                    c['marks'] += 1
                    continue
                c['original'] += 1
                gap = now == 0
                c['gap'] += int(gap)
                if y.covered(v, v+60, False):
                    hit = int(zb-y.depth(v+60) >= 20)
                    c['rise'] += hit
                    c['both'] += hit*gap
                else:
                    c['no60'] += 1
                if not (x.covered(u-180, u) and y.covered(v-180, v)):
                    c['buffer'] += 1
                    continue
                if missing(x, u) or missing(y, v):
                    c['missing'] += 1
                    continue
                if 0 < now < 5:
                    c['sparse'] += 1
                    continue
                features, rotations = [], []
                try:
                    for tag, name, t, z, n in [(x, a, u, za, early), (y, b, v, zb, second)]:
                        features.extend([z/150, *[(tag.depth(t-d)-z)/d for d in (30, 60, 180)], n/30])
                        rotations.extend([*angle(vec[name], t-30), *angle(vec[name], t)])
                except ValueError:
                    c['sensor'] += 1
                    continue
                start = hist.get(tick, (None,))[0]
                features.extend([count/30, 0 if start is None else (tick-start)/600, int(start is None)])
                kind = 'warning' if gap else 'control'
                c[kind] += 1
                target = None
                if y.covered(v, v+30):
                    try:
                        target = angle(vec[b], v+30)
                    except ValueError:
                        pass
                if target is None:
                    c[kind+'_ungraded'] += 1
                rows.append(Row(day, y.name, tick, start, gap, prev.copied(mx, my, da, db),
                                np.array(features), np.array(rotations)/30, target, u-mx[-1],
                                a, b, u, v))
        if not shift:
            assert tuple(c[k] for k in ('original','gap','rise','both')) == expected
        assert sum(c[k] for k in ('history','motion','marks','original')) == c['grid']
        assert sum(c[k] for k in ('buffer','missing','sparse','sensor','warning','control')) == c['original']
        flow[day] = c
    return rows, flow


def matches(r, candidates, turns=True):
    ranked = []
    for q in candidates:
        if q.day == r.day or q.gap or q.target is None:
            continue
        d = np.sum((r.basic-q.basic)**2)
        if turns:
            d += np.sum((r.turns-q.turns)**2)
        ranked.append((float(d), q.day, q.b, q.tick, q))
    chosen = {}
    for dist, _, _, _, q in sorted(ranked):
        chosen.setdefault((q.b, q.start), (q, dist))
        if len(chosen) == 5:
            break
    return list(chosen.values())


def evaluate(rows, sensor=0, turns=True):
    scored = {}
    out = Counter()
    used = Counter()
    for r in rows:
        if not r.gap:
            continue
        near = matches(r, rows, turns)
        if len(near) != 5:
            out['abstain'] += 1
            continue
        if r.target is None:
            out['ungraded'] += 1
            continue
        p = mean(float(q.target[sensor]) for q, _ in near)
        y = float(r.target[sensor])
        used.update(q.key for q, _ in near)
        scored[r.key] = (r.day, y, p, (y-p)**2, (y-min(180, p+10))**2, near[-1][1])
    daily = {day: np.mean([v[1:5] for v in scored.values() if v[0] == day], axis=0)
             for day in sorted({v[0] for v in scored.values()})}
    return scored, daily, out, used


def summary(label, rows, sensor=0, turns=True, detail=False):
    pred, by, counts, used = evaluate(rows, sensor, turns)
    if not by:
        print(label, 'no scores', dict(counts))
        return
    if detail:
        print('B issue observed baseline baseline_sq updated_sq fifth_distance_sq')
        for (b, t), (_, *v) in sorted(pred.items()):
            print(b, t, *(f'{x:.4f}' for x in v))
        print('date observed baseline baseline_sq updated_sq')
        for day, v in by.items():
            print(day, *(f'{x:.4f}' for x in v))
    obs, base, old, new = np.mean(list(by.values()), axis=0)
    print(label, 'scored abstain ungraded dates controls maxreuse', len(pred), counts['abstain'],
          counts['ungraded'], len(by), len(used), max(used.values()), 'obs base MSE_base MSE_new saved_pct',
          *(f'{v:.5f}' for v in (obs, base, old, new, 100*(1-new/old))))
    if detail:
        gains = [v[2]-v[3] for v in by.values()]
        tail = sum(abs(np.dot(s, gains)) >= abs(sum(gains))-1e-10
                   for s in product([-1, 1], repeat=len(gains)))
        print('sign tail', tail, '/', 2**len(gains))
        passed = len(pred) >= 8 and len(by) == 4 and new <= .95*old
        for day in by:
            won = summary('omit '+day, [r for r in rows if r.day != day])
            passed = passed and won
        print('decision', 'retain' if passed else 'retire')
    return new < old


def run(tags, vec):
    for shift in (0, -3, 3):
        rows, flow = collect(tags, vec, shift)
        print('second clock change', shift)
        cols = ('grid history motion marks original gap rise both no60 buffer missing sparse sensor '
                'warning control warning_ungraded control_ungraded').split()
        print('day', *cols)
        for day, c in flow.items():
            print(day, *(c[k] for k in cols))
        summary('magnetic', rows, detail=not shift)
        if not shift:
            summary('acceleration', rows, sensor=1)
            summary('without angles', rows, turns=False)
            print('copy flags warnings controls', sum(r.gap and r.copy for r in rows),
                  sum(not r.gap and r.copy for r in rows))
            summary('without copies', [r for r in rows if not r.copy])


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Enable assertions for the historical checks")
    run(*read(Path(sys.argv[1])))
