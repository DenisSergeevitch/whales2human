"""Reconstruct the private case ledger and independently summarize its pairs."""
import bisect
import csv
import hashlib
import itertools
import json
import math
import sys
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

M = 10**6
CLOCK = {"sw18_140": 2093460000, "sw19_241": 4230110000}
CHECKSUM = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"


def read_tags(file_path):
    raw = file_path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == CHECKSUM
    prefixes = {key + c for key in CLOCK for c in "ab"}
    rows = defaultdict(list)
    for line in raw.splitlines():
        if b"sw18_140" in line or b"sw19_241" in line:
            _, elapsed, code, depth = line.decode("ascii").split()
            tag = code.strip('"')
            if tag in prefixes:
                rows[tag].append((round(Decimal(elapsed).scaleb(6)), Decimal(depth)))
    for tag in prefixes:
        rows[tag].sort(key=lambda sample: sample[0])
    return rows


def regular(rows):
    ordered = sorted(after[0] - before[0] for before, after in itertools.pairwise(rows)
                     if 250_000 <= after[0] - before[0] <= 1_500_000)
    k = len(ordered)
    if k < 5:
        return None
    return Fraction(ordered[(k - 1) // 2] + ordered[k // 2], 2)


def rapid(first, second):
    return 0 < second[0] - first[0] < 50_000


class Listing:
    def __init__(self, rows, offset):
        self.rows = [(t + offset, depth) for t, depth in rows]
        self.times = [row[0] for row in self.rows]
        self.resets = []
        for i, (before, after) in enumerate(itertools.pairwise(self.rows), 1):
            shallow_before = before[1].is_finite() and before[1] < 200
            shallow_after = after[1].is_finite() and after[1] < 200
            if shallow_before or shallow_after or after[0] - before[0] > 60 * M:
                self.resets.append(i)

    def between(self, left, right):
        return self.rows[bisect.bisect_left(self.times, left):bisect.bisect_left(self.times, right)]

    def fast_at(self, start, end):
        lo = max(1, bisect.bisect_left(self.times, start))
        hi = bisect.bisect_right(self.times, end)
        return any(rapid(self.rows[i - 1], self.rows[i]) for i in range(lo, hi))

    def cue_runs(self):
        links = itertools.pairwise(self.rows)
        kinds = itertools.groupby(enumerate(links), key=lambda item: rapid(*item[1]))
        for fast, group in kinds:
            if not fast:
                continue
            sequence = list(group)
            i = sequence[0][0]
            time = self.times[i]
            stop = time + M
            completed = sum(pair[1][0] <= stop for _, pair in sequence)
            end = i + len(sequence) + 1
            short_end = (end < len(self.times) and self.times[end] <= stop
                         and self.times[end] - self.times[end - 1] >= 50_000)
            arm = "unclassified"
            if completed >= 10:
                arm = "long"
            elif 4 <= completed <= 9 and short_end:
                arm = "short"
            yield time, arm

    def history(self, t):
        j = bisect.bisect_left(self.times, t - 20 * M)
        k = bisect.bisect_left(self.times, t - 10 * M)
        i = bisect.bisect_left(self.times, t)
        if i == k or k == j:
            return None
        prior, recent = self.rows[k - 1], self.rows[i - 1]
        if any(not z.is_finite() or z < 300 for _, z in (prior, recent)):
            return None
        if prior[0] < t - 12 * M or recent[0] < t - 2 * M:
            return None
        segment = bisect.bisect_right(self.resets, i - 1)
        if segment != bisect.bisect_right(self.resets, j):
            return None
        q, p = regular(self.rows[j:k]), regular(self.rows[k:i])
        if q is None or p is None:
            return None
        return recent[1], recent[1] - prior[1], p, q, segment


def within(a, b):
    z, dz, p, q, s = a
    w, dw, r, u, h = b
    ratios = [p / r, r / p, (p / q) / (r / u), (r / u) / (p / q)]
    return s == h and abs(z - w) <= 50 and abs(dz - dw) <= 15 and max(ratios) <= Fraction(6, 5)


def reconstruct(a, b):
    records = {}
    pending = {}
    last_assigned = float("-inf")
    for ordinal, (t, arm) in enumerate(a.cue_runs(), 1):
        records[ordinal] = {"arm": arm, "status": "unclassified", "match": "", "p": "", "q": "",
                            "y": "", "near_rapid": ""}
        row = records[ordinal]
        if arm == "unclassified":
            continue
        history_a = a.history(t)
        history_b = b.history(t)
        if history_a is None:
            row["status"] = "A-history"
        elif history_b is None:
            row["status"] = "B-history"
        elif b.fast_at(t - 5 * M, t + M):
            row["status"] = "B-rapid"
        elif t - last_assigned < 30 * M:
            row["status"] = "thin"
        else:
            last_assigned = t
            pool = [n for n, (ts, action, ha, hb) in pending.items()
                    if t - ts <= 300 * M and arm != action
                    and within(history_a, ha) and within(history_b, hb)]
            if not pool:
                pending[ordinal] = (t, arm, history_a, history_b)
                row["status"] = "unmatched"
                continue
            partner = min(pool, key=lambda n: (t - pending[n][0], n))
            earlier, _, _, earlier_history = pending.pop(partner)
            for n, other, at, h in ((ordinal, partner, t, history_b),
                                     (partner, ordinal, earlier, earlier_history)):
                result = regular(b.between(at + 3 * M, at + 13 * M))
                records[n].update(status="matched", match=other, p=h[2], q=h[3],
                                  y="" if result is None else result,
                                  near_rapid=int(b.fast_at(at + M + 1, at + 3 * M)))
    return records


def collect(records, groups, date, shift, direction):
    group = groups[(date, shift)]
    for n, a in records.items():
        if a["status"] != "matched" or a["arm"] != "long":
            continue
        b = records[a["match"]]
        group["pairs"].add((direction, n, a["match"]))
        both = a["y"] != "", b["y"] != ""
        group["availability"][f"{int(both[0])}{int(both[1])}"] += 1
        lower = int(both[0] and a["y"] < a["p"]) - int(not both[1] or b["y"] < b["p"])
        upper = int(not both[0] or a["y"] < a["p"]) - int(both[1] and b["y"] < b["p"])
        group["lower"] += lower
        group["upper"] += upper
        if all(both):
            post = math.log(float((a["p"] * b["y"]) / (b["p"] * a["y"])))
            prior = math.log(float((a["q"] * b["p"]) / (a["p"] * b["q"])))
            losses = tuple(abs(math.log(float(x))) for x in (
                a["p"] / a["y"], Fraction(49, 50) * a["p"] / a["y"], b["p"] / b["y"],
            ))
            group["complete"].append((post, prior, *losses))
            if a["near_rapid"] == b["near_rapid"] == 0:
                group["guard"].append((post, prior, *losses))


def assemble(groups):
    result = {}
    for (date, shift), group in groups.items():
        count = len(group["pairs"])
        cell = {
            "matched": count,
            "complete": len(group["complete"]),
            "guard_complete": len(group["guard"]),
            "availability": dict(group["availability"]),
            "binary_bounds": [group["lower"] / count, group["upper"] / count] if count else None,
            "common_with_nominal": len(group["pairs"] & groups[(date, 0)]["pairs"]),
        }
        names = ("post", "prior", "long_persistence", "long_adjusted", "short_persistence")
        for status, key in (("complete", "scores"), ("guard", "guard_scores")):
            values = group[status]
            cell[key] = ({name: math.fsum(column) / len(values)
                          for name, column in zip(names, zip(*values))} if values else None)
        result.setdefault(date, {})[str(shift)] = cell
    return result


def main(input_path, ledger_path):
    rows = read_tags(input_path)
    table = {}
    with ledger_path.open(newline="", encoding="ascii") as csv_file:
        for row in csv.DictReader(csv_file):
            idx = tuple(row.pop(k) for k in ("tag", "shift", "direction", "run"))
            assert idx not in table, idx
            table[idx] = row
    groups = defaultdict(lambda: {"pairs": set(), "availability": dict.fromkeys(("00", "01", "10", "11"), 0),
                                 "lower": 0, "upper": 0, "complete": [], "guard": []})
    checked = 0
    for date, delta in CLOCK.items():
        for shift in (-1, 0, 1):
            listings = {c: Listing(rows[date + c], delta + shift * M if c == "b" else 0) for c in "ab"}
            for direction in ("ab", "ba"):
                forward, other = direction
                cases = reconstruct(listings[forward], listings[other])
                for n, expected in cases.items():
                    idx = date, str(shift), direction, str(n)
                    observed = table.pop(idx)
                    numeric = {"p", "q", "y", "match", "near_rapid"}
                    for key, value in expected.items():
                        actual = observed[key]
                        decoded = Fraction(actual) if key in numeric and actual else actual
                        assert decoded == value, (idx, key, decoded, value)
                checked += len(cases)
                collect(cases, groups, date, shift, direction)
    assert not table, "Unreconstructed cases"
    print(json.dumps({"checked_rows": checked, "groups": assemble(groups)}, indent=2, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: check.py CLALL PRIVATE_CASES")
    main(Path(sys.argv[1]), Path(sys.argv[2]))
