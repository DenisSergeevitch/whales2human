"""Is the sea louder by day or in the evening, in the band of the clicks? No click is looked for. See plan.md.

  python3 -I background.py choose TABLES     draws the recordings, once, into background-list.txt
  python3 -I background.py fetch SOUND       first 400,000 bytes of each from the archive, about 0.8 GB
  python3 -I background.py measure SOUND     levels into background.csv, and the margins
"""
import concurrent.futures
import csv
import io
import pathlib
import sys
import time
import urllib.request

import numpy as np
import soundfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import day_pace as p

import air_gun_beat as beat
import air_gun_pause as guns
import daylight

PAIRS, SEED = 1000, 20261227
SECONDS, BYTES = 16, 400_000  # so many bytes hold 16 s even if nothing could be compressed, so loud recordings are not lost
PER_DB, LEAST, MOST = 0.011, 0.003, 2.0  # logarithm of the interval for each dB, the smallest margin, and dB beyond which the first is not tested
COUNTS = {13: (878, 343), 14: (216, 85), 15: (478, 302), 16: (1365, 711), 17: (2300, 1521), 19: (1144, 931)}  # recordings that are scored, by day and in the evening
STATION = {"386": 13, "507": 13, "376": 14, "504": 14, "377": 15, "506": 15, "384": 16, "510": 16, "383": 17, "505": 17, "385": 19, "509": 19}
LIST, LEVELS = p.HERE / "background-list.txt", p.HERE / "background.csv"
ARCHIVE = "https://storage.googleapis.com/noaa-passive-bioacoustic/"


def choose(folder):
    """As many by day as in the evening of the same day of a deployment, whale or not, none with shots in it or in the hour before."""
    import gzip
    import json

    names = {}
    for path in sorted(pathlib.Path(folder).glob("*/*part-*.jsonl.gz")):
        for line in gzip.open(path, "rt"):
            name = json.loads(line)["file"]
            names[p.when(name)] = name
    d = p.load(folder, False)
    file = np.array([names[u, t] for u, t in zip(d["device"], d["t"])])
    rng, sides = np.random.default_rng(SEED), [d["calm"] & m for m in p.sides(d)]
    deals = []
    for day in np.unique(d["day"]):
        a, b = (rng.permutation(np.flatnonzero(m & (d["day"] == day))) for m in sides)
        deals += [(i, rng.random(), file[x], file[y]) for i, (x, y) in enumerate(zip(a, b))]
    days = sum(i == 0 for i, *_ in deals)
    deals = sorted(deals)[:PAIRS]  # one pair from every day, then a second one from days drawn at random, and so on
    LIST.write_text("".join(f"{x}\n{y}\n" for *_, x, y in deals))
    print(f"{days} days of a deployment have both, {len(deals)} pairs drawn, up to {max(i for i, *_ in deals) + 1} from a day")


def fetch(folder):
    folder = pathlib.Path(folder)
    folder.mkdir(exist_ok=True)

    def one(name):
        to = folder / name.split("/")[-1]
        for wait in (0, 5, 20):
            if to.exists():
                return
            time.sleep(wait)
            try:
                q = urllib.request.Request(ARCHIVE + name, headers={"Range": f"bytes=0-{BYTES - 1}"})
                part = urllib.request.urlopen(q, timeout=60).read()
                to.with_suffix(".part").write_bytes(part)
                to.with_suffix(".part").rename(to)
            except OSError as e:
                print(name, e)

    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        list(pool.map(one, LIST.read_text().split()))
    print(len(list(folder.glob("*.flac"))), "of", len(LIST.read_text().split()), "are there")


def level(path):
    """Middle over 16 s of the background over which T-2565 measures its clicks: 2 to 3.8 kHz, median of blocks of 2 s. In dB, for one device."""
    x = soundfile.SoundFile(io.BytesIO(path.read_bytes())).read(SECONDS * 8000, dtype="float32")
    if len(x) < SECONDS * 8000:
        return np.nan
    return float(np.median(20 * np.log10(beat.height(*guns.levels(x, 8000)[1])[1])))


def measure(folder):
    names = LIST.read_text().split()
    with concurrent.futures.ProcessPoolExecutor(2) as pool:
        v = list(pool.map(level, [pathlib.Path(folder) / n.split("/")[-1] for n in names], chunksize=20))
    LEVELS.write_text("file,level\n" + "".join(f"{n.split('/')[-1]},{x:.2f}\n" for n, x in zip(names, v)))
    margins()


def margins():
    rows = list(csv.DictReader(open(LEVELS)))
    v = np.array([float(r["level"]) for r in rows]).reshape(-1, 2)
    file = np.array([r["file"] for r in rows]).reshape(-1, 2)
    ok = np.isfinite(v).all(1)
    print(f"{ok.sum()} pairs, {(~ok).sum()} lost")
    v, file = v[ok].ravel(), file[ok].ravel()
    device, t = zip(*map(p.when, file))
    t, device = np.array(t), np.array(device)
    d = dict(unit=device, t=t, solar=(t + np.array([p.EAST[u] for u in device]) / 15) % 24, day=device)
    assert all(m.sum() == len(v) // 2 for m in p.sides(d))
    say = lambda lab, r: print(f"{lab:14s} by day less in the evening {r[0]:+.2f} dB ({r[1][0]:+.2f} to {r[1][1]:+.2f}), {r[2]} pairs, {r[4]} weeks")
    r = daylight.contrast(d, v)
    say("all", r)
    for a, b in (("386", "507"), ("376", "504"), ("377", "506"), ("384", "510"), ("383", "505"), ("385", "509")):
        say(f"AMAR{a}, {b}", daylight.contrast(d, v, (device == a) | (device == b)))
    print(f"spread of a pair {np.std(v[::2] - v[1::2]):.1f} dB")
    day, evening = r[1][1], -r[1][0]
    print(f"margin for a yes {max(LEAST, PER_DB * day):.4f}, for a no and the opposite {max(LEAST, PER_DB * evening):.4f}")
    a, b = weighed(v[::2] - v[1::2], device[::2], t[::2])
    print(f"the stricter of both: for a yes {max(LEAST, PER_DB * max(day, b)):.4f}, for a no and the opposite {max(LEAST, PER_DB * max(evening, -a)):.4f}")
    day, evening = max(day, b), max(evening, -a)
    if max(day, evening) > MOST:
        print("MORE THAN 2 dB: the rule of 1.1% for each dB is not tested there. Stop.")


def weighed(diff, device, t):
    """Stations weighed as in the score, weeks drawn within each station. Added after the first result, before any pace was scored."""
    station, rng = np.array([STATION[u] for u in device]), np.random.default_rng(0)
    total = np.sum(list(COUNTS.values()), 0)
    share = {s: np.mean(np.array(c) / total) for s, c in COUNTS.items()}
    drawn, own = {}, {}
    for s in COUNTS:
        k = station == s
        _, g = np.unique([f"{u} {int(x // 168)}" for u, x in zip(device[k], t[k])], return_inverse=True)
        total_, n = np.bincount(g, diff[k]), np.bincount(g)
        r = rng.integers(len(n), size=(4000, len(n)))
        drawn[s], own[s] = total_[r].sum(1) / n[r].sum(1), diff[k].mean()
    for out in (None, *COUNTS):
        use = {s: w for s, w in share.items() if s != out}
        v = sum(w * own[s] for s, w in use.items()) / sum(use.values())
        lo, hi = np.percentile(sum(w * drawn[s] for s, w in use.items()) / sum(use.values()), [2.5, 97.5])
        if out is None:
            ends = lo, hi
            print("weight in the score: " + ", ".join(f"station {s} {w:.0%}" for s, w in share.items()))
        print(f"weighed so{'' if out is None else f', without station {out}'}: {v:+.2f} dB ({lo:+.2f} to {hi:+.2f}), margins {max(LEAST, PER_DB * hi):.4f} and {max(LEAST, -PER_DB * lo):.4f}")
    return ends


if __name__ == "__main__":
    step, *rest = sys.argv[1:]
    {"choose": choose, "fetch": fetch, "measure": measure}[step](*rest)
