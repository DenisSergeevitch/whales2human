"""A second real W decision. No latent losing clock may be replaced."""
from collections import Counter
from decimal import Decimal
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel import Panel, setup
from probes import hazard
from bounds import quarters, S, UNIT, up, exact, cdf


def candidates(panel):
    """Apply the selection directly on the decimal-clock reader."""
    assert all(c.focal in (0, 1) for c in panel.study.codas)
    result = {}
    for key, k in panel.cases.items():
        s = k.t+1
        nxt = k.next
        if not nxt or nxt.t > s+9:
            result[key] = "no9"
            continue
        if not nxt.focal:
            result[key] = "Cfirst"
            continue
        t = nxt.t+1
        extra = [v for v in k.home.codas if nxt.t <= v.t <= t and v is not nxt]
        if any(not v.focal for v in extra):
            result[key] = "CbyT"
            continue
        other = panel.cases.get(nxt.line)
        if not other:
            result[key] = "ineligible"
            continue
        assert not other.cue
        end = k.home.t[-1]
        first_c = next((v.t-s for v in k.home.codas if s < v.t <= s+15 and not v.focal), None)
        result[key] = nxt.line, nxt.t-s, len(extra), end > t, end >= s+15, other.y is not None, first_c
    return result


def rescan(panel):
    """Independent reconstruction from the integer-clock reader's own marks."""
    out = {}
    q = panel.q
    for rows in panel.groups.values():
        starts = sorted(rows)
        for x in starts:
            line = x[1]
            if line not in panel.rows_by_id:
                continue
            s = x[0]+q.T
            after = [p for p in starts if p[0] > s]
            if not after or after[0][0]-s > 9*q.T:
                out[line] = "no9"
            elif after[0][2] != 1:
                out[line] = "Cfirst"
            else:
                time, key = after[0][:2]
                t = time+q.T
                if any(p[2] != 1 and p[0] <= t for p in after):
                    out[line] = "CbyT"
                elif key not in panel.rows_by_id:
                    out[line] = "ineligible"
                else:
                    row = panel.rows_by_id[key]
                    assert not row[2]
                    first_c = next((Decimal(r[0]-s)/q.T for r in after
                                    if r[2] != 1 and r[0]-s <= 15*q.T), None)
                    out[line] = (key, Decimal(time-s)/q.T, sum(r[0] <= t for r in after[1:]),
                                 starts[-1][0] > t, starts[-1][0] >= s+15*q.T, row[5] is not None, first_c)
    return out


def aging(left, right, delta):
    tt = np.unique(np.r_[left[0], right[0]+delta, delta, 15.])
    tt = tt[(delta <= tt) & (tt <= 15)]
    h = hazard(left, tt)
    h -= h[:, :1].copy()
    new = hazard(right, tt-delta)
    # C needs the same integrated hazard on the common horizon.
    assert abs(h[1]-new[1]).max() < 1e-9
    return abs(h[0]-new[0]).max(), abs(h[1]-new[1]).max()


def test_bins(grid, second, r, wait, law, reverse):
    """Forbidden C mass from both the selected bins and their complement."""
    pi = law[1]
    n = pi.shape[1]
    raw = lambda x: -np.expm1(-hazard(grid, x))
    w, c = raw(15.)
    k = min(n-1, int(n*raw(r)[0]/w))
    allowed = sorted(set(pi[:, k]))
    cutoff = raw(10.)[1]/c
    if reverse:
        # Explicit union over every absent C column in this W bin.
        v = np.arange(n)
        free = np.clip(v+1-cutoff*n, 0., 1.)
        def uncovered(cols):
            keep = free.copy()
            keep[cols] = 0.
            return c*sum(keep)/n
        forbidden = uncovered(allowed)
        assert uncovered(v) == 0.  # independent ranks on the same grid
    else:
        used = sum(max(0., (i+1)/n-max(cutoff, i/n)) for i in allowed)
        forbidden = c*(1-cutoff-used)
    delay = r+1
    error = aging(grid, second, delay)
    prob = forbidden / (1-raw(delay)[1])
    assert min(prob, 1-prob) >= -1e-12
    if wait is None:
        return error, prob, None, None
    col = min(n-1, int(n*raw(wait)[1]/c))
    ok = col in allowed
    # Closed neighborhoods on the original 15 s horizon.
    def cells(x, i):
        a = raw(max(0., x-.01))[i]/(w, c)[i]
        b = raw(min(15., x+.01))[i]/(w, c)[i]
        return set(np.nonzero((np.arange(n)+1 >= n*a) & (np.arange(n) <= n*b))[0])
    x, y = cells(r, 0), cells(wait, 1)
    near = bool(y.intersection(pi[:, sorted(x)].ravel()))
    assert not ok or near
    return error, prob, int(ok), int(near)


def rank_at(grid, wait, side, total):
    """Enclose a rank at an exact decimal wait. Return lower and upper
    endpoints of 2,048 times that rank as integer ratios.
    """
    a, b = wait.as_integer_ratio()
    stop = a*UNIT
    t, rates = grid
    start = integral = 0
    for edge, value in zip(t[1:], rates[side], strict=True):
        end = min(exact(edge)*b, stop)
        integral += exact(value)*(end-start)
        start = end
        if end == stop:
            break
    lo, hi = cdf(integral//b)[0], cdf(up(integral, b))[1]
    return (2048*lo, total[1]), (2048*hi, total[0])


def check_cells(grid, r, wait, law):
    """Check the actual forbidden tail separately from the uniform test L."""
    f, g = quarters(grid)
    def cell(x, side):
        low, high = rank_at(grid, x, side, (f, g)[side][60])
        if high[0] == 0:
            return 0  # F(r)=0 is already a marginal support failure
        i = low[0]//low[1]
        assert 0 <= i < 2048 and low[0] > i*low[1] and high[0] < (i+1)*high[1]
        return i
    pi = law[1]
    allowed = set(map(int, pi[:, cell(r, 0)]))
    # Each allowed column starts no earlier than j*c_low/2048.
    c, C = g[60]
    h, H = g[40]
    used = sum(max(0, (j+1)*C-max(j*c, 2048*h)) for j in allowed)
    tail = max(0, c-H-up(used, 2048))
    lower = tail*S//(S-g[4][0])
    if wait is None:
        return lower, None, None
    fits = int(cell(wait, 1) in allowed)
    def region(x, side):
        total = (f, g)[side][60]
        a = rank_at(grid, max(Decimal(0), x-Decimal(".01")), side, total)[0]
        b = rank_at(grid, min(Decimal(15), x+Decimal(".01")), side, total)[1]
        return list(range(max(0, up(*a)-1), min(2048, b[0]//b[1]+1)))
    wcols, ccols = region(r, 0), region(wait, 1)
    near = int(bool(set(ccols).intersection(pi[:, wcols].ravel())))
    return lower, fits, near


def positive(grid, r, side):
    """Was the rate positive in the entire open 20 ms interval?"""
    t, rates = grid
    a, b = r-Decimal(".01"), r+Decimal(".01")
    return all(v > 0 for left, right, v in zip(t[:-1], t[1:], rates[side], strict=True)
               if Decimal.from_float(float(left)) < b and a < Decimal.from_float(float(right)))


def limits(grid):
    """All probability bounds use units S. Ratios use the same output scale."""
    f, g = quarters(grid)
    w, c = f[60][1], g[60][1]
    tail = g[60][0]-g[40][1]-up(3*c, 2048)
    if tail <= 0:
        return 0, S, S
    L = tail*S//(S-g[4][0])
    ind = up(f[36][1]*(S-g[4][0]), S)
    any_law = up(w*c, L)
    return L, ind, any_law


def support(panel, grids):
    events = candidates(panel)
    assert events == rescan(panel)
    print(panel.name, "first_line second_line date extra_W long resolved C_return fits plus_minus_10ms",
          "min_forbidden bin_lower actual_forbidden W_change C_error W_positive C_positive")
    counts = {date: Counter() for date in panel.study.dates}
    params = {}
    for key, item in sorted(events.items()):
        k = panel.cases[key]
        pair = grids[key]
        a, b = [limits(v) for v in pair]
        L, independent, any_law = min(a[0], b[0]), max(a[1], b[1]), max(a[2], b[2])
        tally = counts[k.date]
        tally["anchors"] += 1
        tally["positive"] += int(L > 0)
        params[key] = (k.date, L, independent, any_law, False)
        if isinstance(item, str):
            tally[item] += 1
            continue
        other, r, extra, seen, long, resolved, wait = item
        flag = "supported" if seen else "end"
        tally[flag] += 1
        if not seen:
            continue
        params[key] = (k.date, L, independent, any_law, True)
        vals = [test_bins(v, u, float(r), None if wait is None else float(wait), panel.law, j)
                for j, (v, u) in enumerate(zip(pair, grids[other]))]
        (dw, dc), p, exact, near = vals[0]
        assert np.max(abs(np.subtract((dw, dc), vals[1][0]))) < 1e-9
        assert abs(p-vals[1][1]) < 1e-9 and (exact, near) == vals[1][2:]
        assert p >= L/S-1e-10
        checks = [check_cells(v, r, wait, panel.law) for v in pair]
        assert all(v[1:] == (exact, near) for v in checks)
        by_bin = min(v[0] for v in checks)
        assert by_bin/S <= p+1e-10
        wp = all(positive(v, r, 0) for v in pair)
        cp = wait is not None and all(positive(v, wait, 1) for v in pair)
        zero = all(hazard(v, float(r))[0] == 0 for v in pair)
        tally.update({"long": long, "resolved": resolved, "extra": extra > 0,
                      "forbidden": L > 0, "by_bin": by_bin > 0, "finite": wait is not None,
                      "fits": exact or 0, "near": near or 0, "W_zero_cdf": zero,
                      "W_positive": wp, "positive_L": wp and L > 0, "both_positive": wp and cp,
                      "positive_fit": int(wp and cp and exact), "positive_near": int(wp and cp and near)})
        print(key, other, k.date, extra, int(long), int(resolved), int(wait is not None),
              '-' if exact is None else exact, '-' if near is None else near,
              f"{L//10**6/1e8:.8f}", f"{by_bin//10**6/1e8:.8f}",
              f"{p:.8f}", f"{dw:.6g}", f"{dc:.3g}", int(wp), '-' if wait is None else int(cp))
    labels = ("anchors no9 Cfirst CbyT ineligible end supported positive forbidden "
              "extra long resolved finite fits near by_bin W_zero_cdf W_positive positive_L "
              "both_positive positive_fit positive_near").split()
    print("date", *labels)
    for date, t in counts.items():
        assert t["anchors"] == sum(t[k] for k in labels[1:7])
        print(date, *(t[k] for k in labels))
    for mode, omit in (("all", None), ("without061", "061")):
        print(mode, *(sum(t[k] for d, t in counts.items() if d != omit) for k in labels))
        use = [v for v in params.values() if v[0] != omit]
        n = sum(t[-1] for t in use)
        free = sum(t[1] == 0 for t in use)
        print("lower mixing weights", mode, "units", S, "unbounded", free)
        for j, label in ((2, "independent"), (3, "arbitrary")):
            # Maximal expected count under these sufficient per-origin limits.
            cap = [v[j] for v in use if v[1] > 0]
            def insufficient(x):
                return free*S+sum(min(S, up(x*q, S)) for q in cap) < n*S
            if not insufficient(0):
                print(label, 0)
                continue
            lo, hi = 0, S
            while hi-lo > 1:
                mid = (lo+hi)//2
                if insufficient(mid):
                    lo = mid
                else:
                    hi = mid
            print(label, lo, "even full weight fails", insufficient(S))


if __name__ == "__main__":
    args = setup()
    for name in ("original", "both", "s01-time"):
        with TemporaryDirectory() as tmp:
            panel = Panel(args, Path(tmp), name)
            support(panel, panel.clocks())
