"""Independently count feasible matchings and verify both exact chances."""

from collections import defaultdict
import csv
from datetime import datetime, timedelta, timezone
from fractions import Fraction
import hashlib
from itertools import combinations, permutations
import json
from math import inf, prod
from pathlib import Path
import runpy
import subprocess
import sys


DATA = "7a9de66af43a81953691d8bdce150682aebfb3d5:experiments/company-below/dives.csv"
HASH = "96cf13738d9c4f12a9cca1f8a99567c7c50b9f6eb29dee6333d27f4cc51f4291"
MIN = 60_000_000
REPLAY = Path(__file__).with_name("score.py")


def matchings(caps, lengths):
    """Count completions, including after a prescribed edge is removed."""
    return prod(
        max(0, sum(length < cap for length in lengths) - index)
        for index, cap in enumerate(sorted(caps))
    )


def match_matrix(caps, lengths):
    total = matchings(caps, lengths)
    return [
        [
            Fraction(matchings(
                [cap for i, cap in enumerate(caps) if i != slot],
                [length for j, length in enumerate(lengths) if j != label],
            ), total) if lengths[label] < caps[slot] else Fraction(0)
            for label in range(len(lengths))
        ]
        for slot in range(len(caps))
    ]


def fixtures():
    score = runpy.run_path(str(REPLAY))
    for caps, lengths in [
        ([7], [3]),
        ([3, 4, 5], [2, 3, 4]),
        ([4, 6, 6, inf], [3, 2, 2, 5]),
        ([inf, 4, 6], [2, 4, 3]),
    ]:
        indices = list(range(len(caps)))
        valid = {
            assignment for assignment in permutations(indices)
            if all(lengths[label] < cap for cap, label in zip(caps, assignment))
        }
        assert len(valid) == matchings(caps, lengths)
        matrix = match_matrix(caps, lengths)
        primary = score["block_marginals"](indices, lengths, caps)
        for slot in indices:
            for label in indices:
                enumerated = Fraction(sum(row[slot] == label for row in valid), len(valid))
                assert matrix[slot][label] == enumerated
                assert abs(primary[slot].get(label, 0) - enumerated) < 1e-12

        class Choices:
            def __init__(self, prefix):
                self.prefix = iter(prefix)
                self.follow = len(indices)
                self.probability = Fraction(1)

            def choice(self, options):
                if self.follow == 0:
                    return options[0]  # Swap attempts become self-swaps.
                self.follow -= 1
                self.probability /= len(options)
                try:
                    return next(self.prefix)
                except StopIteration:
                    raise NextChoice(options) from None

        class NextChoice(Exception):
            pass

        found = {}

        def branch(prefix):
            rng = Choices(prefix)
            try:
                assignment, _ = score["draws"](rng, [(indices, score["slot_order"](indices, caps))], lengths, caps)
            except NextChoice as choices:
                for choice in choices.args[0]:
                    branch((*prefix, choice))
            else:
                found[tuple(assignment)] = rng.probability

        branch(())
        assert found == dict.fromkeys(valid, Fraction(1, len(valid)))


def times(field):
    dt = datetime.fromisoformat(field.replace("Z", "+00:00"))
    assert dt.utcoffset() == timedelta(0)
    return (dt - datetime.fromtimestamp(0, timezone.utc)) // timedelta(microseconds=1)


def data_rows():
    raw = subprocess.check_output(["git", "show", DATA])
    assert hashlib.sha256(raw).hexdigest() == HASH
    dives = defaultdict(list)
    for row in csv.DictReader(raw.decode("utf-8").splitlines()):
        dives[row["whale"]].append((times(row["start_utc"]), times(row["end_utc"])))
    assert len(dives) == 4 and sum(map(len, dives.values())) == 252
    for whale in dives:
        dives[whale].sort()
        assert all(start < end for start, end in dives[whale])
        assert all(dives[whale][i][1] < dives[whale][i + 1][0] for i in range(len(dives[whale]) - 1))
    return dives


def marginals(rows, horizon):
    starts = [start for start, _ in rows]
    lengths = [end - start for start, end in rows]
    caps = [right - left for left, right in zip(starts, starts[1:])] + [inf]
    # Integrate by walking thresholds s/H's remainder leaves until the next block.
    residues = [start % horizon for start in starts]
    thresholds = sorted({0, horizon} | {horizon - residue for residue in residues})
    result = [defaultdict(Fraction) for _ in rows]
    for low, high in zip(thresholds, thresholds[1:]):
        groups = defaultdict(list)
        for index, start in enumerate(starts):
            block = start // horizon + (residues[index] >= horizon - low)
            groups[block].append(index)
        weight = Fraction(high - low, horizon)
        for members in groups.values():
            matrix = match_matrix([caps[i] for i in members], [lengths[i] for i in members])
            for slot, row in zip(members, matrix):
                for label, probability in zip(members, row):
                    if probability:
                        result[slot][starts[slot] + lengths[label]] += weight * probability
    assert all(sum(row.values()) == 1 for row in result)
    return result


def screen(rows, i):
    start = rows[i][0]
    room = rows[i + 1][0] - start if i + 1 < len(rows) else inf
    return any(
        k != i and abs(first - start) <= 180 * MIN and last - first < room
        for k, (first, last) in enumerate(rows)
    )


def start_pairs(dives):
    for a, b in combinations(sorted(dives), 2):
        left, right = dives[a], dives[b]
        edges = sorted(
            (abs(s - t), i, j) for i, (s, _) in enumerate(left) for j, (t, _) in enumerate(right)
        )
        first_left, first_right = set(), set()
        for gap, i, j in edges:
            if gap > 25 * MIN:
                break
            if i not in first_left and j not in first_right:
                yield a, i, b, j, screen(left, i) and screen(right, j)
            first_left.add(i)
            first_right.add(j)


def verify():
    fixtures()
    dives = data_rows()
    cases = list(start_pairs(dives))
    primary = json.loads(subprocess.check_output([sys.executable, "-I", str(REPLAY), "--exact-only"]))
    for hours in (3, 6):
        worlds = {w: marginals(rows, hours * 60 * MIN) for w, rows in dives.items()}
        grouped = defaultdict(list)
        for a, i, b, j, selected in cases:
            real = abs(dives[a][i][1] - dives[b][j][1]) <= 5 * MIN
            probability = sum(
                p * q for u, p in worlds[a][i].items() for v, q in worlds[b][j].items()
                if abs(u - v) <= 5 * MIN
            )
            grouped["all_start_pairs"].append((real, probability))
            if selected:
                grouped["main"].append((real, probability))
                grouped[f"dyad_{a}_{b}"].append((real, probability))
                if i + 1 < len(dives[a]) and j + 1 < len(dives[b]):
                    grouped["exclude_terminal"].append((real, probability))
                for whale in set(dives) - {a, b}:
                    grouped[f"omit_{whale}"].append((real, probability))
        for group, records in grouped.items():
            result = primary["hours"][str(hours)][group]
            assert len(records) == result["pairs"], (hours, group, "pair count")
            assert sum(real for real, _ in records) == result["hits"], (hours, group, "hit count")
            exact = sum(p for _, p in records)
            assert abs(float(100 * exact / len(records)) - result["exact_rate"]) <= 1e-9, (hours, group)
        print(f"{hours} h: verified {len(grouped)} comparisons, {len(grouped['main'])} main pairs, "
              f"{primary['hours'][str(hours)]['main']['exact_rate']:.10f} per 100")
    print("Four labeled permutation fixtures and independent pinned-table exact check passed.")


if __name__ == "__main__":
    verify()
