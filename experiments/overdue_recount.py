"""Independent reconstruction of #394 with integer ticks and rational losses."""
import csv
import sys
from bisect import bisect_left
from collections import defaultdict, namedtuple
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from statistics import mean

import xlrd

S = 10**9
DEV = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
S01 = "S01/sperm-whale-dialogues.csv"
S19 = "S19A/retag.csv"
Mark = namedtuple("Mark", "start line role third")
Score = namedtuple("Score", "rec direction age_bin changed y base old revised")


def ns(x):
    return round(Decimal(str(x)) * S)


def read(root):
    groups = defaultdict(list)
    manifest = Path(__file__).with_name("inputs.sha256")
    pins = {name: digest for digest, name in map(str.split, manifest.read_text().splitlines())
            if name == S01 or name.startswith("S04/")}
    pins[S19] = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    if len(pins) != 29 or S01 not in pins:
        raise ValueError("Unexpected file inventory")
    for name, digest in pins.items():
        path = root / name
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        if name.startswith("S04/"):
            sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
            if path.stem in ("sw140b_Coda_27", "sw143a_Coda_8"):
                continue
            if any(x not in (0, 1) for x in sheet.col_values(1, start_rowx=1)):
                continue
            for i in range(1, sheet.nrows):
                ticks = [ns(x) for x in sheet.row_values(i, 4) if x != ""]
                valid = len(ticks) >= 3 and ticks[0] < ticks[1] < ticks[2]
                groups[path.stem].append(Mark(ticks[0], i+1, int(sheet.cell_value(i, 1)),
                                              ticks[2] if valid else None))
            continue
        with path.open(encoding="utf-8-sig", newline="") as stream:
            for line, r in enumerate(csv.DictReader(stream), 2):
                rec = r["REC"]
                if (rec[:6] not in DEV if name == S01 else r["Tag"] != "sw103a"):
                    continue
                start, third = ns(r["TsTo"]), None
                if int(r["nClicks"]) >= 3:
                    x, y = ns(r["ICI1"]), ns(r["ICI2"])
                    if min(x, y) > 0:
                        third = start + x + y
                groups[rec].append(Mark(start, line, int(r["Whale"]), third))
    return groups


def recount(rec, calls):
    calls.sort()
    times = [item.start for item in calls]
    for i, (a, nxt) in enumerate(zip(calls, calls[1:])):
        t = a.start
        if a.third is None or a.third > t + 9*S//10 or not S <= nxt.start - t <= 8*S:
            continue
        lo = bisect_left(times, t-30*S)
        window = times[lo:i+3]  # Include one more mark to catch a tied target.
        if len(set(window)) < len(window):
            continue
        history = calls[lo:i]
        roles = defaultdict(list)
        for mark in history:
            roles[mark.role].append(mark)
        if len(roles) < 2 or a.role not in roles:
            continue
        own = roles[a.role][-1]
        b = max(v[-1] for role, v in roles.items() if role != a.role)
        if any(x.third is None or x.third >= t for x in (own, b)):
            continue
        age = t - b.start
        age_bin = int(age >= 3*S) + int(age >= 6*S)
        direction, due = 0, None
        if len(roles[b.role]) >= 2:
            due = b.start - roles[b.role][-2].start - age
            wait = t - own.start
            direction = (due < wait) - (due > wait)
        changed = int(due is not None and due < 0)
        votes = [x.role == b.role for x in history[-5:]]
        yes, no = votes.count(True)+1, votes.count(False)+2  # A is a no.
        base = Fraction(yes, yes+no)
        yes *= 2 + (direction == 1)
        no *= 2 + (direction == -1)
        old = Fraction(yes, yes+no)
        new = base if changed else old
        y = int(nxt.role == b.role)
        losses = tuple((p-y)**2 for p in (base, old, new))
        fields = (rec, a.line, own.line, b.line, nxt.line, y, direction, age,
                  due if due is not None else "NA", changed,
                  *(f"{float(p):.12f}" for p in (base, old, new, losses[1]-losses[2])), age_bin)
        yield fields, Score(rec, direction, age_bin, changed, y, *losses)


def audit(tag, rows):
    cells = defaultdict(list)
    for r in rows:
        if r.direction == 1:
            cells[r.rec, r.age_bin].append(r)
    expected = Fraction()
    mixed = 0
    for cell in cells.values():
        k = sum(r.changed for r in cell)
        mixed += 0 < k < len(cell)
        expected += Fraction(k, len(cell)) * sum(r.old-r.base for r in cell)
    base, old, new = (mean(col) for col in list(zip(*rows))[-3:])
    measures = (base, old, new, old-new, expected/len(rows))
    print(tag, len(rows), sum(r.y for r in rows), sum(r.changed for r in rows),
          sum(r.old > r.revised for r in rows), sum(r.old < r.revised for r in rows),
          mixed, len(cells), *(f"{float(x):.10f}" for x in measures), file=sys.stderr)
    return measures


def main(root):
    data = []
    for rec, calls in sorted(read(root).items()):
        for fields, score in sorted(recount(rec, calls)):
            print(*fields, sep="\t")
            data.append(score)
    print("view n B changed wins losses mixed cells count old new gain expected", file=sys.stderr)
    stats = {}
    for view in DEV + ["sw103a", "sw140", "sw143a", "sw140b"]:
        stats[view] = audit(view, [r for r in data if r.rec.startswith(view)])
    print("omitted count old new gain expected", file=sys.stderr)
    for drop in ["none", *DEV]:
        daily = [stats[v] for v in DEV if v != drop]
        print(drop, *(f"{float(mean(col)):.10f}" for col in zip(*daily)), file=sys.stderr)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
