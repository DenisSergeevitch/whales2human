"""Audit file reuse only. Optional final argument is #3419's pinned decisions table."""

import csv
import gzip
import hashlib
import sys
from pathlib import Path

here = Path(__file__).parent
parents = {
    "T-1916": ["adeon/season-forecasts.csv", "adeon/later-forecasts.csv"],
    "T-2229": ["unseen-turns/fine-windows.csv", "unseen-turns/course-windows.csv"],
    "T-3294": [
        "adeon/far-first-test.csv.gz",
        "adeon/far-test.csv.gz",
        "adeon/far-development.csv.gz",
    ],
}
panels = []
for manifest in ["frame.csv", "extra.csv"]:
    with (here / manifest).open() as f:
        panels.append({(r["recorder"], r["recording"]) for r in csv.DictReader(f)})
for name, files in parents.items():
    seen = set()
    for path in files:
        with (gzip.open if path.endswith(".gz") else open)(here.parent / path, "rt") as f:
            for r in csv.DictReader(f):
                site = r["station_day"][:3]
                if name == "T-3294" and site not in (
                    ("hat",) if "first" in path else ("hat", "vac")
                ):
                    continue
                seen.add(r["recording"].removesuffix(".flac"))
    for p in panels:
        matches = [(r, f) for r, f in p if f"AMAR{r[-3:]}.{f}" in seen]
        print(name, len(matches), "of", len(p), "files in input tables")
if len(sys.argv) > 1:
    path = Path(sys.argv[1])
    if (
        hashlib.sha256(path.read_bytes()).hexdigest()
        != "be046faf619503736b839de20c114e9aab3fe2cd0d48ebe763e981f2455c0ec5"
    ):
        raise ValueError("Expected decisions.csv at f4d55ab69fbed74efd1e499e76fd1531ce7123fe")
    with path.open() as f:
        decisions = list(csv.DictReader(f))
    for panel in panels:
        matches = [r for r in decisions if (r["rec"], r["file"]) in panel]
        print(
            "T-3419",
            len({(r["rec"], r["file"]) for r in matches}),
            "of",
            len(panel),
            "files with decisions",
            len(matches),
            "issues",
            sum(r["y"] in ("0", "1") for r in matches),
            "scored",
        )
        for r in matches:
            if (r["file"], r["m"]) in {("20190206T032139Z", "4"), ("20190328T162139Z", "3")}:
                print(r["rec"], r["file"], r["m"], r["B"], r["y"])
