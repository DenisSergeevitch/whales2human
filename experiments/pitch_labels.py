"""T-244 follow-up. Hold the calls fixed when changing spectral labels."""
import argparse
import itertools
import random
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vowel_move as parent  # reviewed T-244 loader, screens, scaling and ridge


def key(c):
    return c["row"], c["pair"]


def intersection(hand, auto):
    by_key = {key(c): c for c in auto}
    both = []
    assert len(by_key) == len(auto) and len(set(map(key, hand))) == len(hand)
    for c in hand:
        if key(c) not in by_key:
            continue
        a = by_key[key(c)]
        assert all(c[k] == a[k] for k in ("date", "t0", "ctype", "x", "y2"))
        both.append(dict(c, auto=a["cue"]))
    assert len({c["row"] for c in both}) == len(both)
    return both


def score(rows, cue, *, train=None, test=None, clip=False, report="", details=False):
    """Masks restrict only their side of each date split. All arrays in row order."""
    x = np.array([c["x"] for c in rows])
    y = np.array([c["y2"] for c in rows])
    days = np.array([c["date"] for c in rows])
    xc = np.column_stack((x, cue))
    losses = []
    if report:
        print(report, "date n i base augmented gain coefficient previous")
    for day in sorted(set(days)):
        tr, te = days != day, days == day
        if train is not None:
            tr &= train
        if test is not None:
            te &= test
        if not tr.any() or not te.any():
            raise ValueError(f"No training or evaluation examples for {day}")
        b, _ = parent.ridge(x, y, tr)
        a, beta = parent.ridge(xc, y, tr)
        if clip:
            b, a = np.clip([b, a], 0, 180)
        err = (np.array([b, a, x[:, 3]]) - y) ** 2
        base, aug, prev = err[:, te].mean(axis=1)
        losses.append((base, aug, prev))
        if report:
            print(day, te.sum(), int(cue[te].sum()), f"{base:.6f} {aug:.6f}",
                  f"{base-aug:+.6f} {beta[-1]:+.4f} {prev:.6f}")
        if details:
            for i in np.flatnonzero(te):
                c = rows[i]
                print("case", report, day, "->".join(c["pair"]), c["row"],
                      "i" if cue[i] else "a", f"{y[i]:.6f} {b[i]:.6f} {a[i]:.6f}",
                      f"{err[0,i]:.6f} {err[1,i]:.6f} {err[0,i]-err[1,i]:+.6f}")
    base, aug, prev = np.mean(losses, axis=0)
    wins = sum(b > a for b, a, _ in losses)
    if report:
        print(f"mean {base:.6f} {aug:.6f} {base-aug:+.6f} previous {prev:.6f}",
              f"wins {wins}/{len(losses)}")
    return float(base - aug), int(wins)


def labels(rows):
    return np.array([[r["cue"], r["auto"]] for r in rows])


def compare(rows, name, **kwargs):
    print(name, len(rows), "cases,", len(parent.exchanges(rows)), "directed exchanges")
    if len({r["date"] for r in rows}) < 2:
        print("too few dates")
        return
    return [score(rows, cue, report=name + "-" + lab, **kwargs)
            for lab, cue in zip(("hand", "auto"), labels(rows).T)]


def coverage(full, both, name):
    common = set(map(key, both))
    mask = np.array([key(c) in common for c in full])
    cue = np.array([c["cue"] for c in full])
    ff = score(full, cue, report=name + "-full")[0]
    cf = score(full, cue, train=mask)[0]
    fc = score(full, cue, test=mask)[0]
    cc = score(full, cue, train=mask, test=mask)[0]
    # Change from full to common, averaging the two orders of removal.
    training = ((cf - ff) + (cc - fc)) / 2
    testing = ((fc - ff) + (cc - cf)) / 2
    print(name, "train/test FF CF FC CC, training and test contributions",
          " ".join(f"{s:+.6f}" for s in (ff, cf, fc, cc, training, testing)))
    for day in sorted({c["date"] for c in full}):
        print(name, day, "only", [c["row"] for c in full
                                  if c["date"] == day and key(c) not in common])
    return ff, cc, training, testing


def bounds(rows, lab, diff):
    """Refit all disputed bits in batches. Eliminate baseline coefficients first.

    With unpenalized intercept, the raw binary column gets a penalty equal
    to its training variance. Eliminating the other columns from the ridge
    normal equations leaves one scalar coefficient per candidate labelling.
    """
    x = np.array([c["x"] for c in rows])
    y = np.array([c["y2"] for c in rows])
    days = np.array([c["date"] for c in rows])
    n = 2 ** len(diff)
    by_day = []
    for day in sorted(set(days)):
        tr, te = days != day, days == day
        sd = x[tr].std(axis=0)
        z = np.column_stack((np.ones(len(x)), (x-x[tr].mean(axis=0))/np.where(sd, sd, 1)))
        penalty = np.diag([0.] + [parent.RIDGE]*x.shape[1])
        fit = np.linalg.solve(z[tr].T @ z[tr] + penalty, z[tr].T)
        residual = y - z @ (fit @ y[tr])
        gains = np.empty(n)
        for start in range(0, n, 1024):
            ix = np.arange(start, min(n, start+1024))
            cue = np.tile(lab[:, 0], (len(ix), 1))
            cue[:, diff] = (ix[:, None] >> np.arange(len(diff))) & 1
            u = cue[:, tr]
            projection = u @ fit.T
            denom = (u*u).sum(1) - (projection * (u @ z[tr])).sum(1)
            variance = u.var(axis=1)
            assert np.all(variance > 0)
            beta = (u @ residual[tr]) / (denom + parent.RIDGE*variance)
            change = (cue[:, te] - projection @ z[te].T)*beta[:, None]
            gains[ix] = (residual[te]**2 - (residual[te]-change)**2).mean(1)
        by_day.append(gains)
        print(day, "gain range", f"{min(gains):+.6f} {max(gains):+.6f}",
              "positive", (gains > 0).sum())
    means = np.mean(by_day, axis=0)
    wins = (np.array(by_day) > 0).sum(axis=0)
    print("all resolutions", n, "range", f"{min(means):+.6f} {max(means):+.6f}",
          "positive", (means > 0).sum(), "dates won", Counter(map(int, wins)))
    # Direct full-design refits at both endpoints and both extremes.
    for j in (0, n-1, means.argmin(), means.argmax()):
        cue = lab[:, 0].copy()
        cue[diff] = (j >> np.arange(len(diff))) & 1
        np.testing.assert_allclose(score(rows, cue), (means[j], wins[j]), rtol=0, atol=1e-8)


def sensitivities(rows, exhaustive):
    lab = labels(rows)
    diff = np.flatnonzero(lab[:, 0] != lab[:, 1])
    print("disagreements", [rows[i]["row"] for i in diff])
    agree = [c for c in rows if c["cue"] == c["auto"]]
    print("agreement only", len(agree))
    if len({r["date"] for r in agree}) >= 2:
        score(agree, labels(agree)[:, 0], report="agree")
    if len(diff) > 16:
        for i in diff:
            flipped = lab.copy()
            flipped[i] = lab[i, ::-1]
            print("flip", rows[i]["row"], *(score(rows, q)[0] for q in flipped.T))
    if len(diff) <= 16 or exhaustive:
        bounds(rows, lab, diff)

    def remove(indices):
        keep = [r for i, r in enumerate(rows) if i not in indices]
        return [score(keep, q)[0] for q in labels(keep).T]

    days = Counter(r["date"] for r in rows)
    for d in sorted(days):
        gain = remove({i for i, r in enumerate(rows) if r["date"] == d})
        print("omit", d, *gain)
        keep = [r for r in rows if r["date"] != d]
        print("bounded", *(score(keep, q, clip=True)[0] for q in labels(keep).T))
        for day in sorted(set(days) - {d}):
            train_depth = [r["x"][0] for r in keep if r["date"] != day]
            test_depth = [r["x"][0] for r in keep if r["date"] == day]
            print(day, "max B depth train/test", max(train_depth), max(test_depth))
        if d == days.most_common(1)[0][0]:
            dominant = gain
    gains = []
    for ex in parent.exchanges(rows):
        gains.append(remove(set(ex)))
        print("omit directed exchange starting row", rows[ex[0]]["row"], len(ex), *gains[-1])
    print("exchange omissions min/max", np.min(gains, axis=0), np.max(gains, axis=0))
    return dominant


def leverage(root, hand, both):
    common = set(map(key, both))
    mask = np.array([key(c) in common for c in hand])
    q = np.array([c["cue"] for c in hand])
    codas, _ = parent.load(root)
    by_row = {c.row: c for calls in codas.values() for c in calls}
    auto = parent.labels(root, True)
    omitted, restored, reasons = {}, {}, Counter()
    for i in np.flatnonzero(~mask):
        row = hand[i]["row"]
        reasons[auto.get(by_row[row].num, (None,))[0]] += 1
        one = np.arange(len(hand)) == i
        omitted[row] = score(hand, q, train=~one, test=mask)[0]
        restored[row] = score(hand, q, train=mask | one, test=mask)[0]
    print("automatic readings on hand-only cases", reasons)
    for action, values in (("omit", omitted), ("restore", restored)):
        extremes = min(values, key=values.get), max(values, key=values.get)
        print(action, "one training row: positive", sum(v > 0 for v in values.values()),
              "min/max (row, gain)", *[(k, values[k]) for k in extremes])


def rotations(rows, observed):
    rng = np.random.default_rng(20261221)
    strata = defaultdict(list)
    for i, r in enumerate(rows):
        strata[r["pair"], r["ctype"]].append(i)
    lab = labels(rows)
    groups = [sorted(g, key=lambda i: rows[i]["t0"]) for g in strata.values()]
    for q in lab.T:
        print("movable labels", sum(len(g) for g in groups if len(set(q[g])) > 1))
    null = []
    for _ in range(999):
        perm = lab.copy()
        for g in groups:
            perm[g] = np.roll(lab[g], rng.integers(len(g)), axis=0)
        null.append([score(rows, q)[0] for q in perm.T])
    cutoff = np.percentile(null, 95, axis=0)
    print("shifts >= observed / 999", (np.asarray(null) >= observed).sum(axis=0),
          "95th percentile", cutoff)
    return cutoff


def schedules(targets, rng):
    """Count maximum sets of five-second targets and draw one by its rank."""
    times, ids = zip(*sorted(targets))
    following = [bisect_left(times, t + 50) for t in times]
    n = len(ids)
    size, ways = [0]*(n+1), [1]*(n+1)
    take = [0]*n
    for i in reversed(range(n)):
        j = following[i]
        size[i] = max(1 + size[j], size[i+1])
        if 1 + size[j] == size[i]:
            take[i] = ways[j]
        ways[i] = take[i] + (ways[i+1] if size[i+1] == size[i] else 0)

    def draw():
        i, rank = 0, rng.randrange(ways[0])
        while i < n:
            if rank < take[i]:
                yield ids[i]
                i = following[i]
            else:
                rank -= take[i]
                i += 1
    return size[0], ways[0], draw


def check_spacing(rows, windows):
    """Earliest placement vs other equally large choices. Post hoc only."""
    rng = random.Random(20261221)
    draws, disjoint = [], set()
    overlaps, total = 0, 1
    for tag, targets in sorted(windows.items()):
        last = kept = -np.inf
        for start, row in sorted(targets):
            overlaps += start < last + 50
            last = start
            if start >= kept + 50:
                disjoint.add(row)
                kept = start
        size, ways, draw = schedules(targets, rng)
        print(tag, len(targets), "maximum size", size, "ways", ways)
        total *= ways
        draws.append(draw)
    print("B windows overlapping a previous B outcome", overlaps)
    first = [c for c in rows if c["row"] in disjoint]
    gains = compare(first, "disjoint")
    rotations(first, [g for g, _ in gains])
    compare([c for c in first if c["date"] != "2014-04-29"], "disjoint-omit-April-2014")
    samples, omitted = [], []
    for _ in range(999):
        chosen = {i for draw in draws for i in draw()}
        assert len(chosen) == len(first)
        keep = [c for c in rows if c["row"] in chosen]
        samples.append([score(keep, q) for q in labels(keep).T])
        keep = [c for c in keep if c["date"] != "2014-04-29"]
        omitted.append([score(keep, q)[0] for q in labels(keep).T])
    print("maximum sets", total)
    for name, results in zip(("hand", "auto"), zip(*samples)):
        saving, wins = np.array(results).T
        print(name, "999 sets: min, quartiles, max", np.percentile(saving, [0, 25, 50, 75, 100]),
              "positive", (saving > 0).sum(), "wins", Counter(map(int, wins)),
              "positive and >=3 wins", ((saving > 0) & (wins >= 3)).sum())
    for name, saving in zip(("hand", "auto"), np.array(omitted).T):
        print(name, "same sets without 2014: min, median, max", np.percentile(saving, [0, 50, 100]),
              "positive", (saving > 0).sum())


def timing(root, rows, details):
    """Placebo before A starts and second view on B, with both histories rebuilt."""
    codas, dates = parent.load(root)
    flags = parent.flags(codas, dates)
    calls = {a.row: a for cs in codas.values() for a in cs}
    tags = {t for c in rows for t in c["pair"]}
    sens = {t: parent.sensors(root, t, dates[t]) for t in tags}
    offsets = {}
    for x, y in {c["pair"] for c in rows}:
        u, v = sorted((x, y))
        off, _ = parent.clock(codas[u], codas[v])
        offsets[x, y] = off if x == u else -off

    def rebuild(c, ta, tb):
        x, y = c["pair"]
        b = sorted((w for w in codas[y] if w.valid), key=lambda w: w.start)
        if not b[0].start <= tb <= b[-1].end:
            return "span"
        counts = []
        for t, end in ((x, ta), (y, tb)):
            history = [w for w in codas[t] if w.claimed and end-30 <= w.end <= end]
            if any((t, w.row) in flags for w in history):
                return "disputed history"
            counts.append(sum(w.valid for w in history))
        pa, _, fa = sens[x]
        pb, qb, fb = sens[y]
        assert fa == fb == 10
        i, j = parent.index(fa, ta), parent.index(fb, tb)
        if (min(i, j) < 100 or i >= len(pa) or j+50 >= min(len(pb), len(qb))
                or not np.isfinite(pa[i-100:i+1]).all()
                or not np.isfinite(pb[j-100:j+51]).all()
                or not np.isfinite(qb[j-100:j+51]).all()):
            return "sensor gap"
        features = [pb[j], pb[j]-pb[j-100], qb[j], abs(qb[j]-qb[j-50]),
                    pa[i], pa[i]-pa[i-100], *c["x"][6:8], *counts]
        return dict(c, x=features, y2=abs(qb[j+50]-qb[j]))

    earlier, mapped, marked, clear, residuals = [], [], [], [], []
    lost, missing = Counter(), Counter()
    sample_steps, windows = Counter(), defaultdict(list)
    release = {"119a": 33470, "119b": 31620, "078a": 35600, "090b": 32485}
    buffered = []
    for c in rows:
        x, y = c["pair"]
        a = calls[c["row"]]
        off = offsets[x, y]
        tb = a.end + off
        windows[y].append((parent.index(sens[y][2], tb), a.row))
        if a.end >= release.get(x, np.inf)-30 or tb+5 >= release.get(y, np.inf)-30:
            buffered.append(a.row)
        check = rebuild(c, a.end, tb)
        assert check["x"] == c["x"] and check["y2"] == c["y2"]
        pre = rebuild(c, a.end-10, tb-10) if a.end-5 < a.start else "too long"
        if isinstance(pre, str):
            lost[pre] += 1
        else:
            earlier.append(pre)

        def match(u, v):
            return abs(v.start-u.start-off) <= 1.5 and parent.same(u, v)

        matches = [b for b in codas[y] if match(a, b)]
        if len(matches) != 1:
            missing["multiple" if matches else "unmarked"] += 1
            continue
        b = matches[0]
        if (b.focal_field != "0.0" or int(b.whale) <= 1
                or sum(match(w, b) for w in codas[x]) != 1):
            missing["credit or ambiguous"] += 1
            continue
        new = rebuild(c, a.end, b.end)
        if isinstance(new, str):
            missing[new] += 1
            continue
        mapped.append(c)
        marked.append(new)
        sample_steps[parent.index(10, b.end) - parent.index(10, tb)] += 1
        residuals.append(b.end-tb)
        other = [t for w in codas[y] if w != b for t in clicks(w)]
        competing = any(abs(t-s) <= .010 for s in clicks(b) for t in other)
        if not competing:
            clear.append(new)
        if details:
            print("linked rows A B", a.row, b.row, "end residual (s)", f"{b.end-tb:+.7f}",
                  "competing mark", competing)
    print("W02 buffer crossings", buffered)
    check_spacing(rows, windows)
    print("earlier exclusions", lost, "second-view exclusions", missing)
    keep = set(map(key, earlier))
    compare([c for c in rows if key(c) in keep], "now")
    compare(earlier, "earlier")
    if residuals:
        print("marked minus mapped end seconds min/median/max", min(residuals),
              np.median(residuals), max(residuals))
    print("B index changes", sample_steps)
    print("second-view disagreements", [c["row"] for c in marked if c["cue"] != c["auto"]])
    compare(mapped, "second-view-mapped")
    compare(marked, "second-view", details=details)
    compare(clear, "no-competing-mark")


def clicks(c):
    return itertools.accumulate(c.gaps, initial=c.start)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--exhaustive", action="store_true", help="also refit all 2^17 resolutions")
    args = parser.parse_args()
    hand = parent.build(args.root)
    auto = parent.build(args.root, auto=True)
    rows = intersection(hand, auto)
    print("common clicks", int(sum(r["x"][7] for r in rows)))
    supported = 0
    for day in sorted({c["date"] for c in rows}):
        subset = [c for c in rows if c["date"] == day]
        print(day, "exchanges", len(parent.exchanges(subset)),
              "hand/auto", Counter(tuple(map(int, p)) for p in labels(subset)))
        supported += len(subset) >= 10 and all(len(set(q)) == 2 for q in labels(subset).T)
    print("supported dates", supported)
    if len({c["date"] for c in rows}) < 3:
        print("inconclusive")
        return
    if args.details:
        print("case model date pair S19A-row label target base cue base_sqerr cue_sqerr gain")
    results = compare(rows, "common", details=args.details)
    compare(rows, "clipped", clip=True)
    hf, hc, ht, he = coverage(hand, rows, "hand")
    af, ac, at, ae = coverage(auto, rows, "auto")
    gains, wins = np.array(results).T
    np.testing.assert_allclose(gains, [hc, ac], atol=1e-8)
    print("auto minus hand: total, training, test, relabel", af-hf, ht-at, he-ae, ac-hc)
    leverage(args.root, hand, rows)
    omissions = sensitivities(rows, args.exhaustive)
    cutoff = rotations(rows, gains)
    timing(args.root, rows, args.details)
    verdict = "inconclusive"
    if supported >= 3:
        if min(gains) <= 0:
            verdict = "failed"
        elif min(wins) >= 3 and min(omissions) > 0 and all(gains > cutoff):
            verdict = "lead"
    print("robust improvement:", verdict)


if __name__ == "__main__":
    main()
