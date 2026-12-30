"""Outward probability bounds for the two clocks on their quarter-second grid."""
from collections import defaultdict
from decimal import Decimal, localcontext
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel import Panel, setup
from probes import hazard, second

UNIT = 1 << 192
S = 10**14
REPORT = 10**9


def up(x, den):
    return -(-x//den)


def exact(x):
    a, b = float(x).as_integer_ratio()
    assert a >= 0 and UNIT % b == 0
    return a*(UNIT//b)


@lru_cache(50000)
def cdf(h):
    assert 0 <= h <= 10000*UNIT**2
    if h == 0:
        return 0, 0
    with localcontext() as ctx:
        ctx.prec = 60
        x = Decimal(h)/Decimal(UNIT**2)
        n = int((1-(-x).exp())*S)
    return max(0, n-1), min(S, n+2)


def quarters(grid):
    """Accumulate exact binary64 inputs on a common integer grid."""
    t, r = grid
    assert t[0] == 0 and t[-1] == 15 and len(r) == 2
    points = [0]
    x = y = 0
    w, c = [cdf(0)], [cdf(0)]
    for stop, u, v in zip(t[1:], *r, strict=True):
        b, du, dv = exact(stop), exact(u), exact(v)
        assert b > points[-1]
        while points[-1] < b:
            a = points[-1]
            end = min(b, len(w)*(UNIT//4))
            x += du*(end-a)
            y += dv*(end-a)
            if end % (UNIT//4) == 0:
                w.append(cdf(x))
                c.append(cdf(y))
            points.append(end)
    assert len(w) == len(c) == 61
    return w, c


def mass(grid):
    F, G = quarters(grid)
    w, W = F[-1]
    c, C = G[-1]
    assert min(w, c) > 0 and max(W, C) < S
    d = S*(w+c)-w*c
    D = S*(W+C)-W*C
    # C-only mass, available even with no shared checkpoint constraints.
    solo = c*(S-W)*REPORT//D
    out = [solo]
    f, g = -np.expm1(-hazard(grid, np.arange(61)/4))
    denom = f[-1]+g[-1]-f[-1]*g[-1]
    assert abs(solo/REPORT-(1-f[-1])*g[-1]/denom) < 2e-9
    for step in (4, 1):
        lower = upper = 0
        for b in range(step, 61, step):
            a = b-step
            lower += (S-F[b][1])*max(0, G[b][0]-G[a][1])
            upper += (S-F[a][0])*(G[b][1]-G[a][0])
        lo, hi = lower*REPORT//D, up(upper*REPORT, d)
        # Separate floating check through integrated rates at all grid points.
        x = np.sum((1-f[step::step])*np.diff(g[::step]))/denom
        y = np.sum((1-f[:-step:step])*np.diff(g[::step]))/denom
        assert -1e-12 <= x-lo/REPORT < 2e-9
        assert -1e-12 <= hi/REPORT-y < 2e-9
        out.extend([lo, hi])
    return out


def summarize(panel, grids, omit):
    rows = defaultdict(list)
    for key, pair in grids.items():
        k = panel.cases[key]
        if k.y is None:
            continue
        a, b = [mass(g) for g in pair]
        assert max(abs(x-y) for x, y in zip(a, b)) < 3
        vals = [op(x, y) for op, x, y in zip((min, min, max, min, max), a, b)]
        rows[k.date, k.cue].append((k.y, *vals))
    print(panel.name, "without", omit or "none", "units", REPORT)
    print("date arm resolved C solo 1s_low 1s_high .25s_low .25s_high 1s_excess .25s_excess")
    for cue in (1, 0):
        total = []
        def show(label, group):
            n = len(group)
            y, *values = map(sum, zip(*group))
            verdict = [int(v-y*REPORT > n*(REPORT//10**6)) for v in (values[1], values[3])]
            print(label, "joined" if cue else "plain", n, y, *values, *verdict)
        for date in sorted(panel.study.dates):
            if rows[date, cue]:
                total.extend(rows[date, cue])
                show(date, rows[date, cue])
        show("all", total)
        if not omit:
            expect = ((262, 98), (544, 323)) if panel.name == "original" else ((266, 100), (553, 326))
            assert (len(total), sum(v[0] for v in total)) == expect[1-cue]


if __name__ == "__main__":
    args = setup()
    for name in ("original", "both", "s01-time"):
        with TemporaryDirectory() as tmp:
            panel = Panel(args, Path(tmp), name)
            for omit in (None, "061"):
                grids = panel.clocks(omit)
                # There were no observable no-onset refresh constraints.
                # Never label "solo" as the full strip result on changed data.
                assert not second(panel)
                summarize(panel, grids, omit)
