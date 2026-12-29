"""T-3921. Could one direct arrival and one return change a local sign?"""
from collections import Counter, defaultdict
import csv
from itertools import product
import json
from pathlib import Path
import sys

import duckdb
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bounds import components
from compare import change, interval
from sample import MINUTES, SLOW, calibration, files, rows

KNOWN = {("20220716T110110Z", 14127, 134), ("20240812T130124Z", 16095, -179)}
ERRORS = (0, 1, 2, 4)


def unit(v):
    size = np.linalg.norm(v, axis=-1, keepdims=True)
    assert np.all(size > 0)
    return v / size


def excluded(u, v, up, lag, depth, error):
    """Necessary flat-surface condition. lag in seconds, error in degrees."""
    s = unit(u + v)
    p = up - (s @ up)[:, None] * s
    d = v - u
    low = 1450 * (lag - .002) / (depth + 5)
    high = 1550 * (lag + .002) / (depth - 5)
    norm2 = (p * p).sum(1)
    q = np.divide((p * d).sum(1), norm2, out=low.copy(), where=norm2 > 0)
    residual = np.linalg.norm(d - np.clip(q, low, high)[:, None] * p, axis=1)
    a, b = 2 * np.sin(np.deg2rad([error, 15]) / 2)
    allowance = 2*a + high * (b + 2*a / np.linalg.norm(u + v, axis=1))
    return residual > allowance + 1e-12


def frames(f):
    year = int(f.day[:4])
    rec, = [r for r in rows(MINUTES / "recorders.csv") if r["recorder"] == str(year)]
    assert rec["lean"] == "0" and float(rec["depth_m"]) == {2022: 244, 2024: 239}[year]
    up = unit(np.array(json.loads((SLOW / "array.json").read_text())[str(year)]["up"]))
    # Invert the linear projection before normalizing. The discarded scale cancels.
    raw = unit(f.h @ np.linalg.inv(calibration(year)[0]))
    return float(rec["depth_m"]), ((f.h, up), (raw, np.array([0., 0., 1.])))


def geometry(f, i, j):
    depth, choices = frames(f)
    lag = (f.tick[j] - f.tick[i]) / 16000
    out = {}
    for error in ERRORS:
        for tag, a, b in (("forward", i, j), ("reverse", j, i)):
            flags = [excluded(h[a], h[b], k, lag, depth, error)
                     for h, k in choices]
            out[error, tag] = flags[0] & flags[1]
    return out


def partners(pairs, first=False):
    """Permitted survivor(s) per row to be removed. The first row is earlier."""
    out = defaultdict(list)
    for i, j in pairs:
        out[j].append(i)
        if not first:
            out[i].append(j)
    return out


def witness(gone, adj, disjoint=True):
    """Match each deletion to a survivor. Reassign earlier matches if needed."""
    banned, owner = set(gone), {}

    def assign(i, seen):
        for j in adj.get(i, ()):
            if j in banned or j in seen:
                continue
            seen.add(j)
            if j not in owner or assign(owner[j], seen):
                owner[j] = i
                return True
        return False

    if not disjoint:  # adj gives the full component, one survivor may serve all.
        return () if all(any(j not in banned for j in adj[i]) for i in gone) else None
    if all(assign(i, set()) for i in gone):
        return tuple(sorted((i, j) for j, i in owner.items()))
    return None


def side(bins, adj, disjoint):
    """Maximum possible bin losses on this side and cheapest masks at each loss."""
    menus, possible = [], set()
    for b, js in enumerate(bins):
        if len(js) < 2:
            continue
        if disjoint:
            # With one survivor inside, at least m-2 partners must come from outside.
            outside = {j for i in js for j in adj.get(i, ())}.difference(js)
            if len(outside) < len(js) - 2:
                continue
        elif sum(len(adj[j]) == 1 for j in js) >= 2:
            continue
        good = [()]
        for survivor in js:
            gone = tuple(j for j in js if j != survivor)
            if witness(gone, adj, disjoint) is not None:
                good.append(gone)
        if len(good) > 1:
            possible.add(b)
            menus.append(good)

    best = {}
    for mask in product(*menus):
        lost = sum(bool(g) for g in mask)
        gone = tuple(j for g in mask for j in g)
        if lost in best and (len(gone), gone) >= best[lost][:2]:
            continue
        matched = witness(gone, adj, disjoint)
        if matched is not None:
            best[lost] = len(gone), gone, matched
    return possible, best


def case(bins, adj, disjoint=True):
    """Both strict extremes with fixed bins. Extra losses on the other side never help."""
    pre, left = side(bins[:12], adj, disjoint)
    post, right = side(bins[12:], adj, disjoint)
    d = sum(len(x) >= 2 for x in bins[12:]) - sum(len(x) >= 2 for x in bins[:12])
    win = None
    if d:
        choices = right if d > 0 else left
        win = min((v for k, v in choices.items() if k > abs(d)), default=None)
    return d, d - max(right), d + max(left), pre | {12+j for j in post}, win


def all_partners(folder, f):
    """Even a row lost at a release screen may be a partner. Negative IDs are extras."""
    x = duckdb.execute("SELECT second FROM read_parquet(?) WHERE recording=? ORDER BY second",
                       [str(folder / (f.day[:4] + ".parquet")), f.stamp]).fetchnumpy()["second"]
    ticks = np.rint(x.astype(float)*16000).astype(np.int64)
    assert np.all(np.diff(ticks) >= 128) and np.array_equal(x, (ticks/16000).astype("f4"))
    ids = -1 - np.arange(len(x))
    pos = np.searchsorted(ticks, f.tick)
    assert np.array_equal(ticks[pos], f.tick)
    ids[pos] = np.arange(len(pos))
    edges = ((int(ids[i]), int(ids[j])) for i, t in enumerate(ticks)
             for j in range(i+1, min(i+4, len(ticks))) if ticks[j]-t < 400)
    return partners(edges), {int(k): int(t) for k, t in zip(ids, ticks)}


def first_gap(bins, ticks, d):
    """Least inclusive lag for the two known rises. Only after losses can help."""
    assert d > 0
    after = bins[12:]
    active = [i for js in after if len(js) >= 2 for i in js]

    def flip(gap):
        adj = {i: [j for j, t in ticks.items() if j != i and abs(ticks[i]-t) <= gap]
               for i in active}
        masks = side(after, adj, True)[1]
        return min((v for k, v in masks.items() if k > d), default=None)

    lo, hi = -1, max(ticks.values()) - min(ticks.values())
    assert flip(hi) is not None
    while hi-lo > 1:
        mid = (lo+hi)//2
        if flip(mid) is None:
            lo = mid
        else:
            hi = mid
    assert flip(hi-1) is None
    win = flip(hi)
    assert max(abs(ticks[i]-ticks[j]) for i, j in win[2]) == hi
    return hi, win


def shortage(js, ticks, gap):
    """A prefix of m scored rows needs at least m-2 partners outside this scored bin."""
    for m in range(len(js), 2, -1):
        external = sorted(t for j, t in ticks.items() if j not in js
                          and any(abs(t-ticks[i]) <= gap for i in js[:m]))
        if len(external) < m-2:
            return m, external


def timed_witness(f, key, k, ticks, win):
    cost, gone, matched = win
    assert len({i for pair in matched for i in pair}) == 2*cost
    keep = f.all.copy()
    keep[list(gone)] = False
    c = key[2]
    old, new = [change(f.score(mask, [c])[c])[k] for mask in (f.all, keep)]
    assert old*new < 0
    return (*key, old, new, "centre_kept", c in f.select(keep),
            "dropped:retained", *(f"{ticks[a]}:{ticks[b]}" for a, b in matched))


def required_links(folder, f, bins, adj, ticks, win):
    """After a time-only reversal, forbid each witness edge in turn and try all others."""
    table = duckdb.execute("SELECT second, x, y, up FROM read_parquet(?) WHERE recording=?",
                           [str(folder / (f.day[:4] + ".parquet")), f.stamp]).fetchnumpy()
    when = np.rint(16000*table["second"].astype(float)).astype(int)
    raw = np.stack([table[c] for c in ("x", "y", "up")], axis=1).astype(float)
    m, a, b = calibration(int(f.day[:4]))
    depth = frames(f)[0]
    for i, j in win[2]:
        trial = adj.copy()
        trial[i] = [k for k in adj[i] if k != j]
        trial[j] = [k for k in adj[j] if k != i]
        if case(bins, trial)[-1]:
            continue
        x, y = [raw[np.flatnonzero(when == ticks[k]).item()] for k in (i, j)]
        u, v = unit(x @ m), unit(y @ m)
        az = np.degrees(np.arctan2(v @ b, v @ a))
        caller = min(abs((f.events[:, 2] - az + 180) % 360 - 180))
        angles = [np.rad2deg(np.arccos(np.clip(p @ q, -1, 1))) for p, q in
                  ((u, v), (unit(x), unit(y)))]
        # Even without a tilt bound, ||v-u|| <= q for a plane reflection.
        q_max = 1550*(abs(ticks[i]-ticks[j])/16000 + .002)/(depth - 5)
        max_angle = 4 + 2*np.rad2deg(np.arcsin(q_max/2))
        yield ("required edge", ticks[i], ticks[j], "angles, ceiling, partner to caller (deg)",
               *(f"{z:.5f}" for z in (*angles, max_angle, caller)))


def examine(f, folder, orders, i, j, totals, details, geo_lines, stress):
    pairs = list(zip(i.tolist(), j.tolist()))
    allowed = [p for p, bad in zip(pairs, orders[2, "forward"]) if not bad]
    groups = components(range(len(f.t)), pairs)
    models = {"groups": {j: g for g in groups for j in g},
              "pairs": partners(pairs), "screen": partners(allowed),
              "first": partners(allowed, first=True)}
    old = f.score(f.all)
    all_times, ticks = all_partners(folder, f)
    strict_times = {a: [b for b in js if b >= 0] for a, js in all_times.items() if a >= 0}
    merged = f.merge()
    for c in old:
        pos = f.index[c + 180]
        for k, t in enumerate(f.starts):
            key = (f.stamp, int(t), c)
            for clock, grid in (("grid", f.edges), ("aligned", f.aligned)):
                z = np.searchsorted(f.t[pos], grid[k])
                bins = [pos[a:b].tolist() for a, b in zip(z, z[1:])]
                losses = {b for b, js in enumerate(bins)
                          if len(js) >= 2 and merged[js].sum() < 2}
                report = clock == "grid" and key in KNOWN
                modes = dict(models)
                if clock == "grid":
                    modes.update(strict_times=strict_times, all_times=all_times)
                for name, adj in modes.items():
                    d, lo, hi, possible, win = case(bins, adj, name != "groups")
                    rec = totals[clock, name]
                    rec.update(cases=1, variable=int(lo != hi), reverse=int(win is not None),
                               lost=len(losses), blocked=len(losses - possible),
                               both=int(lo < 0 < hi))
                    assert (win is not None) == (d*lo < 0 or d*hi < 0)
                    if clock == "grid":
                        assert d == change(old[c])[k]
                    if report or win is not None:
                        if win:
                            cost, gone, matched = win
                            if name != "groups":
                                assert len({j for a in matched for j in a}) == 2*cost
                                assert all(b in adj[a] for a, b in matched)
                            keep = f.all.copy()
                            keep[list(gone)] = False
                            trial = f.score(keep, [c], clock == "aligned")[c]
                            assert d * change(trial)[k] < 0
                            if name in ("strict_times", "all_times"):
                                stress.append((name, *timed_witness(f, key, k, ticks, win)))
                                if name == "all_times":
                                    stress.extend(required_links(folder, f, bins, adj, ticks, win))
                        details.append((*key, clock, name, d, lo, hi, win[0] if win else "-"))
                if report:
                    limit, solution = first_gap(bins, ticks, d)
                    assert limit >= 400
                    max_delay = 2000*(frames(f)[0]+5)/1450 + 2
                    stress.append(("first_gap", limit, "samples", limit/16, "ms, bound_ms",
                                   f"{max_delay:.5f}", *timed_witness(f, key, k, ticks, solution)))
                    blocked = 0
                    for b, js in enumerate(bins):
                        if len(js) >= 2 and b >= 12:
                            proof = shortage(js, ticks, limit-1)
                            if proof:
                                m, outside = proof
                                stress.append(("blocked at", limit-1, "ticks, bin", int(grid[k, b]),
                                               "s, first", m, "need", m-2, "outside, have", outside))
                                blocked += 1
                            neighbours = sorted({q for p in js for q in all_times[p]}
                                                .difference(js))
                            geo_lines.append((*key, int(grid[k, b]), len(js),
                                              [ticks[q] for q in js],
                                              sorted(ticks[q] for q in neighbours)))
                    # More after bins remain active than a strict reversal would permit.
                    assert blocked >= sum(len(js) >= 2 for js in bins[:12])
                    geo_lines.extend((*key, "link", int(f.tick[p]), int(f.tick[q]),
                                      "excluded" if bad else "open")
                                     for (p, q), bad in zip(pairs, orders[2, "forward"])
                                     if p in pos and z[12] <= np.searchsorted(pos, p) < z[24])


def order_counts(f, i, j, orders):
    clean = np.ones(len(i), bool)
    for t, stop, _ in f.events:
        for pos in (i, j):
            clean &= (f.tick[pos] < 160*t) | (f.tick[pos] >= 160*(stop+50))
    out = [len(i)]
    for e in ERRORS:
        out.extend(int(orders[e, tag].sum()) for tag in ("forward", "reverse"))
    out.append(int(clean.sum()))
    out.extend(int((clean & orders[2, tag]).sum()) for tag in ("forward", "reverse"))
    return np.asarray(out)


def describe(weeks, counts):
    n, a, b = counts.T
    k, diff, lo, hi = interval(weeks, b-a, n)
    return (k, *counts.sum(0).tolist(), *(f"{100*x:+.4f}" for x in (diff, lo, hi)))


def main(folder, dest):
    by_day = {}
    totals, cases, bins, stress = defaultdict(Counter), [], [], []
    for f in files(folder, Counter()):
        edges = [(i, j) for i, partners_ in f.graph for j, _ in partners_]
        i, j = np.asarray(edges, dtype=int).reshape(-1, 2).T
        orders = geometry(f, i, j)
        one = defaultdict(Counter)
        examine(f, folder, orders, i, j, one, cases, bins, stress)
        for key, counts in one.items():
            totals[key].update(counts)
        # All eligible files and days stay in the ledger, even those with no cases.
        counts = [1, one["grid", "pairs"]["cases"]]
        counts.extend(order_counts(f, i, j, orders))
        counts.extend(one[clock, "pairs"][field]
                      for clock in ("grid", "aligned") for field in ("variable", "reverse", "blocked"))
        by_day.setdefault((f.day, f.week), np.zeros(len(counts), dtype=int))[:] += counts
    header = ["date", "week", "files", "cases", "links"]
    header += [tag+str(e) for e in ERRORS for tag in ("forward", "reverse")]
    header += ["clear_links", "clear_forward2", "clear_reverse2"]
    header += [clock+"_"+field for clock in ("grid", "aligned")
               for field in ("variable", "reverse", "blocked")]
    with dest.open("w", encoding="ascii", newline="") as stream:
        w = csv.writer(stream, lineterminator="\n")
        w.writerow(header)
        for key, x in sorted(by_day.items()):
            w.writerow([*key, *x])
    week = np.array([k[1] for k in by_day])
    year = np.array([int(k[0][:4]) for k in by_day])
    table = np.array(list(by_day.values()))
    print("Files, dates, cases, links", table[:, 0].sum(), len(table), *table[:, 1:3].sum(0))
    assert tuple(table[:, :3].sum(0)) == (470, 1038, 45278) and len(table) == 182
    print("Clock rule cases variable both-signs strict-reversals primary-losses impossible-losses")
    for (clock, name), counts in totals.items():
        print(clock, name, *(counts[k] for k in ("cases", "variable", "both", "reverse", "lost", "blocked")))
    assert totals["grid", "groups"]["reverse"] == 2
    assert totals["grid", "pairs"]["lost"] == 107
    print("UTC begin_cs centre clock rule original minimum maximum reversal_cost")
    for row in cases:
        print(*row)
    print("Known cases. Active after-bins, start s, size, ticks and outside time neighbours.")
    print("Then links starting in the after minute from this centre, forward screen at 2 degrees.")
    for row in bins:
        print(*row)
    print("Grid time-only stress: rule, case, old and new D, reselection, tick pairs")
    for row in stress:
        print(*row)
    print("Order test: data error weeks links forward_excluded reverse_excluded difference_pp low high")
    labels, ids = np.unique(week, return_inverse=True)
    omit = labels[np.bincount(ids, weights=table[:, 2]).argmax()]
    for e in ERRORS:
        ix = 3 + 2*ERRORS.index(e)
        x = table[:, [2, ix, ix+1]]
        print("all", e, *describe(week, x))
        if e == 2:
            for key, mask in (("2022", year == 2022), ("2024", year == 2024),
                              (f"omit-week-{omit}", week != omit)):
                print(key, e, *describe(week[mask], x[mask]))
            print("clear", e, *describe(week, table[:, 11:14]))


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
