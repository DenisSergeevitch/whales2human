"""T-2023. Run with an external data directory. Detailed case output is private."""

import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

import numpy as np

EXP = Path(__file__).resolve().parents[1]
sys.path[:0] = map(str, [EXP / "dive-order", EXP / "nose-axis", EXP.parent / "tools"])
import frame
import photographs
import s06

# Local seconds plus offset. Probable names on three tags without a table.
DAYS = {
    "2014-04-16": {"106a": ("5720", 0), "106b": ("5719", 12898)},
    "2014-04-24": {"114a": ("5979", 0), "114b": ("5987", 4286)},
    "2014-04-29": {"119a": ("6052", 0), "119b": ("5759", 1870.17)},
    "2015-03-02": {"061a": ("5719", -4986), "061b": ("5586", 0), "061c": ("5712", 3833.84)},
    "2015-03-19": {"078a": ("5151", 0), "078b": ("5133", 1224.22), "078c": ("6070", 2466.84)},
    "2015-03-31": {"090a": ("5560", 0), "090b": ("5151", 1449.80), "090c": ("6058", 4789)},
    "2015-04-01": {"091a": ("5759", 0), "091b": ("5726", 2011.47)},
    "2015-04-10": {"100a": ("5981", 0), "100b": ("5979", 2751)},
}
LIKELY = {"061a", "061c", "090c"}
WEAR = EXP / "behaviour-labels/deployments.csv"
AXES = EXP / "nose-axis/stays.csv"


def verify(path, digest):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(f"Wrong version of {path.name}")


def load(root):
    verify(WEAR, "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
    verify(AXES, "3a80c4d90513ccc16642bdf53dbbd928e5ab0654a81cfce4dc4714d8a4655c82")
    verify(root / "photos.xlsx", photographs.DIGEST)
    pins = {p: h for h, p in map(str.split, (EXP / "inputs.sha256").read_text().splitlines())}
    verify(root / "retag.csv", pins["retag.csv"])
    calls = defaultdict(list)
    with (root / "retag.csv").open(encoding="latin1") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if r["Focal"] and float(r["nClicks"]) >= 3 and 0 < float(r["Duration"]) < math.inf:
                t = float(r["TsTo"])
                calls[r["Tag"][-4:]].append((t, t + float(r["Duration"]), int(float(r["Focal"])), i))
    with WEAR.open() as f:
        wear = {r["tag"]: (int(r["on_whale_s"]) + 30, int(r["off_whale_s"]) - 30) for r in csv.DictReader(f)}
    records = {}
    for day, tags in DAYS.items():
        for key in tags:
            tag = f"sw{day[2:4]}_{key}"
            path = f"S06/{tag}prh10.mat"
            verify(root / path, pins[path])
            m = s06.loadmat(root / path, repair=("faults", "end"))
            m = frame.put_right(m, tag)
            assert m["fs"].item() == 10
            n = m["p"].size // 10
            p, pitch = (
                np.median(m[k].ravel()[: 10 * n].astype(float).reshape(n, 10), axis=1) for k in ("p", "pitch")
            )
            stay = np.zeros(n, int)
            for i, (start, end, _) in enumerate(frame.read(tag), 1):
                stay[math.ceil(start) : int(end)] = i
            lo, hi = wear[tag]
            hi = min(n, hi, 16346 if key == "078c" else n)
            intervals = [(lo, 6432, 0), (6432, hi, 11.23)] if key == "091a" else [(lo, hi, 0)]
            records[key] = [
                Segment(
                    a, b, delta, p, np.degrees(pitch), stay, [r for r in calls[key] if a <= r[0] and r[1] < b]
                )
                for a, b, delta in intervals
            ]
    return photographs.rows(root / "photos.xlsx"), records


def history(rows, day, ids):
    present = defaultdict(set)
    for r in rows:
        present[r["day"]].add(r["whale"])
    train = []
    for r in rows:
        d = r["day"]
        if not "2005" <= d < day or d in DAYS or set(ids) <= present[d]:
            continue
        if d == "2009-03-18" or "2010-02-03" <= d <= "2010-02-11" or d[:7] in ("2015-02", "2015-03"):
            continue
        if any(c in r["part"] for c in ("NNF", "ESCF", "ESF")):
            r = dict(r, part="F")
        train.append(r)
    joint = photographs.joint(train)
    for gap in (3, 161):
        votes = {w: [] for w in ids}
        for a, b, _, first, dt, _ in joint:
            if dt >= gap:
                if a in votes:
                    votes[a].append(first)
                if b in votes:
                    votes[b].append(not first)
        yield [(sum(x), len(x)) for x in votes.values()]


def rise(p):
    return p[-5:].mean() - p[:5].mean() >= 1


@dataclass
class Segment:
    lo: int
    hi: int
    offset: float
    p: np.ndarray
    pitch: np.ndarray
    stay: np.ndarray
    calls: list

    def tilt(self, start, end):
        k = self.stay[start:end]
        x = self.pitch[start:end]
        if not k[0] or not np.all(k == k[0]) or not np.isfinite(x).all():
            return None
        down = x <= -10
        return bool(np.any(down[:-2] & down[1:-1] & down[2:]))

    def age(self, t):
        p = self.p[max(self.lo, t - 600) : t]
        stop = np.flatnonzero(~(p < 10))
        return len(p) - int(stop[-1]) - 1 if stop.size else len(p)

    def cue(self, t, shift, own=0):
        marks = [(a, who, i) for a, b, who, i in self.calls if t - 50 <= a + shift and b + shift < t - 1]
        if {m[1] for m in marks} != {own}:
            return False, ()
        u = math.floor(min(marks)[0] + shift) - round(shift)
        clean = u - 10 >= self.lo and u <= self.hi and not rise(self.p[u - 10 : u])
        return bool(clean), tuple(m[2] for m in marks)

    def events(self, t):
        hits = np.flatnonzero((self.p[t - 1 : t + 299] < 10) & (self.p[t : t + 300] >= 10))
        deep = {}
        for dt in hits.tolist():
            u = t + dt
            if self.p[u : u + 30].min() >= 10 and self.p[u : u + 60].max() >= 30:
                deep[dt] = self.tilt(u, u + 10)
        return (int(hits[0]) if hits.size else None), deep


def possible(events):
    times = []
    for dt, tilt in events.items():
        if tilt is not False:
            times.append(dt)
        if tilt:
            return times
    return times + [None]


def winner(a, b):
    if a is None and b is None:
        return "neither"
    if a is not None and b is not None and abs(a - b) <= 5:
        return "close"
    return 0 if b is None or (a is not None and a < b) else 1


def trials(day, pair, segments, votes, delta, scan=False):
    shifts = [DAYS[day][k][1] + s.offset + i * delta for i, (k, s) in enumerate(zip(pair, segments))]
    start = max(s.lo + round(z) for s, z in zip(segments, shifts))
    end = min(s.hi + round(z) for s, z in zip(segments, shifts))
    prior = [Fraction(w + 1, n + 2) for w, n in votes]
    ticks = range(math.ceil((start + 60) / 60) * 60, end + 1, 60)
    if scan:
        # b + shift < t-1 and a + shift >= t-50 for either recorder.
        ticks = sorted(
            {
                t
                for s, z in zip(segments, shifts)
                for a, endmark, who, _ in s.calls
                if not who
                for t in range(
                    max(start + 60, math.floor(endmark + z + 1) + 1), min(end, math.floor(a + z + 50)) + 1
                )
            }
        )
    for t in ticks:
        local = [t - round(z) for z in shifts]
        ages = [s.age(u) for s, u in zip(segments, local)]
        if min(ages) < 60:
            continue
        pre = [s.tilt(u - 60, u) for s, u in zip(segments, local)]
        ranks = [v + Fraction(age, 1200) for v, age in zip(prior, ages)]
        b = int(ranks[1] > ranks[0])
        problem = (
            "rise"
            if any(rise(s.p[u - 60 : u]) for s, u in zip(segments, local))
            else "axis"
            if None in pre
            else "tilt"
            if any(pre)
            else ""
        )
        censored = any(age == u - s.lo and age < 600 for age, u, s in zip(ages, local, segments))
        strict = (
            not censored
            and not LIKELY.intersection(pair)
            and all(n for _, n in votes)
            and prior[b] > prior[1 - b]
        )
        clean, marks = segments[b].cue(t, shifts[b])
        flags = {
            "flip": clean,
            "raw": bool(marks),
            "earlier": segments[b].cue(t - 60, shifts[b])[0],
            "own": segments[b].cue(t, shifts[b], 1)[0],
        }
        complete = end >= t + 360 and all(
            np.isfinite(s.p[u : u + 360]).all() for s, u in zip(segments, local)
        )
        reason = (
            "tie"
            if ranks[0] == ranks[1]
            else "no_table"
            if pair[b] in LIKELY
            else "short"
            if not complete
            else ""
        )
        r = dict(
            day=day,
            pair=pair,
            t=t,
            pre=problem,
            reason=reason,
            ages=ages,
            censored=censored,
            prior=prior,
            b=b,
            strict=strict,
            marks=marks,
            **flags,
        )
        if scan:
            r["outside"] = [
                (k, i)
                for k, s, z in zip(pair, segments, shifts)
                for a, c, who, i in s.calls
                if not who and t - 50 <= a + z and c + z < t - 1
            ]
        if complete:
            crossings, deep = zip(*(s.events(u) for s, u in zip(segments, local)))
            orders = {winner(x, y) for x, y in product(*map(possible, deep))}
            r.update(
                crossings=crossings,
                deep=deep,
                first=winner(*crossings),
                pressure=winner(*(next(iter(d), None) for d in deep)),
                orders=orders,
                sustained=next(iter(orders)) if len(orders) == 1 else "disputed",
            )
        yield r


def score(label, rows, endpoint="sustained", acoustic=True):
    tally = Counter()
    seen = set()
    for r in rows:
        tally["windows"] += 1
        if r["pre"] and (endpoint != "pressure" or r["pre"] == "rise"):
            tally[r["pre"]] += 1
            continue
        if r["reason"] and (acoustic or r["reason"] != "no_table" or "deep" not in r):
            tally[r["reason"]] += 1
            continue
        tally["issued"] += 1
        tally["strict"] += r["strict"]
        tally["censored"] += r["censored"]
        tally["cued"] += r["flip"]
        tally["outside_only"] += r["raw"]
        tally["tilt_unknown"] += any(None in d.values() for d in r["deep"])
        if endpoint == "sustained" and r["flip"]:
            gains = [0 if isinstance(w, str) else 1 if w != r["b"] else -1 for w in r["orders"]]
            tally["min_gain"] += min(gains)
            tally["max_gain"] += max(gains)
        w = r[endpoint]
        if isinstance(w, str):
            tally[w] += 1
            tally["flip_" + w] += r["flip"]
            continue
        tally["resolved"] += 1
        dt = {
            "sustained": possible(r["deep"][w])[0],
            "first": r["crossings"][w],
            "pressure": next(iter(r["deep"][w]), None),
        }[endpoint]
        seen.add((r["pair"][w], r["t"] + dt))
        tally["base"] += w == r["b"]
        for rule in ("flip", "raw", "earlier", "own"):
            tally[rule + "_changes"] += r[rule]
            tally[rule + "_hits"] += w == (r["b"] ^ r[rule])
        for rule in ("ages", "prior"):
            x, y = r[rule][w], r[rule][1 - w]
            tally[rule] += (x > y) + 0.5 * (x == y)
    print(label, dict(tally), "winning tag-crossings", len(seen))
    return tally


def run(root):
    rows, records = load(root)
    batches = defaultdict(list)
    scan = []
    shifted = defaultdict(list)
    for day, tags in DAYS.items():
        for pair in combinations(tags, 2):
            main, wide = history(rows, day, [tags[k][0] for k in pair])
            print(day, pair, main, wide)
            for seg in product(*(records[k] for k in pair)):
                scan.extend(trials(day, pair, seg, main, 0, scan=True))
                for shift in (-5, 5):
                    shifted[shift].extend(trials(day, pair, seg, main, shift, scan=True))
                for label, votes, delta in (
                    ("main", main, 0),
                    ("wide", wide, 0),
                    ("minus", main, -5),
                    ("plus", main, 5),
                ):
                    batches[label].extend(trials(day, pair, seg, votes, delta))
    for day in DAYS:
        group = [r for r in scan if r["day"] == day]
        print(
            "scan",
            day,
            len(group),
            len({i for r in group for _, i in r["outside"]}),
            Counter((r["pre"], r["reason"], r["raw"], r.get("pressure"), r.get("sustained")) for r in group),
        )
    for delta, rows_at_offset in [(0, scan), *shifted.items()]:
        changes = [r for r in rows_at_offset if not r["pre"] and not r["reason"] and r["flip"]]
        print("all seconds", delta, Counter((r["pair"], r["first"], r["sustained"]) for r in changes))
        if not delta:
            for r in changes:
                print("switch", r["pair"], r["t"], r["ages"], r["b"], r["marks"], r["crossings"])
            for r in scan:
                if r["raw"] and r.get("pressure") in (0, 1):
                    print("pressure rival", r)
    score("scan", scan)
    score("scan pressure", scan, "pressure")
    main = batches["main"]
    score("no table required", main, acoustic=False)
    score("strict first", [r for r in main if r["strict"]], "first")
    print(
        "first vs sustained",
        Counter((r["first"], r["sustained"]) for r in main if not r["pre"] and not r["reason"]),
    )
    print(
        "unknown pre",
        Counter((r["pressure"], r["sustained"]) for r in main if r["pre"] == "axis" and not r["reason"]),
    )
    for k, batch in batches.items():
        score(k, batch)
    for k in ("first", "pressure"):
        score(k, main, k)
    score("named", [r for r in main if not LIKELY.intersection(r["pair"])])
    score("strict", [r for r in main if r["strict"]])
    counts = {d: score(d, [r for r in main if r["day"] == d])["resolved"] for d in DAYS}
    largest = max(counts, key=counts.get)
    score("omit " + largest, [r for r in main if r["day"] != largest])
    for r in main:
        if r["raw"] or (not r["pre"] and not r["reason"] and (r["strict"] or r["first"] != "neither")):
            print("case", r)
    for k, t in (("090a", 13515), ("119b", 7694 - 1870)):
        s = records[k][0]
        p = s.p[t : s.hi]
        end = next((i for i, x in enumerate(p) if x < 10), len(p))
        print("excursion", k, t, end, "max", max(p[:end]), "tilt", s.tilt(t, t + 10))
    return main


if __name__ == "__main__":
    run(Path(sys.argv[1]))
