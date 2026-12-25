"""T-669. Predict the local role two positions back, conditional on a next mark."""
import argparse
from collections import Counter, defaultdict
import csv
from itertools import groupby, product
from math import comb, isfinite, lcm
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pair_range as pr

OLD = {"29-04-2014", "19-03-2015", "31-03-2015", "01-04-2015"}


def combine(a, b):
    out = Counter()
    for i, p in a.items():
        for j, q in b.items():
            out[i+j] += p*q
    return out


def ways(n, runs, edges):
    # Distribute n calls among ordered runs of one role. A singleton
    # on a segment edge cannot be the middle of a scored triple.
    out = Counter()
    for short in range(runs+1):
        long = runs-short
        extra = n-short-2*long
        if extra < 0:
            continue
        splits = comb(extra+long-1, long-1) if long else int(extra == 0)
        if not splits:
            continue
        for e in range(max(0, short-runs+edges), min(short, edges)+1):
            hits = extra+short-e
            out[hits] += splits*comb(edges, e)*comb(runs-edges, short-e)
    assert sum(out.values()) == comb(n-1, runs-1)
    return out


def distribution(seq):
    counts = Counter(seq)
    if len(counts) == 1:
        return Counter({len(seq)-2: 1})
    assert len(counts) == 2
    runs = Counter(k for k, _ in groupby(seq))
    edge = Counter((seq[0], seq[-1]))
    a, b = counts
    return combine(*(ways(counts[k], runs[k], edge[k]) for k in (a, b)))


def hits(seq, step=1):
    triples = list(zip(seq[::step], seq[1::step], seq[2::step]))
    return Counter((a != b, b != c) for a, b, c in triples)


def selftest():
    for n in range(3, 10):
        by_key = defaultdict(Counter)
        for seq in product((0, 1), repeat=n):
            key = seq[0], seq[-1], tuple(sorted(Counter(zip(seq, seq[1:])).items()))
            by_key[key][sum(x == z for x, z in zip(seq, seq[2:]))] += 1
        for seq in product((0, 1), repeat=n):
            key = seq[0], seq[-1], tuple(sorted(Counter(zip(seq, seq[1:])).items()))
            assert distribution(seq) == by_key[key]


def segments(rows, limit, exclusions):
    for _, block in groupby(sorted(rows, key=lambda r: (r["rec"], r["t"])),
                            key=lambda r: r["rec"]):
        block = list(block)
        times = Counter(r["t"] for r in block)
        buf = []
        for r in block:
            ok = (r["role"] > 0 and r["n"] >= 2 and isfinite(r["t"]) and
                  all(isfinite(g) and g > 0 for g in r["gaps"]) and times[r["t"]] == 1)
            reason = None
            if not ok:
                reason = "invalid/tied"
            elif buf and r["t"] <= buf[-1]["clicks"][-1]:
                reason = "overlap"
            elif buf and r["t"]-buf[-1]["t"] > limit:
                reason = "long"
            if reason:
                exclusions[reason] += 1
                if buf:
                    yield buf
                buf = []
            if ok:
                buf.append(r)
        if buf:
            yield buf


def summarize(h):
    n = h.total()
    correct = h[False, False]+h[True, True]
    switches = h[False, True]+h[True, True]
    return correct/n, switches/n, 1-switches/n


def paths(group, threshold, step):
    seq = [r["role"] for r in group]
    bands = [v["t"]-u["t"] > threshold for u, v in zip(group, group[1:])]
    left = Counter(zip(seq, seq[1:], bands))
    roles = sorted(set(seq))
    out = Counter()

    def extend(i, prev, current, score):
        if i == len(bands):
            if current == seq[-1]:
                out[score] += 1
            return
        for nxt in roles:
            edge = current, nxt, bands[i]
            if left[edge]:
                left[edge] -= 1
                hit = i > 0 and (i-1) % step == 0 and prev == nxt
                extend(i+1, current, nxt, score+hit)
                left[edge] += 1
    extend(0, None, seq[0], 0)
    return out


def tail(dist, observed):
    return sum(n for k, n in dist.items() if k >= observed)/dist.total()


def check(segments_by_date, threshold, step):
    daily = {}
    variable = 0
    for date, segments_for_day in segments_by_date.items():
        dist = Counter({0: 1})
        trials = correct = 0
        for group in segments_for_day:
            seq = [r["role"] for r in group]
            h = hits(seq, step)
            w = paths(group, threshold, step)
            if threshold == 8 and step == 1:
                assert w == distribution(seq)
            trials += h.total()
            correct += h[False, False]+h[True, True]
            variable += len(w) > 1
            dist = combine(dist, w)
        daily[date] = (trials, correct, dist)
    scale = lcm(*(n for n, _, _ in daily.values()))
    joint = equal = minus = Counter({0: 1})
    full = weighted = smaller = 0
    for date, (n, correct, dist) in daily.items():
        joint = combine(joint, dist)
        equal = combine(equal, {k*(scale//n): v for k, v in dist.items()})
        full += correct
        weighted += correct*(scale//n)
        if date != "02-03-2015":
            smaller += correct
            minus = combine(minus, dist)
    print("check threshold step variable", threshold, step, variable,
          "hits", full, "pooled, equal, omitted tails",
          tail(joint, full), tail(equal, weighted), tail(minus, smaller),
          "expected equal", sum(k*v for k, v in equal.items())/equal.total()/scale/len(daily))


def run(tags, dates, old=False, last=False, limit=8, singles=False, rows=False):
    print("old last limit singles", old, last, limit, singles)
    pooled, joint, dropped, disjoint = Counter(), Counter({0: 1}), Counter(), Counter()
    scores, thirds = [], []
    kept = defaultdict(list)
    for day, options in sorted(dates.items()):
        if (day in OLD) != old:
            continue
        tag = sorted(options)[-1 if last else 0]
        daily, dist, side = Counter(), Counter({0: 1}), Counter()
        nseg = variable = 0
        dropped["input"] += len(tags[tag])
        for group in segments(tags[tag], limit, dropped):
            seq = [r["role"] for r in group]
            roles = len(set(seq))
            if len(seq) < 3 or roles > 2 or (roles == 1 and not singles):
                reason = "short" if len(seq) < 3 else "many" if roles > 2 else "one"
                dropped[reason] += 1
                dropped[reason+" rows"] += len(seq)
                continue
            kept[day].append(group)
            h, w = hits(seq), distribution(seq)
            nseg += 1
            variable += len(w) > 1
            daily.update(h)
            side.update(hits(seq, 3))
            dist = combine(dist, w)
            if rows:
                print("segment", tag, group[0]["rec"], *(r["row"] for r in group))
        print(day, tag, nseg, variable, daily.total(), end=" ")
        if not daily:
            print("abstain")
            continue
        expected = sum(i*p for i, p in dist.items())/dist.total()/daily.total()
        scores.append((*summarize(daily), expected, int(variable > 0)))
        thirds.append(summarize(side))
        print(*scores[-1][:4])
        pooled.update(daily)
        disjoint.update(side)
        joint = combine(joint, dist)
    print("exclusions", dropped)
    if not (old or last or singles) and limit == 8:
        for threshold, step in [(8, 1), (2, 1), (4, 1), (8, 3)]:
            check(kept, threshold, step)
    print("previous switch, next switch", pooled, "disjoint", disjoint)
    if not scores:
        return
    observed, switch, repeat, expected, varied = zip(*scores)
    gain = [a-b for a, b in zip(observed, expected)]
    actual = pooled[False, False]+pooled[True, True]
    tail = sum(p for i, p in joint.items() if i >= actual)
    print("dates variable hits n", len(scores), sum(varied), actual, pooled.total())
    print("equal date accuracy switch repeat expected", *map(mean, (observed, switch, repeat, expected)))
    print("disjoint accuracy switch repeat", *map(mean, zip(*thirds)))
    print("tail", tail/joint.total(), "ways", joint.total())
    if len(gain) > 1:
        deleted = [(sum(gain)-v)/(len(gain)-1) for v in gain]
        print("gain and omission range", mean(gain), min(deleted), max(deleted))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("root", type=Path)
    p.add_argument("--rows", action="store_true")
    args = p.parse_args()
    selftest()
    data = pr.read(args.root)
    by_tag, dates = defaultdict(list), defaultdict(list)
    with pr.checked(args.root, "S01/sperm-whale-dialogues.csv").open(newline="") as f:
        for r, raw in zip(data, csv.DictReader(f), strict=True):
            r["role"] = int(raw["Whale"]) if raw["Whale"].isdigit() else 0
            by_tag[r["tag"]].append(r)
    for tag, found in pr.dates(args.root, data).items():
        found.pop("unmatched", None)
        if not found and tag == "133a":
            with pr.checked(args.root, "S19A/dswp-2014-2016-retagged-maor-2025.csv").open(
                    newline="", encoding="utf-8-sig") as f:
                matches = [r for r in csv.DictReader(f) if r["Tag"] == "sw133a"]
            assert {r["rec"] for r in by_tag[tag]} <= {r["REC"] for r in matches}
            found.update(r["Date"] for r in matches)
        day, = found
        dates[day].append(tag)
    print("rows tags dates", len(data), len(by_tag), len(dates))
    for old in (False, True):
        for setting in (dict(rows=args.rows), dict(last=True), dict(limit=4), dict(singles=True)):
            run(by_tag, dates, old, **setting)
