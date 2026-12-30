#!/usr/bin/env python3
"""18 of the 129 recordings with an asked coda are not in the click tables of T-2986. Their clicks come from the table blake-codas-clicks.parquet of T-3099. This program makes them once more from the sound that NOAA keeps.

  from_sound.py make FOLDER [JOBS]   reads the 18 recordings of sound.csv from NOAA's public archive, 452 MB, and keeps no sound. Every file must have the SHA-256 and the MD5 of sound.csv. The clicks are
                                     found by the programs of T-3099 as they stand here: hear.py (threshold), adeon/lander.py (detector) and longer.py clicks (columns). Writes FOLDER/from-sound.npz
  from_sound.py compare FOLDER       compares them with FOLDER/blake-codas-clicks.parquet, click by click, and the listeners and silences of T-3198 that follow from both

make needs numpy, scipy, numba and soundfile, compare needs numpy, scipy and duckdb.
"""
import argparse, csv, hashlib, io, multiprocessing, os, pathlib, sys
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(k, "1")
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
COLUMNS = "second whale echo bearing height loud low khz alike x y up".split()    # of the click tables of T-2986


def wanted(): return list(csv.DictReader(open(HERE / "sound.csv")))


def one(r):
    """The clicks of one recording, by the steps of hear.py run and longer.py clicks"""
    sys.path.insert(0, str(HERE.parent / "coda-listeners"))
    import hear, longer, soundfile, tables
    from hear import lander, listen
    b = lander.fetch(r["file"])
    if (str(len(b)), hashlib.md5(b).hexdigest(), hashlib.sha256(b).hexdigest()) != (r["bytes"], r["md5"], r["sha256"]): raise ValueError(f"{r['file']}: not the file of sound.csv")
    with soundfile.SoundFile(io.BytesIO(b)) as f: x, rate = f.read(-1, dtype="float32", always_2d=True).T, f.samplerate    # as in listen.sound
    if rate != longer.RATE or len(x) != 4: raise ValueError(f"{r['file']}: {x.shape} at {rate} Hz")
    d, noise = lander.detect(x, thr=hear.THRESHOLD); d = lander.usable(d).astype("f4"); d = d[d[:, 1] >= longer.SNR]; cal = listen.array(r["recorder"], r["recording"])
    c = tables.every_click(r["recording"], d, cal, tables.alone(listen.whales(d, cal, len(noise)))); return r["recording"], len(noise), {k: np.asarray(c[k]) for k in COLUMNS}


def make(folder, jobs):
    out = {}
    with multiprocessing.Pool(jobs, maxtasksperchild=1) as pool:
        for name, seconds, c in pool.imap(one, wanted(), chunksize=1):
            out |= {f"{k}/{name}": v for k, v in c.items()} | {f"seconds/{name}": np.float32(seconds)}; print(name, len(c["second"]), "clicks", flush=True)
    folder.mkdir(parents=True, exist_ok=True); np.savez_compressed(folder / "from-sound.npz", **out)


def listeners(k, c, rows):
    """The listeners at the true times from these clicks: recording, row, direction, pace and length of the silence. The filters are those of answer.py fetch"""
    import answer
    use = (c["khz"] < answer.KHZ) & ~c["echo"].astype(bool); names = (("t", "second", "f8"), ("b", "bearing", "f8"), ("h", "height", "f8"), ("l", "loud", "f8"), ("w", "whale", "i4"))
    r = answer.Recording(*k, {f"{a}/{k[1]}": c[b][use].astype(kind) for a, b, kind in names}, rows); r.sealed = False    # the true times, open since the score
    return [(k[1], int(i), *map(float, g), float(m), float(s)) for i, _, g, m, s, *_ in r.look(0.0)]


def compare(folder):
    import duckdb
    sys.path.insert(0, str(HERE)); import answer
    new, con, rows = np.load(folder / "from-sound.npz"), duckdb.connect(), answer.read_list(); clicks = same = codas = 0; found = {"NOAA's sound": [], "the table of T-3099": []}
    for k in ((r["recorder"], r["recording"]) for r in wanted()):
        old = con.execute(f"select {', '.join(COLUMNS)}, seconds from '{folder / (answer.LATER + '.parquet')}' where recorder = ? and recording = ?", k).fetchnumpy()
        old, fresh = {c: np.asarray(v) for c, v in old.items()}, {c: new[f"{c}/{k[1]}"] for c in COLUMNS}; n, m = len(old["second"]), len(fresh["second"]); clicks += n; codas += sum(not r["out"] for r in rows[k])
        hit = np.all([old[c] == fresh[c] for c in COLUMNS], 0) if n == m else np.zeros(n, bool); same += hit.sum()
        if not hit.all() or new[f"seconds/{k[1]}"] != old["seconds"][0]: print(*k, f"{n} clicks in the table, {m} from the sound, {hit.sum()} the same")
        for c, v in zip((fresh, old), found.values()): v += listeners(k, c, rows[k])
    print(f"{len(wanted())} recordings with {codas} codas. {clicks:,} clicks in the table of T-3099, {same:,} of them the same from NOAA's sound in all {len(COLUMNS)} columns: {', '.join(COLUMNS)}")
    for text, v in found.items(): print(f"From {text}: {len(v)} listeners, {sum(x[-1] > 0 for x in v)} silent")
    a, b = found.values(); print("Every listener has the same direction, pace and silence" if a == b else "NOT the same listeners")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("step", choices=("make", "compare")); p.add_argument("folder", type=pathlib.Path); p.add_argument("jobs", nargs="?", type=int, default=2); a = p.parse_args()
    make(a.folder, a.jobs) if a.step == "make" else compare(a.folder)


if __name__ == "__main__": main()
