"""Can a match on one recorded return predict repetition on the next?"""

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from runpy import run_path

# Reuse the reviewed input checks, time rules and exclusion logic of T-3092.
parent = run_path(str(Path(__file__).resolve().parents[1] / "count-roles" / "audit.py"))
DATES, Trial, Call = (parent[name] for name in ("DATES", "Trial", "Call"))


@dataclass(frozen=True)
class Return:
    t: Trial
    r: Call | None
    follow: str
    screen: str
    intervening: tuple

    @property
    def match(self):
        return self.t.a.n == self.t.q.n

    @property
    def repeat(self):
        return self.follow == "ok" and self.t.q.n == self.r.n


def strict(t, r, intervening, linked, disputed):
    reason = parent["exclusion"](t, linked, disputed)
    if reason != "keep":
        return reason
    if r.end >= DATES[t.day][2] - 30:
        return "release_R"
    if not r.complete:
        return "incomplete_R"
    if r.row in linked:
        return "linked_R"
    if r.row in disputed:
        return "disputed_R"
    if intervening:
        return "intervening"
    return "keep"


def returns(calls, linked, disputed):
    groups = defaultdict(list)
    for c in calls:
        groups[c.tag, c.section].append(c)
    for group in groups.values():
        own = sorted((c for c in group if c.focal), key=lambda c: (c.start, c.row))
        others = [c for c in group if not c.focal]
        for i, (p, q) in enumerate(zip(own, own[1:])):
            if not 0 < q.start - p.end <= 30:
                continue
            a = max((c for c in others if p.end < c.end < q.start),
                    key=lambda c: (c.end, c.row), default=None)
            if a is None:
                continue
            t = Trial(p, a, q)
            r = own[i + 2] if i + 2 < len(own) else None
            if r is None:
                follow = "absent"
            elif r.start <= q.end:
                follow = "overlap"
            elif r.start - q.end > 30:
                follow = "long"
            else:
                follow = "ok"
            between = tuple(c.row for c in others if r and a.start < c.start < r.start)
            screen = strict(t, r, between, linked, disputed) if follow == "ok" else "-"
            yield Return(t, r, follow, screen, between)


def score(label, rows):
    cells = defaultdict(list)
    for x in sorted(rows, key=lambda x: (x.t.q.start, x.t.q.row)):
        t = x.t
        cells[t.q.tag, t.q.section, t.p.n, t.q.n].append(x)
    days = set()
    mixed = weight = low = high = 0
    expected = exposed = control = Fraction()
    for cell in cells.values():
        flags = [x.match for x in cell]
        outcomes = [x.repeat for x in cell]
        shifts = [sum(a and b for a, b in zip(flags[i:] + flags[:i], outcomes))
                  for i in range(len(cell))]
        low += min(shifts)
        high += max(shifts)
        expected += Fraction(sum(shifts), len(cell))
        n, m = sum(flags), len(cell) - sum(flags)
        if not n or not m:
            continue
        days.add(cell[0].t.day)
        mixed += 1
        w = min(n, m)
        weight += w
        exposed += w * Fraction(shifts[0], n)
        control += w * Fraction(sum(outcomes) - shifts[0], m)
    arms = [f"{sum(x.repeat for x in rows if x.match == b)}/"
            f"{sum(x.match == b for x in rows)}" for b in (True, False)]
    contrast = (f"{exposed/weight} {control/weight} {(exposed-control)/weight}"
                if weight else "NA NA NA")
    print(label, len(rows), *arms, f"{mixed}/{len(cells)}", len(days),
          weight, contrast, expected, f"{low}..{high}")


def main(data, cases):
    calls, linked = parent["read"](data)
    for literal in (True, False):
        trials, counts = parent["reconstruct"](calls, literal)
        if (counts["gaps"], counts["cues"], Counter(t.margin for t in trials)) != (
                991, 406, {1: 101, -1: 21, 0: 34}):
            raise ValueError("Parent counts changed")
    rows = list(returns(calls, linked, parent["disputes"](calls)))
    disagreed = Counter(x.t for x in rows if x.t.p.label != x.t.a.label)
    if len(rows) != 406 or disagreed != Counter(trials):
        raise ValueError("Restored trials changed")
    changes = [x for x in rows if x.t.q.n != x.t.p.n]
    copies = [x for x in changes if x.t.margin == -1]
    print("All cues, same P and Q, changed:", len(rows), len(rows)-len(changes), len(changes))
    print("Parent class matches, literal matches, followed, repeated:",
          len(copies), sum(x.match for x in copies),
          sum(x.match and x.follow == "ok" for x in copies),
          sum(x.match and x.repeat for x in copies))
    if cases:
        print("date tag P A Q R (lines) parent_match exact_match follow repeat strict P_A_overlap other_lines")
        for x in changes:
            t = x.t
            print(t.day, t.q.tag, t.p.row, t.a.row, t.q.row, x.r.row if x.r else "-",
                  int(t.margin == -1), int(x.match), x.follow,
                  int(x.repeat) if x.follow == "ok" else "-", x.screen,
                  int(t.a.start <= t.p.end), ",".join(map(str, x.intervening)) or "-")
    for five in (False, True):
        group = [x for x in changes if (x.t.q.n == 5) == five]
        eligible = [x for x in group if x.follow == "ok"]
        print("Q", "=5" if five else "!=5", len(group), "follow", dict(Counter(x.follow for x in group)),
              "strict", dict(Counter(x.screen for x in eligible)))
        for match in (True, False):
            arm = [x for x in eligible if x.match == match]
            print("Post hoc order", "match" if match else "other", len(arm),
                  "P/A overlap", sum(x.t.a.start <= x.t.p.end for x in arm),
                  "intervening", sum(bool(x.intervening) for x in arm),
                  "pass", sum(x.t.a.start > x.t.p.end and not x.intervening for x in arm))
        print("sample n matched other mixed/cells dates weight rates(M O) diff mean range")
        for label, sample in (("all", eligible), ("strict", [x for x in eligible if x.screen == "keep"])):
            score(label, sample)
            for day in DATES:
                score(day, [x for x in sample if x.t.day == day])
            for day in DATES:
                score("omit-" + day, [x for x in sample if x.t.day != day])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--cases", action="store_true")
    args = parser.parse_args()
    main(args.data, args.cases)
