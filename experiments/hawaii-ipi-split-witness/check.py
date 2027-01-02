"""Independent recount using exact rational clocks and direct pair loops."""

import csv
import hashlib
import io
import json
import math
import random
import subprocess
import sys
from collections import Counter
from fractions import Fraction as F
from itertools import accumulate
from pathlib import Path


def rows(name, sha):
    revision = "17a427defdd6b1d084c02b253203027dbef7eb91"
    data = subprocess.check_output(["git", "cat-file", "blob", f"{revision}:experiments/{name}.csv"])
    if hashlib.sha256(data).hexdigest() != sha:
        raise ValueError(f"Hash mismatch: {name}")
    return list(csv.DictReader(io.StringIO(data.decode("utf-8"))))


def recount():
    catalogue = rows("far-groups-codas", "826b24fde0244b9e4bc4c07f80227a5f502defa029cb77f2ea3e5c84cc825d60")
    estimates = rows("hawaii-within-group-ipis", "409be613487d068e3df89e9aa156f5d630ae8c0ab3b3c8f34e5eeec9b285d553")
    keyed = {int(row["row_idx"]): row for row in estimates}
    assert len(keyed) == len(estimates) and min(keyed) >= 0 and max(keyed) < len(catalogue)
    usable, bins = {}, {}
    for number, call in enumerate(catalogue):
        if number not in keyed or int(call["clicks"]) < 3 or int(call["stray"]) > 8:
            continue
        measure = keyed[number]
        start = F(call["start"])
        gaps = tuple(map(F, call["gaps_ms"].split()))
        assert len(gaps) == int(call["clicks"]) - 1
        rear = F(measure["ipi_34_ms"]) if measure["reliable"] == "1" else None
        front = None
        if (measure["ipi_ch2_ms"] and math.isfinite(float(measure["ipi_ch2_ms"]))
                and int(measure["n_ch2"]) > 0 and F(measure["z_ch2"]) >= F(5, 2)):
            front = int(F(measure["ipi_ch2_ms"]) * 1000)
        site = measure["group"], measure["leg"]
        marks = tuple(accumulate((start * 1000, *gaps)))
        usable[number] = site, start, F(measure["bearing_deg"]), gaps, marks, rear, front
        if rear is not None and front is not None:
            bins.setdefault((*site, start // 120), []).append(number)

    flow = Counter()
    pairs = []
    for number, (site, start, angle, gaps, marks, rear, _) in usable.items():
        for other in range(number + 1, len(catalogue)):
            if other not in usable:
                continue
            where, when, direction, rhythm, times, spacing, _ = usable[other]
            if where != site or not F(1, 20) <= abs(when - start) <= 60:
                continue
            if abs((angle - direction + 180) % 360 - 180) >= F(3, 2):
                continue
            flow["window"] += 1
            if min(abs(t - s) for t in marks for s in times) <= 2:
                flow["shared_click"] += 1
            elif (abs(when - start) <= 2 and len(gaps) == len(rhythm)
                  and max(abs(g - h) for g, h in zip(gaps, rhythm)) <= 10):
                flow["echo"] += 1
            elif rear is None or spacing is None:
                flow["rear_unavailable"] += 1
            else:
                low, high = (number, other) if rear <= spacing else (other, number)
                pairs.append((site[1], low, high, int(1000 * abs(rear - spacing))))
    return len(estimates), usable, bins, flow, pairs


def check(result):
    rows_count, codas, bins, flow, pairs = recount()
    assert result["rows"] == rows_count
    assert result["catalogue_gate"] == len(codas)
    assert result["pair_flow"] == flow
    assert result["rear_available_pairs"] == len(pairs)
    assert result["draws"] == 1999
    for cutoff in (249, 250, 251):
        observed, selected, absent = {}, [], 0
        for leg, low, high, gap in pairs:
            if gap < cutoff:
                continue
            a, b = codas[low][-1], codas[high][-1]
            if a is None or b is None:
                absent += 1
                continue
            selected.append((leg, low, high))
            counts = observed.setdefault(leg, [0, 0, 0, 0])
            counts[0] += 1
            counts[1] += b - a >= cutoff
            counts[2] += a - b >= cutoff
        rng = random.Random(10901475)
        for _ in range(1999):
            donor = {}
            for _, indices in sorted(bins.items()):
                permutation = indices[:]
                rng.shuffle(permutation)
                donor.update(zip(indices, permutation))
            for leg, low, high in selected:
                observed[leg][3] += codas[donor[high]][-1] - codas[donor[low]][-1] >= cutoff

        actual = result[str(cutoff)]
        assert absent == actual["missing_front"], cutoff
        assert observed == actual["by_leg"], cutoff
        n, kept, reversed_sign, null = [sum(v[k] for v in observed.values()) for k in range(4)]
        assert [n, kept, reversed_sign, null] == actual["total"], cutoff
        omit = {leg: [n - size, (kept - hits) * 1999 - (null - counter)]
                for leg, (size, hits, _, counter) in observed.items()}
        assert omit == actual["omit"], cutoff
        if n < 20 or len(observed) < 3:
            expect = "INCONCLUSIVE"
        else:
            gain = F(kept, n) - F(null, n * 1999)
            passes = F(kept, n) > F(1, 2) and gain >= F(1, 10) and min(x[1] for x in omit.values()) > 0
            expect = "SUPPORTED" if passes else "NOT_SUPPORTED"
        assert expect == actual["verdict"], cutoff

    n, hits, reverse, null = result["250"]["total"]
    print(f"Independent check agreed: {hits}/{n} transferred, {reverse} reversed, "
          f"shuffle {null}/{n * 1999}; {result['250']['verdict']}")


if __name__ == "__main__":
    scorer = Path(__file__).with_name("score.py")
    check(json.loads(subprocess.check_output([sys.executable, "-I", str(scorer)])))
