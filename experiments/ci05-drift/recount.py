"""Reconstruct weekday triples by filename without NumPy or CSV row order."""
import csv
from datetime import datetime
from pathlib import Path
from statistics import median

cells = {}
with Path(__file__).with_name("levels.csv").open() as source:
    for row in csv.DictReader(source):
        _, site, deployment, _, stamp = row["file"].split("_")
        t = datetime.strptime(stamp, "%Y%m%dT%H%M%SZ.flac")
        assert deployment == "01" and abs(t.hour + t.minute/60 + t.second/3600 - 12) <= 2
        key = (site, t.date().isoformat())
        assert key not in cells
        cells[key] = t, {band: float(row[band]) for band in ("150", "650", "1150")}


def gap(date, band):
    a, b = (cells[site, date][1] for site in ("CI05", "CI04"))
    return (a[band] - b[band]) - (a["650"] - b["650"])


triples, offsets = [], []
for i in range(7):
    dates = [f"2018-11-{17+i}", f"2018-12-0{1+i}", f"2018-12-{22+i}"]
    for day in dates:
        offsets.append(abs((cells["CI05", day][0] - cells["CI04", day][0]).total_seconds()))
    x, y, z = [gap(day, "150") for day in dates]
    triples.append((z-y, y-x, gap(dates[2], "1150") - gap(dates[1], "1150")))
assert len(cells) == 42
print("Start separations in seconds", min(offsets), median(offsets), max(offsets))
for omit in range(8):
    kept = [v for i, v in enumerate(triples) if i != omit]
    print("omit", omit if omit < 7 else "none", *map(median, zip(*kept)))

# Post-score challenge: remove the shared early-December reference.
print("Late minus November", median(d+p for d, p, _ in triples))
print("First three and last four", *(median(row[0] for row in group)
                                     for group in (triples[:3], triples[3:])))
