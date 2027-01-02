"""Do hunting whales click faster by day off eastern Canada? T-2273 once more with one hydrophone. See plan.md.

  python3 -I day_pace.py schedule TABLES   hours, shots and minutes with a whale. Reads no click time
  python3 -I day_pace.py trial TABLES      the whole score with paces and company dealt out to other hours at random
  python3 -I day_pace.py score TABLES      once, after the plan is public

TABLES holds the 20 test parts of the release air-gun-pause-tables and the 20 development parts of the branch data/air-gun-pause,
in the folders test/ and development/ (inputs.sha256).
"""
import concurrent.futures
import datetime
import gzip
import json
import pathlib
import re
import sys
import zlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "daylight"), str(HERE.parent / "air-gun-pause"), str(HERE.parent / "air-gun-beat")]
import daylight  # T-2273, unchanged

EAST = {"386": -54.19047, "507": -54.19012, "376": -53.46022, "504": -53.46050, "377": -49.19638, "506": -49.19592,
        "384": -53.27441, "510": -53.27477, "383": -48.73373, "505": -48.73358, "385": -49.38087, "509": -46.52543}
FEW = 8  # shots found, from which on a recording is not free of them
HOUR = 1.05  # h before a recording that have to be free of shots too: three recordings
MINUTES, STEADY = 3, 60  # minutes with a whale, and steady intervals
EDGE = np.log(1 - 0.035)  # what 5% by direction looks like if one hydrophone shows 69% of it
MARGIN = (0.0055, 0.0032)  # logarithm of the interval that a noisier day, or evening, may make by itself (background.txt)
CROWD = 0.18  # logarithm of the interval lost for each unit of the share of minutes in which a second whale is noticed
WEEKS = 10
BY_DAY, EVENING = (6, 15), (18, 24)


def when(name):
    """Device, and the middle of the recording in hours since 2016, UTC."""
    m = re.search(r"AMAR(\d+)\.1\.(\d{8}T\d{6})Z", name)
    t = datetime.datetime.strptime(m[2], "%Y%m%dT%H%M%S") - datetime.datetime(2016, 1, 1)
    return m[1], t.total_seconds() / 3600 + 339 / 3600


def steady(tc):
    """Logarithms of the intervals that count: it and the one before last 0.35 to 2 s and differ by less than 20%."""
    d = np.diff(tc)
    ok = (d >= 0.35) & (d <= 2)
    keep = np.r_[False, ok[1:] & ok[:-1] & (np.abs(d[1:] / d[:-1] - 1) < 0.2)]
    return np.log(d[keep])


def pace(chains):
    """Middle steady interval of a recording, as a logarithm."""
    s = [steady(np.asarray(c)) for c in chains]
    return float(np.median(np.concatenate(s))) if len(s) >= MINUTES and sum(map(len, s)) >= STEADY else np.nan


def second(tc, t, q, seed):
    """Is a second whale noticed? The chain and its echoes are taken out, then the same search again."""
    import air_gun_pause as guns
    import chain

    rest = np.min(np.abs(t[:, None] - tc[None]), axis=1) > 1e-3
    t, q = t[rest], q[rest]
    if len(t) < 25:
        return False
    free = guns.echoes(tc, t) < 0
    return bool(free.sum() >= 25 and chain.whale(t[free], q[free], seed) is not None)


def read(job):
    """One part of the tables. Without `clicks` the times of the clicks are not looked at."""
    path, clicks = job
    out = []
    with gzip.open(path, "rt") as lines:
        for line in lines:
            r = json.loads(line)
            device, hour = when(r["file"])
            whale = [p for p in r["pieces"] if p] if r.get("pieces") else []
            row = [r["station"], device, hour, len(r.get("shots") or []), len(whale), int(bool(r.get("short"))), np.nan, np.nan, np.nan, bool(r.get("peaks"))]
            if clicks and len(whale) >= MINUTES:
                if row[3] < FEW:
                    row[6] = pace([p["tc"] for p in whale])
                    row[7] = float(np.median(np.concatenate([p["q"] for p in whale])))
                elif r.get("peaks"):
                    seed = zlib.crc32(r["file"].split("/")[-1].encode()) % 2**31
                    row[8] = np.mean([second(np.array(p["tc"]), np.array(k[0]), np.array(k[1]), seed + i)
                                      for i, (p, k) in enumerate(zip(r["pieces"], r["peaks"])) if p and k])
            out.append(row)
    return out


def load(folder, clicks):
    jobs = [(p, clicks) for p in sorted(pathlib.Path(folder).glob("*/*part-*.jsonl.gz"))]
    with concurrent.futures.ProcessPoolExecutor(2) as pool:
        rows = sorted((r for part in pool.map(read, jobs) for r in part), key=lambda r: (r[0], r[2]))
    d = dict(zip("station device t shots minutes short pace loud company kept".split(), map(np.array, zip(*rows))))
    d["unit"] = np.char.add(np.char.add(d["station"], " "), d["device"])
    solar = d["t"] + np.array([EAST[v] for v in d["device"]]) / 15
    d["solar"], d["day"] = solar % 24, np.array([f"{u} {int(s // 24)}" for u, s in zip(d["unit"], solar)])
    d["free"] = (d["shots"] < FEW) & (d["short"] == 0)
    d["calm"] = np.zeros(len(solar), bool)  # free itself, and the hour before known and free
    for u in np.unique(d["unit"]):
        k = np.flatnonzero(d["unit"] == u)
        first = np.searchsorted(d["t"][k], d["t"][k] - HOUR)
        for i, f in enumerate(first):
            d["calm"][k[i]] = d["free"][k[i]] and i - f >= 3 and np.all(d["shots"][k[f:i]] < FEW)
    return d


def part(d, k):
    return {name: v[k] for name, v in d.items()}


def week(d):
    return np.array([f"{u} {int(t // 168)}" for u, t in zip(d["unit"], d["t"])])


def sides(d):
    s = d["solar"]
    return (s >= BY_DAY[0]) & (s < BY_DAY[1]), (s >= EVENING[0]) & (s < EVENING[1])


def answer(r, c, slow, margin=MARGIN):
    """The rule. r: pace by day less evening. c: the same for the share of minutes with a second whale. slow: r without the slow callers."""
    lo, hi = r[1]
    noisy_day, noisy_evening = margin
    low = lo + min(0, CROWD * c[1][0]) - noisy_evening
    if r[4] < WEEKS:
        return "no verdict"
    if hi < 0:
        if hi + max(0, CROWD * c[1][1]) >= -noisy_day or slow[1][1] >= -noisy_day:
            return "not clear"
        return "yes, but under 5%" if low > EDGE else "yes"
    if lo > 0:
        return "the opposite" if low > 0 else "not clear"
    return "no" if low > EDGE else "not clear"


def turn(r):
    """Company by day less evening, as a share of minutes, that would overturn the answer. Below 0: more company in the evening."""
    lo, hi = r[1]
    return (-MARGIN[0] - hi) / CROWD if hi < 0 else ((0 if lo > 0 else EDGE) + MARGIN[1] - lo) / CROWD


def schedule(d):
    day, evening = sides(d)
    seen = (d["minutes"] >= MINUTES) & d["calm"]
    print(f"{len(day)} recordings, {len(np.unique(d['unit']))} deployments")
    print("station | shots found, 8 or more: by day, in the evening | no shots in it and the hour before, a whale in 3 minutes or more:")
    print("        |                                              | recordings by day, evening | days by day, evening | weeks by day, evening, both")
    total = np.zeros(7, int)
    for s in [*np.unique(d["station"]), "all"]:
        k = np.ones(len(day), bool) if s == "all" else d["station"] == s
        a, b = (100 * np.mean(d["shots"][k & m] >= FEW) for m in (day, evening))
        A, B = k & seen & day, k & seen & evening
        w = week(d)
        n = np.array([A.sum(), B.sum(), len(set(d["day"][A])), len(set(d["day"][B])), len(set(w[A])), len(set(w[B])), len(set(w[A]) & set(w[B]))])
        total += n if s != "all" else 0
        print(f"{s:7s} | {a:5.1f}% {b:5.1f}% | {n[0]:5d} {n[1]:5d} | {n[2]:4d} {n[3]:4d} | {n[4]:4d} {n[5]:4d} {n[6]:4d}")
    print(f"{seen.sum()} such recordings at any hour, in {len(set(week(d)[seen]))} weeks of a recorder")
    loose = (d["minutes"] >= MINUTES) & d["free"]
    print(f"without asking about the hour before: {(loose & day).sum()} by day, {(loose & evening).sum()} in the evening")
    crowd = (d["minutes"] >= MINUTES) & (d["shots"] >= FEW) & d["kept"]
    print(f"recordings with shots, all peaks kept and a whale in 3 minutes or more, for the company: {(crowd & day).sum()} by day, {(crowd & evening).sum()} in the evening")


def score(d, deal=None, planted=0.0):
    """deal: a generator that deals paces and company out to other recordings at random. The score itself has none."""
    if deal is not None:
        for name in ("pace", "loud", "company"):
            k = np.flatnonzero(np.isfinite(d[name]))
            d[name] = d[name].copy()
            d[name][k] = d[name][deal.permutation(k)]
        d["pace"] = d["pace"] + np.where(sides(d)[0], np.log(1 + planted), 0)
    say = daylight.say
    r_ = np.isfinite(d["pace"])
    a = part(d, r_ & d["calm"])
    c = part(d, np.isfinite(d["company"]))
    y = daylight.usual(a)
    crowd = daylight.contrast(c, daylight.usual(c, c["company"]))
    print(f"a second whale noticed, share of minutes by day less evening {100 * crowd[0]:+.1f} points ({100 * crowd[1][0]:+.1f} to {100 * crowd[1][1]:+.1f}), "
          f"{crowd[2]} and {crowd[3]} recordings. It can make {100 * (np.exp(-CROWD * crowd[0]) - 1):+.1f}% ({100 * (np.exp(-CROWD * crowd[1][1]) - 1):+.1f} to {100 * (np.exp(-CROWD * crowd[1][0]) - 1):+.1f})")
    r = say("MAIN  six stations", daylight.contrast(a, y))
    slow = say("  without intervals of 1.4 s or more", daylight.contrast(a, y, a["pace"] < np.log(1.4)))
    print("  ->", answer(r, crowd, slow).upper())
    print(f"  it would turn at {100 * turn(r):+.1f} points of company by day less evening. Measured: {100 * crowd[1][0]:+.1f} to {100 * crowd[1][1]:+.1f}")
    print("\nWithout a vote")
    for s in np.unique(a["station"]):
        say(f"{s} alone", daylight.contrast(a, y, a["station"] == s))
    for s in np.unique(a["station"]):
        say(f"without {s}", daylight.contrast(a, y, a["station"] != s))
    w, m = week(a), sides(a)[0] | sides(a)[1]
    names, n = np.unique(w[m], return_counts=True)
    rich = names[np.argmax(n)]
    say(f"without the fullest week ({rich}, {n.max()})", daylight.contrast(a, y, w != rich))
    calendar = (a["t"] // 168).astype(int)
    names, n = np.unique(calendar[m], return_counts=True)
    say("without the fullest calendar week, all stations", daylight.contrast(a, y, calendar != names[np.argmax(n)]))
    say("calendar weeks drawn, all stations at once", daylight.contrast({**a, "unit": np.full(len(w), "all")}, y))
    say("every day once", daylight.contrast(a, y, once=True))
    say("only intervals below 0.8 s", daylight.contrast(a, y, a["pace"] < np.log(0.8)))
    third = np.quantile(a["loud"], [1 / 3, 2 / 3])
    for lab, k in (("loudness, lowest third", a["loud"] < third[0]), ("loudness, middle", (a["loud"] >= third[0]) & (a["loud"] < third[1])), ("loudness, highest third", a["loud"] >= third[1])):
        say(lab, daylight.contrast(a, y, k))
    for lab, k in (("2015", a["t"] < 0), ("2016", (a["t"] >= 0) & (a["t"] < 8784)), ("2017", a["t"] >= 8784)):
        say(lab, daylight.contrast(a, y, k))
    b = part(d, r_ & d["free"])
    say("shots in the hour before allowed", daylight.contrast(b, daylight.usual(b)))
    ok = np.isfinite(y)
    print("mean by solar hour, log:", " ".join(f"{h}-{h + 3}h {y[ok & (a['solar'] >= h) & (a['solar'] < h + 3)].mean():+.3f} ({(ok & (a['solar'] >= h) & (a['solar'] < h + 3)).sum()})" for h in range(0, 24, 3)))


if __name__ == "__main__":
    step, folder = sys.argv[1:3]
    if step == "schedule":
        schedule(load(folder, False))
    if step == "trial":
        d = load(folder, True)
        for planted in (0.0, -0.035):
            print(f"\n=== paces dealt out at random, {100 * planted:+.1f}% planted by day")
            score(dict(d), np.random.default_rng(20261227), planted)
    if step == "score":
        score(load(folder, True))
