"""Enumerate all date-by-history margins and refit #73 over all positive steps."""
from itertools import product
from math import sqrt
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel import forecasts, groups, load, panel, score, write
from steps import best, partial_profiles

# A maximizing allocation chosen after profiling. Same-day, same-cell ties
# among the same flag can be exchanged without affecting either loss.
WINNER = {53, 130, 181, 214, 237, 328, 745, 1174, 1320, 1803, 3419}


def grid(rows):
    blocks = groups(rows, lambda r: r.day)
    arrays, ordered = [], []
    for block in blocks.values():
        selections = partial_profiles(block)
        y = np.array([[r.y for r in v] for v in selections], float)
        ordered.extend(selections[0])
        arrays.append(y)
    pos = np.array(list(product(*(range(len(a)) for a in arrays))))
    y = np.concatenate([a[pos[:, j]] for j, a in enumerate(arrays)], axis=1)
    assert len(y) == 20880
    # Restore observed order and labels using target IDs.
    ids = [r.ids[4] for r in ordered]
    docs = list(forecasts(rows))
    y = y[:, [ids.index(r.ids[4]) for r, *_ in docs]]
    original = np.array([r.y for r, *_ in docs])
    p0, d, w = np.array([f[1:] for f in docs], float).T
    flag = np.array([r.flag for r, *_ in docs])
    # Daily totals fix the training pooled outcome rates. Only local rates move.
    design = np.array([[int(x.day != r.day and x.h == r.h) for x, *_ in docs] for r, *_ in docs])
    p = p0+(y-original)@(design/(5+design.sum(1))[:, None]).T
    return docs, y, p, d, w, flag


def scan(rows, out):
    docs, y, p, d, w, flag = grid(rows)
    assert np.all((p > 0) & (p < 1))
    knots = (flag-p)/d
    print("earliest saturation", knots.min())
    assert knots.min() > .28
    # Before any clip every profile has the same quadratic coefficient.
    linear = (y-p)@(2*w*d)
    quad = w@(d*d)
    fixed = .10*linear-.01*quad
    b = linear.max()
    crossing = (b-sqrt(b*b-4*.005*quad))/(2*quad)
    assert 0 < crossing < knots.min()
    print("best fixed", fixed.max(), "first crossing", crossing, "coefficients", b, quad)
    # Piecewise quadratic over all ordered breakpoints. The maximum occurs
    # at the interval vertex projected onto its endpoints. Last endpoint
    # contains the entire constant tail. Tied breakpoints give zero width.
    order = knots.argsort(axis=1)
    sort = lambda z: np.take_along_axis(z, order, axis=1)
    left = lambda z: np.column_stack((np.zeros(len(y)), z[:, :-1]))
    tail = lambda z: sort(z)[:, ::-1].cumsum(1)[:, ::-1]
    cap = flag-p
    right = sort(knots)
    a = tail(np.broadcast_to(w*d*d, p.shape))
    b = tail(2*w*d*(y-p))
    c = left(sort(w*cap*(2*(y-p)-cap)).cumsum(1))
    vertex = np.clip(b/(2*a), left(right), right)
    value = c+vertex*(b-a*vertex)
    tops = value.max(1)
    i = np.flatnonzero(tops >= .005-1e-10)
    assert len(i) == 3
    print("profiles", len(tops), "fourth highest", np.sort(tops)[-4], "above", tops[i])
    output = []
    for k in i:
        work = [r._replace(y=int(bit)) for (r, *_), bit in zip(docs, y[k])]
        x, v, _ = best(list(forecasts(work)))
        assert abs(float(v)-tops[k]) < 1e-12
        deletion = []
        for day in sorted({r.day for r in work}):
            omit = list(forecasts([r for r in work if r.day != day]))
            _, possible, _ = best(omit)
            deletion.append(float(possible))
        output.append(dict(peak=float(v), step=float(x), fixed=fixed[k],
                           lowest_omission_max=min(deletion),
                           positives=" ".join(map(str, sorted(r.ids[4] for r in work if r.y)))))
    write(out/"profiles.csv", output)
    want = [r._replace(y=int(r.ids[4] in WINNER)) for r in rows]
    for day in {r.day for r in rows}:
        assert sum(r.y for r in want if r.day == day) == sum(r.y for r in rows if r.day == day)
    fitted = list(forecasts(want))
    x, v, _ = best(fitted)
    assert abs(float(v)-tops.max()) < 1e-12 and abs(score(fitted)[2]-fixed.max()) < 1e-12
    print("refitted witness", score(fitted), float(x), float(v))
    return x


if __name__ == "__main__":
    source, out = map(Path, sys.argv[1:])
    rows, *_ = panel(load(source))
    scan(rows, out)
