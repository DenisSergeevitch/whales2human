"""T02. Which of five dates can test an interaction inside a recording section?"""
from collections import Counter, defaultdict
from csv import DictReader
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from itertools import accumulate, product
import json
from pathlib import Path
import sys
from typing import NamedTuple

PIN = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TAGS = ("097a", "100b", "103a", "115b", "134a")
TOL = F(1, 500)
DELAY = F(1, 10)


class Row(NamedTuple):
    line: int
    rec: str
    wearer: bool
    n: int
    start: F
    gaps: tuple
    cue: int | None


def steady(values):
    pulse = [Decimal(s or "0") for s in values]
    if any(not v.is_finite() or v <= 0 or v == 65535 for v in pulse):
        return None
    return int(max(pulse) - min(pulse) <= Decimal(".09"))


def read(folder):
    raw = (Path(folder) / "S19A" / "retagged.csv").read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("Check S19A version")
    by_tag = defaultdict(list)
    table = DictReader(StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    for i, d in enumerate(table, 2):
        tag = d["Tag"].removeprefix("sw")
        if tag[:3] not in {t[:3] for t in TAGS}:
            continue
        assert table.line_num == i and d["REC"].startswith("sw" + tag)
        focal, whale = d["Focal"], int(d["Whale"])
        assert (focal == "1.0" and whale == 1) or (focal == "0.0" and whale > 1)
        gaps = tuple(F(d[f"ICI{k}"] or 0) for k in range(1, 41))
        assert min(gaps) >= 0
        cue = steady(d[f"IPI{k}"] for k in range(1, 4))
        by_tag[tag].append(Row(i, d["REC"], whale == 1, int(d["nClicks"]),
                               F(d["TsTo"]), gaps, cue))
    assert table.line_num == 3934 and set(by_tag) == {*TAGS, "100a"}
    # Both views of April 10 enter the credit check. Only 100b enters the roster.
    for a, b in product(by_tag["100a"], by_tag["100b"]):
        if a.wearer and b.wearer and a.n == b.n:
            assert any(abs(x - y) > TOL for x, y in zip(a.gaps[:a.n-1], b.gaps[:b.n-1]))
    return by_tag


def prefix(c):
    return c.start, c.start + c.gaps[0], c.start + sum(c.gaps[:2])


def outcome(t, section):
    return int(any(c.wearer and t + 2 < c.start <= t + 6 for c in section))


def select(rows):
    # Times are exact seconds. Pulse spacing above is in milliseconds.
    marks = [(c.line, t) for c in rows
             for t in accumulate((g for g in c.gaps if g > 0), initial=c.start)]
    flow = Counter()
    candidates = []
    for c in rows:
        if c.wearer:
            continue
        flow["openings"] += 1
        times = prefix(c)
        t = times[2] + DELAY
        section = [v for v in rows if v.rec == c.rec]
        if c.n < 3 or min(c.gaps[:2]) <= 0 or times[2] - c.start > 1:
            flow["prefix"] += 1
        elif any(v.line != c.line and c.start - 1 <= v.start <= t for v in rows):
            flow["overlap"] += 1
        elif any(i != c.line and s <= t and c.start - TOL <= s <= times[2] + TOL
                 and any(abs(s - u) <= TOL for u in times) for i, s in marks):
            flow["collision"] += 1
        elif c.cue is None:
            flow["unrated"] += 1
        elif min(v.start for v in section) > c.start - 10:
            flow["history"] += 1
        else:
            candidates.append((t, c.line, c, section))
    kept = []
    last = None
    for t, _, c, section in sorted(candidates):
        spaced = last is None or t >= last + 6
        if spaced:
            last = t  # Reserve before checking later coverage. Never backfill.
            flow["reserved"] += 1
        if max(v.start for v in section) <= t + 6:
            flow["no_bracket"] += 1
            continue
        kept.append((c.rec, c.line, c.cue, outcome(t, section), spaced))
    flow["kept"] = len(kept)
    assert sum(v for k, v in flow.items() if k not in ("openings", "reserved")) == flow["openings"]
    return kept, dict(flow)


def census(data, spaced):
    sections = defaultdict(lambda: [0]*4)
    by_day, signature = {}, []
    for tag in TAGS:
        totals = [0]*4
        for rec, line, x, w, slot in data[tag]:
            if spaced and not slot:
                continue
            signature.append(f"{tag}:{rec}:{line}:{x}:{w}\n")
            sections[tag, rec][2*x+w] += 1
            totals[2*x+w] += 1
        by_day[tag] = totals
    # A full X,W table is necessary but may not suffice for a specified M.
    return dict(by_day=by_day, days_complete=sum(all(v) for v in by_day.values()),
                sections=len(sections), mixed=sum(bool(sum(v[:2]) and sum(v[2:])) for v in sections.values()),
                complete=sum(all(v) for v in sections.values()),
                digest=sha256("".join(signature).encode()).hexdigest(),
                cells=sorted((tag, v) for (tag, rec), v in sections.items()))


def test():
    assert steady(["3", "3.09", "3.04"]) == 1
    assert steady(["3", "3.095", "3.04"]) == 0
    for bad in ("", "0", "nan", "-1", "65535"):
        assert steady(["3", bad, "3"]) is None
    def call(i, s, w=True):
        return Row(i, "demo", w, 3, F(s), (F(".2"), F(".2")), 1)
    first, cue = call(1, 0), call(2, 11, False)
    assert outcome(0, [call(3, 2)]) == 0 and outcome(0, [call(3, 6)]) == 1
    assert not select([first, cue, call(3, "17.5")])[0]
    assert select([first, cue, call(3, 14), call(4, 18)])[0][0][3] == 1
    assert select([first, cue, call(3, 10)])[1]["overlap"] == 1
    assert select([first, cue, call(3, 16, False), call(4, 24)])[0][-1][-1] is False
    print("Pulse, overlap, coverage, thinning and outcome checks passed")


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Require assertions and --test or DATA")
    if sys.argv[1] == "--test":
        test()
    else:
        source = read(sys.argv[1])
        rows, log = {}, {}
        for tag in TAGS:
            rows[tag], log[tag] = select(source[tag])
        print(json.dumps(log))
        for spaced in (False, True):
            print(json.dumps(dict(spaced=spaced, **census(rows, spaced))))
