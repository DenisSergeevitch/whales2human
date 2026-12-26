"""Independent scalar recount of the paired-beat tables. Standard library only."""
import gzip
import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import Counter
from fractions import Fraction
from statistics import median

NS = 1_000_000_000
CLOCKS = """sw14_119a sw14_119b 1870.17
sw15_061b sw15_061c 3833.84
sw15_090a sw15_090b 1449.72
sw18_140a sw18_140b 2093.46
sw19_241a sw19_241b 4230.11
sw19_248a sw19_248b 6587.0014
sw21_215a sw21_215b 13570.05"""


def read(path, tags):
    data = {tag: set() for tag in tags}
    digest = hashlib.sha256()
    with (gzip.open if path.endswith(".gz") else open)(path, "rb") as f:
        digest.update(next(f))
        for line in f:
            digest.update(line)
            _, seconds, name, _ = line.decode().split()
            tag = name.strip('"')
            if tag in data:
                data[tag].add(round(Fraction(seconds) * NS))
    if digest.hexdigest() != "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2":
        raise ValueError("unexpected data")
    return {tag: sorted(times) for tag, times in data.items()}


def anchors(x, y, correction, q):
    """Match six positions by walking backwards. All times in ns."""
    expected = x[q] + correction
    for j in range(max(5, bisect_left(y, expected - 3 * NS)), bisect_right(y, expected + 3 * NS)):
        # Two offsets more than 6 ms apart cannot both pass.
        if abs((x[q] - x[q-1]) - (y[j] - y[j-1])) > 6_000_000:
            continue
        delays = [v - u for u, v in zip(x[q-5:q+1], y[j-5:j+1])]
        delay = median(delays)
        if all(abs(d - delay) <= 3_000_000 for d in delays):
            yield j, delay


def count(x, y, correction, step, totals):
    natural = set()
    for q in range(5, len(x) - step):
        end = x[q + step]
        interval = end - x[q]
        gaps = [x[k] - x[k-1] for k in range(q-4, q+1)]
        p = median(gaps)
        if abs(interval - 2*p)*5 > p:
            continue
        if not all(NS//4 <= g <= NS*3//2 and abs(g-p)*5 <= p for g in gaps):
            continue
        totals["eligible"] += 1
        for sign in (-1, 1):
            shifted = list(anchors(x, y, correction - sign*120*NS, q))
            totals[sign] += len(shifted) == 1
        pairs = list(anchors(x, y, correction, q))
        if len(pairs) != 1:
            continue
        j, delta = pairs[0]
        totals["linked"] += 1
        center = (end + x[q]) / 2
        # The input times and half-integer ns here fit exactly in a double.
        candidates = []
        u = j + 1
        while u < len(y) and y[u] - delta < end:
            if abs(y[u] - delta - center)*5 <= p:
                candidates.append(y[u] - delta)
            u += 1
        use = len(candidates) == 1
        totals["zero"] += not candidates
        totals["multiple"] += len(candidates) > 1
        totals["copy"] += use
        edge = bisect_left(y, end + delta - 5_000_000)
        near = edge < len(y) and y[edge] <= end + delta + 5_000_000
        totals["right"] += near
        totals["right_copy"] += use and near
        if step == 1:
            natural.add((q, j))
            continue
        given = candidates[0] if use else center
        true = x[q + 1]
        hit = abs(given - true) <= 5_000_000
        base = abs(center - true) <= 5_000_000
        totals["accurate"] += use and hit
        totals["hits"] += hit
        totals["midpoint"] += base
        totals["mirror"] += abs((end - true) - (given - x[q])) <= 5_000_000
        totals["wins"] += hit and not base
        totals["losses"] += base and not hit
        totals["right_error"] += use and near and not hit
        totals["other_copy"] += use and not near
        totals["other_error"] += use and not near and not hit
    return natural


def main(source, output):
    clocks = [s.split() for s in CLOCKS.splitlines()]
    data = read(source, [tag for a, b, _ in clocks for tag in (a, b)])
    with open(output) as f:
        reports = set(line.strip() for line in f)
    for a, b, offset in clocks:
        name = a[:-1]
        value = int(Fraction(offset) * NS)
        for step in (1, 2):
            c = Counter()
            forward = count(data[a], data[b], -value, step, c)
            back = count(data[b], data[a], value, step, c)
            prefix = f"links {name} {step}"
            lines = {prefix: ["eligible", "linked", -1, 1, "zero", "multiple", "copy", "right", "right_copy"]}
            if step == 2:
                lines[f"scores {name}"] = ("linked copy accurate hits midpoint mirror wins losses "
                                           "right_copy right_error other_copy other_error").split()
            else:
                print(name, "reciprocal natural anchors", len(forward & {(j, q) for q, j in back}))
            for label, fields in lines.items():
                expected = label + " " + " ".join(str(c[key]) for key in fields)
                if expected not in reports:
                    raise ValueError("missing or different row " + expected)
    print("All 14 link and 7 score rows agree.")


if __name__ == "__main__":
    main(*sys.argv[1:])
