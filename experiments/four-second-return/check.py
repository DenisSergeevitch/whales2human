"""Independent four-second forecast. Run from repository root with input DIR.

Reuse T-865 readers and duplicate flags. Rebuild opportunities, history and
all five models. Solve the score equations by Levenberg-Marquardt. For each
unit, convolve the individual Bernoulli distributions to score the count.
Only aggregate output.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product
from math import log, log1p
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import root as solve
from scipy.special import expit

sys.path.insert(0, str(Path("experiments").resolve()))
import lead_placebo as L
import lead_placebo_may as M


@dataclass
class Case:
    day: str
    unit: str
    y: int
    values: list


def groups(rows, key):
    result = defaultdict(list)
    for r in rows:
        result[key(r)].append(r)
    return result


def waits(rows, sec):
    """Emit the origin, follow-up length in ticks and return indicator."""
    spans = []
    cluster = {}
    for w in rows:
        if not spans or w.start-spans[-1] > 30*sec:
            spans.append(w.reach)
        spans[-1] = max(spans[-1], w.reach)
        cluster[w] = len(spans)-1
    flags = [(w.start, w.reach) for w in rows if w.flag]
    blocks = [(w.block, w.reach+7*sec) for w in rows if w.block is not None]
    series = [w for w in rows if w.focal == 1]
    for w, nxt in zip(series, series[1:]+[None]):
        if not w.complete or (nxt and nxt.start <= w.end):
            continue
        e = w.end
        if any(a <= e and b >= e-60*sec for a, b in flags):
            continue
        if any(a <= e <= b for a, b in blocks):
            continue
        until = min([spans[cluster[w]], e+60*sec]+[a for a, _ in flags+blocks if a > e])
        if until > e:
            if nxt and not nxt.flag and cluster[w] == cluster[nxt] and nxt.start <= until:
                yield w, nxt.start-e, True
            else:
                yield w, until-e, False


def features(rows, w, sec, screen):
    b, e = w.start, w.end
    arows = [x for x in rows if x.focal == 0]
    brows = [x for x in rows if x.focal == 1]
    past = [x.end for x in brows if x.complete and x.end < b]
    gap = min(30, (b-max(past))/sec) if past else 30

    def count(source, left, right):
        return log1p(sum(e+sec*left < x.start <= e+sec*right for x in source))

    def overlap(start, end):
        for x in arows:
            if not (start-sec < x.start <= start and any(start <= c <= end for c in x.clicks)):
                continue
            if screen and any(abs(c-d)*1000 <= sec for c in x.clicks if c <= e
                              for y in brows for d in y.clicks if d <= e):
                continue
            return 1
        return 0

    z_end = b-sec
    return [1, log1p((e-b)/sec), log1p(len(w.clicks)),
            count(brows, -30, -6), count(brows, -6, 0), log1p(gap),
            int(rows[0].start <= e-30*sec),
            count(arows, -30, -6), count(arows, -6, 0),
            count(arows, 0, 3), count(arows, 3, 4),
            int(any(e+3*sec < c <= e+4*sec for x in arows for c in x.clicks)),
            overlap(b, e), overlap(z_end-(e-b), z_end)]


def collect(root, early, mode):
    if early:
        L.U = L.SEC = 10**22
        data, dates = L.load(root)
    else:
        data, dates = M.load(root, views=mode == 'views'), M.DATES
        if mode == 'clean':
            data = [x for x in data if x.unit not in ('sw140b_Coda_27', 'sw143a_Coda_8')]
    L.flag_duplicates(data, dates)
    sec, rows, audit = L.SEC, [], Counter()
    for unit, batch in sorted(groups(data, lambda r: r.unit).items()):
        if unit.startswith('screen:'):
            continue
        batch.sort(key=lambda r: (r.start, r.line))
        counts = Counter(r.end for r in batch if r.focal == 1 and r.complete)
        for w, length, event in waits(batch, sec):
            audit['total'] += 1
            if counts[w.end] != 1:
                audit['ambiguous'] += 1
                continue
            audit['tie4'] += int(length == 4*sec)
            audit['tie5'] += int(length == 5*sec)
            if length <= 4*sec:
                continue
            v = features(batch, w, sec, mode == 'screen')
            if mode == 'history' and not v[6]:
                continue
            y = int(length <= 5*sec) if event else (0 if length >= 5*sec else -1)
            rows.append(Case(dates[w.tag], unit, y, v))
            audit['censored'] += int(not event)
            audit['unknown'] += int(y < 0)
    if mode == 'main':
        assert audit['total'] == (1002 if early else 258)
    print('early' if early else 'May', 'dates without opportunities',
          sorted(set(dates.values())-{r.day for r in rows}))
    print('early' if early else 'May', 'intervals ambiguous tie4 tie5 censored unknown',
          *(audit[k] for k in ('total', 'ambiguous', 'tie4', 'tie5', 'censored', 'unknown')))
    return rows


def design(rows):
    x = np.asarray([r.values for r in rows], float)
    return [x[:, :7], x[:, :12], x[:, :13], x[:, [*range(12), 13]], x[:, [*range(7), 12]]]


def fit(rows):
    known = [r for r in rows if r.y >= 0]
    y = np.array([r.y for r in known])
    out = []
    for x in design(known):
        def gradient(w):
            g = (expit(x @ w)-y) @ x
            g[1:] += w[1:]
            return g

        ans = solve(gradient, np.zeros(x.shape[1]), method='lm',
                    options={'ftol': 1e-12, 'xtol': 1e-12, 'gtol': 1e-12})
        assert np.max(np.abs(gradient(ans.x))) < 1e-6, ans.message
        out.append(ans.x)
    return out


def predict(rows, coefficients):
    logits = np.column_stack([x @ w for x, w in zip(design(rows), coefficients)])
    return list(zip(rows, expit(logits)))


def count_mass(p, k):
    masses = np.ones(1)
    for x in p:
        masses = np.convolve(masses, [1-x, x])
    return masses[k]


def test_mass():
    p = np.array([.6, .05, .01, .7, .8])
    for n in range(len(p)+1):
        mass = sum(np.prod(np.where(y, p, 1-p)) for y in product([0, 1], repeat=len(p))
                   if sum(y) == n)
        assert abs(mass-count_mass(p, n)) < 1e-12


def report(label, pairs):
    known = [(r, p) for r, p in pairs if r.y >= 0]
    if not known:
        print(label, 'no scores')
        return
    y = np.array([r.y for r, _ in known], int)
    predictions = np.stack([p for _, p in known])
    ll = np.log(np.where(y[:, None], predictions, 1-predictions))
    delta = (ll[:, [2, 3, 4, 1]]-ll[:, [1, 1, 0, 0]]).mean(0)
    count_part = 0
    for unit in groups(known, lambda row: row[0].unit).values():
        k = sum(r.y for r, _ in unit)
        count_part += sum(sign*log(count_mass([p[j] for _, p in unit], k))
                          for j, sign in ((2, 1), (1, -1)))
    br = np.mean((y-predictions[:, 1])**2-(y-predictions[:, 2])**2)
    x = [r.values[12] for r, _ in known]
    z = [r.values[13] for r, _ in known]
    bounds = np.full(2, len(y)*delta[0])
    for r, p in pairs:
        if r.y < 0:
            bounds += sorted([log(p[2]/p[1]), log((1-p[2])/(1-p[1]))])
    print(label, len(y), sum(y), sum(x), y @ x, sum(z), y @ z, len(pairs)-len(y),
          *(f'{q:+.8f}' for q in [*delta, delta[0]-count_part/len(y), br,
                                  *predictions.mean(0), *(bounds/len(pairs))]))


def evaluate(early, may, more):
    fits = fit(early)
    print('full H+X slope', f'{fits[2][-1]:+.8f}')
    print('sample N Y X XY Z ZY unknown HX-H HZ-H BX-B H-B placement Brier_gain',
          'mean_B mean_H mean_HX mean_HZ mean_BX lower upper')
    held = []
    for day, batch in sorted(groups(early, lambda r: r.day).items()):
        reduced = fit([r for r in early if r.day != day])
        held.extend(predict(batch, reduced))
        if more:
            report('omit-early-'+day, predict(may, reduced))
    transfer = predict(may, fits)
    for label, rows in [('early', held), ('May', transfer)]:
        report(label, rows)
        if not more and label == 'early':
            continue
        for day, subset in sorted(groups(rows, lambda pair: pair[0].day).items()):
            report(day, subset)
        if more:
            halves = [[], []]
            for u, subset in sorted(groups(rows, lambda pair: pair[0].unit).items()):
                if label == 'May':
                    report('omit-'+u, [p for p in rows if p[0].unit != u])
                scored = [p for p in subset if p[0].y >= 0]
                cut = len(scored)//2
                halves[0].extend(scored[:cut])
                halves[1].extend(scored[cut:])
            for k, half in enumerate(halves):
                report(label+'-half-'+str(k+1), half)


if __name__ == '__main__':
    test_mass()
    root = Path(sys.argv[1])
    for variant in ['main', 'screen', 'history', 'clean', 'views']:
        print('variant', variant)
        evaluate(collect(root, True, variant), collect(root, False, variant),
                 variant == 'main')
