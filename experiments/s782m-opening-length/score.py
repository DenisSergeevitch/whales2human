from collections import Counter, defaultdict
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
from random import Random
from statistics import fmean
import sys


DIGEST = "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"
REPEATS = {*range(135, 149), 278, 279, 1029, 1030, *range(1032, 1039),
           2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101}
HALF_MS = Decimal("0.5")


def load(path):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Incorrect S782M checksum")
    rows = {}
    seen = set()
    excluded = Counter()
    for row in csv.DictReader(StringIO(raw.decode("utf-8-sig"))):
        key = int(row["codanum"])
        if key in seen:
            raise ValueError("Repeated coda key")
        seen.add(key)
        if row["loc"] != "HEL":
            excluded["area"] += 1
            continue
        if row["codacontam"] != "clean":
            excluded["flag"] += 1
            continue
        if key in REPEATS:
            excluded["documented_copy"] += 1
            continue
        try:
            count = int(row["nclicks"])
            day = date(int(row["year"]), int(row["month"]), int(row["day"]))
            file = row["file"].strip()
            if not file:
                raise ValueError("Missing file")
        except ValueError:
            excluded["metadata"] += 1
            continue
        if not 4 <= count <= 10:
            excluded["count"] += 1
            continue
        try:
            gaps = tuple(Decimal(row[f"ICI{i}"]) * 1000 for i in range(1, count))
        except InvalidOperation:
            excluded["gaps"] += 1
            continue
        if any(not x.is_finite() or x < 15 for x in gaps):
            excluded["gaps"] += 1
            continue
        if max(gaps[:2]) >= 50:
            excluded["opening"] += 1
            continue
        vector = day, count, gaps
        if vector in rows:
            excluded["exact_copy"] += 1
        if vector not in rows or key < rows[vector][0]:
            rows[vector] = key, file
    return rows, dict(sorted(excluded.items()))


def contrast(long, short, widen):
    a, b = long
    c, d = short
    if (b - widen) * (c - widen) > (d + widen) * (a + widen):
        return 2
    if (b + widen) * (c + widen) < (d - widen) * (a - widen):
        return 0
    return 1


def panel(rows, shift, widen):
    strata = defaultdict(lambda: ([], []))
    for (day, count, gaps), (_, file) in rows.items():
        a, b = gaps[:2]
        band = (a + b - shift) // 5
        strata[day, file, band][count > 4].append((a, b))

    files = defaultdict(list)
    short_n = long_n = 0
    pairs = [0, 0, 0]
    for (day, file, _), (short, long) in sorted(strata.items()):
        if not short or not long:
            continue
        short_n += len(short)
        long_n += len(long)
        counts = Counter(contrast(x, y, widen) for x in long for y in short)
        for i in range(3):
            pairs[i] += counts[i]
        files[day, file].append((counts[2] + counts[1] / 2) / sum(counts.values()))

    by_date = defaultdict(list)
    for (day, _), bands in sorted(files.items()):
        by_date[day].append(fmean(bands))
    return {
        "short": short_n, "long": long_n, "pairs_loss_tie_win": pairs,
        "bands": sum(map(len, files.values())), "files": len(files),
        "day_auc": [fmean(x) for x in by_date.values()],
    }


def analyze(rows, excluded):
    primary = panel(rows, 0, 0)
    shifted = panel(rows, Decimal("2.5"), 0)
    perturbed = panel(rows, 0, HALF_MS)
    days = primary["day_auc"]
    center = fmean(days) if days else None
    omissions = [fmean(days[:i] + days[i + 1:]) for i in range(len(days))] if len(days) > 1 else []
    rng = Random(268120261229)
    interval = []
    if days:
        draws = sorted(fmean(days[rng.randrange(len(days))] for _ in days) for _ in range(10000))
        interval = [draws[250], draws[9749]]
    sensitivity = [fmean(p["day_auc"]) if p["day_auc"] else None for p in (shifted, perturbed)]
    verdict = "Unresolved"
    if len(days) >= 8 and min(primary["short"], primary["long"]) >= 30:
        if center >= 0.55 and interval[0] > 0.50 and min(omissions) > 0.50 and all(
            value is not None and value > 0.50 for value in sensitivity
        ):
            verdict = "Supported"
        elif interval[1] < 0.55:
            verdict = "Useful effect failed"
    return {
        "eligible_short": sum(n == 4 for _, n, _ in rows),
        "eligible_long": sum(n > 4 for _, n, _ in rows),
        "excluded": excluded, "primary": primary, "shifted": shifted,
        "perturbed": perturbed, "auc": center, "interval": interval,
        "omissions": omissions, "sensitivity_auc": sensitivity, "verdict": verdict,
    }


if __name__ == "__main__":
    print(json.dumps(analyze(*load(sys.argv[1])), indent=2))
