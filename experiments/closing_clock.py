"""T-826. S01 W01 trigger sensitivity. Python 3.10+, no external packages."""
from collections import Counter
from itertools import accumulate, pairwise
from pathlib import Path
from runpy import run_path
from statistics import mean
import sys

MS = 10_000  # 0.1 microsecond units match closing.py's seven decimal places
LIMIT = 100 * MS


def crossing(gaps):
    # Number of gaps through the trigger. Add one for the click number.
    return next((k for k, g in enumerate(gaps, 1) if k >= 8 and g >= LIMIT), 0)


def phases(gaps, step):
    ticks = list(accumulate(gaps, initial=0))
    cuts = sorted({(-t) % step for t in ticks} | {step})
    widths = Counter()
    for a, b in pairwise(cuts):
        # All quantized timestamps are constant throughout [a,b).
        clock = ((t + a) // step * step for t in ticks)
        widths[crossing(y - x for x, y in pairwise(clock))] += b - a
    assert sum(widths.values()) == step
    return widths


def compare(calls, ms):
    step = ms * MS
    rows = []
    for i, (day, gaps, pace) in enumerate(calls, 1):
        g = [round(x * MS * 1000) for x in gaps]
        k = crossing(g)
        dist = phases(g, step)
        stable = set(dist) == {k}
        # An earlier gap can reach 100 iff it exceeds 100 minus a grid step.
        # The original crossing cannot fall below 100 on a divisor grid.
        assert LIMIT % step == 0
        assert stable == all(x <= LIMIT - step for x in g[7:k-1 if k else None])
        rounded = crossing((x + step // 2) // step * step for x in g)
        rows.append((day, gaps, pace, k, dist, stable, rounded))
        if ms == 10 and (not stable or (k and len(g) - k > 2)):
            print(day, i, 'original click', k+1 if k else '-',
                  'click or 0 : width in ms',
                  {j+1 if j else 0: n/MS for j, n in sorted(dist.items())},
                  'total clicks', len(g)+1)

    print(ms, 'ms: date eligible issued hits invariant new-possible gap-round-same'
          ' E[issued] E[hits] matched correct expected')
    by_date = {}
    for day in sorted({r[0] for r in rows}):
        group = [r for r in rows if r[0] == day]
        issued = hits = fixed = added = same = forecasts = good = 0
        observed = []
        expected = []
        for _, g, pace, k, dist, stable, rounded in group:
            forecasts += step - dist[0]
            good += sum(n for j, n in dist.items() if j and len(g)-j <= 2)
            if not k:
                added += not stable
                continue
            issued += 1
            hits += len(g)-k <= 2
            same += rounded == k
            if not stable:
                continue
            fixed += 1
            peers = []
            for _, h, other, _, outcomes, _, _ in group:
                if len(h) < k or any(0 < j <= k for j in outcomes):
                    continue
                dt, dp = abs(sum(g[:k])-sum(h[:k])), abs(pace-other)
                if dt <= .100 and dp <= .010:
                    peers.append((dt + 4*dp, len(h)-k <= 2))
            if peers:
                observed.append(len(g)-k <= 2)
                nearest = sorted(peers, key=lambda p: p[0])[:3]
                expected.append(mean(hit for _, hit in nearest))
        by_date[day] = (len(group), issued, hits, fixed, added, same,
                        forecasts/step, good/step, len(observed), sum(observed), sum(expected))
    total = tuple(map(sum, zip(*by_date.values())))
    for day, vals in [*by_date.items(), ('ALL', total)]:
        print(day, *(round(x, 4) for x in vals))
    assert total[:3] == (115, 74, 71)
    for day, v in by_date.items():
        print('without', day, total[3]-v[3], '/', total[1]-v[1])


if __name__ == '__main__':
    replay = run_path(str(Path(__file__).with_name('closing.py')))
    source = list(replay['calls']('dominica', Path(sys.argv[1])))
    for grid in (1, 5, 10):
        compare(source, grid)
