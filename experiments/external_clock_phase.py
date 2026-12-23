"""Post hoc external clock sensitivity. Pass the same data root as for the score."""
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from itertools import pairwise, product
from math import log
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace


path = Path(__file__).with_name("external_clock.py")
if (not __debug__ or path.is_symlink() or path.stat().st_size > 100_000 or
        sha256(path.read_bytes()).hexdigest() !=
        "4c3bb23ac0563945b56c6561f967e76f977663d38cea92fb6f809ba1c26ab894"):
    raise ValueError("Check assertions and external_clock.py")
lib = SimpleNamespace(**runpy.run_path(str(path)))
sweep = lib.sweep
MS, STEP = sweep.MS, sweep.STEP


def train(streams):
    fit = lib.model.Fit()
    for stream in streams:
        for c in sweep.cells(stream, outcomes=True):
            fit.add(c.keys, c.weight, c.m, c.x, c.n, c.k)
    fit.freeze()
    return fit


def tick(c, fit):
    # Sum computed binary floating-point gains as exact rationals.
    gain = F(fit.issue(c.keys, c.m, c.x)(c.n, c.k).gain) if c.m and c.n else F(0)
    return gain, int(c.m > 0), 1


def total(rows):
    return tuple(map(sum, zip(*rows)))


def curve(stream, fit):
    """Fold [lo,hi) onto phases. Keep the final allowed instant separately."""
    stop = stream[0] - STEP
    assert stop >= 4400*MS
    r = stop % STEP
    changes = {0: (0, 0, 0)}
    integral = (0, 0, 0)
    for c in sweep.cells(stream, outcomes=True):
        row = tick(c, fit)
        integral = total([integral, tuple((c.hi-c.lo)*v for v in row)])
        a, p = divmod(c.lo, STEP)
        b, q = divmod(c.hi, STEP)
        # Multiplicity b-a + [h<q] - [h<p]. Add jumps only after phase zero.
        for h, delta in ((0, b-a+(q > 0)-(p > 0)), (p, int(p > 0)), (q, -int(q > 0))):
            if delta:
                change = tuple(delta*v for v in row)
                changes[h] = total([changes.get(h, (0, 0, 0)), change])
    changes = {h: v for h, v in changes.items() if any(v)}
    a, b = [sweep._Marks(stream[1], role) for role in (0, 1)]
    last = sweep.Cell(F(1), *sweep._state(a, b, stop, 0, True), stop, stop)
    result = changes, r, tick(last, fit)
    assert total(tuple((hi-lo)*v for v in rows[0])
                 for lo, hi, _, rows in grids([result])) == integral
    return result


def grids(curves):
    """Yield left, right, includes-left and one (D,E,W) per stream.

    A singleton includes both endpoints. All intervals exclude their right end.
    """
    atoms = {r for _, r, _ in curves}
    cuts = {0, 100*MS, STEP} | atoms | {h for jumps, _, _ in curves for h in jumps}
    values = [(0, 0, 0)] * len(curves)
    for h, end in pairwise(sorted(cuts)):
        for i, (jumps, _, _) in enumerate(curves):
            if h in jumps:
                values[i] = total([values[i], jumps[h]])
        if h in atoms:
            yield h, h, True, tuple(total([v, last]) if h == r else v
                                    for v, (_, r, last) in zip(values, curves, strict=True))
        yield h, end, h not in atoms, tuple(values)


def synthetic():
    lib.synthetic()
    fit = train([sweep.latent()])
    streams = [sweep.latent()]
    for r in (0, 1, 100*MS, STEP-1):
        for end in (4600*MS+r, 5200*MS+r):
            streams.append((end, {1: ("a", 0, (end-500*MS, end-350*MS)),
                                  2: ("b", 1, (end-199*MS, end))}))
    for lo, hi, closed, rows in grids([curve(s, fit) for s in streams]):
        for h in ({lo} if closed else set()) | {F(lo+hi, 2)}:
            for (end, rec), expected in zip(streams, rows, strict=True):
                a, b = [sweep._Marks(rec, role) for role in (0, 1)]
                t = 4400*MS + h
                result = (0, 0, 0)
                while t <= end-STEP:
                    c = sweep.Cell(F(1), *sweep._state(a, b, t, 0, True), t, t)
                    result = total([result, tick(c, fit)])
                    t += STEP
                assert result == expected
    curves = [curve(s, fit) for s in streams[:3]]
    options = [[rows[0] for _, _, _, rows in grids([c])] for c in curves]
    exhaustive = [rate(total(rows)) for rows in product(*options)]
    for choose in (min, max):
        assert rate(optimum(curves, choose)) == choose(exhaustive)
    print("Phase folding, short clocks, ties, midpoints and free phases passed")


def rate(row):
    d, _, w = row
    return F(18000*d, w)


def optimum(curves, choose):
    """Optimize D/W. For tied D at fixed W, choose the same extreme of E."""
    best = {0: (0, 0)}
    for c in curves:
        options = {}
        for _, _, _, ((d, e, w),) in grids([c]):
            options[w] = choose(options.get(w, (d, e)), (d, e))
        joined = {}
        for w, (d, e) in best.items():
            for n, (g, x) in options.items():
                pair = d+g, e+x
                joined[w+n] = choose(joined.get(w+n, pair), pair)
        best = joined
    return choose(((d, e, w) for w, (d, e) in best.items() if w), key=rate)


def show(label, pieces, test, detail=False):
    runs = []
    for lo, hi, closed, rates, pooled in pieces:
        if test(rates, pooled):
            if runs and runs[-1][1] == lo and (closed or runs[-1][3]):
                runs[-1][1], runs[-1][3] = hi, hi == lo
            else:
                runs.append([lo, hi, closed, lo == hi])
    print(label, "runs", len(runs), "ms", Decimal(sum(b-a for a, b, *_ in runs))/MS)
    if detail:
        for a, b, left, right in runs:
            print("  ", "[" if left else "(", Decimal(a)/MS, Decimal(b)/MS,
                  "]" if right else ")")


def report(streams):
    fit = train(streams[k] for k in lib.EARLIER)
    dates = {d: v for d, v in lib.dates(streams).items() if d not in lib.EARLIER}
    names = sorted({n for group in dates.values() for n in group})
    curves = {n: curve(streams[n], fit) for n in names}
    panels = {"later": lib.LATER, "May": lib.MAY,
              "May-a": ["140a", "143"], "May-b": ["140b", "143"]}
    for a, b in ("ba", "ab", "bb"):
        panels[a+b] = ["091"+a, "097a", "100"+b] + lib.LATER[3:]

    def summarize(by_date):
        rates = {d: rate(row) for d, row in by_date.items()}
        pooled = {k: total(by_date[d] for d in group) for k, group in panels.items()}
        for k, group in panels.items():
            rates[k] = sum(rates[d] for d in group)/len(group)
        return rates, pooled

    pieces = []
    for lo, hi, closed, rows in grids(list(curves.values())):
        by_file = dict(zip(names, rows, strict=True))
        by_date = {d: total(by_file[n] for n in group) for d, group in dates.items()}
        pieces.append((lo, hi, closed, *summarize(by_date)))
        if closed and lo in (0, 100*MS):
            print("Grid ms", lo//MS, {k: float(pieces[-1][3][k]) for k in panels})
    print("Phase pieces", len(pieces), "singletons", sum(a == b for a, b, *_ in pieces))
    for k in [*dates, *panels]:
        show(k, pieces, lambda rates, _: rates[k] > 0, k in panels or k.startswith("14"))
    for group in (["later", "May"], ["later", "140", "143"], ["140", "143"],
                  ["ba", "May"], ["ab", "May"], ["bb", "May"], list(panels),
                  ["later", "May", "May-a"], ["later", "May", "May-b"]):
        show("+".join(group), pieces, lambda r, _: all(r[k] > 0 for k in group), True)

    def substantial(r, pooled):
        d, e, _ = pooled["later"]
        return r["later"] > 0 and d >= log(2) and 1000*d >= e

    show("Later practical", pieces, substantial, True)
    both = [p for p in pieces if p[3]["later"] > 0 and p[3]["May"] > 0]
    show("Later practical with positive May", both, substantial, True)
    if both:
        rows = [p[4]["later"] for p in both]
        print("Both positive, later maxima D and 1000D/E",
              float(max(d for d, e, w in rows)), float(max(1000*d/e for d, e, w in rows)))

    for choose in (min, max):
        chosen = {d: optimum([curves[n] for n in group], choose) for d, group in dates.items()}
        rates, _ = summarize(chosen)
        print("Free phase per file", choose.__name__, {k: float(v) for k, v in rates.items()})
        # One consistent choice across overlapping views, optimizing May tags separately.
        assert sorted(dates["140a"] + dates["140b"]) == dates["140"]
        chosen["140"] = total([chosen["140a"], chosen["140b"]])
        rates, pooled = summarize(chosen)
        print("Simultaneous example, smallest and largest date rates",
              float(min(map(rate, chosen.values()))), float(max(map(rate, chosen.values()))))
        for k, (d, e, w) in pooled.items():
            print(k, "rate, D, 1000D/E", float(rates[k]), float(d), float(1000*d/e))


if __name__ == "__main__":
    synthetic()
    if len(sys.argv) > 1:
        report(lib.reader.load(sys.argv[1]))
