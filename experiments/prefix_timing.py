"""Rebuild #303, then check the timing of A with its onset and cue fixed."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from itertools import accumulate, pairwise
from pathlib import Path

MS = 1_000_000  # nanoseconds
SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
# Left and right tags, left minus right (ns), rate envelope (tenths of ms/h).
PAIRS = (("sw119a", "sw119b", 1870160800000, 488),
         ("sw078a", "sw078c", 2466837950000, 3356),
         ("sw090a", "sw090b", 1449713750000, 203))


def load(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA:
        raise ValueError("Expected the pinned S01 dialogue CSV")
    tags, records = defaultdict(list), defaultdict(list)
    rec, role, times = {}, {}, {}
    keep = {tag for p in PAIRS for tag in p[:2]}
    for i, row in enumerate(csv.DictReader(data.decode("utf-8-sig").splitlines()), 2):
        tag = row["REC"][:6]
        if tag in keep:
            tags[tag].append(i)
            rec[i], role[i] = row["REC"], row["Whale"]
            records[rec[i]].append(i)
            keys = ["TsTo"] + [f"ICI{j}" for j in range(1, int(row["nClicks"]))]
            times[i] = tuple(accumulate(round(Decimal(row[k])*10**9) for k in keys))
    return tags, rec, records, role, times


def cue(b, k, group, role, times):
    """Return A, j and twice the signed distance from the midpoint; indices start at 1."""
    x, l, r = times[b][k-3:k]
    short, long = sorted((l-x, r-l))
    if short < 30*MS or long > 300*MS or long*5 > short*6:
        return "irregular"
    hits = [(a, j, t) for a in group if a != b for j, t in enumerate(times[a], 1)
            if l <= t <= r]
    if len(hits) != 1:
        return "crowded" if hits else "empty"
    a, j, t = hits[0]
    if min(r-t, t-l) <= 2*MS:
        return "edge"
    if role[b] == role[a]:
        return "role"
    if j < 2 or times[a][j-2] >= l or not 30*MS <= t-times[a][j-2] <= 300*MS:
        return "prior"
    return a, j, 2*t-l-r


def gaps(t):
    return [v-u for u, v in pairwise(t)]


def pair_at(k, left, right, offset, times):
    """Mutually unique neighbors from the graph of compatible prefixes."""
    near, back = defaultdict(list), Counter()
    for i in left:
        for j in right:
            if min(len(times[i]), len(times[j])) < k:
                continue
            if abs(times[i][0]-times[j][0]-offset) > 100*MS:
                continue
            if all(abs(a-b) <= MS for a, b in zip(gaps(times[i][:k]), gaps(times[j][:k]))):
                near[i].append(j)
                back[j] += 1
    return {i: js[0] for i, js in near.items() if len(js) == 1 and back[js[0]] == 1}


def rebuild(inputs, details):
    tags, rec, records, role, times = inputs
    check, rows, excerpts = [], [], set()
    for left, right, offset, rate in PAIRS:
        cache = {}

        def partner(i, k):
            if k not in cache:
                cache[k] = pair_at(k, tags[left], tags[right], offset, times)
            return cache[k].get(i)

        selected = {}
        for b in tags[left]:
            for k in range(3, len(times[b])+1):
                c = cue(b, k, records[rec[b]], role, times)
                if isinstance(c, tuple):
                    selected[b] = k, c, partner(b, k)
                    break
            if details and b not in selected:
                print("skip", b, "no_decision")
        used = Counter(t for k, c, t in selected.values())
        n = Counter()
        for b, (k, (a, j, z), t) in selected.items():
            if not t or used[t] > 1:
                if details:
                    print("skip", b, "unmatched" if not t else "reuse", k, a, j)
                continue
            n["pairs"] += 1
            excerpts.add(rec[b])
            c = cue(t, k, records[rec[t]], role, times)
            if isinstance(c, str):
                code, u, v, w = c, 0, 0, 0
            else:
                n["local"] += 1
                u, v, w = c
                if j != v:
                    code = "index"
                else:
                    n["equal"] += 1
                    same = (z > 0) - (z < 0) == (w > 0) - (w < 0)
                    n["equal_sign"] += same
                    if abs(times[a][0]-times[u][0]-offset) > 100*MS:
                        raise ValueError("A onset outside the published window")
                    if partner(a, j) != u:
                        code = "gap"
                    else:
                        n["matched"] += 1
                        n["same"] += same
                        code = "same" if same else "flip"
                    rows.append((b, t, k, a, u, j, rate, code))
            if details:
                print("pair", rec[b], b, t, k, a, j, z, u, v, w, code)
        sizes = (len(tags[left]), len(selected), n["pairs"], n["local"], n["matched"], n["same"])
        check.append(sizes)
        print("screen", left, *sizes, "equal_index", n["equal"])
        print("ceiling", left, n["pairs"], n["local"], n["equal"], n["equal_sign"])
    failed = sorted(b for b, *_, code in rows if code == "gap")
    if (check != [(95, 8, 2, 2, 1, 1), (185, 32, 5, 3, 1, 1), (334, 53, 30, 25, 15, 14)]
            or failed != [1368, 1369, 2073, 2079, 2129, 2201, 2203, 2205, 2280, 2284, 2303, 3422]
            or [b for b, *_, code in rows if code == "flip"] != [2215]):
        raise ValueError("Original #303 decisions differ")
    return rows, excerpts


def clock(x, y, rate):
    """Minimize max |r*x_i-y_i|. All rate intervals must intersect."""
    lo = max(Fraction(v-MS, u) for u, v in zip(x, y))
    hi = min(Fraction(v+MS, u) for u, v in zip(x, y))
    bound = Fraction(rate, 36_000_000)
    limited = max(lo, 1-bound) <= min(hi, 1+bound)
    # At residual e, every lower bound (v-e)/u must be <= every upper (t+e)/s.
    optimum = max(Fraction(abs(v*s-t*u), u+s)
                  for u, v in zip(x, y) for s, t in zip(x, y))
    if (optimum <= MS) != (max(0, lo) <= hi):
        raise ValueError("Inconsistent rate checks")
    return limited, optimum, lo, hi


def moves(a, other, j, b, k, inputs):
    """Shift the interior time at index h. Adjacent gaps change by +d and -d."""
    _, rec, records, role, times = inputs
    t = times[a][:j]
    x, y = gaps(t), gaps(times[other][:j])
    diff = [u-v for u, v in zip(x, y)]
    for h in range(1, j-1):
        if any(abs(d) > MS for i, d in enumerate(diff) if i not in (h-1, h)):
            continue
        lo = max(-MS-diff[h-1], diff[h]-MS, 1-x[h-1])
        hi = min(MS-diff[h-1], diff[h]+MS, x[h]-1)
        if h == j-2:
            lo = max(lo, x[h]-300*MS)
            hi = min(hi, x[h]-30*MS, times[b][k-2]-t[h]-1)
        if lo > hi:
            continue
        closest = min(max(0, lo), hi)
        for d in {lo, hi, closest}:
            edited = list(times[a])
            edited[h] += d
            actual = cue(b, k, records[rec[b]], role, {**times, a: edited})
            if (actual != cue(b, k, records[rec[b]], role, times)
                    or min(gaps(edited[:j])) <= 0
                    or max(abs(v-u) for u, v in zip(gaps(edited[:j]), y)) > MS):
                raise ValueError("Invalid one-mark witness")
        yield a, h+1, lo, hi, closest


def main(path, details):
    inputs = load(path)
    _, rec, _, _, times = inputs
    rows, excerpts = rebuild(inputs, details)
    failures, counts = [], Counter()
    for b, t, k, a, u, j, rate, code in rows:
        x, y = gaps(times[a][:j]), gaps(times[u][:j])
        worst = max(abs(v-w) for v, w in zip(x, y))
        if (worst > MS) != (code == "gap") or min(x+y) <= 0:
            raise ValueError("Check A match failure type")
        limited, optimum, lo, hi = clock(x, y, rate)
        options = [*moves(a, u, j, b, k, inputs), *moves(u, a, j, t, k, inputs)]
        if details:
            print("test", b, a, u, j, worst, int(limited), int(optimum <= MS),
                  f"{float(optimum):.6f}", f"{float(lo):.12f}", f"{float(hi):.12f}", len(options))
            print("differences", b, *(left-right for left, right in zip(x, y)))
            for choice in options:
                print("move", b, *choice)
                if code == "gap":
                    line, index = choice[:2]
                    print("inspect", b, rec[line], line, index, times[line][index-1])
        counts[a, u] += 1
        if code == "gap":
            failures.append((rec[b], b, a, u, limited, optimum <= MS, bool(options)))
            print("failure", b, "worst_ns", worst, "best_rate_ns", f"{float(optimum):.3f}",
                  "smallest_move_ns", min((abs(z[-1]) for z in options), default="-"))
    print("equal_index", len(rows), "distinct_A_pairs", len(counts),
          "repeated", sorted((a, u, n) for (a, u), n in counts.items() if n > 1))

    def summary(label, data):
        print(label, len(data), len({(r[2], r[3]) for r in data}),
              *(sum(z[i] for z in data) for i in (4, 5, 6)),
              sum(not z[5] and not z[6] for z in data))

    summary("all", failures)
    for tag, *_ in PAIRS:
        summary("tag "+tag, [z for z in failures if z[0].startswith(tag)])
    for r in sorted(excerpts):
        summary("omit "+r, [z for z in failures if z[0] != r])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("s01", type=Path)
    cli.add_argument("--details", action="store_true")
    opt = cli.parse_args()
    main(opt.s01, opt.details)
