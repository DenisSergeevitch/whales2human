"""Simulate cue and return credit on fixed timing templates. Python 3.15."""
import csv
import gzip
import hashlib
import math
import random
from bisect import bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
from functools import cache
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "marmoset-call-again/cage-kinds.csv.gz"
DIGEST = "8451a78dee4c176cc022f2b9c8e83aaeaecde6768a4ecfe10f15dd598dd7338d"
DRAWS = 4000
# label policy, chance of delaying all starts given cue, private foresight
CELLS = [(mode, 0, False) for mode in ("clean", "iid", "run", "break", "checkX", "checkY")]
CELLS += [(mode, d, False) for mode in ("clean", "run", "checkX") for d in (.25, .125)]
CELLS += [(mode, 0, True) for mode in ("clean", "checkX")]


def read():
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("unexpected S2627C extract")
    streams = defaultdict(list)
    with gzip.open(SOURCE, "rt", newline="") as src:
        for i, row in enumerate(csv.DictReader(src), 2):
            start, end = Decimal(row["start_s"]), Decimal(row["end_s"])
            assert start.is_finite() and end.is_finite() and start <= end
            key = int(row["pair"]), row["setting"], int(row["animal"])
            streams[key].append((end, i, start))
    return streams


def count(times, lo, hi):
    return bisect_right(times, hi) - bisect_right(times, lo)


def history(t, start, own, mate):
    earlier = count(own, t - 10, t) - (start > t - 10)
    return earlier > 0, count(mate, t - 10, t) > 0


def matches(streams):
    funnel, rows = Counter(), []
    for (pair, setting, b), events in sorted(streams.items()):
        own = sorted(s for _, _, s in events)
        mate = sorted(s for _, _, s in streams.get((pair, setting, 3-b), []))
        lo, hi = min(own + mate) + 10, max(own + mate) - 2
        ends = sorted(t for t, _, _ in events)
        pending = {}
        last = None
        for t, i, start in sorted(events):
            funnel["calls"] += 1
            if not lo <= t <= hi:
                funnel["edge"] += 1
            elif bisect_right(own, t) > bisect_right(ends, t):
                funnel["active"] += 1
            elif last is not None and start <= last + 2:
                funnel["guard"] += 1
            else:
                last = t
                flags = history(t, start, own, mate)
                m = count(own, t, t + 2)
                funnel["retained"] += 1
                funnel["retained hits"] += m > 0
                if flags in pending:
                    j, n = pending.pop(flags)
                    rows.append((pair, .05 if flags[0] else .10, n, m, j, i))
                else:
                    pending[flags] = i, m
        funnel["odd"] += len(pending)
    return funnel, rows


def joint(p, m, mode, delay, oracle):
    """Distribution of observed (cue, any return) for one copy."""
    if oracle and m:
        p /= 2
    q = 0 if mode == "clean" else .04
    out = Counter()
    for cue, pc in [(False, 1-p), (True, p)]:
        for flipped, pe in [(False, 1-q), (True, q)]:
            x = cue or (flipped and mode != "checkX")
            if mode == "iid":
                missed = q**m if m else 1
            elif mode == "break":
                missed = q
            elif mode == "checkY":
                missed = 0
            else:
                missed = int(flipped)
            hit = (m > 0) * (1-missed) * (1-delay*cue)
            out[x, True] += pc * pe * hit
            out[x, False] += pc * pe * (1-hit)
    return out


def votes(p, n, m, cell):
    a, b = (joint(p, k, *cell) for k in (n, m))
    return (a[1, 0]*b[0, 1] + b[1, 0]*a[0, 1],
            a[1, 1]*b[0, 0] + b[1, 1]*a[0, 0])


@cache
def threshold(total):
    """Least F with exact upper tail <= 1/20. Impossible for total < 5."""
    tail = 0
    for f in range(total, -1, -1):
        tail += math.comb(total, f)
        if 20*tail > 2**total:
            return f+1


def wilson(n):
    z, p = 1.96, n / DRAWS
    c = p + z*z/(2*DRAWS)
    r = z*math.sqrt((p*(1-p)+z*z/(4*DRAWS))/DRAWS)
    return tuple(100*x/(1+z*z/DRAWS) for x in (c-r, c+r))


def simulate(groups, cell, omit):
    rng = random.Random(901)
    diffs = Counter()
    ef = er = 0.
    totals = [[0, 0, 0, 0] for _ in range(DRAWS)]
    for (pair, p, n, m), size in sorted(groups.items()):
        a, b = votes(p, n, m, cell)
        diffs[pair] += size*(a-b)
        ef += size*a
        er += size*b
        if not (a or b):
            continue
        for draw in totals:
            f = rng.binomialvariate(size, a)
            r = rng.binomialvariate(size-f, b/(1-a))
            draw[0] += f
            draw[1] += r
            if pair != omit:
                draw[2] += f
                draw[3] += r
    results = []
    for i in (0, 2):
        decisions = sum(v[i] >= threshold(v[i]+v[i+1]) for v in totals)
        results.append((decisions, *wilson(decisions)))
    return ef, er, diffs, results


def main():
    funnel, rows = matches(read())
    print(dict(funnel))
    sizes = Counter(row[0] for row in rows)
    omit = min(sizes, key=lambda a: (-sizes[a], a))
    groups = Counter(row[:4] for row in rows)
    print("cage: matched pairs / snippets with returns")
    for pair in sorted(sizes):
        hits = sum((n > 0)+(m > 0) for k, _, n, m, *_ in rows if k == pair)
        print(pair, sizes[pair], hits)
    print("total", len(rows), sum((n > 0)+(m > 0) for _, _, n, m, *_ in rows))
    print("example (pair, p, m1, m2, CSV lines):", next(r for r in rows if r[2] and r[3]))
    print(f"mode delay oracle | E F, R, neither | decisions/{DRAWS} [95% MC %], all then excluding {omit}")
    for cell in CELLS:
        ef, er, diffs, results = simulate(groups, cell, omit)
        print(*cell, f"| {ef:.5f} {er:.5f} {len(rows)-ef-er:.5f}",
              *(f"| {n} [{lo:.2f},{hi:.2f}]" for n, lo, hi in results))
        print("  E(F-R) by cage:", *(f"{diffs[k]:.4f}" for k in sorted(sizes)))


if __name__ == "__main__":
    main()
