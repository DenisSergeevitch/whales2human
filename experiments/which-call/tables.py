"""The original, corrected, and original-on-common-keys #5746 panels."""
import csv
import gzip
import hashlib
from pathlib import Path

OLD = "e2de622fd77dd2d123978aeb384e0769a561b36bf0e8911fc2fc8612e6b9aaf4"
FIXED = "d89327ce5922987b9a2d08ca85b8baa050f604c3f21f8fe9ce6caecd00358ff5"


def read(path):
    digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    n = {OLD: 226, FIXED: 212}[digest]
    with gzip.open(path, "rt") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len({(r["kind"], r["number"]) for r in rows}) == n
    assert sum(r["kind"] == "old" for r in rows) == 160
    assert sum(r["kind"] == "fresh" for r in rows) == n - 160
    return digest, rows


def load(paths):
    digest, rows = read(paths[0])
    if len(paths) == 1:
        return rows
    assert len(paths) == 2 and digest == OLD
    version, repaired = read(paths[1])
    assert version == FIXED

    def key(r):
        return r["kind"], r["place"], r["clock"]

    by_time = {key(r): r for r in repaired}
    assert len(by_time) == len(repaired) and len(set(map(key, rows))) == len(rows)
    same = [r for r in rows if key(r) in by_time]
    if len(same) != len(repaired):
        raise ValueError("No exact roster match")
    print("common rows, changed targets and changed predictors", len(same),
          sum(r["after"] != by_time[key(r)]["after"] for r in same),
          sum(any(r[f] != by_time[key(r)][f] for f in r if f not in
                  ("kind", "place", "number", "clock", "after", "lines")) for r in same))
    return same
