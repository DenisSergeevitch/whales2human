"""An oracle can call any subset copies, subject to a recorded RMS budget."""
import csv
import math
import pickletools
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

from scipy.optimize import linprog

TOOLS = Path(__file__).resolve().parents[2] / "tools"
LIMIT = .04 ** 2


def verified(path, digest):
    content = path.read_bytes()
    assert sha256(content).hexdigest() == digest, path.name
    return content


@dataclass
class Call:
    line: int
    day: str
    rec: str
    bout: str | None
    role: int
    start: float
    duration: float
    n: int
    gaps: tuple
    rhythm: int


def load(folder):
    verified(TOOLS / "coda_pairs.py", "035eefd4eb9d22699957376f16b18397bf36d0d5a08e6cc4f4ae45c5d610122b")
    verified(TOOLS / "coda-pairs.csv", "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    sys.path.insert(0, str(TOOLS))
    import coda_pairs
    other = coda_pairs.second("dialogues")
    data = verified(folder / "sperm-whale-dialogues.csv",
                    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    code = verified(folder / "rhythms.p",
                    "cd204bef55e7c296ac7f035babfc71b0e34ee8f81ad286c3e430186bc9f2238b")
    retag = verified(folder / "retag.csv",
                     "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    labels = [val for op, val, pos in pickletools.genops(code) if op.name == "BININT1"]
    by_tag, day = defaultdict(list), {}
    for row in csv.DictReader(retag.decode("utf-8-sig").splitlines()):
        tag = row["Tag"]
        d, m, y = row["Date"].split("-")
        m = {"מרץ": "03", "מאי": "05"}.get(m, m)
        day[tag] = f"{y}-{m}-{d}"
        by_tag[tag].append((float(row["TsTo"]), int(row["nClicks"]),
                            float(row["ICI1"] or 0), row["Bout"]))
    files = defaultdict(list)
    raw = csv.DictReader(data.decode("utf-8-sig").splitlines())
    for line, (row, label) in enumerate(zip(raw, labels, strict=True), 2):
        rec = row["REC"]
        tag = rec[:6]
        t, n = float(row["TsTo"]), int(row["nClicks"])
        offset = 7446.3355 if tag == "sw133a" else 0.
        gaps = tuple(float(row[f"ICI{k}"]) for k in range(1, 29))
        candidates = [(abs(v-t+offset), b) for v, count, first, b in by_tag[tag]
                      if abs(v-t+offset) <= .05 and n == count and abs(first-gaps[0]) <= .002]
        bout = min(candidates)[1] if candidates else None
        files[rec].append(Call(line, day[tag], rec, bout, int(row["Whale"]), t,
                               float(row["Duration"]), n, gaps, label))
    kept = []
    for rec, data in sorted(files.items()):
        data.sort(key=lambda c: (c.start, c.line))
        direct = [c.bout for c in data]
        for i, c in enumerate(data):
            if c.bout is None:
                neighbors = {next(filter(bool, side), None)
                             for side in (reversed(direct[:i]), direct[i+1:])} - {None}
                c.bout = f"alone-{c.line}" if len(neighbors) > 1 else next(iter(neighbors), None)
            if c.n >= 3 and abs(sum(c.gaps)-c.duration) <= .001:
                kept.append(c)
    return kept, other


@dataclass
class Trial:
    cue: Call
    target: Call
    own: Call
    delay: float
    group: tuple


def support(trials):
    freq = Counter(t.group for t in trials)
    return [t for t in trials if freq[t.group] >= 2]


def pairs(calls, conversation, excluded):
    before = {}
    trials = []
    previous = None
    for b in calls:
        unit = (b.rec, b.bout if conversation else None)
        own = before.get((unit, b.role))
        if (previous == unit and own and a.role != b.role and b.line not in excluded):
            delta = b.start - a.start - a.duration
            if delta <= 10:
                trials.append(Trial(a, b, own, delta, (unit, a.role, b.role)))
        before[unit, b.role] = b
        previous, a = unit, b
    return support(trials)


def cost(a, b, kind):
    if a.n != b.n or (kind != "count" and a.rhythm != b.rhythm):
        return math.inf
    if kind == "gaps":
        n = a.n - 1
        if n > len(a.gaps) or min(*a.gaps[:n], *b.gaps[:n]) <= 0:
            return math.inf
        return math.fsum(math.log(x / y)**2 for x, y in zip(a.gaps[:n], b.gaps[:n])) / n
    return math.log(b.duration / a.duration)**2


def maximum(costs, check):
    ordered = sorted(costs)
    spent = 0.
    k = 0
    for j, v in enumerate(ordered, 1):
        spent += v
        if spent > LIMIT*j:
            break
        k = j
    if check and ordered:
        for n in {k, k+1} & set(range(1, len(costs)+1)):
            # With a fixed cardinality and unit upper bounds this LP
            # has integer vertices. Use the original order, not the sort.
            result = linprog([10000*v for v in costs], A_eq=[[1]*len(costs)],
                             b_eq=[n], bounds=(0, 1))
            assert result.success and (result.fun <= n*10000*LIMIT) == (n <= k)
            assert abs(result.fun / 10000 - math.fsum(ordered[:n])) < 1e-9
    return k


def summary(rows, kind="duration", own=False, check=False):
    values = [(cost(t.own if own else t.cue, t.target, kind), t.target.line, t) for t in rows]
    values = [x for x in values if math.isfinite(x[0])]
    k = maximum([v for v, _, _ in values], check)
    hard = sum(v <= LIMIT for v, _, _ in values)
    need = (len(rows)+9)//10
    picked = sorted(values)[:need]
    rms, also = "-", "-"
    if need and len(picked) == need:
        rms = f"{math.sqrt(math.fsum(v for v, _, _ in picked)/need):.6f}"
        if not own:
            also = sum(cost(t.own, t.target, "duration") <= LIMIT for _, _, t in picked)
    return len(values), hard, k, rms, also


def report(label, rows):
    print(label, len(rows), "need", (len(rows)+9)//10)
    print("reference metric | candidates hard pooled min_RMS_for_tenth also_fit_own")
    for own in (False, True):
        for kind in ("duration", "gaps", "count"):
            print("own" if own else "last", kind, "|", *summary(rows, kind, own, True))
    print("date n need duration gaps | omitted_n need duration gaps")
    for day in sorted({t.target.day for t in rows}):
        def group(inside):
            pool = [t for t in rows if (t.target.day == day) == inside]
            return (len(pool), (len(pool)+9)//10, summary(pool)[2], summary(pool, "gaps")[2])
        print(day, *group(True), "|", *group(False))


if __name__ == "__main__":
    assert maximum([0, .05**2], True) == 2 and .05**2 > LIMIT
    calls, second = load(Path(sys.argv[1]))
    original = pairs(calls, False, set())
    fixed = pairs(calls, True, second)
    full = [t for t in fixed if t.delay >= 0]
    quick = support([t for t in full if t.delay <= 2])
    sizes = (len(calls), len(original), len(fixed), len(fixed)-len(full), len(quick))
    print("rows file repaired overlap quick", *sizes)
    assert sizes == (3825, 1957, 1736, 719, 337)
    report("completed", full)
    report("quick", quick)
