"""Replication on the 36 #1152 BLE files. No retrieval-based selection."""
from collections import Counter
import csv
from dataclasses import replace
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import id_adeonline_extract as extractor

source = Path(__file__).resolve().parent/"adeon-onsets"
al = extractor.al


def manifest():
    original = {s.amar: s for s in al.HOLDOUT_MANIFEST if s.site == "BLE"}
    used = {s.date_utc for s in al.HOLDOUT_MANIFEST + al.DEV_MANIFEST}
    chosen = []
    with (source/"files.csv").open() as f:
        for r in csv.DictReader(f):
            if r["site"] != "BLE":
                continue
            filename = Path(r["path"]).name
            template = original[filename.split(".")[0].lower()]
            assert r["date"] not in used
            assert filename.split(".")[1][:8] == r["date"].replace("-", "")
            chosen.append(replace(template, filename=filename, date_utc=r["date"]))
    assert len({s.filename for s in chosen}) == 36
    assert set(Counter(s.date_utc for s in chosen).values()) == {3}
    return chosen


if __name__ == "__main__":
    root, out = map(Path, sys.argv[1:3])
    out.mkdir(exist_ok=True, parents=True)
    hashes = al.load_sha256_map(source/"audio.sha256")
    for recorder in ("amar384", "amar705"):
        if len(sys.argv) == 3 or recorder in sys.argv[3:]:
            group = [s for s in manifest() if s.amar == recorder]
            extractor.extract(root, out, group, hashes, by_file=True)
