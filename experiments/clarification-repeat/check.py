"""Independently select, classify and pair the two primary contrasts from the CSVs."""
import csv
import sys
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, pairwise, takewhile
from pathlib import Path
from typing import NamedTuple

DEV = set("106a 114b 119b 061b 078a 085a 090b".split())
CUT = dict(zip("061b 078a 085a 090b 106a 106b 114b 119b".split(),
               (26830, 35600, 34260, 32485, 30655, 32175, 23390, 31620)))
DIGEST = ("17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
          "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7")
SEC = 10**9
EPS = 2_000_000


class Row(NamedTuple):
    start: int
    line: int
    day: str
    clock: str
    rec: str
    role: int
    gaps: tuple

    @property
    def end(self):
        return self.start + sum(self.gaps)


def near(a, b):
    return len(a.gaps) == len(b.gaps) and all(
        abs(x-y) <= EPS for x, y in zip(a.gaps, b.gaps))


def read(path, birth):
    if sha256(path.read_bytes()).hexdigest() != DIGEST[birth]:
        raise ValueError("Unexpected source version")
    clocks, segments, tags, wearers = (defaultdict(list) for _ in range(4))
    bad = set()

    def ns(v):
        return round(Decimal(v or 0) * SEC)

    with path.open(newline="") as src:
        for i, r in enumerate(csv.DictReader(src), 2):
            gaps = [ns(v) for k, v in r.items() if k.startswith("ICI")]
            if birth:
                clock = rec = r["Recording"]
                day, role, start = "2023-07-08", int(r["SegmentWhale"]), ns(r["TfS"])
                while gaps and gaps[-1] == 0:
                    gaps.pop()
            else:
                clock, rec = r["Tag"][2:], r["REC"]
                day = datetime.strptime(r["Date"][-4:]+clock[:3], "%Y%j").date().isoformat()
                role, start = int(r["Whale"]), ns(r["TsTo"])
                if float(r["Focal"] or -1) != int(role == 1):
                    bad.add(i)
                size = int(r["nClicks"])-1
                gaps = gaps[:size]
                if len(gaps) != size:
                    bad.add(i)
                tags[day].append(clock)
            a = Row(start, i, day, clock, rec, role, tuple(gaps))
            segments[day, clock, rec].append(a)
            if len(gaps) < 2 or min(gaps) <= 0:
                bad.add(i)
            elif not birth and role == 1 and i not in bad:
                wearers[day].append(a)
            if clock in CUT and a.end >= (CUT[clock]-30)*SEC:
                bad.add(i)
            valid = takewhile(lambda x: x > 0, gaps)
            clocks[clock].extend((t, i) for t in accumulate(valid, initial=start))

    for pulses in clocks.values():
        for (t, i), (u, j) in pairwise(sorted(pulses)):
            if u-t <= EPS and i != j:
                bad.update((i, j))
    for group in wearers.values():
        for a in group:
            if any(a.clock != b.clock and near(a, b) for b in group):
                bad.add(a.line)
    for (day, tag, _), group in sorted(segments.items()):
        if not birth and tag != min(tags[day], key=lambda t: (t not in DEV, t)):
            continue
        yield ("birth" if birth else "dev" if tag in DEV else "later"), sorted(group), bad


def eligible(window, bad, birth):
    a, b = window[:2]
    return (a.role != b.role and (birth or a.role == 1)
            and all(x.role == window[j % 2].role and x.line not in bad
                    for j, x in enumerate(window))
            and all(SEC//10 <= y.start-x.end <= 10*SEC for x, y in pairwise(window))
            and not any(near(x, y) for x in window[::2] for y in window[1::2]))


def repeat(a, b):
    # The sum of the common area of the two gap distributions must be >= 90%.
    p, q = sum(a.gaps), sum(b.gaps)
    return len(a.gaps) == len(b.gaps) and 10*sum(
        min(x*q, y*p) for x, y in zip(a.gaps, b.gaps)) >= 9*p*q


def scores(rows, bad, birth):
    for i in range(len(rows)-2):
        tri = rows[i:i+3]
        if not eligible(tri, bad, birth):
            continue
        a, b, c = tri
        slow = (repeat(a, c) and 10*sum(c.gaps) >= 11*sum(a.gaps)
                and min(c.gaps) >= min(a.gaps))
        n = len(b.gaps)-len(a.gaps)
        yield "slow", ("short" if n < 0 else "equal" if n == 0 else "long"), slow, tri
        five = rows[i:i+5]
        if slow and len(five) == 5 and eligible(five, bad, birth):
            arm = "match" if repeat(c, five[3]) else "other"
            yield ("switch" if n < 0 else "other slow"), arm, not repeat(c, five[4]), five


def matched(cases, exposed, baseline):
    controls = [w for w in cases if w[0] == baseline]
    for arm, outcome, rows in cases:
        if arm != exposed:
            continue
        a, b = rows[-3:-1]
        options = []
        for j, (_, _, others) in enumerate(controls):
            x, y = others[-3:-1]
            dt = abs(y.end - b.end)
            p, q = sum(a.gaps), sum(x.gaps)
            if (a.role == x.role and len(a.gaps) == len(x.gaps) and dt <= 60*SEC
                    and 5*max(p, q) <= 6*min(p, q) and set(rows).isdisjoint(others)):
                options.append((dt, y.line, j))
        if options:
            _, control, _ = controls.pop(min(options)[2])
            yield outcome, control


def birth_geometry(rows, counts, pauses):
    # Post hoc. Inspect complete triples before quality screens, with roles unrestricted.
    for a, b, c in zip(rows, rows[1:], rows[2:]):
        if any(len(x.gaps) < 2 or min(x.gaps) <= 0 for x in (a, b, c)):
            continue
        p, q = b.start-a.end, c.start-b.end
        if a.role == c.role != b.role:
            pauses.append(min(p, q))
        if min(p, q) >= SEC//10 and max(p, q) <= 10*SEC:
            roles = (a.role, b.role, c.role)
            key = dict(zip(dict.fromkeys(roles), "ABC"))
            counts["".join(map(key.get, roles))] += 1


def check(path, birth):
    raw, pairs = defaultdict(list), defaultdict(list)
    counts, pauses = Counter(), []
    for panel, rows, bad in read(path, birth):
        if birth:
            birth_geometry(rows, counts, pauses)
        stages = defaultdict(list)
        for stage, arm, outcome, group in scores(rows, bad, birth):
            raw[panel, stage, arm].append(outcome)
            stages[stage].append((arm, outcome, group))
            if outcome or stage != "slow":
                print(panel, stage, arm, outcome, "lines", *(x.line for x in group))
        for stage, arm, ref in [("slow", "short", "equal"), ("switch", "match", "other")]:
            pairs[panel, stage, rows[0].day].extend(matched(stages[stage], arm, ref))
    if birth:
        print("complete ABA count and largest shorter pause in ns", len(pauses), max(pauses))
        print("complete triples with qualifying pauses", sum(counts.values()), dict(counts))
    for panel in sorted({p for p, _, _ in pairs}):
        for stage, arms in [("slow", ["short", "equal", "long"]), ("switch", ["match", "other"])]:
            for arm in arms:
                flags = raw[panel, stage, arm]
                print(panel, stage, arm, f"{sum(flags)}/{len(flags)}")
    print("sample step date pairs exposed-hits control-hits discordant")
    for label, pairs_day in sorted(pairs.items()):
        print(*label, len(pairs_day), sum(x for x, _ in pairs_day),
              sum(y for _, y in pairs_day), sum(x != y for x, y in pairs_day))


if __name__ == "__main__":
    s19, s05 = map(Path, sys.argv[1:])
    check(s19, False)
    check(s05, True)
