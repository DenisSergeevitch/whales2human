"""A sample of the source files with object names and SHA-256, to check our tables against the originals. Run from the root of the repository

    python3 sample.py experiments/turn-to-starter/results/sample.csv

From each half 4 beginnings with a faint train before them and 4 without are drawn at random. Every file is read again from the archive, the minute is cut out and searched
again by gate.py. The last column says whether the published table has the same values. Some 0.5 GB, none is kept"""
import csv, hashlib, io, pathlib, random, sys
import numpy as np, soundfile
sys.path[:0] = [str(pathlib.Path(__file__).parent)]
import gate, lander, train
from train import FS
from gate import rows, unit
from marks import HERE, found, key, known
import inputs

SEED = 3830
FILES = {k.split(".")[1]: sorted(v, key=lambda f: not f[0].endswith(".flac"))[0][0] for k, v in inputs.listing(gate.SOUND).items() if "." in k}
same = lambda a, r: all((str(a[k]) if a[k] is not None else "") == r[k] for k in ("score", "off", "first", "last", "clicks"))


def read(name):
    b = lander.fetch(FILES[name]); x, fs = soundfile.read(io.BytesIO(b), dtype="float32"); assert fs == FS; return x.T, [FILES[name], len(b), hashlib.sha256(b).hexdigest()]


def minute(x, begin):
    i, j = round((begin - 62) * FS), round((begin + 1) * FS); y = np.zeros((4, j - i), "f4"); c = x[:, max(i, 0):j]; y[:, max(0, -i):max(0, -i) + c.shape[1]] = c; return train.band(y)[:, FS:]


if __name__ == "__main__":
    out, g = [], random.Random(SEED)
    for half in ("odd", "even"):
        real = [r for r in rows(HERE / f"results/{half}/beginnings.csv.gz") if r["turned"] == "0"]
        for why, some in (("a train before", [r for r in real if found(r)]), ("none before", [r for r in real if not found(r)])):
            for r in sorted(g.sample(some, 4), key=key):
                k = known[key(r)]; x, f = read(r["recording"]); a = gate.answer(minute(x, float(r["begin"])), train.axes(unit(float(k["bearing"]), float(k["height"])), r["recording"]), float(k["pace"]))
                out.append([half, why, r["recording"], r["begin"], k["bearing"], k["height"], *f, *a.values(), "yes" if same(a, r) else "no"]); print(out[-1][:4], out[-1][-1], flush=True)
    with open(sys.argv[1], "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow("weeks why recording begin bearing height object bytes sha256 score degrees_off train_first_s train_last_s train_clicks same_in_our_table".split()); w.writerows(out)
    print(len(out), "files, the same as in our table:", sum(r[-1] == "yes" for r in out))
