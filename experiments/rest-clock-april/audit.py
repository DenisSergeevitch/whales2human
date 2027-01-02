"""One spent day. Times in tenths of a second for clocks, whole seconds for rest."""
import csv
import hashlib
import itertools
import math
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "experiments" / "dive-order"))
import photographs
import s06

SHIFT = 2751
IDS = ("5981", "5979")
FILES = ("sw15_100aprh10.mat", "sw15_100bprh10.mat")
HOURS = ((-42000, -30000), (-6000, 6000))


def verify(path, expected):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Unexpected version of {path.name}")


def inputs(folder):
    pins = dict(line.split()[::-1] for line in (ROOT / "experiments/inputs.sha256")
                .read_text().splitlines() if "S06/sw15_100" in line)
    for name in FILES:
        verify(folder / name, pins["S06/" + name])
    verify(ROOT / "experiments/nose-axis/stays.csv",
           "3a80c4d90513ccc16642bdf53dbbd928e5ab0654a81cfce4dc4714d8a4655c82")
    verify(folder / "photos.xlsx", photographs.DIGEST)
    verify(folder / "retagged.csv",
           "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    with (folder / "retagged.csv").open(encoding="utf-8-sig") as f:
        rows = [r for r in csv.DictReader(f) if r["Tag"] in ("sw100a", "sw100b")]
    logs, marks = [], []
    for tag in ("sw100a", "sw100b"):
        group = [r for r in rows if r["Tag"] == tag]
        clock, = {r["TagOnTime"] for r in group}
        logs.append(sum(int(x) * w for x, w in zip(clock.split(":"), (3600, 60, 1))))
        calls = []
        for r in group:
            try:
                n = int(float(r["nClicks"]))
                gaps = [float(r[f"ICI{i}"]) for i in range(1, n)]
                end = float(r["TsTo"]) + sum(gaps)
                if (2 <= n <= 41 and n == float(r["nClicks"]) and math.isfinite(end)
                        and all(g > 0 for g in gaps)):
                    calls.append((end, n))
            except (ValueError, KeyError):
                continue
        print(tag, "rows", len(group), "invalid", len(group) - len(calls))
        marks.append(calls)
    if logs[1] - logs[0] != SHIFT:
        raise ValueError("Check log offset")
    photos = [r for r in photographs.rows(folder / "photos.xlsx")
              if r["day"] == "2015-04-10" and r["whale"] in IDS]
    return logs, marks, photos


def dives(p):
    """Last shallow sample and first deep sample. Availability starts at the latter."""
    shallow = np.flatnonzero(p < 10)
    found = {}
    for deep in np.flatnonzero(p > 100):
        j = shallow.searchsorted(deep)
        if j:
            found.setdefault(int(shallow[j - 1]), int(deep))
    return found


def support(log, deep, photos, cutoff=math.inf, camera=math.inf, hours=HOURS):
    """Exact maximum agreement regions on a 0.1 s grid (all endpoints lie on it)."""
    wins = []
    for lo, hi in hours:
        votes = np.zeros(hi - lo + 1, dtype=int)
        for q in photos:
            if q >= camera:
                continue
            vote = np.zeros_like(votes, dtype=bool)
            for x, known in deep.items():
                if known < 10 * cutoff:
                    e = 10 * (log - q) + x
                    if lo - 50 <= e <= hi + 50:
                        vote[max(0, e - lo - 50):e - lo + 51] = True
            votes += vote
        top = int(votes.max())
        idx = np.flatnonzero(votes == top)
        wins.append((top, int(idx[0]) + lo, int(idx[-1]) + lo, len(idx)))
    best = max(v[0] for v in wins)
    top = [v for v in wins if v[0] == best]
    _, first, last, size = top[0]
    interval = (first, last) if best >= 2 and len(top) == 1 and last-first+1 == size else None
    return tuple(v[0] for v in wins), interval


def relative(fit):
    a, b = [v[1] for v in fit]
    if a and b:
        return (a[0] - b[1]) / 10, (a[1] - b[0]) / 10


def calibrate(logs, deep, photos, extra):
    rows = [r for r in photos if r["part"].startswith("F") or
            (extra and any(s in r["part"] for s in ("NNF", "ESCF", "ESF")))]
    bursts = []
    for whale in IDS:
        times = sorted(r["s"] for r in rows if r["whale"] == whale)
        bursts.append([s for i, s in enumerate(times) if not i or s-times[i-1] >= 120])
    fit = [support(*args) for args in zip(logs, deep, bursts)]
    print("extra codes", extra, "bursts", list(map(len, bursts)), "fit", fit,
          "correction (s)", relative(fit))
    omissions = []
    for k in (0, 1):
        for q in bursts[k]:
            reduced = fit.copy()
            reduced[k] = support(logs[k], deep[k], [s for s in bursts[k] if s != q])
            if max(reduced[k][0]) < max(fit[k][0]):
                omissions.append(relative(reduced))
    return bursts, relative(fit), Counter(omissions)


def rests(p, pitch, offset):
    z = p[::10]
    v = np.median(np.lib.stride_tricks.sliding_window_view(pitch[::10], 60), axis=1)
    ok = (np.abs(np.degrees(v)) > 50) & np.isfinite(v) & (z[30:-29] > 2) & (z[30:-29] < 40)
    edges = np.flatnonzero(np.diff(np.r_[False, ok, False])) + 30
    spans, starts = [], {}
    for i, j in edges.reshape(-1, 2):
        if j - i >= 180:
            if spans and i - spans[-1][1] <= 120:
                spans[-1][1] = j
            else:
                spans.append([i, j])
    for u, _ in spans:
        if not SHIFT + 1200 < u + offset < 20510 - 1200:
            continue
        top = np.flatnonzero(z[:u] < 1.5)
        d = int(top[-1]) + 1 if len(top) else 0
        if d < 151 or not np.isfinite(z[d-151:u+1]).all() or d in starts:
            print("invalid or duplicate departure", u)
            continue
        starts[d] = int(u)
    print("merged", len(spans), "retained", len(starts))
    return list(starts.items())


def bounds(lag, delta, sampling):
    if delta is None:
        return "unsupported"
    lo, hi = lag + delta[0] - sampling, lag + delta[1] + sampling
    state = "close" if -30 <= lo and hi <= 30 else "apart" if hi < -30 or lo > 30 else "?"
    return f"{state} [{lo:.1f},{hi:.1f}]"


def comparison(a, b, delta, omissions):
    def nearest(u, group, offset):
        return min(group, key=lambda x: (abs(x[1] + offset - u), x[1]), default=None)

    pairs = {}
    for i, (d, u) in enumerate(a, 1):
        other = nearest(u, b, SHIFT)
        if other and abs(other[1]+SHIFT-u) <= 60 and nearest(other[1], a, -SHIFT) == (d, u):
            pairs[d] = other[0] + SHIFT
            lag = pairs[d] - d
            pose = other[1] + SHIFT - u
            stress = (delta[0]-160, delta[1]+160) if delta else None
            print(i, "b", b.index(other)+1, "seconds to label", u-d, other[1]-other[0],
                  "pose", pose, bounds(pose, delta, 0),
                  "departure", lag, bounds(lag, delta, 1), "cameras", bounds(lag, stress, 1))
            for shift, n in omissions.items():
                print("  omit one", n, "at", shift, "pose", bounds(pose, shift, 0),
                      "departure", bounds(lag, shift, 1))
        else:
            print(i, "unpaired")
    y = list(pairs.values())
    if y and delta:
        votes = Counter()
        for order in itertools.permutations(np.diff(y)):
            alt = itertools.accumulate(order, initial=y[0])
            count = sum(-30 <= v-d+delta[0]-1 and v-d+delta[1]+1 <= 30
                        for d, v in zip(pairs, alt))
            votes[int(count)] += 1
        print("reordered gaps: close count -> orders", votes)
    return pairs


def availability(a, pairs, pressure, logs, deep, bursts, delta, marks):
    x, y = [z[::10] for z in pressure]
    lo, hi = delta or (-5, 5)
    for i, (d, _) in enumerate(a, 1):
        t = d - 150
        for margin in (4800, 10, 11):
            cond = margin != 4800
            camera = logs[0] + t + (3000 if cond else -600)
            cuts = (t, t - SHIFT - margin)
            fit = [support(*args, camera, HOURS[:1] if cond else HOURS)
                   for args in zip(logs, deep, bursts, cuts)]
            print(i, "margin", margin, [v[0] for v in fit], relative(fit),
                  bounds(pairs[d]-d, relative(fit), 1) if d in pairs else "-")
        phase_b = max(x[t+110], x[t+120]) < 1.5 and abs(x[t+110]-x[t+120]) <= .5
        phase_a = all(y[j] < 1.5 for k in (t+110, t+120)
                      for j in range(math.floor(k-SHIFT-hi), math.floor(k-SHIFT-lo)+1))
        counts = []
        for calls, left, right in zip(marks, (0, SHIFT+lo), (0, SHIFT+hi)):
            found = [n for s, n in calls if s+right >= t and s+left < t+120]
            counts.append((len(found), found.count(5)))
        print(i, "phase B,A", bool(phase_b), phase_a, "marks (all,five) a,b", counts)


def click_windows(path, starts, pairs, delta):
    """Separate S429C inventory. A timestamp alone cannot identify its maker."""
    verify(path, "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2")
    if delta is None:
        print("No joint clock, skip click inventory")
        return
    lists = {"sw15_100a": set(), "sw15_100b": set()}
    with path.open() as f:
        rows = csv.reader(f, delimiter=" ", skipinitialspace=True)
        next(rows)
        for row in rows:
            if row[2] in lists:
                sec = float(row[1])
                if 0 <= sec < s06.END[row[2]]:
                    lists[row[2]].add(sec)
    for tag, times in lists.items():
        if not times:
            print(tag, "no list, abstain")
            continue
        lo, hi = (0, 0) if tag.endswith("a") else (SHIFT + delta[0], SHIFT + delta[1])
        print(tag, "windows (possible, secure) for 150–30 and 30–1 seconds before departure")
        for i, (d, _) in enumerate(starts, 1):
            flags = []
            for start, end in [(d-150, d-30), (d-30, d-1)]:
                possible = any(t+hi >= start and t+lo < end for t in times)
                secure = any(start <= t+lo and t+hi < end for t in times)
                flags.append((int(possible), int(secure)))
            print(i, "paired" if d in pairs else "solo", flags)


def main(folder, clicks=None):
    logs, marks, photos = inputs(folder)
    for repair in (False, True):
        print("posture repair", repair)
        sensors = [s06.loadmat(folder / name, repair=("faults", "end") + ("posture",)*repair,
                               variable_names=["fs", "p", "pitch"]) for name in FILES]
        if any(m["fs"].item() != 10 for m in sensors):
            raise ValueError("Unexpected sample rate")
        p = [m["p"].ravel() for m in sensors]
        deep = list(map(dives, p))
        a, b = [rests(z, m["pitch"].ravel(), shift)
                for z, m, shift in zip(p, sensors, (0, SHIFT))]
        for extra in (False, True) if repair else (False,):
            bursts, delta, omissions = calibrate(logs, deep, photos, extra)
            pairs = comparison(a, b, delta, omissions)
            if repair:
                availability(a, pairs, p, logs, deep, bursts, delta, marks)
                if clicks and not extra:
                    click_windows(clicks, a, pairs, delta)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
