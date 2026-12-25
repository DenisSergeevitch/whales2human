"""Do sperm whales click less after an earthquake is heard under water? Every rule is in plan.md.

    python3 -I quake.py index CAT WORK      list of sound files (CAT holds the earthquake tables, WORK is a scratch folder)
    python3 -I quake.py times CAT WORK      earthquakes and made-up times -> times.csv
    python3 -I quake.py peek  CAT WORK      four pieces of 10 s before each time -> peeks.csv
    python3 -I quake.py low   CAT WORK      low bands around the times that pass -> low.csv (no click is looked at)
    python3 -I quake.py before CAT WORK     clicks in the 5 minutes before -> before.csv
    python3 -I quake.py aftermade CAT WORK  clicks in the 5 minutes after made-up times only -> after.csv
    python3 -I quake.py after CAT WORK      clicks in the 5 minutes after -> after.csv; only once the plan is public
"""
import csv
import datetime as dt
import math
import random
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reader as R  # noqa: E402

SEED = 20261224
SITES = dict(hawaii=(19.58, -156.02, ("hawaii-a", "hawaii-b", "hawaii-collapse-alltypes")),
             saipan=(15.32, 145.46, ("marianas",)), tinian=(15.04, 145.75, ("marianas",)))
USE = dict(hawaii="02 07 09 10 11 17 18 19 20 22 23 26 27 28 29 30", saipan="03 04 05 06 07 08 09", tinian="03 04 05 06 07 09")
LOUD, OTHER, QUIET = 135, 130, 7200         # estimated dB of a candidate, of one that spoils a time, and seconds of quiet before
MADE = dict(hawaii=3, saipan=1, tinian=1)   # made-up times per earthquake
PEEKS = (60, 150, 240, 330)                 # seconds before the time
SPAN = 300
LOW = {"10-100": butter(4, [10, 100], fs=R.SR, btype="bandpass", output="sos"), "50-500": butter(4, [50, 500], fs=R.SR, btype="bandpass", output="sos")}
P = dt.datetime.fromisoformat
sec = lambda s: dt.timedelta(seconds=s)


def km(a, b, c, d):
    a, b, c, d = map(math.radians, (a, b, c, d))
    return 12742 * math.asin(math.sqrt(math.sin((c - a) / 2) ** 2 + math.cos(a) * math.cos(c) * math.sin((d - b) / 2) ** 2))


def guess(mag, dist):
    """level in 10 to 100 Hz fitted to 81 earthquakes off California (sd 5.5 dB); only orders the list, the sound decides"""
    return 130.2 + 15.9 * mag - 26 * math.log10(dist)


def quakes(cat, site):
    la, lo, names = SITES[site]
    ev = {}
    for f in names:
        for r in csv.DictReader(open(cat / f"{f}.csv")):
            m = float(r["mag"])
            d = math.hypot(km(la, lo, float(r["latitude"]), float(r["longitude"])), float(r["depth"] or 0))
            ev[r["id"]] = P(r["time"].replace("Z", "")), m, d, guess(m, d), r["id"]
    return sorted(ev.values())


def spoiled(ev, t, before, after=0.):
    return any(-after <= (t - e[0]).total_seconds() < before and e[3] >= OTHER and e[0] != t for e in ev)


def times(cat, work):
    rec, rng, out = R.recorders(work / "files.json"), random.Random(SEED), []
    for site in SITES:
        ev = quakes(cat, site)
        dep = {f"pipan_{site}_{k}": rec[f"pipan_{site}_{k}"] for k in USE[site].split()}
        span = {k: (r.files[0][0] + sec(3600), r.files[-1][0]) for k, r in dep.items()}
        for t, m, d, g, i in ev:
            k = next((k for k, (a, b) in span.items() if a < t < b), None)
            if g < LOUD or k is None or spoiled([e for e in ev if abs((e[0] - t).total_seconds()) < QUIET], t, QUIET):
                continue
            out.append(("quake", site, k, t.isoformat(), m, round(d, 1), round(g, 1), i))
            days = [x for x in range(-20, 21) if x]
            rng.shuffle(days)
            n = 0
            for x in days:
                u = t + dt.timedelta(days=x)
                if n < MADE[site] and span[k][0] < u < span[k][1] and not spoiled(ev, u, QUIET, 600):
                    out.append(("made-up", site, k, u.isoformat(), m, round(d, 1), round(g, 1), f"{i}{x:+d}d"))
                    n += 1
    with open(work / "times.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("kind site deployment utc magnitude km guess id".split())
        w.writerows(out)
    for s in SITES:
        print(s, *(f"{k} {sum(o[0] == k and o[1] == s for o in out)}" for k in ("quake", "made-up")))


def run(work, source, target, head, job, keep=lambda r: True, threads=8):
    """job(row) for every row of a table, appended to another, so that a broken run goes on where it stopped"""
    rec, path = R.recorders(work / "files.json"), work / target
    rows = [r for r in csv.DictReader(open(work / source)) if keep(r)]
    done = {r["id"] + r["site"] for r in csv.DictReader(open(path))} if path.exists() else set()
    f = open(path, "a", newline="")
    w, lock = csv.writer(f), threading.Lock()
    if not done:
        w.writerow(head.split())

    def one(r):
        if r["id"] + r["site"] in done:
            return
        try:
            o = job(rec[r["deployment"]], r)
        except Exception as e:                  # noqa: BLE001  said in the table
            o = ["error " + repr(e)[:60].replace(",", ";")]
        with lock:
            w.writerow([r["kind"], r["site"], r["deployment"], r["utc"], r["id"], *o])
            f.flush()
    with ThreadPoolExecutor(threads) as ex:
        list(ex.map(one, rows))
    print(target, len(rows), "rows,", round(R.used[0] / 1e6), "MB read")


BASE = "kind site deployment utc id "


def peek(cat, work):
    def job(r, a):
        o = []
        for s in PEEKS:
            p = R.peek(r, P(a["utc"]) - sec(s + 30))
            if p is None or len(p[0]) < 8 * R.SR:
                o += ["-", "-"]
            else:
                assert P(a["utc"]) - p[1] > sec(9.9)          # it ends before the earthquake begins
                t, h, _ = R.events(p[0])
                o += [int(R.starts(t, h)), len(t)]
        return o
    run(work, "times.csv", "peeks.csv", BASE + " ".join(f"row{s} sounds{s}" for s in PEEKS), job)


def lively(r):
    return any(r[f"row{s}"] == "1" or (r[f"sounds{s}"] or "-") != "-" and int(r[f"sounds{s}"]) >= 5 for s in PEEKS)


def levels(L, t0):
    """one level per second and band: (second after t0, dB of 10 to 100 Hz, dB of 50 to 500 Hz)"""
    out = []
    for t, x in L:
        m = len(x) // R.SR
        v = [10 * np.log10((sosfilt(f, x - x.mean())[:m * R.SR].reshape(m, R.SR) ** 2).mean(1) + 1e-9) for f in LOW.values()]
        out += [((t - t0).total_seconds() + i, v[0][i], v[1][i]) for i in range(1, m)]
    return np.array(out).reshape(-1, 3)


def low(cat, work):
    dist = {r["id"] + r["site"]: float(r["km"]) for r in csv.DictReader(open(work / "times.csv"))}

    def job(r, a):
        t = P(a["utc"])
        far = min(dist[a["id"] + a["site"]] / 1.4, 300) + 60
        v = levels(R.stretch(r, t - sec(120), t + sec(far)), t)
        p, q = v[v[:, 0] < 0], v[v[:, 0] >= 0]
        if len(p) < 30 or len(q) < .5 * far:
            return ["little sound"]
        b, on = np.median(p[:, 1:], 0), q[q[:, 1] > max(np.median(p[:, 1]) + 10, p[:, 1].max() + 3)]
        return ["ok", *(round(float(x), 1) for x in (b[0], q[:, 1].max(), q[q[:, 1].argmax(), 0], b[1], q[:, 2].max())), round(float(on[0, 0]), 1) if len(on) else "-"]
    run(work, "peeks.csv", "low.csv", BASE + "state base peak peak_at base50 peak50 onset", job, lively, 4)


def count(r, a, z):
    """per piece of 10 s between two times: second of its middle, short sounds, row or not"""
    out = []
    for t, x in R.stretch(r, a, z):
        for i in range(len(x) // (10 * R.SR)):
            e, h, _ = R.events(x[i * 10 * R.SR:(i + 1) * 10 * R.SR])
            out.append(((t - a).total_seconds() + 10 * i + 5, len(e), int(R.starts(e, h))))
    return out


def zero(work):
    """moment 0 of every time: when the low band rises; a made-up time takes the delay of its earthquake"""
    rows = {r["id"] + r["site"]: r for r in csv.DictReader(open(work / "low.csv"))}
    lag = {}
    for r in csv.DictReader(open(work / "times.csv")):
        lag[r["id"] + r["site"]] = float(r["km"]) / 6
    return {k: P(r["utc"]) + sec(float(r["onset"]) if r["kind"] == "quake" and r["state"] == "ok" and r["onset"] != "-" else lag[k]) for k, r in rows.items()}


def lively5(r):
    """before.csv: 100 s of sound or more, 0.3 short sounds a second or more, a steady row in three pieces of 10 s or more"""
    return (r["seconds"] or "").isdigit() and int(r["seconds"]) >= 100 and int(r["sounds"]) / int(r["seconds"]) >= .3 and int(r["rows"]) >= 3


def heard(r):
    """low.csv: a jump of 20 dB or more in 10 to 100 Hz"""
    return r["state"] == "ok" and r["onset"] != "-" and float(r["peak"]) - float(r["base"]) >= 20


def before(cat, work, name="before.csv", side=0, only=None):
    z = zero(work)

    def job(r, a):
        t = z[a["id"] + a["site"]] + sec(side * SPAN)
        c = count(r, t - sec(SPAN), t)
        first = [x for x in c if x[0] < 60]
        return [10 * len(c), sum(x[1] for x in c), sum(x[2] for x in c), 10 * len(first), sum(x[1] for x in first)]
    keep = lambda r: (only is None or r["id"] + r["site"] in only) and (heard(r) if r["kind"] == "quake" else r["state"] == "ok" and not heard(r))
    run(work, "low.csv", name, BASE + "seconds sounds rows seconds60 sounds60", job, keep, 4)


def after(cat, work, kinds=("quake", "made-up")):
    """only for times with whales in the 5 minutes before"""
    before(cat, work, "after.csv", 1, {r["id"] + r["site"] for r in csv.DictReader(open(work / "before.csv")) if lively5(r) and r["kind"] in kinds})


def after_made(cat, work):
    after(cat, work, ("made-up",))


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    c, w = Path(sys.argv[2]), Path(sys.argv[3])
    w.mkdir(exist_ok=True)
    if sys.argv[1] == "index":
        R.index(w / "files.json")
    else:
        dict(times=times, peek=peek, low=low, before=before, after=after, aftermade=after_made)[sys.argv[1]](c, w)
