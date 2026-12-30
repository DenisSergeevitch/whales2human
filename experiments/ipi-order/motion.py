"""Read the eleven frozen S06 recordings and count usable onset samples."""
from bisect import bisect_right
from collections import Counter
import csv
from hashlib import file_digest
import math
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
S06 = runpy.run_path(str(HERE.parents[1] / "tools/s06.py"))
TAGS = set("sw14_106a sw14_114b sw14_119a sw14_119b sw15_061b sw15_078a "
           "sw15_085a sw15_090a sw15_090b sw15_091a sw15_091b".split())


def sensors(folder):
    manifest = HERE.parent / "ship-noise-classifier/s06.sha256"
    pins = {name: pin for pin, name in (line.split() for line in manifest.read_text().splitlines())}
    with (HERE.parent / "behaviour-labels/deployments.csv").open(newline="") as src:
        bounds = {r["tag"]: (float(r["on_whale_s"]), float(r["off_whale_s"]))
                  for r in csv.DictReader(src) if r["tag"] in TAGS}
    files = {}
    for tag in sorted(TAGS):
        # The S06 reader identifies the deployment by this name, even for a symlink.
        path = Path(folder) / (tag + "prh10.mat")
        with path.open("rb") as src:
            if file_digest(src, "sha256").hexdigest() != pins[path.name]:
                raise ValueError(f"Unexpected S06 version for {tag}")
        lo, hi = bounds[tag]
        files[tag] = (path, lo, min(hi, 6431) if tag == "sw15_091a" else hi)
    return files


def extract(panel, folder):
    files = sensors(folder)
    readings, counts = {}, {}
    for (day, tag), (rows, _) in sorted(panel.items()):
        name = f"sw{day[2:4]}_{tag[2:]}"
        count = counts[day, tag] = Counter(rows=len(rows))
        if name not in files:
            count["unavailable"] = len(rows)
            continue
        path, lo, hi = files[name]
        data = S06["loadmat"](path, repair=("faults", "end", "compass", "posture"),
                              blame="acc", variable_names=["p", "pitch", "fs"], squeeze_me=True)
        if data["fs"] != 10 or S06["tag_of"](path) != name:
            raise ValueError(f"Unexpected sensor clock or tag for {tag}")
        jumps = S06["jumps"](name)
        for row in rows:
            if not lo <= row.time <= hi:
                count["outside_wear"] += 1
                continue
            idx = round(10 * row.time)
            if not 0 <= idx < min(len(data["p"]), len(data["pitch"])):
                count["outside_array"] += 1
                continue
            depth = float(data["p"][idx])
            pitch = math.degrees(data["pitch"][idx])
            if not (math.isfinite(depth) and math.isfinite(pitch)):
                count["nonfinite"] += 1
                continue
            readings[row.line] = (depth, pitch, bisect_right(jumps, idx/10))
            count["valid"] += 1
    return readings, counts


def samples(panel, folder):
    """Map original S19A line to depth (m), pitch (degrees), and local segment."""
    return extract(panel, folder)[0]


def main(s19a, s01, folder):
    panel = runpy.run_path(str(HERE / "roster.py"))["build"](s19a, s01)
    readings, counts = extract(panel, folder)
    cols = "rows unavailable outside_wear outside_array nonfinite valid".split()
    print("date tag", *cols)
    total = Counter()
    for (day, tag), count in counts.items():
        assert count["rows"] == sum(count[c] for c in cols[1:])
        print(day, tag, *(count[c] for c in cols))
        total.update(count)
    assert total["valid"] == len(readings)
    print("total", *(total[c] for c in cols))


if __name__ == "__main__":
    main(*sys.argv[1:])
