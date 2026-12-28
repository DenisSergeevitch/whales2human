"""Exact limits on post-coda attribution. Uses the annotation clock only."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from hashlib import file_digest
from itertools import product
from math import ceil
from pathlib import Path
from statistics import mean
import sys


ROOT = Path(__file__).resolve().parents[1]
TAGS = ("106a", "061b", "078a", "085a", "090b", "100b")
FORK = {"078a", "085a", "090b"}
CAP = F(24, 1000)
GUARD = F(1, 5)


def rational(s):
    try:
        return F(s.strip())
    except (ValueError, ZeroDivisionError):
        return F(-1)


def rows(table):
    manifest = (ROOT / "same-call/inputs.sha256").read_text(encoding="utf-8-sig")
    expected = [x.split()[0] for x in manifest.splitlines() if "S19A/" in x]
    with table.open("rb") as stream:
        if expected != [file_digest(stream, "sha256").hexdigest()]:
            raise ValueError("S19A hash mismatch")
    by_tag = {tag: [] for tag in TAGS}
    with table.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            tag = row["Tag"].removeprefix("sw")
            if tag not in by_tag:
                continue
            start, n, bout, role, focal = map(rational, (
                row["TsTo"], row["nClicks"], row["Bout"], row["Whale"], row["Focal"]))
            if start < 0:
                raise ValueError("Unexpected clock exclusion on the pinned panel")
            gaps = []
            if 2 <= n <= 41 and n.denominator == 1:
                gaps = [rational(row["ICI" + str(i)]) for i in range(1, int(n))]
            valid = bool(gaps) and min(gaps) > 0
            end = start + (sum(gaps) if valid else max(0, rational(row["Duration"])))
            label = row["guy_coda_type"].strip()
            reason = None
            if not valid or n != 5 or label.lower() in {"", "unknown", "na", "nan", "unclassified"}:
                reason = "clicks/type"
            elif focal or role < 2 or bout < 0 or role.denominator != 1 or bout.denominator != 1:
                reason = "role/bout"
            by_tag[tag].append((start, end, line, reason, (bout, role), label == "1+1+3"))
    return by_tag


def panel(marks, bounds):
    counts, cells = Counter(), defaultdict(lambda: [[], []])
    marks.sort()
    prior_end = -1
    on, off = bounds
    for j, (s, e, line, reason, group, target) in enumerate(marks):
        if not reason:
            later = j + 1 < len(marks) and marks[j + 1][0] <= e + F(1, 100)
            b = ceil(10 * (s - GUARD)) - 50
            r = ceil(10 * (e + GUARD))
            if prior_end >= s - F(1, 100) or later:
                reason = "overlap"
            elif 2*b - r < on * 10 or r + 49 >= off * 10:
                reason = "attachment"
            else:
                cells[group][target].append(line)
        prior_end = max(prior_end, e)
        counts[reason or "eligible"] += 1

    paired = [arms for arms in cells.values() if all(arms)]
    total = sum(min(map(len, arms)) for arms in paired)
    weights = {}
    for a, b in paired:
        scale = F(min(len(a), len(b)), total)
        weights.update(dict.fromkeys(a, -scale / len(a)))
        weights.update(dict.fromkeys(b, scale / len(b)))
    assert sum(weights.values()) == 0
    assert sum(map(abs, weights.values())) == 2
    counts["unsupported"] = counts.pop("eligible") - len(weights)
    counts["target"] = sum(x > 0 for x in weights.values())
    counts["other"] = len(weights) - counts["target"]
    counts["cells"] = len(paired)
    counts["bouts"] = len({bout for (bout, _), arms in cells.items() if all(arms)})
    schedule = {line: (e + GUARD, weights.get(line, 0)) for _, e, line, *_ in marks}
    isolated = [{i: schedule[i] for i in a + b} for a, b in paired]
    return counts, schedule, isolated


def witness(active):
    """Height per unit cap. Smallest weights take -1, largest take +1."""
    order = sorted(active, key=lambda i: (active[i], i))
    h = len(order) // 2
    if not h:
        return F(0)
    values = {i: int(k >= len(order)-h) - int(k < h) for k, i in enumerate(order)}
    med = active[order[h]]
    gain = sum(active[i]*v for i, v in values.items())
    assert gain == sum(abs(x - med) for x in active.values())
    # Both plants give the same trace, including over a known nonzero baseline.
    assert sum(values.values()) == 0
    assert F(1, 3) + CAP*sum(values.values()) == F(1, 3) - CAP*sum(values.values())
    return gain


def continuous(schedule, tapered=False):
    changes = defaultdict(list)
    margin = F(1, 20) if tapered else 0
    for i, (s, c) in schedule.items():
        changes[s + margin].append((i, c))
        changes[s + 5 - margin].append((i, None))
    active, result, last = {}, F(0), None
    for t in sorted(changes):
        if len(active) > 1:
            length = t - last
            area = length
            if tapered:
                area = length - F(1, 4) if length >= F(1, 2) else length**2
            result += area * witness(active)
        for i, c in changes[t]:
            if c is None:
                del active[i]
            else:
                active[i] = c
        last = t
    return CAP * result / 5


def boxes(schedule, width):
    """At the earliest nonzero bin start, no later bin can cancel its sum."""
    bins = defaultdict(dict)
    for i, (s, c) in schedule.items():
        r = ceil(10*s)
        for start in range(r, r + 50, width):
            bins[start][i] = c
    return CAP * sum(witness(b) for b in bins.values() if len(b) > 1) * width / 50


def tests():
    same = {1: (F(1), 1), 2: (F(1), 1)}
    opposite = {1: (F(1), 1), 2: (F(1), -1)}
    apart = {1: (F(1), 1), 2: (F(6), -1)}
    for sample, want in ((same, 0), (opposite, 2*CAP), (apart, 0)):
        assert continuous(sample) == want
        for width in (1, 10, 50):
            assert boxes(sample, width) == want
    assert continuous(opposite, True) == 2*CAP*F(465, 500)
    for n in range(2, 6):
        for c in product((-1, 0, 2), repeat=n):
            brute = max(sum(x*y for x, y in zip(c, v))
                        for v in product((-1, 0, 1), repeat=n) if not sum(v))
            assert brute == witness(dict(enumerate(c)))
    print("Synthetic checks passed")


def main(table):
    path = ROOT / "behaviour-labels/deployments.csv"
    with path.open(encoding="utf-8-sig", newline="") as f:
        bounds = {r["tag"]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
                  for r in csv.DictReader(f) if r["tag"][-4:] in TAGS}
    data = rows(table)
    inventory, design = Counter(), {}
    for t, marks in data.items():
        full = ("sw14_" if t == "106a" else "sw15_") + t
        counts, schedule, separate = panel(marks, bounds[full])
        print(t, len(marks), dict(sorted(counts.items())))
        inventory.update(counts)
        design[t] = schedule, separate
    print("total", dict(sorted(inventory.items())))
    if (sum(map(len, data.values())), inventory["target"], inventory["other"],
            inventory["cells"]) != (2452, 84, 34, 20):
        raise ValueError("panel mismatch")
    print("group  free     taper    anchors  cells    5s       1s       .1s      cap-for-.012")
    scores = {}
    for t, (all_marks, separate) in design.items():
        anchors = {i: v for i, v in all_marks.items() if v[1]}
        scores[t] = (continuous(all_marks), continuous(all_marks, True),
                     continuous(anchors), sum(map(continuous, separate)),
                     *(boxes(all_marks, w) for w in [50, 10, 1]))

    def show(label, selected):
        row = [mean(v) for v in zip(*(scores[t] for t in selected))]
        cap = float(CAP * F(12, 1000) / row[0]) if row[0] else float("inf")
        print(f"{label:6}", " ".join(f"{float(x):.6f}" for x in row), f"{cap:.6f}")
        return row

    for t in TAGS:
        show(t, [t])
    pooled = show("all", TAGS)
    omissions = [show("-" + t, [u for u in TAGS if t != u]) for t in TAGS]
    omissions += [show("-FORK", [u for u in TAGS if u not in FORK]),
                  show("-drift", [u for u in TAGS if u not in ("061b", "090b")])]
    for j, label in enumerate(("free", "taper")):
        limit = F(12, 1000)
        n = sum(v[j] >= limit for v in scores.values())
        print(label, n, "dates, gate", n >= 4 and min(v[j] for v in [pooled] + omissions) >= limit)


if __name__ == "__main__":
    tests()
    if len(sys.argv) > 1:
        main(Path(sys.argv[1]))
