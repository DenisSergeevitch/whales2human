"""T-1493. Paired pressure audit of the three openings in #1821."""
import hashlib
import math
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import partner_fluke as parent

OPEN = [(2058, 2343), (2136, 2421), (2217, 2504)]
EXCLUDED = {n for pair in OPEN for n in pair}
DIGESTS = ("3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
           "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8")


def pressure(path, digest):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError("Check S06 " + path.name)
    d = loadmat(path, squeeze_me=True, variable_names=["p", "fs"])
    assert float(d["fs"]) == 10
    return d["p"].astype(float)


def index(t):
    return math.ceil(round(10*t, 8))


def med(p, end):
    j = index(end)
    return np.median(p[j-10:j])


def history(p, calls, start, stop, control):
    u = start-1
    if u-21 < 60 or start+21 > min(stop, len(p)/10-60):
        return None
    past = p[index(u-21):index(start+1)]
    if not np.isfinite(past).all():
        return None
    depth = p[index(u-10):index(u)]
    if not ((depth >= 2) & (depth <= 200)).all():
        return None
    if control and any(r["t"] <= start+1 and r["t"]+r["dur"] > start-10 for r in calls):
        return None
    # Exclude the opening itself from its preceding gap, even on a
    # slightly offset clock. Retain past openings for later controls.
    last = max((r["t"]+r["dur"] for r in calls if r["t"] < start
                and (control or r["line"] not in EXCLUDED)), default=-np.inf)
    z = med(p, u)
    return z, (z-med(p, u-4))/4, (z-med(p, u-20))/20, min(300, start-last)


def prior(traces, calls, a, lag, control):
    both = [history(p, rows, s, stop, control) for p, rows, s, stop in
            zip(traces, calls, (a, a-lag), (36520, 32425))]
    if None not in both:
        return np.array(both)


def select(traces, calls, a, lag):
    h = prior(traces, calls, a, lag, False)
    if h is None:
        raise ValueError("opening history")
    pool = []
    for q in range(math.ceil(a-900), math.floor(a-45)+1):
        v = prior(traces, calls, q, lag, True)
        if v is None:
            continue
        diff = abs(h-v)
        if max(diff[:, 0]) > 40 or max(diff[:, 1]) > .5:
            continue
        cost = np.sum(diff[:, :3]/[10, .15, .15])
        ratio = h[:, 3]/v[:, 3]
        pool.append((float(cost), -q, bool(np.all((ratio >= .25) & (ratio <= 4)))))
    return sorted(pool)


def movement(traces, a, lag, phase=0):
    # Relative to the end of the first second. Prior changes end at onset.
    values = np.array([[med(p, t+1+k-phase/10) for k in range(-21, 21)]
                       for p, t in zip(traces, (a, a-lag))])
    if not np.isfinite(values).all():
        return None
    gap = values[0]-values[1]
    change = abs(gap[-1]-gap[21])
    cross = []
    for row in values:
        steps = row[22:]-row[21]
        k = next((i+1 for i, x in enumerate(steps) if abs(x) >= 3), 0)
        cross.append(k*int(np.sign(steps[k-1])) if k else 0)
    return change, gap[[1, 21, -1]], cross, values[:, 20]-values[:, 16], (
        values[:, 20]-values[:, 0]), values[:, -1]-values[:, 21]


def compare(traces, calls, a, lag):
    pool = select(traces, calls, a, lag)
    origin = movement(traces, a, lag)
    print("lag", round(lag, 6), "pool", len(pool), "gap matched", sum(x[2] for x in pool))
    if origin is None:
        print("missing cue")
        return
    print("cue", *origin)
    # Post hoc. Look for excursions hidden by the endpoint and verify
    # whether any eligible controls also had two ongoing ascents.
    trajectory = np.array([[med(p, s+1+k) for k in range(21)]
                           for p, s in zip(traces, (a, a-lag))])
    gap = trajectory[0]-trajectory[1]
    print("max departure", max(abs(gap-gap[0])))
    print("history", prior(traces, calls, a, lag, False))
    print("phases", [movement(traces, a, lag, i)[2] for i in range(10)])
    for r, s in zip(calls, (a, a-lag)):
        print("first focal", min(((round(x["t"]-s-1, 6), x["line"]) for x in r
                                  if x["focal"] and s+1 < x["t"] <= s+21), default=None))
    if pool:
        q = -pool[0][1]
        print("control", q, prior(traces, calls, q, lag, True))
        print("outcome", movement(traces, q, lag))
        results = [movement(traces, -x[1], lag) for x in pool]
        ok = [r[0] for r in results if r is not None]
        prior_rise = [r for r in results if r is not None and max(r[4]) <= -3]
        print("both rose 3 m", len(prior_rise), "both subsequently rose 3 m",
              sum(max(r[2]) < 0 for r in prior_rise))
        print("lost", len(pool)-len(ok), "range", min(ok, default=None), max(ok, default=None))


def run(table, folder):
    rows = parent.load_table(table)
    calls = [[x for x in rows if x["tag"] == tag] for tag in ("sw090a", "sw090b")]
    traces = [pressure(folder/f"sw15_090{k}prh10.mat", h) for k, h in zip("ab", DIGESTS)]
    links = {(x["line"], y["line"]): (x["t"], x["t"]-y["t"])
             for x, y in parent.link_pair(*calls)}
    print("links", len(links))
    for pair in OPEN:
        a, own = links[pair]
        print("opening", pair, a, own)
        for mode in ("near", "own", "earlier"):
            offsets = sorted((abs(t-a), t, d) for key, (t, d) in links.items()
                             if key not in OPEN and abs(t-a) <= 900 and (mode != "earlier" or t < a))
            print(mode, len(offsets))
            if mode != "own" and len(offsets) < 3:
                continue
            lag = own if mode == "own" else np.median([d for _, _, d in offsets[:10]])
            print("residual ms", round((own-lag)*1000, 4))
            compare(traces, calls, a, lag)


if __name__ == "__main__":
    run(sys.argv[1], Path(sys.argv[2]))
