"""Spectral matching with the nominal, double-view T-3759 screen."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations, product
from math import floor, ceil
from pathlib import Path
from statistics import mean
import csv
import sys

import numpy as np

sys.path.insert(0, str(Path("tools").resolve()))
import s06

WEAR = {"119a": (697, 33363), "119b": (0, 31572), "090a": (0, 36851),
        "090b": (0, 26886), "091a": (0, 31504), "091b": (5373, 29500)}
SHIFTS = {"119": 1870, "090": 1450, "091": None}
NOMINAL = {"119": (37, 37, 32), "090": (8, 3, 1), "091": (6, 6, 6)}
FREQ = np.arange(5, 43)*.234375
HIGH = FREQ >= 5
MODEL = np.column_stack([np.ones(38), FREQ, HIGH])
LABELS = ("balance", "detail", "count")
RATES = (F(1, 10), F(1, 2), None)


@dataclass
class View:
    line: int
    code: int
    times: np.ndarray
    gaps: np.ndarray
    missing: bool
    db: np.ndarray = None
    frame: np.ndarray = None
    depth: float = None
    level: float = None


def verify(path, expected, lf=False):
    raw = path.read_bytes()
    if sha256(raw.replace(b"\r\n", b"\n") if lf else raw).hexdigest() != expected:
        raise ValueError(f"Unexpected input {path.name}")


def records(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def clean(c, tag, calls, powers):
    first, last = c.times[[0, -1]]
    lo, hi = WEAR[tag]
    if not lo <= first <= last <= hi or c.missing or min(c.gaps) < .015:
        return False
    if tag == "091a" and first <= 6450 and last >= 6414:
        return False
    if sorted(powers) != list(range(1, len(c.times)+1)):
        return False
    for other in calls:
        t = other.times
        if other is c or t[0] > last+.002 or t[-1] < first-.002:
            continue
        if other.missing or np.min(np.abs(t[:, None]-c.times)) <= .002:
            return False
    p = np.stack([powers[k] for k in sorted(powers)])
    if not np.isfinite(p).all() or p.min() <= 0:
        return False
    c.db = 10*np.log10(p)
    c.level = np.mean(10*np.log10(p.sum(axis=1)))
    return True


def posture(c, sensor, skips):
    lo, hi = floor(10*c.times[0]), ceil(10*c.times[-1])
    if lo < 0 or hi >= len(sensor["p"]) or any(lo <= 10*k <= hi for k in skips):
        return False
    sl = slice(lo, hi+1)
    up = s06.unit(sensor["Aw"][sl])
    east = s06.unit(np.cross(up, sensor["Mw"][sl]))
    frames = np.stack([np.cross(east, up), east, up], axis=1)
    depth = sensor["p"][sl]
    c.frame, c.depth = frames[0].copy(), depth[0]
    cosine = ((frames*c.frame).sum(axis=(1, 2))-1)/2
    return np.ptp(depth) <= 5 and np.all(cosine >= np.cos(np.radians(15)))


def support(tables, sensors):
    pins = {name: h for h, name in (row.split(maxsplit=1) for row in
            Path("experiments/inputs.sha256").read_text().splitlines()
            if row and not row.startswith("#"))}
    verify(tables/"time.csv", pins["S19A/dswp-2014-2016-retagged-maor-2025.csv"])
    verify(tables/"codasp.csv", "770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b")
    verify(tables/"clickspec.csv", "f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60")
    pin = Path("tools/coda-pairs.csv")
    verify(pin, "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b", True)
    links = {frozenset([int(r["line"]), int(r["other_line"])]): r
             for r in records(pin) if r["table"] == "S19A"}
    excluded = {int(r["click_twice"] or max(k)) for k, r in links.items()}
    ids = {int(r["codanum"]) for r in records(tables/"codasp.csv")}
    spectra = defaultdict(dict)
    with (tables/"clickspec.csv").open(encoding="utf-8-sig", newline="") as f:
        src = csv.reader(f)
        hz = np.array(next(src)[2:], float)
        keep = (hz >= 1000) & (hz < 10000)
        assert np.array_equal(hz[keep]/1000, FREQ)
        for key, no, *p in src:
            group = spectra[int(key)]
            assert int(no) not in group
            group[int(no)] = np.array(p, float)[keep]
    calls = defaultdict(list)
    for line, row in enumerate(records(tables/"time.csv"), 2):
        tag = row["REC"][2:6]
        if tag not in WEAR:
            continue
        n = int(row["nClicks"])
        gaps = np.array([row[f"ICI{k}"] or "nan" for k in range(1, min(n, 41))], float)
        missing = n > 41 or not np.isfinite(gaps).all()
        offsets = [0, float(row["Duration"])] if missing else np.r_[0, gaps.cumsum()]
        t = float(row["TsTo"])+np.array(offsets)
        calls[tag].append(View(line, int(row["codaNUM2018"]), t, gaps, missing))

    sample = {}
    used = set()
    print("day candidates after_timing_and_wear after_pose")
    for day, shift in SHIFTS.items():
        sides = [[c for c in calls[day+s] if c.code in ids and c.code in spectra] for s in "ab"]
        if shift is None:
            raw = [(a,b) for a,b in product(*sides) if 7564 <= a.code <= 7569 and b.code == a.code+91]
        else:
            raw = [(a,b) for a,b in product(*sides) if abs(a.times[0]-b.times[0]-shift) < .5]
        freq = Counter(c.line for pair in raw for c in pair)
        chosen = [(a,b) for a,b in raw if freq[a.line] == freq[b.line] == 1 and
                  len(a.gaps) == len(b.gaps) >= 4 and np.max(abs(a.gaps-b.gaps)) <= .002]
        assert all(frozenset((a.line, b.line)) in links for a,b in chosen)
        timed = [pair for pair in chosen if all(clean(c, day+s, calls[day+s], spectra[c.code])
                 for c,s in zip(pair, "ab"))]
        good = set()
        for j, suffix in enumerate("ab"):
            name = ("sw14_" if day == "119" else "sw15_")+day+suffix+"prh10.mat"
            path = sensors/name
            verify(path, pins["S06/"+name])
            sensor = s06.loadmat(path, variable_names=["Aw","Mw","p","fs"], squeeze_me=True,
                                 repair=s06.KNOWN, blame="acc")
            assert sensor["fs"] == 10
            skips = s06.jumps(s06.tag_of(path))
            good.update(pair[j].line for pair in timed if posture(pair[j], sensor, skips))
            del sensor
        sample[day] = [pair for pair in timed if all(c.line in good for c in pair)]
        used.update(frozenset(c.line for c in pair) for pair in sample[day])
        sizes = (len(chosen), len(timed), len(sample[day]))
        print(day, *sizes)
        if sizes != NOMINAL[day]:
            raise ValueError("T-3759 support changed")
    flagged = [k for k in used if int(links[k]["part"]) or links[k]["click_twice"]
               or links[k]["clicks"] != links[k]["other_clicks"]]
    n = sum(len(c.db) for day in sample.values() for pair in day for c in pair)
    assert n == 406 and len(used) == 39 and not flagged and all(len(k & excluded) == 1 for k in used)
    print("spectra", n, "shared links", len(used), "of", len(links), "flagged", len(flagged),
          "one endpoint removed per link")
    return sample


def loss(x, y, strict):
    limits = (3, 5, 15) if strict else (6, 10, 30)
    if len(x[0].times) != len(y[0].times):
        return "count"
    if any(np.max(np.abs(a.gaps-b.gaps)) > .020 for a,b in zip(x,y)):
        return "pace"
    if any(abs(a.level-b.level) > limits[0] for a,b in zip(x,y)):
        return "level"
    if any(abs(a.depth-b.depth) > limits[1] for a,b in zip(x,y)):
        return "depth"
    if any(((a.frame*b.frame).sum()-1)/2 < np.cos(np.radians(limits[2])) for a,b in zip(x,y)):
        return "orientation"
    return "kept"


def features(x, profile):
    z = x.db-x.db.mean(axis=1, keepdims=True)-profile
    tilt = z[:,HIGH].mean(axis=1)-z[:,~HIGH].mean(axis=1)
    fit = MODEL@np.linalg.lstsq(MODEL, z.T, rcond=None)[0]
    return tilt, z-fit.T, np.array([len(z)])


def distances(sample, i, j):
    rows = []
    for h in range(2):
        other = [p[h].db.mean(axis=0) for k,p in enumerate(sample) if k not in (i,j)]
        mean_db = np.mean(other, axis=0)
        profile = mean_db-mean_db.mean()
        rows.append([features(sample[k][h], profile) for k in (i,j)])
    for k in (0,1):
        yield [(np.sqrt(np.mean((a-b)**2)), np.sqrt(np.mean((a-wrong)**2)))
               for a,b,wrong in zip(rows[0][k], rows[1][k], rows[1][1-k])]


def score(pairs, rate):
    rivals = sorted(b for _,b in pairs)
    n = len(pairs)
    if rate is None:
        accept = lambda x: F(1)
    else:
        bound = rivals[ceil(rate*n)-1]
        share = (rate*n-sum(r < bound for r in rivals))/rivals.count(bound)
        def accept(x):
            return share if x == bound else F(int(x < bound))
        assert sum(map(accept, rivals)) == rate*n
    return sum(accept(a)*F(1 if a == b else 2 if a < b else 0,2) for a,b in pairs)/n


def report(sample, strict):
    day_scores = {}
    qualified = 0
    print("\nstrict", strict, "columns at 10%, 50%, ungated each balance/detail/count in %")
    for date, day in sample.items():
        flow = Counter()
        edges = []
        queries = []
        for i,j in combinations(range(len(day)),2):
            why = loss(day[i], day[j], strict)
            if why == "kept" and len(day) < 3:
                why = "no profile"
            flow[why] += 1
            if why == "kept":
                edges.append({i,j})
                queries.extend(distances(day,i,j))
        disjoint = any(not (u & v) for u,v in combinations(edges, 2))
        qualified += int(disjoint)
        print(date, dict(sorted(flow.items())), "events", len(set().union(*edges)),
              "choices", len(queries), "two disjoint", disjoint)
        if queries:
            scores = [score(list(p), rate) for rate in RATES for p in zip(*queries)]
            day_scores[date] = scores
            print(date, *(f"{100*float(x):.4f}" for x in scores))
    advantage = True
    for skip in [None, *sample]:
        values = [s for d,s in day_scores.items() if d != skip]
        if not values:
            print("omit", skip, "no support")
            advantage = False
            continue
        scores = [mean(v) for v in zip(*values)]
        print("omit", skip, *(f"{100*float(x):.4f}" for x in scores))
        advantage &= scores[1] > max(scores[0],scores[2])
    print("qualified dates", qualified, "verdict",
          "insufficient" if qualified < 2 else "pass" if advantage else "unsupported")


if __name__ == "__main__":
    data = support(Path(sys.argv[1]), Path(sys.argv[2]))
    for tighter in (False, True):
        report(data, tighter)
