"""Clicks and their directions from the four hydrophones of a box array. Sound is streamed and never stored.

    python3 hear.py index PLACE FROM TO WORK          sets of four files that start at the same millisecond, e.g. BACNH 2021-04-01 2021-12-01 work/bac21
    python3 hear.py detect WORK SEEK.csv JOBS [MOST]  every set within 1.5 h of a file of seek.py that has a whale. MOST: at most so many stretches of ten minutes a day, in pieces of 40 minutes, evenly spread
    python3 hear.py plan WORK SEEK.csv [MOST]         how many sets that are. Reads no sound

WORK/clicks holds one table per set, rows as in ../adeon/lander.py (detect). Resumes where it stopped."""
import csv
import io
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import archive as A
import box
import seek

L = box.L
PIECE = 4                                                                    # stretches of ten minutes read in a row, see spread.py
THR = 6.0                                                                    # clicks 7.8 dB over the noise. The shape of the array keeps chance out
STAMP = re.compile(r"_(\d{8}T\d{6}\.\d{3})Z\.flac$")


def when(s):
    return datetime.strptime(s, "%Y%m%dT%H%M%S.%f").replace(tzinfo=timezone.utc)


def index(place, start, end):
    """{stamp: [four names]}, and how many sets were left out because their four files do not start together"""
    got = []
    for h in "1234":
        f, day = {}, np.datetime64(start)
        while day < np.datetime64(end):
            to = min(day + np.timedelta64(10, "D"), np.datetime64(end))
            try:
                f.update({STAMP.search(x["filename"])[1]: x["filename"] for x in A.files(f"{place}.H{h}", f"{day}T00:00:00.000Z", f"{to}T00:00:00.000Z", ext="flac") if STAMP.search(x["filename"])})
            except RuntimeError as e:
                print(place, h, day, str(e)[-120:], flush=True)
            day = to
        got.append(f)
    same = sorted(set.intersection(*map(set, got)))
    minutes = [{k[:13] for k in f} for f in got]
    return {k: [f[k] for f in got] for k in same}, len(set.intersection(*minutes) - {k[:13] for k in same}), [len(f) for f in got]


def read(name):
    """one file at 64 kHz, full scale 1"""
    import soundfile as sf
    from scipy.signal import resample_poly
    x, fs = sf.read(io.BytesIO(A.get("archivefile/download", filename=name)), dtype="float32")
    while fs > 64000:                                                        # in steps of four, much faster than at once
        x, fs = resample_poly(x, 1, 4).astype("f4"), fs // 4
    if fs != 64000:
        raise ValueError(f"unexpected rate {fs}")
    return x


def slow(x):
    from scipy.signal import resample_poly
    return resample_poly(x, 1, 4).astype("f4")


def load(names, second=None):
    """float32 array (4, n) at 16 kHz. second: H2 at 64 kHz, if it was read before"""
    with ThreadPoolExecutor(4) as ex:
        x = list(ex.map(lambda k: slow(second if k == 1 and second is not None else read(names[k])), range(4)))
    n = [len(q) for q in x]
    if max(n) - min(n) > 8000:                                               # half a second
        raise ValueError(f"lengths differ {n}")
    return np.stack([q[:min(n)] for q in x])


def detect(a):
    """First H2 alone. Only if it has a row of at least 10 clicks, longer than any row found by chance, the other three are read."""
    names, target, how = a
    if target.exists():
        return 0
    try:
        second = read(names[1])
        s = seek.look(second, 64000)
        d, nf, heard = np.zeros((0, 10)), np.zeros(0), s[5] >= 10 and s[5] > s[6]
        if heard:
            d, nf = L.detect(load(names, second), **how)
            d = L.usable(d)
        tmp = target.with_suffix(".tmp.npz")
        np.savez(tmp, d=d.astype("f4"), noise=(10 * np.log10(nf + 1e-20)).astype("f4"), screen=np.array(s[2:8], int), heard=heard)
        tmp.rename(target)
        return 1 + heard
    except Exception as e:                                                   # recorded and counted
        with open(target.parent.parent / "errors.txt", "a") as f:
            f.write(f"{names[0]} {e!r}\n")
        return -1


def has_whale(r):
    return r["longest"] != "" and int(r["longest"]) >= 12 and int(r["longest"]) >= 2 * int(r["longest_by_chance"])


def choose(sets, heard, most=None):
    """stamps of the sets within 90 minutes of a file with a whale. With a limit only full stretches of ten minutes, at most so many a day, PIECE in a row, the pieces evenly spread over those there are"""
    near, out = timedelta(minutes=90), {}
    for k in sets:
        t = when(k)
        if any(abs(t - h) <= near for h in heard):
            out.setdefault(int(t.timestamp() // 600), []).append(k)
    if most:
        days = {}
        for b in sorted(b for b, v in out.items() if len(v) == 2):
            days.setdefault(b // 144, []).append(b)
        keep = {b for v in days.values() for a in (np.linspace(0, len(v) - PIECE, most // PIECE).round().astype(int) if len(v) > most else range(0, len(v), PIECE)) for b in v[a:a + PIECE]}
        out = {b: v for b, v in out.items() if b in keep}
    return [k for b in sorted(out) for k in out[b]]


def main():
    if sys.argv[1] == "index":
        place, start, end, work = sys.argv[2:6]
        Path(work, "clicks").mkdir(parents=True)
        sets, apart, n = index(place, start, end)
        Path(work, "sets.json").write_text(json.dumps(dict(place=place, start=start, end=end, sets=sets, not_together=apart, files=n)))
        print(place, start, end, len(sets), "sets of four that start together,", apart, "that do not, files", n)
        return
    only = sys.argv[1] == "plan"
    work, table, *rest = Path(sys.argv[2]), sys.argv[3], *map(int, sys.argv[4:])
    jobs, most = 0 if only else rest.pop(0), rest[0] if rest else None
    q = json.loads((work / "sets.json").read_text())
    looked = list(csv.DictReader(open(table)))
    heard = [when(STAMP.search(r["file"])[1]) for r in looked if has_whale(r)]
    days = {STAMP.search(r["file"])[1][:8] for r in looked}                    # only dates that were looked through
    q["sets"] = {k: v for k, v in q["sets"].items() if k[:8] in days}
    how = dict(box.use(A.PLACES[q["place"]]), thr=THR)
    todo = [(q["sets"][k], work / "clicks" / (k + ".npz"), how) for k in choose(q["sets"], heard, most)]
    print(q["place"], len(heard), "files with a whale,", len(todo), "sets on", len({t[1].name[:8] for t in todo}), "dates", flush=True)
    if only:
        return
    with Pool(jobs) as pool:
        r = []
        for i, v in enumerate(pool.imap_unordered(detect, todo)):
            r.append(v)
            if i % 100 == 99:
                print(i + 1, datetime.now(timezone.utc).strftime("%H:%M"), flush=True)
    print("done,", r.count(-1), "errors,", r.count(2), "with a whale-like row,", r.count(1), "without", flush=True)


if __name__ == "__main__":
    main()
