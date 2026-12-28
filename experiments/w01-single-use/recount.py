"""Independent replay from the three pinned inputs, with a forward matching DP."""
import argparse
import csv
import os
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations_with_replacement
from math import factorial, prod
from pathlib import Path
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
CALENDAR = {
    "106": "2014-04-16", "114": "2014-04-24", "119": "2014-04-29",
    "061": "2015-03-02", "078": "2015-03-19", "085": "2015-03-26", "090": "2015-03-31",
}
TAGS = {"sw106a", "sw106b", "sw114a", "sw114b", "sw119a", "sw119b", "sw061b",
        "sw078a", "sw078b", "sw078c", "sw085a", "sw090a", "sw090b"}
SOURCES = ("S01", "S19A")
TOL = Q(1, 1000)


class Entry(NamedTuple):
    rec: str
    time: Q
    gaps: tuple

    @property
    def day(self):
        return CALENDAR[self.rec[2:5]]


def verified(path, key):
    if sha256(path.read_bytes()).hexdigest() != key:
        raise ValueError(f"Bad digest for {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def load(folder, s):
    rel = ("S01/sperm-whale-dialogues.csv" if s == "S01"
           else "S19A/dswp-2014-2016-retagged-maor-2025.csv")
    sums = (HERE.parent / "inputs.sha256").read_text().splitlines()
    digest, = [x.split()[0] for x in sums if x.endswith("  " + rel)]
    raw = {}
    for num, row in enumerate(verified(folder / rel, digest), 2):
        text = (row.get(f"ICI{j}") for j in range(1, int(row["nClicks"])))
        raw[num] = Entry(row["REC"][0:6], Q(row["TsTo"]), tuple(Q(v) if v else None for v in text))
    return raw


def align(x, y):
    def valid(r):
        return len(r.gaps) >= 2 and all(a and a > 0 for a in r.gaps[:2])

    ordered = sorted((r.time, j) for j, r in y.items() if valid(r))
    times = [v for v, _ in ordered]
    for shift in (0, -30, 30):
        candidates = []
        for i, row in x.items():
            if not valid(row):
                continue
            t = row.time - shift
            for _, j in ordered[bisect_left(times, t - TOL):bisect_right(times, t + TOL)]:
                b = y[j]
                if row.rec == b.rec and max(abs(row.gaps[g] - b.gaps[g]) for g in (0, 1)) <= TOL:
                    candidates.append((i, j))
        ix = Counter(i for i, _ in candidates)
        iy = Counter(j for _, j in candidates)
        match = {i: j for i, j in candidates if ix[i] + iy[j] == 2}
        print("link", shift, len(match), len(x)-len(ix), len(ix)-len(match), len(y)-len(iy), len(iy)-len(match))
        if shift == 0:
            primary = match
        elif match:
            raise ValueError("Shifted release has a unique link")
    return primary


def mark_filter(dev):
    stamps = defaultdict(list)
    excluded = set()
    for i, r in dev.items():
        t = r.time
        if r.rec == "sw078c" and t >= 16346:
            excluded.add(i)
        stamps[r.rec].append((t, i))
        for g in r.gaps:
            if g is None or g < Q(3, 200):
                excluded.add(i)
            if not g or g < 0:
                break
            t += g
            stamps[r.rec].append((t, i))
    for group in stamps.values():
        group.sort()
        for pos, (t, i) in enumerate(group):
            j = pos - 1
            while j >= 0 and group[j][0] >= t - TOL:
                if i != group[j][1]:
                    excluded.update((i, group[j][1]))
                j -= 1
    return excluded


def rhythm(gaps):
    first, second = gaps[:2]
    if any(t < .015 - 1e-8 for t in gaps[:8]) or max(first, second) > .23 + 1e-7:
        return
    start = 0
    if max(first, second) >= .1 - 1e-10:
        start = 1 if first >= second else 2
    a, b = sorted(gaps[start:start+6])[2:4]
    if .03 <= (a+b)/2 <= .06:
        return (a+b)/2


def cohorts(s, raw, dev, lost, extra):
    links, ignore, compound = [], set(), set()
    for r in verified(HERE.parents[1] / "tools/coda-pairs.csv",
                      "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"):
        if r["table"] != {"S01": "dialogues", "S19A": "S19A"}[s]:
            continue
        lines = [int(r[prefix+"line"]) for prefix in ("", "other_")]
        for line, tag in zip(lines, (r["tag"], r["other_tag"])):
            if raw[line].rec != tag:
                raise ValueError("Bad row ID")
        links.append((set(lines), 1-int(r["usual_rule"])))
        ignore.add(int(r["click_twice"]) if r["click_twice"] else sorted(lines)[1])
        if int(r["part"]):
            compound.update(lines)

    nine = {i for i in dev if len(dev[i].gaps) >= 8}
    valid = {}
    missing = invalid = 0
    for i in sorted(nine):
        r = dev[i]
        if s == "S19A":
            if None in r.gaps:
                missing += 1
                continue
            if not all(t > 0 for t in r.gaps):
                invalid += 1
                continue
            valid[i] = tuple(float(g) for g in r.gaps)
        else:
            start, dt = float(r.time), 0.
            times = [start]
            for v in r.gaps:
                dt += float(v)
                times.append(start + dt)
            valid[i] = tuple(t - times[pos] for pos, t in enumerate(times[1:]))
    legacy = set()
    for i, a in valid.items():
        for j in legacy:
            b = valid[j]
            if dev[i].day != dev[j].day or dev[i].rec == dev[j].rec or len(a) != len(b):
                continue
            if max(map(lambda x, y: abs(x-y), a, b)) < .002:
                break
        else:
            legacy.add(i)
    pools = {}
    for mode, subset in (("old", legacy), ("list", valid.keys() - ignore)):
        pool = {}
        for i in sorted(subset):
            g = valid[i]
            if max(g[0], g[1]) > .23 + 1e-10 or rhythm(g) is None:
                continue
            rounded = tuple(round(z, 7) for z in g)
            pace = rhythm(rounded)
            if pace is not None:
                trigger = next((k for k, v in enumerate(rounded, 1) if k >= 8 and v >= .1), 0)
                pool[i] = (pace, trigger, rounded)
        print("screen", s, mode, len(raw), len(dev), len(nine), missing, invalid,
              len(valid) - len(subset), len(subset) - len(pool), len(pool))
        pools[mode] = pool
    for stage, bucket in {"all": raw, "dev": dev, "nine": nine, **pools}.items():
        flags = [flag for lines, flag in links if lines.issubset(bucket)]
        print("pairs", s, stage, len(flags), sum(flags), len(ignore.intersection(bucket)))
        if stage == "list" and flags:
            raise ValueError("A listed pair survived")
    print("lost", s, *sorted(lost))
    return pools, {"base": set(), "lost": lost,
                     "strict": lost | extra | compound | mark_filter(dev)}


def make_edges(pool, skip, dev, arms, arm, table):
    """Construct risk sets by click count, without comparing suffixes for ranking."""
    active = {i: pool[i] for i in pool if i not in skip}
    risk = defaultdict(list)
    for j, (pace, trigger, g) in active.items():
        for k in range(8, trigger or len(g)+1):
            risk[dev[j].day, k].append((j, sum(g[:k]), pace))
    alarms = {}
    edges = {}
    for i, (p, k, g) in active.items():
        remaining, control = -1, ()
        if k:
            remaining = len(g) - k
            options = {}
            for j, time, q in risk[dev[i].day, k]:
                diff = abs(time - sum(g[:k]))
                if abs(q-p) <= .01 and diff <= .1:
                    options[j] = diff + 4*abs(q-p)
            ids = sorted(options, key=options.get)[:3]
            control = tuple((j, len(active[j][2])-k) for j in ids)
            alarms[i] = (k, remaining, control)
            for j, r in control:
                edges[i, j, k] = int(r > 2) - int(remaining > 2)
        arms[table, i, k, remaining, control].append(arm)
    return len(active), alarms, edges


def optimal(graph):
    """Solve twice by sweeping vertices. State stores already occupied future endpoints."""
    adj = defaultdict(dict)
    for (i, j, k), score in graph.items():
        adj[i][j] = adj[j][i] = score
    pending = set(adj)
    schedule = []
    while pending:
        node = min(pending, key=lambda v: (len(adj[v].keys() & pending), v))
        pending.remove(node)
        schedule.append((node, [(w, a) for w, a in adj[node].items() if w in pending]))

    def run(sign):
        # One more pair always outweighs every possible change in signed excess.
        scale = len(adj) + 1
        states = {frozenset(): 0}
        for v, choices in schedule:
            nxt = {}
            for taken, score in states.items():
                free = taken - {v}
                nxt[free] = max(score, nxt.get(free, -1))
                if v not in taken:
                    for w, value in choices:
                        if w not in taken:
                            updated = taken | {w}
                            nxt[updated] = max(nxt.get(updated, -1), score + scale + sign*value)
            states = nxt
        answer = states[frozenset()]
        count = (answer + scale//2)//scale
        return count, sign * (answer - scale*count)

    n, least = run(-1)
    m, most = run(1)
    if n != m:
        raise ArithmeticError("Different maximum cardinalities")
    return n, least, most


def report(label, dev, eligible, forecasts, graph, conflicts=0):
    per_date = {}
    matched_days = []
    hit_count = matched_count = observed = 0
    expected = Q()
    for day in CALENDAR.values():
        pairs = {e: value for e, value in graph.items() if dev[e[0]].day == day}
        per_date[day] = optimal(pairs)
        stats = ["-"] * 5
        if forecasts is not None:
            items = [a for i, a in forecasts.items() if dev[i].day == day]
            right = sum(t < 3 for _, t, _ in items)
            compared = [a for a in items if a[2]]
            wins = sum(t < 3 for _, t, _ in compared)
            null = sum((Q(len(peers) - sum(t > 2 for _, t in peers), len(peers))
                        for _, _, peers in compared), Q())
            stats = [right, len(items), wins, len(compared), null]
            observed += wins
            hit_count += right
            expected += null
            matched_count += len(compared)
            if compared:
                matched_days.append(wins - null)
        print("day", *label, day, *stats, len(pairs), *per_date[day])
    total = tuple(map(sum, zip(*per_date.values())))
    if label == ("S01", "base", "old") and total != (28, 4, 11):
        raise ValueError("Disjoint control failed")
    deletion = [sum(l for d, (_, l, _) in per_date.items() if d != day) for day in per_date]
    test = "PASS" if min(deletion + [total[1]]) > 0 else "FAIL"
    if sum(v[0] > 0 for v in per_date.values()) <= 1:
        test = "INCONCLUSIVE"
    stats = ["-"] * 7
    if forecasts is not None:
        score = [hit_count, len(forecasts), observed, matched_count, expected]
        if label[1:] == ("base", "old"):
            target = ([71, 74, 52, 54, Q("98/3")] if label[0] == "S01"
                      else [65, 70, 49, 51, Q("187/6")])
            if score != target:
                raise ValueError("Historical benchmark failed")
        effect = observed - expected
        gate = "INCONCLUSIVE"
        if len(matched_days) >= 4 and matched_count >= 30:
            if effect <= 0:
                gate = "FAIL"
            elif (effect >= max(5, Q(matched_count, 10))
                  and min(effect-t for t in matched_days) > 0
                  and sum((v > 0) - (v < 0) for v in matched_days) > 0):
                gate = "PASS"
        stats = [eligible, *score, gate]
    print("total", *label, *stats, len(graph), conflicts, *total, min(deletion), max(deletion), test)
    return per_date


def resample(s, mask, old, new):
    days = [d for d in old if old[d][0] + new[d][0]]
    n = len(days)
    if n == 0:
        return
    for version, results in (("old", old), ("list", new)):
        counts = Counter((results[d][1] > 0) - (results[d][1] < 0) for d in days)
        up, down = counts[1], counts[-1]
        # Repeated convolution of the fair sign distribution.
        pmf = [Q(1)]
        for _ in range(up + down):
            pmf = [(a+b)/2 for a, b in zip([0]+pmf, pmf+[0])]
        print("sign", s, mask, version, up, counts[0], down, sum(pmf[up:]))
    dist = [Counter() for _ in range(3)]
    for draw in combinations_with_replacement(days, n):
        multiplicity = factorial(n) // prod(factorial(v) for v in Counter(draw).values())
        x = sum(old[d][1] for d in draw)
        y = sum(new[d][1] for d in draw)
        for bucket, v in zip(dist, [x, y, y-x]):
            bucket[v] += multiplicity

    def quantile(freq, percent):
        n_seen = 0
        for value in sorted(freq):
            n_seen += freq[value]
            if 1000*n_seen >= percent*n**n:
                return value
        raise ArithmeticError("Empty distribution")
    print("boot", s, mask, n**n, *(quantile(h, q) for h in dist for q in [25, 975]))


def replay(folder):
    raw = [load(folder, s) for s in SOURCES]
    dev = [{i: r for i, r in table.items() if r.rec in TAGS} for table in raw]
    print("link shift unique unmatched01 ambiguous01 unmatched19 ambiguous19")
    mapping = align(*dev)
    reverse = {v: k for k, v in mapping.items()}
    suspects = {2188, 2475, *range(901, 905)}
    print("screen table policy all dev nine missing nonpositive view opening eligible")
    print("pairs table stage links missed listed_removals")
    data = [cohorts("S01", raw[0], dev[0], {52, 129}, {reverse[j] for j in suspects if j in reverse}),
            cohorts("S19A", raw[1], dev[1], {mapping[52], mapping[129]}, suspects)]
    print("day table mask policy date raw_hits issued O matched E edges size L U")
    print("total table mask policy eligible raw_hits issued O matched E T78 edges disagree size L U minLOO maxLOO T843")
    print("sign table mask policy positive tied negative tail")
    print("boot table mask draws old_low old_high list_low list_high change_low change_high")
    manifest = defaultdict(list)
    for mask in ["base", "lost", "strict"]:
        days = defaultdict(list)
        for code, policy in enumerate(["old", "list"]):
            both = []
            for num, s in enumerate(SOURCES):
                pools, omissions = data[num]
                values = make_edges(pools[policy], omissions[mask], dev[num], manifest, mask[0]+str(code), s)
                days[s].append(report((s, mask, policy), dev[num], *values))
                both.append(values[2])
            other = {(reverse[i], reverse[j], k): value for (i, j, k), value in both[1].items()
                     if i in reverse and j in reverse}
            shared = other.keys() & both[0].keys()
            conflict = sum(other[e] != both[0][e] for e in shared)
            subset = {e: min(other[e], both[0][e]) for e in shared}
            days["common"].append(report(("common", mask, policy), dev[0], 0, None, subset, conflict))
        for s in (*SOURCES, "common"):
            resample(s, mask, *days[s])
    print("cases table line tag S19A_link k left peer/left arms")
    for (s, i, k, left, comparisons), codes in sorted(manifest.items()):
        link = mapping.get(i, "-") if s == "S01" else "-"
        ordered = ",".join(f"{line}/{tail}" for line, tail in comparisons)
        print("case", s, i, dev[SOURCES.index(s)][i].rec, link, k, left, ordered or "-", ",".join(codes))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", nargs="?", default=os.getenv("D", "~/whales2human-inputs"),
                     help="Root of the original input tree (default $D or ~/whales2human-inputs)")
    replay(Path(cli.parse_args().root).expanduser())
