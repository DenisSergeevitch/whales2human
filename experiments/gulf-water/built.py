"""Tracks of all AEON recorders with the frame as built, and the range of every whale inside the Gulf that has one. See plan-near.md

    python3 built.py SITE=WORK [SITE=WORK ...]     clicks of WORK (scan.py). Writes ../aeon/built-inside.csv.gz, ../aeon/built-entrance.csv.gz, ranges.csv
    python3 built.py score                         the published likeness of T-2233 and T-2022 beside that of the new tracks
    python3 built.py north                         the norths of north.py once more, from the new tracks"""
import csv
import gzip
import io
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import late as L
from again import interval
from late import F

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "aeon"


def one(a):
    path, cal = a
    with np.load(path) as z:
        d, sec = z["d"], len(z["noise"])
    if not 60 <= len(d) <= 40000:
        return path.stem, []
    return path.stem, [(w, L.place(d, cal, w, 1), L.place(d, cal, w, -1)) for w in F.tracks(d, cal, max(sec, 300))]


def text(path):
    """gzip without a date in it, so that the same tracks give the same file"""
    return io.TextIOWrapper(gzip.GzipFile(filename="", mode="wb", fileobj=open(path, "wb"), mtime=0), newline="")


def table(names):
    return {k: v for n in names for k, v in F.read(OLD / f"{n}.csv.gz")[0].items()}


if __name__ == "__main__":
    if sys.argv[1] == "north":
        import north
        north.TRACKS = [OLD / "built-entrance.csv.gz"]
        sys.exit(north.score(["2022:231.9:-1", "2023:326.8:-1", "2024:232.8:-1"]))
    if sys.argv[1] == "score":
        inside, out = ["inner-tracks", "course-tracks", "again-tracks", "third-tracks"], ["tracks", "last-tracks", "sides-tracks"]
        for name, old, new in (("inside the Gulf, T-2233", inside, "built-inside"), ("entrance, T-2022", out, "built-entrance")):
            for label, files in (("published", table(old)), ("frame as built", table([new]))):
                files = {k: v for k, v in files.items() if k[1].startswith("aeon1") == name.startswith("entrance")}
                day, x = F.pairs(files)
                for unit in ("", *(sorted({k[0].split(".")[0] for k in files}) if name.startswith("entrance") else ())):
                    use = np.array([True] * len(day)) if not unit else np.isin(day, [k[1] for k in files if k[0].startswith(unit)])
                    n = x[use, 0] * x[use, 1] * x[use, 2]
                    q, weeks = interval(day[use], n, abs(n))
                    print(f"{name}, {label}{', ' + unit if unit else ''}: {n.sum() / abs(n).sum():+.2f} ({q[0]:+.2f} to {q[1]:+.2f}), {use.sum()} pairs on {len(set(day[use]))} days in {weeks} weeks")
        sys.exit()
    files = {k: text(OLD / f"built-{k}.csv.gz") for k in ("inside", "entrance")}
    for f in files.values():
        f.write("recording,station_day,tilt,whale,second,bearing\n")
    with open(HERE / "ranges.csv", "w", newline="") as g:
        g.write("recording,station_day,whale,range_m\n")
        for a in sys.argv[1:]:
            site, work = a.split("=")
            paths, f = sorted(Path(work, "clicks").glob("*.npz")), files["entrance" if site.startswith("aeon1") else "inside"]
            with Pool(4) as p:
                cal, arms, good = L.as_built(np.concatenate(p.map(L.loud, paths, chunksize=32)))
                rows = list(p.imap(one, [(q, cal) for q in paths], chunksize=8))
            up, down = (sum(np.isfinite(w[k]) for _, v in rows for w in v) for k in (1, 2))
            for name, v in rows:
                day = site + name.split(".")[1][:8]
                for i, w in enumerate(v):
                    f.writelines(f"{name},{day},0,{i},{s:.0f},{b:.2f}\n" for s, b in w[0])
                    r = w[1 if up >= down else 2]
                    if np.isfinite(r) and not site.startswith("aeon1"):
                        g.write(f"{name},{day},{i},{r:.0f}\n")
            print(f"{site} {Path(work).name}: arms {', '.join(f'{100 * x:.1f}' for x in arms)} cm, {good:.0%} of loud clicks fit, {sum(len(v) for _, v in rows)} whales, range {max(up, down)}, upside down {min(up, down)}", flush=True)
    for f in files.values():
        f.close()
