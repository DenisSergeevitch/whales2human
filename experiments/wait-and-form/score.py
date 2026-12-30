"""T-4330. Python 3.10+ and xlrd 2.0.2. No network or input writes."""

import csv
import itertools
import sys
from collections import Counter
from hashlib import sha256
from math import log
from pathlib import Path
from statistics import mean
from typing import NamedTuple

import xlrd

S = 1_000_000
ROOT = Path(__file__).resolve().parents[1]
FILES = sorted(
    f"sw{tag}_Coda_{i}"
    for tag, nums in (
        ("140a", [2, 3, 15, 16]),
        ("140b", [11, 12, 13, 14, 25]),
        ("143a", [1, 2, 3, 4, 5, 6, 7, 9]),
    )
    for i in nums
)


def verified(path, digest):
    data = path.read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"Hash mismatch: {path.name}")
    return data


class Row(NamedTuple):
    i: int
    b: bool
    t: tuple

    @property
    def sign(self):
        return 1 if (self.t[1] - self.t[0]) * (len(self.t) - 1) > self.t[-1] - self.t[0] else -1


def clips(directory):
    sources = verified(
        ROOT / "onset-sources.tsv",
        "c6678c830291ffe6993cd736d53541ea12f82a2e6f789641ce037375ea458358",
    )
    hashes = {Path(p).stem: h for h, p, url in map(str.split, sources.decode().splitlines())}
    times = verified(
        ROOT / "missed-codas/recordings.csv",
        "f5c70e4c8772f8d99e92df779a655014d3a30df14218a07312c44d132d8cf816",
    )
    ends = {
        r["recording"]: round((float(r["minutes"]) - 0.001) * 60 * S)
        for r in csv.DictReader(times.decode().splitlines())
    }
    for name in FILES:
        data = verified(directory / (name + ".xls"), hashes[name])
        sheet = xlrd.open_workbook(file_contents=data).sheet_by_index(0)
        rows = []
        for j in range(1, sheet.nrows):
            r = sheet.row_values(j)
            t = tuple(round(v * S) for v in r[4:] if isinstance(v, float))
            if (
                r[1] not in (0, 1)
                or len(t) != r[0]
                or len(t) < 3
                or any(y <= x for x, y in itertools.pairwise(t))
            ):
                raise ValueError((name, j + 1))
            rows.append(Row(j + 1, bool(r[1]), t))
        yield name, sorted(rows, key=lambda r: (r.t[0], r.i)), ends[name]


def near(row, rows):
    return any(abs(x - y) <= 2000 for r in rows if r.i != row.i for x in row.t for y in r.t)


def prefix(rows, u):
    return [Row(r.i, r.b, tuple(t for t in r.t if t < u)) for r in rows if r.t[0] < u]


def decide(rows, u, i, free):
    seen = prefix(rows, u)
    cue = next(r for r in seen if r.i == i)
    if cue.t[-1] > u - S:
        return "still going"
    if u < free:
        return "busy"
    bs = [r for r in seen if r.b]
    if any(r.t[-1] >= cue.t[0] for r in bs):
        return "B ongoing or intervening"
    if not bs:
        return "no history"
    past = [
        r
        for r in seen
        if not r.b and r.t[0] >= cue.t[0] - 30 * S and r.t[-1] < cue.t[0] and len(r.t) == len(cue.t)
    ]
    if not past:
        return "no match"
    old = past[-1]
    if near(cue, seen) or near(old, seen):
        return "shared"
    recent = [r for r in seen if r.t[0] >= u - 10 * S]
    q = (1 + sum(r.b for r in recent)) / (2 + len(recent))
    history = [
        (r.t[0] - prev.t[-1] <= 4 * S, len(r.t) == 5)
        for prev, r in list(itertools.pairwise(bs))[-5:]
    ]
    p = {}
    for short in (True, False):
        group = [five for condition, five in history if condition == short]
        p[short] = (1 + sum(group)) / (2 + len(group))
    return cue.sign, old.sign, q, u - max(r.t[-1] for r in bs), p


def follow(rows, u, end):
    if any(r.b and r.t[0] < u <= r.t[-1] for r in rows):
        return "spanning"
    targets = [r for r in rows if r.b and u <= r.t[0] < u + 10 * S]
    if not targets:
        return "edge" if u + 10 * S > end else "unlisted"
    first = targets[0]
    if len(targets) > 1 and targets[1].t[0] == first.t[0]:
        return "tie"
    if near(first, rows):
        return "ambiguous"
    if first.t[-1] > end:
        return "truncated"
    return first.t[0] - u, len(first.t) == 5, first.i


def tilt(p, scale):
    return scale * p / (1 - p + scale * p)


class Forecast(NamedTuple):
    name: str
    i: int
    info: tuple
    outcome: object
    continues: bool

    def timing_example(self, equal=False):
        x, _, q, age, p = self.info
        early = p[age <= 3 * S]
        late = early if equal else p[False]
        w = tilt(q, 2**x)
        a, b = [late + t * (early - late) for t in (w, q)]
        return abs(a - b), q * (a * log(a / b) + (1 - a) * log((1 - a) / (1 - b)))

    def evaluate(self, fine, earlier):
        x, z, q, age, p = self.info
        w = tilt(q, 2**x)
        edges = [0, 1, 2, 6, 10] if fine else [0, 2, 10]
        gains = [0.0]
        hit = None
        for left, right in itertools.pairwise(edges):
            rate = q * (w if left < 2 else 1 - w) / (2 if fine else 1)
            base = p[age + (left + right) * S // 2 <= 4 * S]
            current = tilt(base, (11 / 9) ** x)
            other = tilt(base, (11 / 9) ** z) if earlier else base
            for five in (False, True):
                g, h = [log(rate * (v if five else 1 - v)) for v in (current, other)]
                gains.append(g - h)
                if isinstance(self.outcome, tuple):
                    delay, label, _ = self.outcome
                    if left * S <= delay < right * S and five == label:
                        hit = (g - h, g, h, x * (five - base))
        return hit, min(gains), max(gains)


def schedule(directory):
    issues = []
    for name, rows, end in clips(directory):
        free = 0
        counts = Counter()
        for u, i in sorted((t + S, r.i) for r in rows if not r.b for t in r.t[2:]):
            decision = decide(rows, u, i, free)
            cut = prefix(rows, u)
            assert decision == decide(cut, u, i, free)
            assert decision == decide(cut + [Row(-1, True, (u,))], u, i, free)
            if isinstance(decision, str):
                counts[decision] += 1
                continue
            free = u + 10 * S
            result = follow(rows, u, end)
            continues = next(r for r in rows if r.i == i).t[-1] >= u
            issues.append(Forecast(name, i, decision, result, continues))
            counts["issued"] += 1
        print(
            name,
            "rows, A, clicks",
            len(rows),
            sum(not r.b for r in rows),
            sum(len(r.t) for r in rows),
            dict(counts),
        )
    return issues


def summary(issues, fine=False, earlier=False):
    rows = [r.evaluate(fine, earlier) for r in issues]
    seen = [hit for hit, _, _ in rows if hit]
    total = sum(v[0] for v in seen)
    limits = []
    for side, extreme in ((1, min), (2, max)):
        bound = total + sum(row[side] for row in rows if row[0] is None)
        change = extreme([0] + [r[side] - r[0][0] for r in rows if r[0]])
        limits.extend([bound / len(rows), (bound + change) / len(rows)])
    return (len(rows), len(seen), *(mean(vals) for vals in zip(*seen)), total / len(rows), *limits)


def report(issues):
    largest = max(FILES, key=Counter(r.name for r in issues).__getitem__)
    print("Largest", largest)
    print(
        "columns: issues answers gain current rival slope known/issue "
        "lower lower_with_one upper upper_with_one"
    )
    for day in ("sw140", "sw143"):
        group = [r for r in issues if r.name.startswith(day)]
        print(
            day,
            Counter(
                r.outcome if isinstance(r.outcome, str) else (r.outcome[0] < 2 * S, r.outcome[1])
                for r in group
            ),
        )
        print(
            "continues, signs differ",
            sum(r.continues for r in group),
            sum(r.info[0] != r.info[1] for r in group),
        )
        for r in sorted(group, key=lambda r: (r.name, r.i)):
            hit = r.evaluate(False, False)[0]
            print(
                "audit",
                r.name,
                r.i,
                r.outcome if not hit else r.outcome[2],
                None if not hit else round(hit[0], 8),
            )
        for equal in (False, True):
            shifts, expected = zip(*(r.timing_example(equal) for r in group))
            print(
                "equal p",
                equal,
                "nonzero, max shift, expected gain",
                sum(v > 0 for v in shifts),
                max(shifts),
                mean(expected),
            )
        for fine in (False, True):
            for earlier in (False, True):
                print("fine", fine, "earlier", earlier)
                for label, sample in [
                    ("all", group),
                    ("end", [r for r in group if not r.continues]),
                    ("no b25", [r for r in group if r.name != "sw140b_Coda_25"]),
                    ("no largest", [r for r in group if r.name != largest]),
                ]:
                    if sample:
                        print(label, *(round(x, 8) for x in summary(sample, fine, earlier)))
                    else:
                        print(label, "unsupported")
                omitted = [
                    summary(sample, fine, earlier)
                    for f in FILES
                    if f.startswith(day)
                    if (sample := [r for r in group if r.name != f])
                ]
                if omitted:
                    print("drop one", end=" ")
                    for col in zip(*omitted):
                        print(f"{min(col):.6f}..{max(col):.6f}", end=" ")
                    print()


if __name__ == "__main__":
    report(schedule(Path(sys.argv[1])))
