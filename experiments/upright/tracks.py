"""The published tracks of our depth tests once more, from the same clicks, with another shape of the array and another vertical. See plan.md.

    python3 tracks.py make NAME CLICKS_DIR PUBLISHED.pkl OUT.pkl [--mast] [--first] [--part K] [--jobs N]
         --mast: no lean, up is the arm that carries hydrophone 1. --first: the first leans of #2986, which their author has withdrawn
         --part: only the time before the recorder first moved (0), after that (1) and so on. Each part has its own vertical
    python3 tracks.py parts NAME                                                          how many
    python3 tracks.py join OUT.pkl PART.pkl PART.pkl ...
    python3 tracks.py compare PUBLISHED_DIR                                               our verticals beside those of #2986, no depth is read

recorders.csv and moved.csv are copied from experiments/whale-minutes of #2986 (@lemonleks), commit 7fe4e334f7cbd9ba0b9ab72b1d16c2e30dcb3e82, recorders-first.csv from 244d303a8b9e1aa2b84c6a6132592f4ff09012c4.
CLICKS_DIR holds what `scan.py detect` of ../adeon wrote, PUBLISHED.pkl what `scan.py track` made of it."""
import argparse
import csv
import pickle
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "adeon"))
import lander                                            # noqa: E402
import scan                                              # noqa: E402

R = {r["name"]: r for r in csv.DictReader(open(HERE / "recorders.csv"))}
FIRST = {r["name"]: r for r in csv.DictReader(open(HERE / "recorders-first.csv"))}
MOVED = list(csv.DictReader(open(HERE / "moved.csv")))


def parts(name):
    """first day of each stand of the recorder, lean, toward"""
    return [("0", R[name]["lean"], R[name]["toward"])] + [(m["from"], m["lean"], m["toward"]) for m in MOVED if m["name"] == name]


def makers(name, mast=False, part=0, first=False):
    """matrix from the slowness of lander.detect to a direction, and the vertical, for three arms at right angles that meet in one hydrophone"""
    r = FIRST[name] if first else R[name] | dict(zip(("lean", "toward"), parts(name)[part][1:]))
    corner = int(r["corner"]) - 1
    ends = [h for h in (1, 2, 3) if h != corner] + [0]
    arms = np.array([float(r[k]) / 100 for k in ("x_cm", "y_cm", "up_cm")])
    lean, toward = np.radians([0 if mast else float(r["lean"]), float(r["toward"])])
    return (np.stack([lander.VERT[h] - lander.VERT[corner] for h in ends]) / arms[:, None],
            np.array([np.sin(lean) * np.cos(toward), np.sin(lean) * np.sin(toward), np.cos(lean)]))


def make(a):
    old = pickle.loads(Path(a.published).read_bytes())
    T, up = makers(a.name, a.mast, a.part or 0, a.first)
    cal = old["cal"] | dict(T=T, up=up)
    paths = sorted(Path(a.clicks).glob("*.npz"))
    if a.part is not None:
        since = [p[0] for p in parts(a.name)] + ["9"]
        paths = [q for q in paths if since[a.part] <= q.stem.split(".")[1][:8] < since[a.part + 1]]
    with Pool(a.jobs) as pool:
        r = dict(pool.imap_unordered(scan.track, [(q, cal, old["depth"]) for q in paths], chunksize=4))
    files = {k + ".flac": v for k, v in sorted(r.items()) if v}
    Path(a.out).write_bytes(pickle.dumps(dict(depth=old["depth"], station=old["station"], cal=cal, files=files)))
    print(a.name, len(paths), "recordings,", len(files), "with whales,", sum(len(v[0]) for v in files.values()), "tracks, published", sum(len(v[0]) for v in old["files"].values()))


def join(out, *some):
    x = [pickle.loads(Path(p).read_bytes()) for p in some]
    Path(out).write_bytes(pickle.dumps(x[0] | dict(files=dict(sorted((k, v) for q in x for k, v in q["files"].items())))))


def compare(folder):
    q = np.random.default_rng(0).normal(size=(20000, 3))
    q /= np.linalg.norm(q, axis=1)[:, None]
    print("recorder    vertical of #2986: from the mast | ours: from it, from the mast | the same click, height by ours less by theirs: middle, half within")
    for n, part in ((n, k) for n in R for k in range(len(parts(n)))):
        cal = pickle.loads((Path(folder) / f"{n}.pkl").read_bytes())["cal"]
        T, up = makers(n, part=part)
        u = T @ np.linalg.solve(cal["T"], cal["up"])
        u /= np.linalg.norm(u)
        h = q[(q @ up > 0) & (q @ up < 0.75)]
        o = np.linalg.solve(T, h.T).T @ cal["T"].T
        o /= np.linalg.norm(o, axis=1)[:, None]
        d = np.degrees(np.arcsin(np.clip(o @ cal["up"], -1, 1)) - np.arcsin(np.clip(h @ up, -1, 1)))
        angle = lambda a, b: np.degrees(np.arccos(np.clip(a @ b, -1, 1)))
        print(f"{n} {part}  {angle(up, [0, 0, 1]):5.1f} | {angle(u, up):5.1f} {angle(u, np.array([0, 0, 1])):5.1f} | {np.median(d):+5.1f} {np.median(abs(d)):5.1f}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    s = p.add_subparsers(dest="what", required=True)
    m = s.add_parser("make")
    for k in ("name", "clicks", "published", "out"):
        m.add_argument(k)
    m.add_argument("--mast", action="store_true")
    m.add_argument("--first", action="store_true")
    m.add_argument("--part", type=int)
    m.add_argument("--jobs", type=int, default=4)
    s.add_parser("compare").add_argument("folder")
    s.add_parser("parts").add_argument("name")
    j = s.add_parser("join")
    j.add_argument("out")
    j.add_argument("some", nargs="+")
    a = p.parse_args()
    make(a) if a.what == "make" else compare(a.folder) if a.what == "compare" else print(len(parts(a.name))) if a.what == "parts" else join(a.out, *a.some)
