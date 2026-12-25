"""T-1316. One onset, two local histories. Standard library and #768's timing helpers."""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from statistics import mean
from typing import NamedTuple

sys.path.append(str(Path(__file__).resolve().parent))  # allow the sibling with python -I
from pulse_portability import PIN, SEC, MS, Row, candidates, ticks

CUT = 2500 * MS


class View(NamedTuple):
    call: Row
    prev: Row
    pause: int
    switch: bool

    @property
    def short(self) -> bool:
        return self.pause < CUT


def read(path: Path):
    if sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Expected S19A at aab40e2")
    tags, recs = defaultdict(list), defaultdict(list)
    roles, marks = {}, {}
    clicks = 0
    with path.open(encoding="utf-8", newline="") as f:
        for i, raw in enumerate(csv.DictReader(f), 2):
            n, tag, t = int(raw["nClicks"]), raw["Tag"], ticks(raw["TsTo"])
            day = datetime.strptime(raw["Date"][-4:] + tag[2:5], "%Y%j").date().isoformat()
            clicks += n
            gaps = []
            for j in range(1, min(n, 41)):
                x = ticks(raw[f"ICI{j}"])
                if x <= 0:
                    break
                gaps.append(x)
            row = Row(i, day, tag, t, tuple(gaps), raw["REC"], "")
            marks[i] = row.marks  # partial predecessors retain their observed prefix
            if len(gaps) != n - 1:
                row = row._replace(gaps=())  # ineligible for complete-call checks
            roles[i] = int(raw["Whale"] or "0")
            recs[tag, row.rec].append(row)
            tags[tag].append(row)
    print("tags excerpts rows clicks", len(tags), len(recs), len(roles), clicks)
    return tags, recs, marks, roles


def gap(now: int, prior: tuple[int, ...]) -> int | None:
    """Only the immediate predecessor's clicks through the new mark are visible."""
    if now - prior[0] > 10 * SEC:
        return None
    last = None
    for pulse in prior[1:]:
        if pulse > now:
            break
        last = pulse
    return now - last if last is not None and last < now else None


def freeze(recs, marks):
    flags = {}
    for rows in recs.values():
        ordered = sorted(rows, key=lambda r: (r.start, r.line))
        starts = Counter(r.start for r in ordered)
        for p, t in zip(ordered, ordered[1:]):
            if starts[p.start] > 1 or starts[t.start] > 1:
                continue
            pause = gap(t.start, marks[p.line])
            if pause is not None:
                flags[t.line] = p, pause
    return flags


def links(tags):
    """Retrospective S19A timing links as in #1271. Never use roles or IPIs."""
    starts = Counter((r.tag, r.start) for rows in tags.values() for r in rows)
    edges = []
    for a, b in combinations(sorted(tags), 2):
        if tags[a][0].day == tags[b][0].day:
            edges.extend(candidates(tags[a], tags[b]))
    degree = Counter(r.line for edge in edges for r in edge)
    clean = [(a, b) for a, b in edges if all(degree[r.line] == 1 and
             starts[r.tag, r.start] == 1 for r in (a, b))]
    pairs = [(a, b) for a, b in clean if any(
        a != x and a.tag == x.tag and b.tag == y.tag and
        max(abs(a.start-x.start), abs(b.start-y.start)) <= 60 * SEC and
        abs((a.start-b.start) - (x.start-y.start)) <= 100 * MS for x, y in clean)]
    print("candidates unique-untied corroborated", len(edges), len(clean), len(pairs))
    return pairs


def evaluate(pairs, flags, roles):
    def side(t):
        p, g = flags[t.line]
        return View(t, p, g, roles[t.line] != roles[p.line])

    scores, lost = [], Counter()
    for a, b in pairs:
        have = [r for r in (a, b) if r.line in flags]
        if len(have) < 2:
            if have:
                lost["only short" if flags[have[0].line][1] < CUT else "only long"] += 1
            else:
                lost["neither"] += 1
        elif any(roles[r.line] <= 0 or roles[flags[r.line][0].line] <= 0 for r in (a, b)):
            lost["unknown role"] += 1
        else:
            scores.append((side(a), side(b)))
    print("unscored links", dict(lost))
    return sorted(scores, key=lambda z: (z[0].call.day, z[0].call.tag, z[0].call.start))


def ceiling(left, right):
    """Max correct directions under one shared permutation in a cell.

    Pair A's (flag, switch) with B's (switch, flag). Identical states can
    always be paired first by the triangle inequality. Among unmatched
    states any opposite-parity pair has one bit right, all others zero.
    """
    a, b = Counter(left), Counter(right)
    same = sum((a & b).values())
    x, y = a - b, b - a
    even = lambda c: c[0, 0] + c[1, 1]
    rest = len(left) - same
    return 2*same + min(even(x), rest-even(y)) + min(even(y), rest-even(x))


def score(rows):
    cells, days = defaultdict(list), defaultdict(Counter)
    for a, b in rows:
        cells[a.call.day, a.call.tag, b.call.tag, a.call.rec, b.call.rec].append((a, b))
    for (day, *_), cell in cells.items():
        d, n = days[day], len(cell)
        movable = False
        for i in (0, 1):
            w = sum(z[i].short for z in cell)
            y = sum(z[1-i].switch for z in cell)
            hits = sum(z[i].short and z[1-i].switch for z in cell)
            d.update(tp=hits, fp=w-hits, fn=y-hits, tn=n-w-y+hits, repeat=n-y,
                     own=sum(z[i].short == z[i].switch for z in cell),
                     null=F(w*y + (n-w)*(n-y), n))
            movable |= 0 < w < n and 0 < y < n
        best = ceiling([(a.short, a.switch) for a, b in cell],
                       [(b.switch, b.short) for a, b in cell])
        d.update(n=n, cells=1, best=best, mixed=int(movable), informative=n if movable else 0)
    return days


def report(label, rows):
    days = score(rows)
    print(label, len(rows), "targets")
    print("date n cells informative TP FP FN TN cross% rotate% own% repeat% max% gain-pp")
    rates = []
    for day, d in sorted(days.items()):
        k = 2*d["n"]
        values = [F(v, k) for v in (d["tp"]+d["tn"], d["null"], d["own"], d["repeat"], d["best"])]
        values.append(values[0] - values[1])
        rates.append(values)
        print(day, *(d[m] for m in ("n", "cells", "informative", "tp", "fp", "fn", "tn")),
              *(f"{float(x)*100:.4f}" for x in values))
    if not rates:
        return
    avg = list(map(mean, zip(*rates)))
    g = [v[-1] for v in rates]
    omit = [mean(g[:i]+g[i+1:]) for i in range(len(g))] if len(g) > 1 else []
    print("equal dates", *(f"{float(x)*100:.4f}" for x in avg),
          "omit", *(f"{float(x)*100:.4f}" for x in omit))
    if label == "primary":
        print("mixed cells, informative targets", sum(d["mixed"] for d in days.values()),
              sum(d["informative"] for d in days.values()))
        enough = (len(rows) >= 50 and len(days) >= 3 and
                  sum(d["informative"] for d in days.values()) >= 20 and
                  sum(d["informative"] > 0 for d in days.values()) >= 2)
        print("verdict", "inconclusive" if not enough else
              "lead" if avg[-1] >= F(1, 20) and min(omit) > 0 else "retire")


def run(path: Path, details: bool):
    tags, recs, marks, roles = read(path)
    flags = freeze(recs, marks)
    print("decisions short long", len(flags), sum(g < CUT for _, g in flags.values()),
          sum(g >= CUT for _, g in flags.values()))
    pairs = links(tags)
    rows = evaluate(pairs, flags, roles)
    paired = {(x.line, y.line) for x, y in pairs}
    by_prev, done, separate, used = defaultdict(list), [], [], set()
    agreement = Counter()
    for a, b in rows:
        same = (a.prev.line, b.prev.line) in paired
        by_prev[same].append((a, b))
        finished = all(v.prev.gaps and marks[v.prev.line][-1] < v.call.start for v in (a, b))
        if finished:
            done.append((a, b))
        agreement[a.short, b.short, int(a.switch) + int(b.switch), finished] += 1
        ids = {a.call.line, a.prev.line, b.call.line, b.prev.line}
        if used.isdisjoint(ids):
            separate.append((a, b))
            used.update(ids)
        if details:
            print("pair", a.call.day, a.prev.line, a.call.line, b.prev.line, b.call.line,
                  a.pause, b.pause, int(a.switch), int(b.switch), int(same), int(finished))
    print("shortA shortB switches both-finished targets")
    for key, n in sorted(agreement.items()):
        print(*map(int, key), n)
    report("primary", rows)
    report("linked predecessors", by_prev[True])
    report("other predecessors", by_prev[False])
    report("finished", done)
    report("disjoint", separate)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    run(args.csv, args.details)
