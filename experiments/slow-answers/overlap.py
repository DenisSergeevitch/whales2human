"""Can the recorder hear two slow clickers at once? The slow clicks of one real caller are cut out and added to a
recording with another real caller.

    python3 -I overlap.py OUT.csv [PAIRS]      streams about 60 MB a recording, keeps nothing but the table

Each slow click of the second caller is cut out with the 0.3 s after it and added so that its row begins a chosen
number of seconds after the first one's. "apart" puts it where the two rows of slow clicks do not overlap.
"whole" adds the whole second recording instead, with its other whales and its noise, 25 s after.
Uses only recordings with one calling direction, never one with two."""
import csv
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "adeon"), str(HERE.parent / "slow-listeners")]
import lander
import slow

FS = lander.FS
NEAR = (3, 12, 25, 40, 55)


def found(x, cal, bearing, begin):
    d, _ = lander.detect(x)
    d, u = lander.directions(lander.usable(d), cal, 11.8)
    if len(d) < 5:
        return 0
    b = slow.bouts(d[:, 0].astype(float), lander.azel(u, cal["up"])[0], d[:, 1], d[:, 9])
    return [int(any(abs(slow.turn(v[5] - a)) < 10 and abs(v[0] - t) < 10 for v in b)) for a, t in zip(bearing, begin)]


def cut(y, cal, bearing, begin, end):
    """The sound of one row of slow clicks, silence between them"""
    d, u = lander.directions(lander.usable(lander.detect(y)[0]), cal, 11.8)
    t, az = d[:, 0].astype(float), lander.azel(u, cal["up"])[0]
    m = abs(slow.turn(az - bearing)) < 6
    b, e, s, low, a = slow.events(t[m], d[m, 1], d[m, 9], az[m])
    gap = np.r_[99, b[1:] - e[:-1]]
    ok = (e - b < 0.6) & (gap > 2.5) & (np.r_[gap[1:], 99] > 2.5) & (low > 0.55) & (b > begin - 0.5) & (b < end + 0.5)
    w = np.zeros(y.shape[1], "f4")
    k = np.r_[np.linspace(0, 1, 160), np.ones(4800 - 320), np.linspace(1, 0, 160)].astype("f4")
    for v in b[ok]:
        i = int(v * FS) - 480
        if i >= 0 and i + 4800 <= len(w):
            w[i:i + 4800] = np.maximum(w[i:i + 4800], k)
    return y * w


def name(rec):
    amar = rec.split(".")[0]
    return f"aeon/audio/{slow.FOLDER[amar]}.1-2-3-4.16000/audio/{rec}.{'wav' if amar == 'AMAR511' else 'flac'}"


def pair(job):
    season, a, b = job
    cal = {k: np.array(v) for k, v in json.loads((HERE.parent / "slow-listeners/array.json").read_text())[season].items()}
    try:
        x, y = lander.load(name(a["recording"])), lander.load(name(b["recording"]))
    except Exception as e:                                                     # a file that cannot be read is listed, not replaced
        return [(season, a["recording"], b["recording"], "failed", str(e)[:60], "", "")]
    n = min(x.shape[1], y.shape[1])
    x, y = x[:, :n], y[:, :n]
    L = n / FS
    f = lambda v, k: float(v[k])
    rows = []
    alone = found(x, cal, [f(a, "bearing")], [f(a, "begin")]), found(y, cal, [f(b, "bearing")], [f(b, "begin")])
    rows.append((season, a["recording"], b["recording"], "alone", "", *(z[0] if z else 0 for z in alone)))
    row = cut(y, cal, f(b, "bearing"), f(b, "begin"), f(b, "end"))
    length = f(b, "end") - f(b, "begin")
    far = [t for t in (f(a, "end") + 25, f(a, "begin") - 25 - length) if 10 <= t and t + length <= L - 5]
    for kind, at in [("near", f(a, "begin") + d) for d in NEAR] + [("apart", t) for t in far]:
        if at + length > L - 2:
            continue
        for what, sound in ((kind, row), ("whole", y)):
            if what == "whole" and at != f(a, "begin") + 25:
                continue
            z = found(x + np.roll(sound, int(round((at - f(b, "begin")) * FS)), axis=1), cal, [f(a, "bearing"), f(b, "bearing")], [f(a, "begin"), at]) or [0, 0]
            rows.append((season, a["recording"], b["recording"], what, round(at - f(a, "begin")), *z))
    return rows


def main(out, pairs):
    rng, jobs = np.random.default_rng(2038), []
    for season in ("2022", "2023", "2024"):
        rec = {}
        for r in csv.DictReader(open(HERE.parent / f"slow-listeners/{season}-bouts.csv")):
            rec.setdefault(r["recording"], []).append(r)
        size = {r["recording"]: int(r["seconds"]) for r in csv.DictReader(open(HERE.parent / f"slow-listeners/{season}-recordings.csv"))}
        one = [b[0] for n, b in rec.items() if len(b) == 1 and size[n] > 500 and float(b[0]["begin"]) >= 10]
        one = [one[i] for i in rng.permutation(len(one))]
        k = 0
        while k < pairs // 3 and len(one) > 1:
            a = one.pop()
            j = next((i for i, v in enumerate(one) if abs(slow.turn(float(v["bearing"]) - float(a["bearing"]))) > 20), None)
            if j is not None:
                jobs.append((season, a, one.pop(j)))
                k += 1
    with open(out, "w") as f, Pool(2) as p:
        f.write("season,first,second,kind,seconds_after,first_found,second_found\n")
        for rows in p.imap(pair, jobs):
            for r in rows:
                f.write(",".join(map(str, r)) + "\n")
            f.flush()
    r = [v for v in csv.DictReader(open(out))]
    for kind in ("alone", "near", "apart", "whole"):
        z = [(int(v["first_found"]), int(v["second_found"])) for v in r if v["kind"] == kind]
        print(kind, len(z), "first %.2f second %.2f both %.2f" % (*np.mean(z, 0), np.mean([a * b for a, b in z])))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 30)
