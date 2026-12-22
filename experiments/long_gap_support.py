"""Audit two-tag support for the T-551 long gaps. Python 3.11+, standard library."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate
from pathlib import Path

DEV = {"106", "114", "119", "061", "078", "085", "090"}
ORIGINAL = {215, 233, 1443, 1552, 1844, 1902, 1948, 2008, 2045, 2080}
EXTRA = {515, 1010}
TOL = Decimal(".002")


@dataclass(frozen=True)
class Coda:
    row: int
    rec: str
    start: Decimal
    count: int
    role: int
    credit: bool
    gaps: tuple

    @property
    def own(self):
        return self.role == 1

    @property
    def tag(self):
        return self.rec[:6]

    @property
    def complete(self):
        return len(self.gaps) == self.count - 1

    def opening(self):
        g = self.gaps[:4]
        return len(g) == 4 and min(g) >= Decimal(".015") and sum(g) <= 2


def read(root, name):
    hashes = {f: h for h, f in map(str.split, Path(__file__).with_name(
        "inputs.sha256").read_text().splitlines())}
    path = root/name
    if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[name]:
        raise ValueError(name)
    result = defaultdict(list)
    with path.open(newline="") as f:
        for n, r in enumerate(csv.DictReader(f), 2):
            role = int(r["Whale"])
            credit = "Focal" not in r or r["Focal"] == str(float(role == 1))
            gaps = []
            for k in range(1, int(r["nClicks"])):
                gap = Decimal(r.get(f"ICI{k}") or 0)
                if gap <= 0:
                    break
                gaps.append(gap)
            event = Coda(n, r["REC"], Decimal(r["TsTo"]), int(r["nClicks"]),
                         role, credit, tuple(gaps))
            result[event.tag[2:5]].append(event)
    return result


def same(x, y, full=False, tol=TOL):
    if full:
        if x.count < 3 or y.count != x.count or not (x.complete and y.complete):
            return False
        return all(abs(a-b) < tol for a, b in zip(x.gaps, y.gaps))
    return (min(len(x.gaps), len(y.gaps)) >= 4 and
            all(abs(a-b) < tol for a, b in zip(x.gaps[:4], y.gaps[:4])))


def clean(c, calls, full):
    marks = accumulate(c.gaps if full else c.gaps[:4], initial=c.start)
    other = [t for row in calls if row != c for t in accumulate(row.gaps, initial=row.start)]
    return not any(abs(u-v) <= TOL for u in marks for v in other)


def mode_without(left, right, a, b, x, y):
    offsets = Counter(round(v.start-u.start)
                      for u in left if u not in (a, b) and u.opening()
                      for v in right if v not in (x, y) and v.opening() and same(u, v))
    best = offsets.most_common(2)
    if best and best[0][1] >= 5 and (len(best) == 1 or best[1][1] < best[0][1]):
        return best[0][0]
    return None


def audit(day, events, totals, selected=None, loose=False, details=False):
    tags = defaultdict(list)
    used = set()
    for c in sorted(events, key=lambda r: (r.start, r.row)):
        tags[c.tag].append(c)
    tol = 2*TOL if loose else TOL
    for tag, local in tags.items():
        others = [v for k, v in tags.items() if k != tag]
        for a, b in zip(local, local[1:]):
            if selected is not None and b.row not in selected:
                continue
            if not a.own or b.own or not a.complete or len(b.gaps) < 4:
                continue
            if a.rec != b.rec and not loose:
                continue
            if not 4 <= b.start - a.start - sum(a.gaps) <= 8:
                continue
            totals["local"] += 1
            totals["second"] += bool(others)
            matches = [(remote, y) for remote in others for y in remote if same(b, y, tol=tol)]
            totals["B"] += bool(matches)
            both = [(x, y) for remote, y in matches for x in remote
                    if x != y and same(a, x, True, tol)]
            totals["both"] += bool(both)
            if details:
                print("case", day, a.row, b.row, "tags", len(tags),
                      "B", [y.row for _, y in matches], "both", [(x.row, y.row) for x, y in both])
                for x, y in both:
                    if x.start < y.start:
                        remote = tags[x.tag]
                        m = mode_without(local, remote, a, b, x, y)
                        offsets = x.start-a.start, y.start-b.start
                        ok = [clean(u, tags[u.tag], u in (a, x)) for u in (a, b, x, y)]
                        print("  views", (a.row, b.row), (x.row, y.row), "roles",
                              [u.role for u in (a, b, x, y)], "mode", m,
                              "rounded offsets", list(map(round, offsets)), "delta_ms",
                              (offsets[1]-offsets[0])*1000, "clean", ok)
            if loose:
                continue
            reciprocal = [(x, y) for x, y in both if not x.own and y.own and
                          all(v.credit for v in (a, b, x, y))]
            totals["roles"] += bool(reciprocal)
            ordered = [(x, y) for x, y in reciprocal if x.start < y.start]
            if len(ordered) != 1:
                continue
            x, y = ordered[0]
            if any(v.own and v.tag != u.tag and same(u, v, True)
                   for u in (a, y) for v in events):
                continue
            totals["unique"] += 1
            remote = tags[x.tag]
            if not all(clean(u, tags[u.tag], full) for u, full in
                       [(a, True), (b, False), (x, True), (y, False)]):
                continue
            totals["clean"] += 1
            mode = mode_without(local, remote, a, b, x, y)
            if mode is None:
                continue
            totals["anchor"] += 1
            left, right = round(x.start-a.start), round(y.start-b.start)
            if left == right == mode:
                link = frozenset((a.row, b.row, x.row, y.row))
                if link not in used:
                    totals["supported"] += 1
                    used.add(link)
            elif left == right and 1 <= abs(left-mode) <= 10:
                totals["decoys"] += 1


def main(root):
    for name in ("S01/sperm-whale-dialogues.csv", "retag.csv"):
        days = read(root, name)
        print(name, "date tags rows listed_clicks incomplete no_credit |",
              "local second B both roles unique clean anchor supported decoys | loose_local loose_B loose_both")
        panels, counts = defaultdict(Counter), defaultdict(list)
        for d, events in sorted(days.items()):
            panel = "dev" if d in DEV else "103a" if d == "103" else "spent"
            c, loose = Counter(), Counter()
            audit(d, events, c, details=True)
            audit(d, events, loose, loose=True)
            c.update({"loose_"+k: loose[k] for k in ("local", "B", "both")})
            panels[panel].update(c)
            counts[panel].append(c["supported"])
            print(d, len({e.tag for e in events}), len(events), sum(e.count for e in events),
                  sum(not e.complete for e in events), sum(not e.credit for e in events), "|",
                  *(c[k] for k in "local second B both roles unique clean anchor supported decoys".split()),
                  "|", c["loose_local"], c["loose_B"], c["loose_both"])
        for label, counter in panels.items():
            print("panel", label, dict(counter), "supported", counter["supported"],
                  "dates", sum(v > 0 for v in counts[label]), "without largest",
                  counter["supported"]-max(counts[label]))
        if name.startswith("S01"):
            for selected in (ORIGINAL, ORIGINAL | EXTRA):
                c = Counter()
                for day in DEV:
                    audit(day, days[day], c, selected)
                assert c["local"] == len(selected)
                print("T-551", len(selected), dict(c), "supported", c["supported"])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
