"""Recount the discrepancies in T-1374. See PLAN.md for the frozen rules."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from functools import cache
from itertools import accumulate
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def verify(base, manifest):
    for line in (HERE / manifest).read_text().splitlines():
        digest, name = line.split()
        if hashlib.sha256((base / name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)


def rows(name):
    with (ROOT / name).open(newline="") as stream:
        yield from csv.DictReader(stream)


def clock_edges(df, intervals):
    residual = {}
    print("tags anchors clock_s old")
    for _, g in df[df.nClicks.between(3, 40)].groupby(df.Tag.str[:-1]):
        tags = sorted(g.Tag.unique())
        for i, t in enumerate(tags):
            for u in tags[i + 1:]:
                a, b = g[g.Tag == t], g[g.Tag == u]
                lag = np.subtract.outer(a.TsTo.values, b.TsTo.values)
                same = np.equal.outer(a.nClicks.values, b.nClicks.values)
                delta = (intervals.loc[a.index].fillna(0).values[:, None]
                         - intervals.loc[b.index].fillna(0).values[None])
                anchor = same & (np.abs(delta).max(axis=2) < .002)
                if anchor.sum() < 5:
                    print(t, u, anchor.sum(), "-", 0)
                    continue
                clock = np.median(lag[anchor])
                offset = abs(lag - clock)
                keep = same & (offset < .300)
                print(t, u, anchor.sum(), f"{clock:.6f}", keep.sum())
                for r, s in zip(*np.nonzero(keep)):
                    k = tuple(sorted((int(a.index[r]), int(b.index[s]))))
                    residual[k] = offset[r, s]
    return residual


def components(edges):
    adjacent = defaultdict(set)
    for e in edges:
        for i in e:
            adjacent[i].add(e)
    todo = set(edges)
    while todo:
        found = set()
        queue = [min(todo)]
        while queue:
            edge = queue.pop()
            if edge in todo:
                todo.remove(edge)
                found.add(edge)
                for i in edge:
                    queue.extend(adjacent[i] & todo)
        yield sorted(found)


def extremes(edges, data, tags):
    # One component for one pair of tags. Maximize size before considering cost.
    left = min(tags[k] for e in edges for k in e)
    choices = defaultdict(list)
    for e in edges:
        a, b = sorted(e, key=tags.get)
        assert tags[a] == left and tags[b] != left
        choices[a].append((b, float(data[e] @ data[e])))
    order = sorted(choices)

    @cache
    def best(i, used):
        if i == len(order):
            return 0, 0., 0.
        options = [best(i + 1, used)]
        for b, cost in choices[order[i]]:
            if b not in used:
                n, lo, hi = best(i + 1, used | {b})
                options.append((n + 1, lo + cost, hi + cost))
        size = max(x[0] for x in options)
        return (size, min(x[1] for x in options if x[0] == size),
                max(x[2] for x in options if x[0] == size))

    lengths = {len(data[e]) for e in edges}
    assert len(lengths) == 1
    count, lo, hi = best(0, frozenset())
    return count, count * lengths.pop(), lo, hi


def by_pair(edges, tags):
    out = defaultdict(set)
    for e in edges:
        out[tuple(sorted(tags[i] for i in e))].add(e)
    return dict(sorted(out.items()))


def matching(edges, data, tags):
    totals = np.zeros(4)
    reuse = shared = 0
    for group in by_pair(edges, tags).values():
        degree = Counter(i for e in group for i in e)
        reuse += sum(n > 1 for n in degree.values())
        shared += sum(any(degree[i] > 1 for i in e) for e in group)
        for block in components(group):
            totals += extremes(block, data, tags)
    size, gaps, lo, hi = totals
    print(f"edges={len(edges)} reused_vertices={reuse} incident_edges={shared} "
          f"max_pairs={size:.0f} gaps={gaps:.0f} SSE={lo:.6f}..{hi:.6f} "
          f"half_RMS={np.sqrt(lo/gaps)/2:.6f}..{np.sqrt(hi/gaps)/2:.6f}")


def nearest(edges, tags, residual):
    keep = set()
    for group in by_pair(edges, tags).values():
        near = defaultdict(list)
        for a, b in group:
            near[a].append((residual[a, b], b))
            near[b].append((residual[a, b], a))
        other = {i: min(v)[1] for i, v in near.items()}
        keep.update((a, b) for a, b in group if other[a] == b and other[b] == a)
    return keep


def pool(group, data):
    return np.concatenate([data[e] for e in sorted(group)]) if group else np.array([])


def trim(v, cut):
    return v[np.abs(v) <= cut]


def rms(v):
    return f"{np.sqrt(np.mean(v**2))/2:.6f}" if len(v) else "-"


def report(name, group, data, cutoff):
    v = pool(group, data)
    if not len(v):
        print(name, 0)
        return
    q = np.quantile(abs(v), .95)
    own, fixed = trim(v, q), trim(v, cutoff)
    print(name, len(group), len(v), f"{v@v:.6f}", rms(v), f"{q:.9f}",
          len(own), rms(own), len(fixed), f"{fixed@fixed:.6f}", rms(fixed))


def tolerances(path, data):
    # Compare exactly at the boundary, using the printed decimals.
    with path.open(newline="") as stream:
        raw = dict(enumerate(csv.DictReader(stream), 2))
    need = {}
    for (a, b), v in data.items():
        keys = [f"ICI{i+1}" for i in range(len(v))]
        shifts = list(accumulate((Decimal(raw[a][k])-Decimal(raw[b][k])
                                  for k in keys), initial=Decimal(0)))
        need[a, b] = (max(shifts) - min(shifts)) * 250
    return need


def limits(name, group, data, need):
    if not group:
        return
    # Cumulative gap differences are differences between marks up to a shift.
    worst = min(group, key=lambda e: (-float(data[e] @ data[e]), e))
    counts = [sum(need[e] > Decimal(cap) for e in group) for cap in ("0.1", "1", "2.84", "7.36")]
    print(name, len(group), *counts, *worst, f"{data[worst]@data[worst]:.6f}",
          f"{need[worst]:.6f}")


def main(folder):
    verify(folder, "input.sha256")
    verify(ROOT, "repo.sha256")
    df = pd.read_csv(folder / "retag.csv")
    df.index += 2
    tags = df.Tag.to_dict()
    count = df.nClicks.to_dict()
    gaps = df[[f"ICI{i}" for i in range(1, 40)]]
    print("rows, eligible", len(df), df.nClicks.between(3, 40).sum())
    residual = clock_edges(df, gaps)
    old = set(residual)
    links = {}
    for row in rows("tools/coda-pairs.csv"):
        if row["table"] == "S19A":
            i, j = int(row["line"]), int(row["other_line"])
            assert (tags[i], tags[j]) == (row["tag"], row["other_tag"])
            key = tuple(sorted((i, j)))
            assert key not in links
            links[key] = row
    bad = {int(r["line"]) for r in rows("experiments/s19a-rows/rows.csv")}
    equal = {(a, b) for a, b in links if count[a] == count[b]}
    both = old & equal
    out = old - both
    print("list, equal, unequal, both, old_only, list_only_equal, flagged_rows",
          len(links), len(equal), len(links)-len(equal), len(both), len(out), len(equal-old), len(bad))
    flags = Counter((int(links[e]["part"]) != 0, bool(links[e]["click_twice"]),
                     bool(bad.intersection(e))) for e in both)
    print("both by part, click_twice, flagged row")
    for f, n in sorted(flags.items()):
        print(*map(int, f), n)
    clean = {e for e in both if not int(links[e]["part"]) and
             not links[e]["click_twice"] and not bad.intersection(e)}
    unflagged = {e for e in old if not bad.intersection(e)}
    data = {}
    for a, b in old | equal:
        n = int(count[a]) - 1
        assert 2 <= n <= 39
        v = 1000 * (gaps.loc[a].values[:n] - gaps.loc[b].values[:n])
        assert np.isfinite(v).all()
        data[a, b] = v

    v = pool(old, data)
    q = np.quantile(abs(v), .95)
    lines = (f"marked on two tags: {len(old)} calls, {len(v)} gaps, exactly equal {np.mean(abs(v)<1e-6):.3f}\n"
             f"  error of one click {float(rms(v)):.2f} ms, from the middle 95% {float(rms(trim(v,q))):.2f} ms")
    assert lines in (ROOT / "experiments/inner-clock/results/real.txt").read_text()
    print(lines)
    for label, x, y in (("raw", v, pool(out, data)), ("fixed", trim(v,q), trim(pool(out,data),q))):
        print(f"old-only fraction of {label} SSE {(y@y)/(x@x):.7f}")
    matching(old, data, tags)
    matching(unflagged, data, tags)
    groups = {"old": old, "old_unflagged": unflagged, "old_only": out, "both": both,
              "both_screened": clean, "list_only_equal": equal-old, "list_equal": equal}
    print("group edges gaps SSE half_RMS own_cut own_n own_half_RMS fixed_n fixed_SSE fixed_half_RMS")
    for name, group in groups.items():
        report(name, group, data, q)
    for ms in (30, 100, 300):
        group = {e for e in old if residual[e] < ms/1000}
        report(f"onset_{ms}", group, data, q)
        report(f"mutual_{ms}", nearest(group, tags, residual), data, q)
    for pair, group in by_pair(old | equal, tags).items():
        for name in ("old", "old_only", "both", "both_screened", "list_only_equal"):
            report("_".join((*pair, name)), group & groups[name], data, q)
    days = {tags[a][:-1] for a, b in old | equal}
    for day in sorted(days) + ["sw090+sw091"]:
        for name in ("old", "old_only", "both", "both_screened"):
            group = groups[name]
            same = {e for e in group if tags[e[0]][:-1] in day.split("+")}
            if "+" not in day:
                report(day+"_"+name, same, data, q)
            report("omit_"+day+"_"+name, group-same, data, q)
    need = tolerances(folder / "retag.csv", data)
    print("group edges above_0.1 above_1 above_2.84 above_7.36 worst_lines SSE required_ms")
    for name, group in groups.items():
        limits(name, group, data, need)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
