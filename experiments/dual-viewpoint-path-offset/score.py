"""Held-half pulse-offset calibration on T-3412's exported tracks."""

import csv
import datetime as dt
import hashlib
import io
import json
import math
import subprocess
from collections import Counter, defaultdict
from statistics import mean, median

PIN = "17a427defdd6b1d084c02b253203027dbef7eb91:experiments/dual-viewpoint-ipi/full-tracks.tsv"
DIGEST = "c9de617e962a17c4b174c9cfe163bdad75b2c933015898aa141038c65cc31c46"
DEV = {
    "Atlantic": {"2011-W33", "2011-W34"},
    "Pacific": {"2006-W35", "2006-W36", "2008-W31", "2008-W32", "2011-W25", "2011-W26", "2011-W48"},
}
HALVES = ("d1", "e1", "d2", "e2")
MARGIN = 0.004


def load():
    raw = subprocess.check_output(["git", "show", PIN])
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Pinned export digest mismatch")
    rows = csv.DictReader(io.StringIO(raw.decode("utf-8")), delimiter="\t")
    seen, kept, counts = set(), [], Counter()
    for row in rows:
        counts["candidate"] += 1
        deployment = row["deployment"]
        key = (deployment, row["file_sha256"], row["block_idx"], row["track_idx"])
        if key in seen:
            raise ValueError(f"Duplicate track: {key}")
        seen.add(key)
        date = dt.datetime.fromisoformat(row["block_utc"].replace("Z", "+00:00")).date()
        year, week, _ = date.isocalendar()
        label = f"{year}-W{week:02}"
        ocean = row["ocean"]
        if label in DEV[ocean]:
            counts["DEV"] += 1
            continue
        ipi = [float(row[f"{h}_ipi_ms"] or "nan") for h in HALVES]
        quality = [float(row[f"{h}_q"] or "nan") for h in HALVES]
        if not all(map(math.isfinite, ipi)) or not all(math.isfinite(q) and q >= 2 for q in quality):
            counts["not_four_clear"] += 1
            continue
        direct1, echo1, direct2, echo2 = ipi
        kept.append((ocean, label, deployment, date.isoformat(), echo1 - direct1, echo2 - direct2))
    return kept, dict(counts)


def evaluate(tracks):
    groups = defaultdict(list)
    for ocean, week, deployment, date, early, late in tracks:
        groups[ocean, week].append((deployment, date, early, late))
    weeks = {}
    for (ocean, week), rows in sorted(groups.items()):
        training = [row[3] for (o, w), data in groups.items() if o == ocean and w != week for row in data]
        if not training:
            continue
        fixed = median(training)
        errors = [(abs(early - late), abs(late), abs(fixed - late)) for _, _, early, late in rows]
        weeks[f"{ocean}:{week}"] = {
            "tracks": len(rows),
            "dates": len({row[1] for row in rows}),
            "mae_ms": [mean(values) for values in zip(*errors)],
        }
    panels = {}
    for panel in ("Combined", *DEV):
        members = [row for key, row in weeks.items() if panel == "Combined" or key.startswith(panel + ":")]
        maes = [mean(values) for values in zip(*(row["mae_ms"] for row in members))]
        wtl = []
        for baseline in (1, 2):
            differences = [row["mae_ms"][baseline] - row["mae_ms"][0] for row in members]
            wtl.append([sum(d > 1e-12 for d in differences),
                        sum(abs(d) <= 1e-12 for d in differences),
                        sum(d < -1e-12 for d in differences)])
        panels[panel] = {"weeks": len(members), "tracks": sum(row["tracks"] for row in members),
                         "mae_ms": maes, "weekly_wtl": wtl}
    return panels, weeks


def gain(panel):
    early, *baselines = panel["mae_ms"]
    return [baseline - early for baseline in baselines]


def supported(panels):
    return panels["Combined"]["weeks"] >= 8 and all(panels[o]["weeks"] >= 2 for o in DEV)


def main():
    tracks, counts = load()
    panels, weeks = evaluate(tracks)
    deletions = {}
    for index, kind in ((1, "week"), (2, "deployment")):
        # A calendar week is deleted in both oceans if both have rows.
        deletions[kind] = {}
        for value in sorted({row[index] for row in tracks}):
            remaining, _ = evaluate([row for row in tracks if row[index] != value])
            deletions[kind][value] = gain(remaining["Combined"]) if supported(remaining) else None

    if not supported(panels):
        verdict = "INSUFFICIENT_SUPPORT"
    elif min(gain(panels["Combined"])) <= MARGIN + 1e-12:
        verdict = "NO_DEMONSTRATED_IMPROVEMENT"
    elif any(result is None or min(result) <= MARGIN + 1e-12
             for group in deletions.values() for result in group.values()):
        verdict = "ROBUSTNESS_INCONCLUSIVE"
    else:
        verdict = "SUPPORTED"
    print(json.dumps({"counts": counts, "eligible": len(tracks), "panels": panels, "weeks": weeks,
                      "deletions": deletions, "verdict": verdict}, indent=2))


if __name__ == "__main__":
    main()
