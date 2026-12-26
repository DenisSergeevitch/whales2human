"""Which sound files stand behind the scored times. Added after the score, on 24 December 2026, for @DenisSergeevitch's recount.

    python3 -I files.py WORK > files.txt

WORK holds files.json, the list that `quake.py index WORK` saves (SHA-256 in inputs.md). For each of the 18 earthquakes and
71 made-up times of after.csv it writes to files.csv every FLAC file with sound in one of the windows that were read, its
size and the MD5 the archive lists. Only the heads of the files are read (about 24 kB each), no sound.

before_s, after_s   seconds in the 300 s before and after moment 0, in whole blocks of a recorded stretch
level_s             seconds in the window in which the rumble was looked for (rule 4)
look                1 if the first look (rule 3) fell into this file
"""
import base64
import bisect
import csv
import datetime as dt
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import quake as Q  # noqa: E402
import reader as R  # noqa: E402

sec, P = Q.sec, Q.P


def last(h):
    """the last sample that reader.stretch can reach: it cuts the sound at a point of the seek table"""
    if "last" not in h:
        h["last"] = max(v[0] for v in R.points(h, max(0, h["points"] - 400), h["points"] - 1) if v[0] < 1 << 62)
    return h["last"]


def sound(rec, t0, t1, whole=1):
    """seconds of sound by file, by the same rule as reader.stretch: blocks of a second or more; whole=10 counts pieces of 10 s"""
    out = {}
    for k in range(max(0, bisect.bisect_right([f[0] for f in rec.files], t0) - 1), len(rec.files)):
        if rec.files[k][0] > t1:
            break
        h = rec.usable(k)
        for pos, b, n in h["blocks"] if h else ():
            a = max(0, int(-(-(t0 - b).total_seconds() * R.SR // 1)))
            z = min(n, int((t1 - b).total_seconds() * R.SR))
            if z - a >= R.SR and pos + z <= h["n"]:
                z = min(z, last(h) - pos)
            if z - a >= R.SR and pos + z <= h["n"]:
                out[rec.files[k][1]] = out.get(rec.files[k][1], 0) + (z - a) // (whole * R.SR) * whole
    return out


def main(work):
    listed = {i["name"]: i for i in json.load(open(work / "files.json"))}
    rec, zero = R.recorders(work / "files.json"), Q.zero(HERE)
    rows = list(csv.DictReader(open(HERE / "after.csv")))
    km = {r["id"] + r["site"]: float(r["km"]) for r in csv.DictReader(open(HERE / "times.csv"))}
    early = {r["id"] + r["site"]: r for r in csv.DictReader(open(HERE / "before.csv"))}

    def one(r):
        key, c, t = r["id"] + r["site"], rec[r["deployment"]], P(r["utc"])
        m = zero[key]
        b, a = sound(c, m - sec(Q.SPAN), m, 10), sound(c, m, m + sec(Q.SPAN), 10)
        low = sound(c, t - sec(120), t + sec(min(km[key] / 1.4, 300) + 60))
        look = set()
        for s in Q.PEEKS:                            # up to 25 s late, 10 s long
            look |= set(sound(c, t - sec(s + 30), t - sec(s + 30) + sec(35)))
        return r, m, b, a, low, look
    with ThreadPoolExecutor(8) as ex:
        found = list(ex.map(one, rows))
    names, off = set(), []
    with open(HERE / "files.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("kind site deployment id utc moment0 file bytes md5_as_listed md5_hex before_s after_s level_s look".split())
        for r, m, b, a, low, look in found:
            for n in sorted({*b, *a, *low, *look}):
                i = listed[n]
                w.writerow([r["kind"], r["site"], r["deployment"], r["id"], r["utc"], m.isoformat(), n, i["size"], i["md5Hash"],
                            base64.b64decode(i["md5Hash"]).hex(), b.get(n, 0), a.get(n, 0), low.get(n, 0), int(n in look)])
                names.add(n)
            old = int(early[r["id"] + r["site"]]["seconds"]), int(r["seconds"])
            if (sum(b.values()), sum(a.values())) != old:
                off.append((r["id"], sum(b.values()), sum(a.values()), *old))
    kinds = [r["kind"] for r in rows]
    print(f"{kinds.count('quake')} earthquakes and {kinds.count('made-up')} made-up times, {len(names)} different files, "
          f"{sum(int(listed[n]['size']) for n in names) / 1e9:.1f} GB in all")
    print(f"seconds before and after moment 0 agree with before.csv and after.csv for {len(rows) - len(off)} of {len(rows)} times")
    for o in off:
        print("  not:", *o)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
