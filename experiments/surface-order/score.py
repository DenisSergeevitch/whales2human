"""Reversed count support on spent Dominica records. See plan.md."""
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations, product
from pathlib import Path
from statistics import mean

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import s06

DATES = "106 114 119 061 078 085 090 091 097 100 103 115 133 134".split()
PINS = {name: h for h, name in (line.split() for line in
        (ROOT / "experiments/inputs.sha256").read_text().splitlines() if line and not line.startswith("#"))}


def checked(folder, name):
    path = folder / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != PINS[name]:
        raise ValueError(name)
    return path


@dataclass(frozen=True)
class Mark:
    line: int
    tag: str
    bout: str
    role: int
    own: int
    start: float
    end: float
    n: int
    gaps: tuple


def read(folder):
    marks, tags, copies = {}, defaultdict(list), defaultdict(list)
    with checked(folder, "retag.csv").open() as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            tag = r["Tag"][2:]
            if tag == "133b":
                continue
            n = int(float(r["nClicks"]))
            start = float(r["TsTo"])
            m = Mark(i, tag, r["Bout"], int(float(r["Whale"])), int(float(r["Focal"])),
                     start, start + float(r["Duration"] or 0), n,
                     tuple(float(r[f"ICI{k}"] or 0) for k in range(1, min(n, 41))))
            marks[i] = m
            tags[tag].append(m)
    with (ROOT / "tools/coda-pairs.csv").open() as f:
        for r in csv.DictReader(f):
            if r["table"] == "S19A":
                i, j = int(r["line"]), int(r["other_line"])
                for x, y in ((i, j), (j, i)):
                    copies[x].append(marks.get(y) if r["part"] == "0" else None)
    return tags, copies


def clean(m, rows, t):
    return (3 <= m.n <= 41 and min(m.gaps) >= .015 and m.end > m.start
            and abs(m.end - m.start - sum(m.gaps)) <= .010
            and not (m.tag == "061b" and m.line in (52, 53, 129, 130))
            and not any(o != m and o.start < t and o.end >= m.start - .010
                        and o.start <= m.end + .010 for o in rows))


def companion(a, b, tags, copies):
    if any(len(copies[m.line]) != 1 for m in (a, b)):
        return None
    x, y = (copies[m.line][0] for m in (a, b))
    if not x or not y or x.tag != y.tag or x.start >= y.start:
        return None
    t = math.floor(y.end) + 2
    if all(o.own and o.n == m.n and clean(o, tags[o.tag], t)
           for o, m in ((x, a), (y, b))):
        return x, y


def candidates(tags, copies, counts):
    for tag, rows in tags.items():
        roles = defaultdict(list)
        for m in sorted(rows, key=lambda x: (x.start, x.line)):
            if m.role >= 2 and m.bout:
                roles[m.bout, m.role].append(m)
        for group in roles.values():
            for i, (a, b) in enumerate(zip(group, group[1:])):
                counts["adjacent"] += 1
                t = math.floor(b.end) + 2
                if a.own or b.own or a.start < t - 60 or (i+2 < len(group) and group[i+2].start < t):
                    counts["role/time"] += 1
                elif a.n == b.n:
                    counts["equal"] += 1
                elif a.end >= b.start or not clean(a, rows, t) or not clean(b, rows, t):
                    counts["quality"] += 1
                else:
                    counts["candidate"] += 1
                    yield a, b, companion(a, b, tags, copies)


def deployments():
    with (ROOT / "experiments/behaviour-labels/deployments.csv").open() as f:
        return {r["tag"][-4:]: (r["tag"], int(r["on_whale_s"]), int(r["off_whale_s"]))
                for r in csv.DictReader(f) if r["off_whale_s"]}


def filename(name):
    return "S06/" + name + ("prh13.mat" if name.endswith("134a") else "prh10.mat")


def depths(folder, needed):
    result = {}
    for tag in sorted(needed):
        name, on, off = deployments()[tag]
        m = s06.loadmat(checked(folder, filename(name)), repair=("faults", "end"),
                        variable_names=["p", "fs"])
        p, fs = m["p"].ravel().astype(float), float(m["fs"].squeeze())
        length = min(off, math.floor(len(p)/fs), 16346 if tag == "078c" else off)
        edges = np.ceil(np.arange(length + 1)*fs).astype(int)
        z = np.add.reduceat(p[:edges[-1]], edges[:-1]) / np.diff(edges)
        z[:on] = np.nan
        result[tag] = z
    return result


def state(a, b, depth):
    t, s = math.floor(b.end) + 2, math.floor(a.start) - 1
    z = depth[a.tag]
    if (t < 120 or len(z) < t or not np.isfinite(z[t-120:t]).all()
            or (a.tag == "091a" and t-120 < 6432 < t)):
        return "past"
    if max(z[s:t]) > 10 or any(z[j] - z[j-10] >= 1 for j in (s, t-1)):
        return "moving/deep"
    return (z[t-1] <= 2, z[t-1] <= z[t-11], max(z[t-61:t]) >= 50)


def history(a, b, t, rows):
    key = [b.end - a.end <= 10, min(3, sum(t-60 <= m.start < t and m.bout == a.bout
                                        and m.role == a.role for m in rows))]
    for role in (0, 1):
        ages = [t-m.end for m in rows if m.own == role and 0 < t-m.end <= 120]
        recent = sum(x <= 60 for x in ages)
        key.extend((min(3, recent), min(3, len(ages)-recent),
                    sum(min(ages, default=121) > x for x in (10, 60, 120))))
    return tuple(key)


@dataclass
class Case:
    tag: str
    t: int
    line: int
    counts: tuple
    down: bool
    base: tuple
    calls: tuple
    partner: tuple | None
    stayed: bool
    dive: bool

    @property
    def date(self):
        return self.tag[:3]


def score(chains, tags, depth, counts):
    for a, b, other in chains:
        t = math.floor(b.end) + 2
        z = depth[b.tag]
        base = state(a, b, depth)
        if isinstance(base, str):
            counts[base] += 1
            continue
        if t+151 > len(z) or not np.isfinite(z[t:t+151]).all() or (b.tag == "091a" and t <= 6432 < t+151):
            counts["follow-up"] += 1
            continue
        partner = None
        if other:
            alt = state(*other, depth)
            if isinstance(alt, tuple):
                partner = (other[0].tag, alt)
            else:
                counts["A "+alt] += 1
        else:
            counts["no clean companion"] += 1
        stayed = not any(min(z[j:j+10]) > 10 for j in range(t, t+120))
        dive = any(z[j-1] < 30 and min(z[j:j+31]) >= 30 and z[j+30]-z[j] >= 10
                   for j in range(t, t+120))
        yield Case(b.tag, t, b.line, tuple(sorted((a.n, b.n))), a.n > b.n,
                   base, history(a, b, t, tags[b.tag]), partner, stayed, dive)


def main(folder):
    tags, copies = read(folder)
    counts = Counter()
    chains = list(candidates(tags, copies, counts))
    needed = {a.tag for a, _, _ in chains} | {pair[0].tag for _, _, pair in chains if pair}
    if "--files" in sys.argv:
        for tag in sorted(needed):
            print(filename(deployments()[tag][0]))
        return
    cases = list(score(chains, tags, depths(folder, needed), counts))
    print(dict(counts))
    report(chains, cases)


def contrasts(cases):
    edges = [(x, y) for x, y in combinations(sorted(cases, key=lambda x: x.t), 2)
             if x.counts == y.counts and x.down != y.down]
    yield "reversal", edges
    for name, keep in [
        ("same tag", lambda x, y: x.tag == y.tag),
        ("disjoint", lambda x, y: y.t - x.t >= 271),
        ("pressure", lambda x, y: x.base == y.base),
        ("listings", lambda x, y: x.calls == y.calls),
        ("paired", lambda x, y: x.partner is not None and x.partner == y.partner),
    ]:
        edges = [(x, y) for x, y in edges if keep(x, y)]
        yield name, edges


def evaluate(edges):
    used = defaultdict(list)
    differences = defaultdict(list)
    swaps = []
    for x, y in sorted(edges, key=lambda e: (e[1].t - e[0].t, e[0].t, e[1].t,
                                            e[0].tag, e[0].line, e[1].line)):
        if any(abs(m.t - t) < 271 for t in used[x.tag] for m in (x, y)):
            continue
        used[x.tag].extend([x.t, y.t])
        high, low = (x, y) if x.down else (y, x)
        delta = int(high.stayed) - int(low.stayed)
        differences[x.date].append(delta)
        # Both swapped, neither swapped, or just one (prediction ties).
        swaps.append(mean((.5 - delta/2, .5 + delta/2, .5, .5)))
        print("  decreasing/increasing (line,stay)", x.tag, high.line, int(high.stayed),
              low.line, int(low.stayed))
    if not differences:
        print("  no score")
        return
    diffs = [mean(v) for v in differences.values()]
    n, wins = sum(d != 0 for d in diffs), sum(d > 0 for d in diffs)
    tail = sum(math.comb(n, k) for k in range(wins, n+1)) / 2**n
    print("  dates", dict(differences), "delta", mean(diffs), "credit", .5+mean(diffs)/2,
          "baseline", .5, "shuffle", mean(swaps), "sign tail", tail)


def swap_audit(cases):
    """Post-score support bound. Swap each window independently, even if it shares a mark."""
    pairs = [(i, j) for i, j in combinations(range(len(cases)), 2)
             if cases[i].counts == cases[j].counts]
    disjoint = [(i, j) for i, j in pairs if cases[i].tag == cases[j].tag
                and abs(cases[i].t-cases[j].t) >= 271]
    print("same composition", len(pairs), "disjoint on same tag", len(disjoint))
    for i, j in pairs:
        x, y = cases[i], cases[j]
        if x.down != y.down or (i, j) in disjoint:
            print("  lines", x.line, y.line, "seconds apart", abs(x.t-y.t),
                  "reversed", x.down != y.down, "same stay", x.stayed == y.stayed)
    counts = Counter()
    for order in product((False, True), repeat=len(cases)):
        edges = [(cases[i], cases[j]) for i, j in disjoint if order[i] != order[j]]
        counts[len(edges), sum(x.stayed != y.stayed for x, y in edges),
               sum(x.base == y.base and x.calls == y.calls for x, y in edges)] += 1
    print("swap (disjoint reversals, discordant, matched):", dict(counts))


def report(chains, cases):
    print("day candidates corroborated-before-pressure scored paired down/exits up/exits dives")
    for day in DATES:
        rows = [r for r in cases if r.date == day]
        starts = [o for a, b, o in chains if a.tag[:3] == day]
        print(day, len(starts), sum(o is not None for o in starts), len(rows),
              sum(r.partner is not None for r in rows),
              *(f"{sum(r.down == d for r in rows)}/{sum(r.down == d and not r.stayed for r in rows)}"
                for d in (True, False)), sum(r.dive for r in rows))
    for r in cases:
        if not r.stayed:
            print("exit", r.tag, r.line, "decreasing" if r.down else "increasing", "dive", r.dive)
    swap_audit(cases)
    largest = max(DATES, key=lambda d: sum(r.date == d for r in cases))
    for drop in (None, largest):
        print("omit", drop, "stage / edges / discordant / dates touching discordant edges")
        for stage, edges in contrasts([r for r in cases if r.date != drop]):
            discord = [(x, y) for x, y in edges if x.stayed != y.stayed]
            print(stage, len(edges), len(discord), sorted({r.date for e in discord for r in e}))
            if stage in ("listings", "paired"):
                evaluate(edges)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
