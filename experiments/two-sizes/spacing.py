"""Pulse spacing of the whales of ../two-ends/ends.csv.gz, read from the sound. Compares no whale with another.

    python3 spacing.py OUT_FOLDER JOBS NAME=tracks.pkl [...]     streams each recording once, keeps one small table per recording
    python3 spacing.py table OUT_FOLDER                          ranged.csv

The clicks are those of the track, up to 600, evenly picked. Spacing, height and "clear" by ../adeon/length.py, unchanged. Recorders sampled at 8 kHz are too low for it."""
import csv
import pickle
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "adeon"), str(HERE.parent / "two-ends")]


PLACES = {n: f"{n[:3]}/adeon_{n[:3]}_amar{n[3:]}.1-2-3-4.16" for n in ("ble384", "ble705", "sav509", "sav679", "wil504", "wil532")}


def one(a):
    import length
    import lander
    out, name, whales = a
    if out.exists():
        return
    for go in range(4):
        try:
            x = lander.load(name)
            break
        except Exception as e:                                               # a lost connection, tried again
            if go == 3:
                return f"{name} {e!r}"
    x = length.sosfiltfilt(length.SOS, x, axis=1).astype("f4")
    text = ""
    for n, t in whales:
        c = length.cepstra(x, t) if len(t) >= 60 else np.zeros((0,))
        if len(c) >= 60:
            s, h, ok = length.spacing(np.stack([c[0::2].mean(0), c[1::2].mean(0)]))
            q = len(c) // 2                                                  # the first and the second half in time: does a whale that moves keep its spacing?
            e, l = (length.spacing(np.stack([k[0::2].mean(0), k[1::2].mean(0)])) if len(k) >= 60 else (np.nan, 0, False) for k in (c[:q], c[q:]))
            text += f"{n},{len(c)},{s:.3f},{h:.1f},{int(ok)},{e[0]:.3f},{int(e[2])},{l[0]:.3f},{int(l[2])}\n"
        else:
            text += f"{n},{len(c)},,,0,,0,,0\n"
    out.write_text(text)


def main(out, jobs, *sources):
    from ends import hunting
    from scan import index
    out, todo, n = Path(out), [], 0
    out.mkdir(exist_ok=True)
    for s in sources:
        name, path = s.split("=")
        files = pickle.load(open(path, "rb"))["files"]
        full = {Path(x[0]).name: x[0] for x in index(PLACES[name])} if name in PLACES else {}
        for k in sorted(files):
            w = [q for q in files[k][0] if hunting(q) is not None]
            if w and name in PLACES:
                todo.append((out / (Path(k).stem + ".csv"), full[Path(k).name], [(n + i, np.sort(q["t"])) for i, q in enumerate(w)]))
            n += len(w)
    print(len(todo), "recordings,", sum(len(t[2]) for t in todo), "whales, of", n, flush=True)
    with Pool(int(jobs)) as pool:
        for i, r in enumerate(pool.imap_unordered(one, todo)):
            if r or i % 50 == 49:
                print(i + 1, r or "", flush=True)
    print("done", flush=True)


def table(folder):
    from again import ROWS
    got = {}
    for p in Path(folder).glob("*.csv"):
        for x in p.read_text().splitlines():
            q = x.split(",")
            got[int(q[0])] = q[1:]
    more = list(csv.DictReader(__import__("io").TextIOWrapper(__import__("gzip").open(HERE.parent / "two-ends/more.csv.gz"))))
    with open(HERE / "ranged.csv", "w", newline="") as h:
        o = csv.writer(h, lineterminator="\n")
        o.writerow("row,deployment,recorder,file,date,start,end,bearing,range,depth,pace,sideways,clicks,spacing,height,clear,early,early_clear,late,late_clear".split(","))
        for n in sorted(got):
            r, m = ROWS[n], more[n]
            rec = "AMAR" + r["deployment"][-3:]
            o.writerow([n, r["deployment"], rec, r["file"], r["file"][:8], r["first"], r["last"], r["bearing"], r["range"], r["depth"], f"{np.exp(float(m['pace'])):.4f}" if m["pace"] else "", m["sideways"], *got[n]])
    print(len(got), "whales,", sum(v[3] == "1" for v in got.values()), "with a clear spacing")


if __name__ == "__main__":
    table(sys.argv[2]) if sys.argv[1] == "table" else main(*sys.argv[1:])
