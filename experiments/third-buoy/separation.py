"""Which matched flanks already rule out a common direct arrival under the path model?"""
import csv
from itertools import groupby
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import audio
import paths
import ranges
import score


def original(cache, folder):
    # Optional source replay. Byte offsets are for the first requested float64
    # in each contiguous x, y or z vector, from native HDF5 H5Dget_offset.
    assert not cache.is_relative_to(HERE.parents[1])
    cache.mkdir(parents=True, exist_ok=True)
    catalog = audio.catalog(cache)
    files = {(r["date"], r["device"]): r for r in audio.manifest(folder)}
    rows = audio.rows(folder / "tracks.csv")
    tracks = {}
    for date, group in groupby(rows, lambda r: r["date"]):
        path = cache / (date+"-tracks.npy")
        stored = path.exists()
        grids = np.load(path, allow_pickle=False) if stored else np.empty((4, 3, 240), "<f8")
        assert grids.shape == (4, 3, 240) and grids.dtype == "<f8"
        for row, device, block in zip(group, "ABCD", grids, strict=True):
            assert device == row["device"]
            record = files[date, device]
            name = "Recordings/" + record["file"]
            assert catalog[name] == record["source"]
            if not stored:
                starts = [int(row[k]) for k in "xyz"]
                lo, hi = min(starts), max(starts) + 8*240
                assert 0 <= lo < hi and hi-lo < 1_500_000
                raw = ranges.request(ranges.ROOT+name, lo, hi-lo)
                for a, begin in zip(block, starts):
                    a[:] = np.frombuffer(raw, "<f8", 240, begin-lo)
            audio.check(block, row["sha256"], (date, device))
            tracks[date, device] = np.column_stack((np.arange(240), block.T))
        if not stored:
            np.save(path, grids, allow_pickle=False)
    if folder != HERE:
        count = 0
        for name in ("buoys", "zero-buoys"):
            path = HERE.parent / f"s09-3of4-pace-{name}.tsv"
            with path.open(encoding="utf8") as f:
                for r in csv.DictReader(f, delimiter="\t"):
                    day = r["date"]
                    row = files.get((day, "A"))
                    if not row or r["file"] != row["file"]:
                        continue
                    i = int(r["t0_abs"]) - int(row["start"])
                    if 0 <= i < 240:
                        for dev in "ABCD":
                            fixed = [float(r[dev+"_"+axis]) for axis in "xyz"]
                            assert np.array_equal(tracks[day, dev][i, 1:], fixed)
                        count += 1
        print("Earlier track rows checked", count)
    return tracks


def report(folder, tracks):
    gaps = [g for g in score.load(folder, "gaps") if int(g["keep"])]
    matches = {score.key(r): r for r in score.load(folder, "matches")}
    visible = score.load(folder, "visible")
    for label, rows in [("gap", gaps), ("visible", visible)]:
        errors, retained = [], []
        for g in rows:
            if label == "gap":
                m, probe = matches[score.key(g)], g
            else:
                m = g
                probe = dict(g, q=1, offset=int(g["observed"])-int(g["at_q"]))
            e = paths.excess(tracks, probe, m)
            errors.append(e)
            if e.get("triple", e["pair"]) > 20:
                print("flag", label, g["date"], g["witness"], g["target"], g["a"], g["b"])
                continue
            if label == "gap":
                retained.append(g)
            elif m["state"] == "single":
                joint = {k: int(max(abs(int(g["at_"+k])-int(g[j]))
                                    for j in ("observed", "r")) <= 64) for k in score.BASE}
                retained.append(joint)
        for k in ("pair", "triple", "peak", "three_peaks"):
            v = np.array([e[k] for e in errors if k in e])
            print(label, k, len(v), "above 0,20 m", (v > 0).sum(), (v > 20).sum())
        score.show(label+" with admissible flanks", retained)


def example(root, tracks):
    def point(device, sample):
        i, r = divmod(sample, 16000)
        tr = tracks["2023-12-19", device]
        return ((16000-r)*tr[i, 1:] + r*tr[i+1, 1:])/16000

    for row in score.load(root, "visible"):
        if row["date"] == "2023-12-19" and row["m"] == "2313589" and row["target"] == "A":
            a, b = int(row["observed"]), int(row["wM"])
            dist = np.linalg.norm(point("A", a)-point("B", b))
            print("A B m lag_ms limit_ms", a, b, round(dist, 4), (b-a)/16, round(dist/1.468, 4))


if __name__ == "__main__":
    folder = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else HERE
    if folder == HERE:
        data = paths.positions()
        if len(sys.argv) > 1:
            full = original(Path(sys.argv[1]).resolve(), folder)
            for key, x in full.items():
                assert abs(x-data[key]).max() <= .000050001
            data.update(full)
        example(folder, data)
    else:
        data = original(Path(sys.argv[1]).resolve(), folder)
    report(folder, data)
