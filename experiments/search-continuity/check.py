"""Rebuild the cases by endpoint sweeps and recount their nearest-neighbor losses."""

from collections import Counter
from csv import DictReader
from decimal import Decimal, InvalidOperation
from functools import reduce
from gzip import decompress
from hashlib import sha256
from math import lcm
from pathlib import Path
from runpy import run_path
from subprocess import check_output

HERE = Path(__file__).resolve().parent
REV = "4e9ffafd35d65e3a3d4099c6acf13de3d583d1b1"
PINS = {
    "audit_rc_buzz": "68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d",
    "mtabs_c2b": "e4277e3ffa4b596f8182f6c03256f9ea474e1e279bdf199ca0366647d6e74c77",
}
BLOCKS = (
    "05_199a 05_199b 05_199c", "17_182a 17_182b", "17_186a 17_186b",
    "19_241a 19_241b", "19_244a 19_245a", "19_255b 19_255c", "19_259a 19_259b",
)
MIN = 60_000


def read(key):
    path = f"experiments/dc-blackfish-audit/extract/s2648r_{key}.csv.gz"
    data = check_output(["git", "cat-file", "blob", f"{REV}:{path}"], cwd=HERE.parents[1])
    if sha256(data).hexdigest() != PINS[key]:
        raise ValueError(f"Digest mismatch: {path}")
    return list(DictReader(decompress(data).decode().splitlines()))


def number(text):
    try:
        val = Decimal(text)
    except InvalidOperation:
        return None
    return val if val.is_finite() else None


def millis(text):
    val = number(text)
    return None if val is None else int((val * 1_000).to_integral_value())


def components(pairs):
    changes = Counter()
    for left, right in pairs:
        changes[left] += 1
        changes[right] -= 1
    count = 0
    result = []
    for point, delta in sorted(changes.items()):
        after = count + delta
        if count == 0 and after > 0:
            begin = point
        if count > 0 and after == 0:
            result.append((begin, point))
        count = after
    return result


def cases():
    events = read("audit_rc_buzz")
    minutes = read("mtabs_c2b")
    result = []
    for group, block in enumerate(BLOCKS):
        for short in block.split():
            tag = f"sw{short}"
            minute_starts = {}
            for row in minutes:
                if row["ind"] == tag and (t := millis(row["sfromtot"])) is not None:
                    minute_starts.setdefault(t, []).append(number(row["depth_mean"]))
            pairs = [set(), set()]
            for row in events:
                if row["ind"] != tag:
                    continue
                t, length = (millis(row[key]) for key in ("sfromtot", "duration"))
                if t is not None and length is not None and length > 0:
                    pairs[("BUZZ", "RC").index(row["label"])].add((t, t + length))
            buzz, rc = map(components, pairs)
            starts = sorted((start, label) for label, runs in enumerate((buzz, rc))
                            for start, _ in runs)
            ends = tuple(set(b for _, b in runs) for runs in (buzz, rc))
            for t, current in sorted(minute_starts.items()):
                before = minute_starts.get(t - MIN, [])
                earlier = minute_starts.get(t - 2 * MIN, [])
                if any(len(x) != 1 for x in (current, before, earlier)):
                    continue
                depth, past = before[0], earlier[0]
                if depth is None or past is None or depth < 200 or past < 0:
                    continue
                now = [(max(a, t - MIN), min(b, t)) for a, b in rc if a < t and b > t - MIN]
                if len(now) < 2:
                    continue
                old_max = max((min(b, t - MIN) - max(a, t - 2 * MIN)
                               for a, b in rc if a < t - MIN and b > t - 2 * MIN), default=0)
                history = [right - left for left, right in now]
                buzz_count = sum(t - MIN <= a < t for a, _ in buzz)
                outputs = [(a, kind) for a, kind in starts if t <= a < t + MIN]
                if len(outputs) > 1 and outputs[0][0] == outputs[1][0]:
                    continue
                y, near = 2, False
                if outputs:
                    edge, y = outputs[0]
                    near = any(abs(edge - end) <= 1_000 for end in ends[1 - y])
                values = (depth, depth - past, sum(history), len(history),
                          t - now[-1][1], buzz_count, max(history), old_max)
                result.append((group, tag, t, values, y, near))
    return result


def recompute(inputs):
    units = [100, 25, MIN, 4, 15_000, 2, 20_000, 20_000]
    places = max((max(0, *(-v.as_tuple().exponent for v in row[3][:2]))
                  for row in inputs), default=0)
    scale = reduce(lcm, units) * 10 ** places
    observations = {
        (g, tag, t): (tuple(int(value * (scale // denominator))
                            for value, denominator in zip(features, units)), y)
        for g, tag, t, features, y, _ in inputs
    }
    result = []
    for key, (point, y) in observations.items():
        comparable = [(name, v, target) for name, (v, target) in observations.items()
                      if name[0] != key[0]]
        if len(comparable) < 50:
            continue
        distances = []
        for (_, tag, t), v, target in comparable:
            base = sum(abs(point[j] - v[j]) for j in range(6))
            distances.append((base, base + abs(point[6] - v[6]),
                              base + abs(point[7] - v[7]), tag, t, target))
        losses = []
        for model in range(3):
            top = sorted(distances, key=lambda row: (row[model], row[3], row[4]))[:50]
            counts = [1, 1, 1]
            for row in top:
                counts[row[-1]] += 1
            counts[y] -= 53
            losses.append(sum(n * n for n in counts))
        result.append((*key, y, tuple(losses)))
    return result


def main():
    expected = cases()
    score = run_path(str(HERE / "score.py"))
    primary, _ = score["new_cases"]()
    if sorted(expected) != sorted(primary):
        raise ValueError("Landmark or feature mismatch")
    sizes = []
    for rows in (expected, [row for row in expected if not row[-1]]):
        actual = sorted(score["predictions"](rows))
        reference = sorted(recompute(rows))
        if reference != actual:
            raise ValueError("Neighbor vote or Brier loss mismatch")
        sizes.append(len(reference))
    print(f"INDEPENDENT_CHECK PASS primary={sizes[0]} boundary={sizes[1]}")


if __name__ == "__main__":
    main()
