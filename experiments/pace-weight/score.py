"""Rebuild T-2930 and vary only the share given to track A. See plan.md."""
import csv
import sys
from collections import Counter
from datetime import timedelta
from itertools import combinations
from math import copysign, fsum
from pathlib import Path

import numpy as np
from scipy.optimize import linear_sum_assignment

PARENT = Path(__file__).resolve().parents[1] / "forward-pace"
sys.path.insert(0, str(PARENT))
from tracks import FILES, issue, match, read, verify


def slope(residual, d):
    return 100 * (copysign(1, residual) * d if residual else -abs(d))


def rebuild():
    verify()
    counts, shifts = Counter(), Counter()
    sent, options = {}, {}
    for name in FILES:
        files = read(name)
        issues, count = issue(name, files)
        counts.update(count)
        for t in sorted({i.t for i in issues}):
            prefix = {u: g for u, g in files.items() if u <= t}
            expected = [i for i in issues if i.t == t]
            for sample in (prefix, {**prefix, t + timedelta(seconds=600): files[t]}):
                assert [i for i in issue(name, sample)[0] if i.t == t] == expected
        for i in issues:
            status, y = match(i, files)
            sent[i] = status, y
            counts[status] += 1
            for shift in (-60, 60):
                shifts[shift] += match(i, files, shift=shift) != (status, y)
            if y is None:
                continue
            limit = abs(i.b.best[0] - y.best[0])
            options[i] = [w for u, g in files.items() if 720 < (u-i.t).total_seconds() < 5400
                          for w in g if w.best and abs(w.best[0] - i.b.best[0]) <= limit]
    print("Tracks", sum(counts.values()) - len(sent), dict(counts))
    print("Changed follow-ups by shift (seconds)", dict(shifts))
    with (PARENT / "results/decisions.csv").open() as f:
        known = {(r["deployment"], int(r["B"])): r for r in csv.DictReader(f)}
    assert len(known) == len(sent) == 386 and len(options) == 165
    for i, (status, y) in sent.items():
        r = known[i.key]
        assert (int(r["A"]), r["status"], r["target"], r["date"]) == (
            i.a.line, status, str(y.line) if y else "", str(i.t.date()))
    return sent, options


def arrays(rows, sent):
    return (np.array([sent[i][1].log - i.forecasts()[0] for i in rows]),
            np.array([i.a.log - i.c for i in rows]))


def gain(r, d, w):
    return 100 * (abs(r) - abs(r - w*d))


def optimum(r, d, mass):
    bends = r[d != 0] / d[d != 0]
    weights = np.unique(np.clip(np.r_[0., bends, .2], 0, .2))
    scores = gain(r, d, weights[:, None]) @ mass
    k = np.flatnonzero(scores >= scores.max() - 1e-12)[0]
    return weights[k], scores[k]


def bounds(rows, sent, options):
    cols = sorted({(i.name, w.line) for i in rows for w in options[i]})
    cost = np.full((len(rows), len(cols)), np.nan)
    for j, i in enumerate(rows):
        for w in options[i]:
            cost[j, cols.index((i.name, w.line))] = slope(
                w.log - i.forecasts()[0], i.a.log - i.c)
    for sign in (1, -1):
        ix, sel = linear_sum_assignment(np.where(np.isnan(cost), np.inf, sign*cost))
        assert len(ix) == len(rows)
        changed = [f"{i.name}/{i.b.line}->{cols[k][1]}" for i, k in zip(rows, sel)
                   if sent[i][1].line != cols[k][1]]
        print("slope", "min" if sign == 1 else "max", f"{cost[ix, sel].mean():+.8f}",
              "changed B->target", *changed)


def diagnose(rows, sent, options):
    r, d = arrays(rows, sent)
    slopes = np.array([slope(x, z) for x, z in zip(r, d)])
    dates = np.array([str(i.t.date()) for i in rows])
    freq = Counter(dates)
    for label, mass in [("per forecast", np.ones(len(rows))),
                        ("per date", np.array([1/freq[t] for t in dates]))]:
        mass /= mass.sum()
        w, g = optimum(r, d, mass)
        print(f"{label}  n={len(rows)} dates={len(freq)} slope={slopes@mass:+.8f}"
              f" best_w={w:.8f} gain={g:+.8f} gain20={gain(r,d,.2)@mass:+.8f}")
        omit = [np.average(slopes[dates != t], weights=mass[dates != t]) for t in freq]
        for t, value in zip(freq, omit):
            if value*(slopes@mass) < 0:
                print(f"Sign flips without {t}: {value:+.8f}")
        print(f"omit one date slope {min(omit):+.8f} to {max(omit):+.8f}")
    bounds(rows, sent, options)


def test(rows, sent, weight):
    r, d = arrays(rows, sent)
    g = gain(r, d, weight)
    print(f"Later MAE history={100*abs(r).mean():.8f} fitted={100*abs(r-weight*d).mean():.8f}"
          f" fifth={100*abs(r-.2*d).mean():.8f}")
    print(f"Frozen w={weight:.8f} gain={g.mean():+.8f} better={sum(g>0)} worse={sum(g<0)}")
    common = [i for i in rows if i.donor]
    x, z = arrays(common, sent)
    old = np.array([i.donor[1] for i in common])
    print(f"Common {len(common)} current={gain(x,z,weight).mean():+.8f}"
          f" displaced={gain(x,old,weight).mean():+.8f}")
    dates = np.array([i.t.date() for i in rows])
    freq = Counter(dates)
    busiest = min(freq, key=lambda t: (-freq[t], t))
    print(f"Without {busiest} ({freq[busiest]} checks) gain={g[dates!=busiest].mean():+.8f}")
    print(f"Equal-date gain={np.mean([g[dates==t].mean() for t in freq]):+.8f}")
    weeks = sorted({i.week for i in sent if i.t.year > 2022})
    totals = np.zeros((len(weeks), 2))
    for i, value in zip(rows, g):
        totals[weeks.index(i.week)] += (value, 1)
    samples = np.random.default_rng(2930).integers(len(weeks), size=(10000, len(weeks)))
    num, den = totals[samples].sum(axis=1).T
    ok = den > 0
    lo, hi = np.percentile(num[ok]/den[ok], [2.5, 97.5])
    print(f"Weeks {len(weeks)} checked={sum(totals[:,1]>0)} empty draws={sum(~ok)}"
          f" 95% [{lo:+.8f}, {hi:+.8f}]")


def identity(rows, sent, options, weight):
    """Post hoc bounds on the later sample. The early fit stays fixed."""
    cols = sorted({(i.name, w.line) for i in rows for w in options[i]})
    r = np.full((len(rows), len(cols)), np.nan)
    for j, i in enumerate(rows):
        for w in options[i]:
            r[j, cols.index((i.name, w.line))] = w.log - i.forecasts()[0]
    d = np.array([i.a.log-i.c for i in rows])[:, None]
    original = [cols.index((i.name, sent[i][1].line)) for i in rows]
    ix = np.arange(len(rows))

    def best(w):
        values = gain(r, d, w)
        _, choice = linear_sum_assignment(np.where(np.isnan(r), np.inf, -values))
        return values[ix, choice].mean(), choice

    bends = np.divide(r, d, out=np.zeros_like(r), where=d != 0)
    weights = np.unique(np.clip(np.r_[0., bends[np.isfinite(bends)], .2], 0, .2))
    scores = np.array([best(w)[0] for w in weights])
    optimal = weights[np.flatnonzero(scores >= scores.max()-1e-12)[0]]
    for w in (weight, optimal):
        score, choice = best(w)
        changes = [f"{i.name}/{i.b.line}->{cols[c][1]}"
                   for i, c, k in zip(rows, choice, original) if c != k]
        print(f"Max gain w={w:.10f} gain={score:+.10f} changes={len(changes)}", *changes)

    alternatives = [(j, k) for j, k in zip(*np.where(np.isfinite(r))) if k != original[j]]
    for n in (0, 1, 2):
        high = -np.inf
        for swaps in combinations(alternatives, n):
            if len({j for j, k in swaps}) != n:
                continue
            choice = original.copy()
            for j, k in swaps:
                choice[j] = k
            if len(set(choice)) == len(rows):
                high = max(high, fsum(slope(x, z) for x, z in zip(r[ix, choice], d[:, 0]))/len(rows))
        print(f"Changes={n} max slope={high:+.8f}")

    g = gain(r[ix, original], d[:, 0], weight)
    for j in (g.argmin(), g.argmax()):
        print("Extreme", *rows[j].key, f"gain={g[j]:+.8f}")


def sensitivity(sent, weight):
    """Post hoc fault checks. Do not change any issued forecast."""
    snr = {}
    for prefix in sorted({v[1] for v in FILES.values()}):
        table = PARENT.parent / "aeon" / (prefix + "pace.csv")
        with table.open() as f:
            snr[prefix] = {j: float(q["snr"]) for j, q in enumerate(csv.DictReader(f), 2)}

    def loud(i, track):
        return snr[FILES[i.name][1]][track.line] >= 20

    later = [i for i in sent if i.t.year > 2022]
    both = [i for i in later if loud(i, i.a) and loud(i, i.b)]
    for label, selected in [("omit-2023-recorder", [i for i in later if i.name != "2023"]),
                            ("loud-at-issue", both), ("also-loud-at-match", both)]:
        rows = [i for i in selected if sent[i][1] and
                (label != "also-loud-at-match" or loud(i, sent[i][1]))]
        if not rows:
            print(label, "no checks", len(selected), "issues")
            continue
        r, d = arrays(rows, sent)
        start = np.mean([slope(x, z) for x, z in zip(r, d)])
        print(f"{label} {len(rows)}/{len(selected)} gain={gain(r,d,weight).mean():+.8f}"
              f" slope={start:+.8f}")


def main():
    sent, options = rebuild()
    early = [i for i in options if i.t.year == 2022]
    later = [i for i in options if i.t.year > 2022]
    w, _ = optimum(*arrays(early, sent), np.ones(len(early))/len(early))
    test(later, sent, w)
    for label, rows in [("Training", early), ("Evaluation", later), ("All", list(options))]:
        print(label)
        diagnose(rows, sent, options)
    identity(later, sent, options, w)
    sensitivity(sent, w)
    print("Date issued checked gain_at_frozen_weight (2022 in sample)")
    for t in sorted({i.t.date() for i in sent}):
        daily = [i for i in options if i.t.date() == t]
        value = f"{gain(*arrays(daily,sent),w).mean():+.8f}" if daily else "-"
        print(t, sum(i.t.date() == t for i in sent), len(daily), value)
    print("Deployment B-line status target-line gain_at_frozen_weight (2022 in sample)")
    for i, (status, y) in sent.items():
        value = f"{gain(y.log-i.forecasts()[0], i.a.log-i.c, w):+.8f}" if y else "-"
        print(*i.key, status, y.line if y else "-", value)


if __name__ == "__main__":
    main()
