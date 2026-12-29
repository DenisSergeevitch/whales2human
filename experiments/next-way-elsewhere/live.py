#!/usr/bin/env python3
"""Does the way of the whales around it foretell where a hunting whale goes in the next two minutes, away from Blake Escarpment?

  live.py fetch CLICKS             download the 32 click tables of T-2986, 0.8 GB, and check them
  live.py build CLICKS OUT         follow the whales forward in time, one table of forecasts for each recorder. Also cuts recordings off to see that nothing looks ahead
  live.py count OUT                how many forecasts there are. Prints no movement
  live.py dev OUT                  Blake Escarpment only: the numbers the rules were chosen on
  live.py sim                      the whole path on made-up clicks
  live.py gate OUT                 what the test can find: the true relation is taken out and another one planted
  live.py score OUT                the planned score (plan.md)

Every rule stands in words in plan.md."""
import bisect
import csv
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import datetime
import gzip
import hashlib
import pathlib
import sys
import urllib.request

import numpy as np
from scipy.stats import t as student

HERE = pathlib.Path(__file__).resolve().parent
TABLES = HERE.parent / "whale-minutes"
NAMES = [r["recorder"] for r in csv.DictReader(open(TABLES / "recorders.csv"))]
BIN, WIDE, FEW, LEAST_APART = 30.0, 2.5, 10, 5.0    # s; degrees each side of a direction; clicks in 30 s; degrees between two directions
JUMP, HIGH = 4.0, 60.0                              # degrees a direction may move in 30 s; greatest height above the horizon
BACK, AHEAD = 8, 4                                  # half minutes looked back and ahead
CLOSE, EVEN = 0.3, 0.5                               # s; least share of intervals like the one before
COPY = 0.25                                         # a neighbour repeats fewer of the clicks at one delay
APART = 12.0                                        # degrees between the whale and a neighbour in every half minute both have
FIT = 70                                            # % of loud clicks that fit the array
MOST = 4.0                                          # degrees a minute; faster drifts are set to this
EDGE = 1e-6                                         # bearings come in steps of 0.1 degrees, so many distances lie on a limit: they count as inside
OLDER = (240.0, 5400.0)                             # s before the forecast: whales of earlier recordings
DEVELOPMENT = "Blake Escarpment"
FAMILIES = {"seven other places": ("Virginia Canyons", "Savannah Deep", "Cape Hatteras", "Wilmington", "Jacksonville", "Gulf of Maine, second site", "Charleston Bump"),
            "Northeast Channel": ("Northeast Channel",)}
SEEN = {"Savannah Deep": ("20181130", "20190424", "20190801", "20200412", "20200817"), "Wilmington": ("20200511",),
        "Charleston Bump": ("20200808",)}            # dates away from Blake with a forecast in T-1254 or T-1522: left out
HATTERAS_DOUBT = ("HAT2018-381", "HAT2019-378")     # one leans, one has two hydrophones swapped
ALONE, TOGETHER = (0.113, 0.269), (0.111, 0.240, 0.380, -0.162)    # last, long; and way, spin. Fitted at Blake Escarpment
HALF = TOGETHER[2] / 2                              # half of the slope at Blake Escarpment
RIDGE, DRAWS, AWAY = 1.0, 999, (3, 30)              # weight of "no common way", in neighbours; draws of borrowed neighbours; days they are taken from
CLICKS = "https://github.com/lemonleks/whales2human/releases/download/whale-minutes/"


def turn(a, b):
    return (a - b + 180) % 360 - 180


# ---------------------------------------------------------------- following whales forward
def directions(b):
    """Directions from which at least FEW clicks came in one half minute, busiest first: bearing, clicks (as a mask)"""
    out, free = [], np.ones(len(b), bool)
    while free.sum() >= FEW:
        x = np.sort(b[free]); y = np.r_[x, x + 360]
        n = np.searchsorted(y, x + 2 * WIDE + EDGE, "right") - np.arange(len(x))
        i = int(np.argmax(n))
        if n[i] < FEW: break
        middle = float(np.median(y[i:i + n[i]]))
        near = free & (abs(turn(b, middle)) <= WIDE + EDGE)
        if near.sum() < FEW: break
        middle = middle + float(np.median(turn(b[near], middle)))
        out.append((turn(middle, 0.0), near))
        free &= abs(turn(b, middle)) > LEAST_APART + EDGE
    return out


def follow(t, b, loud, bins):
    """Tracks, each {half minute: bearing} and the times of its clicks. Half minute k only uses what came before its end."""
    tracks = []
    for k in range(bins):
        m = np.flatnonzero((t >= k * BIN) & (t < (k + 1) * BIN))
        found = directions(b[m])
        pairs = []
        for i, tr in enumerate(tracks):
            gap = k - tr["last"]
            if gap <= 2:
                pairs += [(round(abs(turn(found[j][0], tr["way"][tr["last"]])), 6), i, j) for j in range(len(found))]
        used, taken = set(), set()
        for d, i, j in sorted(pairs):
            if d <= JUMP * (k - tracks[i]["last"]) and i not in used and j not in taken:
                used.add(i); taken.add(j)
                tracks[i]["way"][k] = found[j][0]; tracks[i]["last"] = k; tracks[i]["t"].append((t[m[found[j][1]]], loud[m[found[j][1]]]))
        for j in range(len(found)):
            if j not in taken: tracks.append(dict(way={k: found[j][0]}, last=k, t=[(t[m[found[j][1]]], loud[m[found[j][1]]])]))
    return tracks


def steady(t, loud):
    """Usual interval and the share of intervals within a fifth of the one before. Of clicks less than CLOSE apart only the loudest counts:
    the others are echoes off the ground and pulses of the same click."""
    keep = []
    for i in np.lexsort((t, -loud)):
        j = bisect.bisect_left(keep, t[i])
        if (j == 0 or t[i] - keep[j - 1] >= CLOSE) and (j == len(keep) or keep[j] - t[i] >= CLOSE): keep.insert(j, t[i])
    g = np.diff(keep); pair = (g[1:] < 3) & (g[:-1] < 3); g3 = g[g < 3]
    if len(g3) < 15 or pair.sum() < 10: return np.nan, 0.0
    return float(np.median(g3)), float(np.mean(abs(g[1:][pair] / g[:-1][pair] - 1) < 0.2))


def rhythmic(clicks):
    """Clicks like those of a hunting whale"""
    usual, share = steady(*(np.concatenate(x) for x in zip(*clicks)))
    return CLOSE + 0.05 <= usual <= 2 and share >= EVEN


def copies(a, b):
    """Greatest share of the clicks of the rarer track that has a click of the other at one fixed delay (10 ms) within a second"""
    a, b = (a, b) if len(a) <= len(b) else (b, a)
    lo, hi = np.searchsorted(b, a - 1), np.searchsorted(b, a + 1)
    lags = np.array([(y - x, i) for i, (x, p, q) in enumerate(zip(a, lo, hi)) for y in b[p:q]])
    if not len(lags): return 0.0
    lags = lags[np.argsort(lags[:, 0], kind="stable")]; n = np.searchsorted(lags[:, 0], lags[:, 0] + 0.01, "right") - np.arange(len(lags))
    return max(len(set(lags[i:i + k, 1])) for i, k in enumerate(n) if k == n.max() or k >= COPY * len(a)) / len(a)


def drift(way, first, end, least):
    """Degrees a minute: straight line through the bearings of the half minutes first to end - 1. NaN with fewer than least"""
    k = np.array([i for i in range(first, end) if i in way])
    if len(k) < least: return np.nan
    a = np.unwrap(np.radians([way[i] for i in k])); s = (k - k.mean()) * BIN / 60
    return float(np.clip(np.degrees((s * a).sum() / (s * s).sum()), -MOST, MOST))


def recording(t, b, loud, end):
    """Forecast rows and, for later recordings, the drift and bearing of every whale over the whole recording"""
    bins = int(end // BIN); tracks = follow(t, b, loud, bins); rows = []
    for c in range(4, bins - AHEAD + 1, 4):
        past = []
        for tr in tracks:
            way = {k: a for k, a in tr["way"].items() if c - BACK <= k < c}
            if len(way) < 3 or max(way) < c - 2: continue
            clicks = [(x[m], y[m]) for x, y in tr["t"] for m in [(x >= (c - BACK) * BIN) & (x < c * BIN)]]
            if not rhythmic(clicks): continue
            past.append((tr, way, drift(way, c - BACK, c, 3), np.concatenate([x for x, _ in clicks])))
        for tr, way, long, mine in past:
            last = drift(way, c - 4, c, 3)
            if c - 1 not in way or np.isnan(last): continue
            near = []
            for other, w, d, theirs in past:
                both = [abs(turn(way[k], w[k])) for k in way if k in w]
                if other is not tr and len(both) >= 2 and min(both) >= APART - EDGE and copies(mine, theirs) < COPY: near.append((w[max(w)], d))
            if not near: continue
            rows.append((c, way[c - 1], last, long, drift(tr["way"], c, c + AHEAD, 3), near))
    whole = [(tr["way"][max(tr["way"])], drift(tr["way"], 0, bins, 4)) for tr in tracks if len(tr["way"]) >= 4 and rhythmic(tr["t"])]
    return rows, [x for x in whole if x[1] == x[1]]


def blind(t, b, loud, end, rng):
    """Does a forecast stay the same when the recording is cut off at its moment? True or False for one forecast, None if there is none"""
    rows, _ = recording(t, b, loud, end)
    if not rows: return None
    c = rows[rng.integers(len(rows))][0]; cut = t < c * BIN; fake = np.r_[t[cut], c * BIN + np.sort(rng.uniform(0, 120, 600))]
    again, _ = recording(fake, np.r_[b[cut], rng.uniform(-180, 180, 600)], np.r_[loud[cut], rng.uniform(5, 30, 600)], c * BIN + 120)
    pick = lambda x: [(y[1:4], y[5]) for y in x if y[0] == c]
    return pick(rows) == pick(again)


def seconds(name):
    return datetime.datetime.strptime(name[:15], "%Y%m%dT%H%M%S").replace(tzinfo=datetime.timezone.utc).timestamp()


def opened(path):
    return gzip.open(path, "rt") if str(path).endswith(".gz") else open(path)


def pinned(path, key):
    if hashlib.sha256(path.read_bytes()).hexdigest() != {r["file"]: r["sha256"] for r in csv.DictReader(open(HERE / "inputs.csv"))}[key]: raise SystemExit(f"{key}: not the file in inputs.csv")
    return path


def fetch(clicks):
    folder = pathlib.Path(clicks); folder.mkdir(parents=True, exist_ok=True)
    def one(name):
        path = folder / f"{name}.parquet"
        if not path.exists(): path.write_bytes(urllib.request.urlopen(CLICKS + path.name, timeout=300).read())
        pinned(path, path.name)
    with ThreadPoolExecutor(6) as pool: list(pool.map(one, NAMES))


def tables(clicks, name):
    """The recordings of one recorder that count: name, length, and time, bearing and loudness of every click"""
    import pyarrow.parquet as pq
    path = pinned(pathlib.Path(clicks) / f"{name}.parquet", f"{name}.parquet"); pinned(TABLES / f"recordings/{name}.csv.gz", f"recordings/{name}.csv.gz")
    fit = {r["recording"]: float(r["seconds"]) for r in csv.DictReader(opened(TABLES / f"recordings/{name}.csv.gz")) if r["fit"] and float(r["fit"]) >= FIT}
    kind = {r["day"]: r["kind"] for r in csv.DictReader(open(pinned(TABLES / "days.csv", "days.csv"))) if r["recorder"] == name}
    held = {r["recording"] for r in csv.DictReader(open(HERE.parent / "silent-neighbour/left-out.csv")) if r["recorder"] == name}   # coda-like runs, as in T-3112
    held |= {r["path"].split(".")[-2] for r in csv.DictReader(open(HERE.parent / "adeon-coupling-files.csv"))                       # kept closed by T-1545
             if r["split"] == "held" and name.startswith(r["site"]) and name.endswith(r["path"].split("AMAR")[-1][:3])}
    closed = {r["day"] for r in csv.DictReader(open(HERE / "closed-days.csv"))} if name in ("2022", "2023", "2024") else ()            # kept closed by T-1863
    d = pq.read_table(path, columns=["recording", "second", "bearing", "height", "loud"])
    r = d["recording"].combine_chunks(); names = np.array(r.dictionary.to_pylist()); r = r.indices.to_numpy()
    t, b, h, l = (d[x].to_numpy() for x in ("second", "bearing", "height", "loud"))
    good = np.isfinite(b) & (h <= HIGH); r, t, b, l = r[good], t[good].astype(float), np.round(b[good].astype(float), 1), l[good].astype(float)
    order = np.lexsort((t, r)); r, t, b, l = r[order], t[order], b[order], l[order]
    for i in np.unique(r):
        rec = str(names[i])
        if rec not in fit or kind.get(rec[:8]) == "other" or rec in held or rec[:8] in closed: continue
        a, z = np.searchsorted(r, i), np.searchsorted(r, i, "right")
        yield rec, fit[rec], t[a:z], b[a:z], l[a:z]


def build(clicks, out, name):
    rows, whole, fit, rng, same = [], {}, {}, np.random.default_rng(1), []
    for rec, fit[rec], t, b, l in tables(clicks, name):
        x, w = recording(t, b, l, fit[rec])
        if x and len(same) < 40: same.append(blind(t, b, l, fit[rec], rng))
        rows += [(rec, *y) for y in x]
        if w: whole[rec] = w
    starts = sorted(whole, key=seconds)
    when = np.array([seconds(s) for s in starts])
    with gzip.GzipFile(pathlib.Path(out) / f"{name}.csv.gz", "w", mtime=0) as f:
        f.write(b"recording,half_minute,bearing,last,long,next,neighbours,older\n")
        for rec, c, way, last, long, nxt, near in rows:
            now = seconds(rec) + c * BIN
            old = [x for s, u in zip(starts, when) if now - u <= OLDER[1] and u + fit[s] <= now - OLDER[0] for x in whole[s]] if len(when) else []
            say = lambda x: ";".join(f"{p:.3f}:{q:.4f}" for p, q in x)
            f.write(f"{rec},{c},{way:.3f},{last:.4f},{long:.4f},{'' if nxt != nxt else format(nxt, '.4f')},{say(near)},{say(old)}\n".encode())
    return (f"{name}: {len(rows)} forecasts, {len({x[0] for x in rows})} recordings. Cut off at the moment of the forecast and followed by noise, {sum(same)} of {len(same)} stay the same")


# ---------------------------------------------------------------- reading the forecasts
def load(out, places=None):
    """Every forecast with an outcome or not, as a list of dicts. Of two recorders at one place only the earlier one counts on a shared date."""
    where = {r["recorder"]: r["place"] for r in csv.DictReader(open(TABLES / "recorders.csv"))}
    first = {n: min(r["recording"][:8] for r in csv.DictReader(opened(TABLES / f"recordings/{n}.csv.gz"))) for n in where}
    dates = {n: {r["recording"][:8] for r in csv.DictReader(opened(TABLES / f"recordings/{n}.csv.gz"))} for n in where}
    rows, pairs = [], lambda x: [tuple(map(float, y.split(":"))) for y in x.split(";") if y]
    for n, place in where.items():
        if places and place not in places: continue
        shadow = set().union(*[dates[m] for m in where if where[m] == place and (first[m], m) < (first[n], n)] or [set()])
        for r in csv.DictReader(opened(pathlib.Path(out) / f"{n}.csv.gz")):
            if r["recording"][:8] in shadow or r["recording"][:8] in SEEN.get(place, ()): continue
            day = datetime.date(int(r["recording"][:4]), int(r["recording"][4:6]), int(r["recording"][6:8])); iso = day.isocalendar()
            rows.append(dict(recorder=n, place=place, recording=r["recording"], day=day, week=f"{place} {iso[0]}-{iso[1]:02d}", c=int(r["half_minute"]),
                             bearing=float(r["bearing"]), last=float(r["last"]), long=float(r["long"]), next=float(r["next"] or "nan"),
                             near=pairs(r["neighbours"]), older=pairs(r["older"])))
    return rows


def count(out):
    rows = load(out)
    for place in sorted({r["place"] for r in rows}):
        x = [r for r in rows if r["place"] == place]; y = [r for r in x if r["next"] == r["next"]]
        wide = [r for r in y if all(np.cos(np.radians(r["bearing"] - a)) < 0 for a, _ in r["near"])]
        weeks = np.unique([r["week"] for r in y], return_counts=True)[1] if y else np.zeros(0)
        print(f"{place:28s} {len(x):5d} forecasts, {len(y):5d} with an outcome, {len({r['recording'] for r in y}):4d} recordings, {len({r['day'] for r in y}):4d} days, "
              f"{len(weeks):3d} weeks worth {weeks.sum() ** 2 / max((weeks ** 2).sum(), 1):5.1f}, {len(wide):4d} with all neighbours more than 90 degrees away, {sum(bool(r['older']) for r in y):4d} with older whales")


# ---------------------------------------------------------------- the score
def padded(lists):
    """Bearings and drifts of whales as two rectangular arrays, NaN where there is none"""
    wide = max([len(x) for x in lists] + [1]); a = np.full((len(lists), wide), np.nan); d = a.copy()
    for i, x in enumerate(lists):
        for j, (p, q) in enumerate(x): a[i, j], d[i, j] = p, q
    return a, d


def common(bearing, a, d):
    """Drift that a whale at this bearing would have if it swam the common way of the whales at a with drifts d. A way (east, north) of
    speed one moves a whale at bearing x by (-sin x, cos x) times it. Least squares, with RIDGE for no common way."""
    x, y, z = -np.sin(np.radians(a)), np.cos(np.radians(a)), np.nan_to_num(d); x, y = np.nan_to_num(x), np.nan_to_num(y)
    p, q, r = (x * x).sum(1) + RIDGE, (x * y).sum(1), (y * y).sum(1) + RIDGE; u, v = (x * z).sum(1), (y * z).sum(1); k = p * r - q * q
    return -np.sin(np.radians(bearing)) * (r * u - q * v) / k + np.cos(np.radians(bearing)) * (p * v - q * u) / k


def round_and_round(a, d):
    """The same if the recorder turns: every whale drifts alike, wherever it is"""
    return np.nansum(d, 1) / (np.isfinite(d).sum(1) + RIDGE)


def slope(y, x, given, unit):
    """Slope of y on x beside the columns of given, 95% interval from leaving out one unit at a time, p two-sided, units and what they are worth"""
    u, i = np.unique(unit, return_inverse=True); X = np.column_stack([x] + given)
    A = np.zeros((len(u), X.shape[1], X.shape[1])); B = np.zeros((len(u), X.shape[1]))
    np.add.at(A, i, X[:, :, None] * X[:, None, :]); np.add.at(B, i, X * y[:, None])
    solve = lambda a, b: np.linalg.lstsq(a, b, rcond=None)[0][0]
    full = solve(A.sum(0), B.sum(0)); left = np.array([solve(A.sum(0) - A[g], B.sum(0) - B[g]) for g in range(len(u))])
    Z = X[:, 1:]; rest = x - Z @ np.linalg.lstsq(Z, x, rcond=None)[0]; weight = np.bincount(i, rest * rest); worth = weight.sum() ** 2 / (weight ** 2).sum()
    error = np.sqrt((len(u) - 1) / len(u) * ((left - left.mean()) ** 2).sum()); free = max(worth - 1, 1)
    half = student.ppf(0.975, free) * error
    return full, full - half, full + half, 2 * student.sf(abs(full) / error, free), len(u), worth


class Table:
    def __init__(self, rows):
        rows = [r for r in rows if r["next"] == r["next"]]; self.rows = rows
        for k in ("bearing", "last", "long", "next"): setattr(self, k, np.array([r[k] for r in rows]))
        self.week, self.recording, self.recorder = (np.array([r[k] for r in rows]) for k in ("week", "recording", "recorder"))
        self.day = np.array([r["day"].toordinal() for r in rows]); self.a, self.d = padded([r["near"] for r in rows]); self.own = [self.last, self.long]
        self.way = common(self.bearing, self.a, self.d); self.spin = round_and_round(self.a, self.d)
        self.older = np.array([bool(r["older"]) for r in rows]); self.past = common(self.bearing, *padded([r["older"] for r in rows]))
        self.pool = common(self.bearing, *padded([r["near"] + r["older"] for r in rows]))

    def part(self, keep):
        return Table([r for r, k in zip(self.rows, keep) if k])

    def borrowed(self, rng, same_day=False):
        """The common way of the neighbours of another recording of this recorder: 3 to 30 days away, or of the same day"""
        take = np.full(len(self.rows), -1)
        for n in np.unique(self.recorder):
            mine = np.flatnonzero(self.recorder == n); recs, at = np.unique(self.recording[mine], return_index=True); days = self.day[mine[at]]
            members = {r: mine[self.recording[mine] == r] for r in recs}
            for r, day in zip(recs, days):
                gap = abs(days - day); ok = (gap == 0) & (recs != r) if same_day else (gap >= AWAY[0]) & (gap <= AWAY[1])
                if ok.any(): take[members[r]] = rng.choice(members[rng.choice(recs[ok])], len(members[r]))
        a, d = self.a[take].copy(), self.d[take].copy(); d[(take < 0)[:, None] | (abs(turn(a, self.bearing[:, None])) < APART)] = np.nan
        a[np.isnan(d)] = np.nan
        return common(self.bearing, a, d), round_and_round(a, d), (take >= 0) & np.isfinite(d).any(1)


def say(name, s):
    print(f"  {name:62s} {s[0]:+.3f} ({s[1]:+.3f} to {s[2]:+.3f})  p {s[3]:.4f}  {s[4]} units worth {s[5]:.1f}")


def heaviest(y, given, unit):
    """The unit with the most weight in slope()"""
    u, i = np.unique(unit, return_inverse=True); Z = np.column_stack(given)
    return u[np.argmax(np.bincount(i, (y - Z @ np.linalg.lstsq(Z, y, rcond=None)[0]) ** 2))]


def quick(y, x, given):
    return np.linalg.lstsq(np.column_stack([x] + given), y, rcond=None)[0][0]


def across(rows):
    return np.array([all(np.cos(np.radians(r["bearing"] - a)) < 0 for a, _ in r["near"]) for r in rows])


def dev(out):
    T = Table(load(out, (DEVELOPMENT,))); print(f"{DEVELOPMENT}: {len(T.next)} forecasts in {len(set(T.recording))} recordings")
    say("way of the neighbours, beside its own drift and a turn", slope(T.next, T.way, T.own + [T.spin], T.week)); report(T)
    print("  last and long alone", np.linalg.lstsq(np.column_stack(T.own), T.next, rcond=None)[0].round(3), " last, long, way, spin",
          np.linalg.lstsq(np.column_stack(T.own + [T.way, T.spin]), T.next, rcond=None)[0].round(3))


def world(rng, recordings, shared=0.0, turning=0.0, jitter=0.0, tilting=0.0):
    """Forecasts from clicks made up here, through the same tracker. In each recording three to five whales within 100 degrees, 1.5 to 5 km away and 300 to 700 m above.
    Each has a way of its own, 0.28 m/s on an axis, and wanders by 0.6 m/s over 80 s. shared: m/s that all have alike. turning, tilting: degrees a minute, steady
    in a recording. Each recording draws its own around zero, with these standard deviations. jitter: degrees that all bearings are wrong by for some 40 s"""
    wave = lambda n, over: np.convolve(rng.normal(0, 1, n + 6 * over), np.exp(-np.arange(5 * over) / over) * (2 / over) ** 0.5, "full")[5 * over:5 * over + n]
    rows = []
    for n in range(recordings):
        end = 840; s = np.arange(end); many = rng.integers(3, 6); middle, lean = rng.uniform(0, 2 * np.pi, 2); clicks = []
        common = rng.normal(0, shared, 2) if shared else np.zeros(2); turned = rng.normal(0, turning) * s / 60 + jitter * wave(end, 40); tilt = rng.normal(0, tilting) * (s - end / 2) / 60
        for i in range(many):
            x, r, up = middle + np.radians(rng.uniform(-50, 50)), rng.uniform(1500, 5000), rng.uniform(300, 700)
            at = r * np.array([np.cos(x), np.sin(x)]) + np.cumsum(np.c_[0.6 * wave(end, 80), 0.6 * wave(end, 80)] + rng.normal(0, 0.28, 2) + common, 0)
            a = np.arctan2(at[:, 1], at[:, 0]); b = np.degrees(a) + turned + tilt * up / np.hypot(*at.T) * np.sin(a - lean) + 0.7 * wave(end, 20)
            t = np.cumsum(rng.normal(rng.uniform(0.6, 1.1), 0.04, 1500)); t = t[(t < end - 1) & (rng.random(1500) < 0.85)]
            clicks.append(np.c_[t, b[t.astype(int)] + rng.normal(0, 0.7, len(t)), np.full(len(t), 15.0 + i)])
        c = np.concatenate(clicks); c = c[np.argsort(c[:, 0])]
        for k, way0, last, long, nxt, near in recording(c[:, 0], turn(c[:, 1], 0), c[:, 2], end)[0]:
            rows.append(dict(recorder="made up", place="made up", recording=f"{n}", day=datetime.date(2000, 1, 1) + datetime.timedelta(n), week=f"{n // 8}", c=k,
                             bearing=way0, last=last, long=long, next=nxt, near=near, older=[]))
    return rows


WORLDS = {"ways of their own only": {}, "a shared way, 0.33 m/s": dict(shared=0.33), "a recorder that turns, 0.4 degrees a minute": dict(turning=0.4), "bearings that jitter together, 1 degree": dict(jitter=1.0),
          "a recorder that tilts, 1 degree a minute": dict(tilting=1.0), "a recorder that tilts, 3 degrees a minute": dict(tilting=3.0), "a shared way and jitter": dict(shared=0.33, jitter=1.0)}


def made_up(name):
    T = Table(world(np.random.default_rng(11), 640, **WORLDS[name])); own = np.linalg.lstsq(np.column_stack(T.own), T.next, rcond=None)[0]
    return name, len(T.next), own, slope(T.next, T.way, T.own + [T.spin], T.week), slope(T.next, T.way, T.own, T.week)


def sim():
    with ProcessPoolExecutor(6) as pool:
        for name, n, own, two, one in pool.map(made_up, WORLDS):
            print(f"{name}: {n} forecasts, last and long alone {own.round(2)}"); say("way, beside its own drift and a turn (the score)", two); say("way, beside its own drift only", one)


def verdict(s):
    return "yes" if s[1] > 0 else "weaker" if s[2] < HALF else "uncertain"


def try_out(task):
    """How often each reading comes, if the slope were the one planted. The true relation is taken out first, what is left is mirrored or not by a coin for every week"""
    out, name, places, without, planted, tries = task
    T = Table(load(out, places)); given = np.column_stack(T.own + [T.way, T.spin]); fit = np.linalg.lstsq(given, T.next, rcond=None)[0]; rest = T.next - given @ fit
    base = np.column_stack(T.own) @ ALONE; keep = np.ones(len(rest), bool); u, i = np.unique(T.week, return_inverse=True)
    if without: keep = T.week != heaviest(T.way, T.own + [T.spin], T.week)
    rng = np.random.default_rng(7); out = dict(yes=0, weaker=0, uncertain=0); inside = failed = 0
    for _ in range(tries):
        y = base + planted * T.way + rest * rng.choice([-1, 1], len(u))[i]
        s = slope(y[keep], T.way[keep], [x[keep] for x in T.own] + [T.spin[keep]], T.week[keep]); failed += not np.isfinite(s[:3]).all(); out[verdict(s)] += 1; inside += s[1] <= planted <= s[2]
    return f"  {name:58s} planted {planted:.2f}: yes {out['yes'] / tries:4.0%}, less than half of Blake {out['weaker'] / tries:4.0%}, too uncertain {out['uncertain'] / tries:4.0%}. The interval holds the planted slope in {inside / tries:.0%}, no number in {failed}"


def gate(out, tries=400):
    seven = FAMILIES["seven other places"]; tasks = [(out, f"{n}{', without the heaviest week' if w else ''}", p, w, x, tries)
             for n, p, w in (("seven other places", seven, False), ("seven other places", seven, True), ("the same without Virginia Canyons", seven[1:], False), ("Northeast Channel", FAMILIES["Northeast Channel"], False))
             for x in (0, 0.1, HALF, 0.25, TOGETHER[2])]
    with ProcessPoolExecutor(6) as pool: print("\n".join(pool.map(try_out, tasks)))


def gain(T, draws=2000, seed=3):
    """Less squared error than its own drift alone, in per cent, with the numbers of Blake Escarpment. 95% from drawing weeks"""
    a = (T.next - np.column_stack(T.own) @ ALONE) ** 2; b = (T.next - np.column_stack(T.own + [T.way, T.spin]) @ TOGETHER) ** 2
    u, i = np.unique(T.week, return_inverse=True); A, B = np.bincount(i, a), np.bincount(i, b)
    k = np.random.default_rng(seed).integers(len(u), size=(draws, len(u))); draw = 100 * (1 - B[k].sum(1) / A[k].sum(1))
    return 100 * (1 - B.sum() / A.sum()), *np.percentile(draw, [2.5, 97.5])


def runs(T):
    """Dates of one place with no more than two empty days between them, as one unit"""
    out = np.zeros(len(T.next), int); place = np.array([r["place"] for r in T.rows]); n = 0
    for p in np.unique(place):
        days = np.unique(T.day[place == p]); run = np.r_[0, np.cumsum(np.diff(days) > 3)] + n; n = run.max() + 1
        out[place == p] = run[np.searchsorted(days, T.day[place == p])]
    return out


def report(T):
    """What has no vote"""
    full = T.own + [T.spin]
    say("  a turn (spin), beside its own drift and the way", slope(T.next, T.spin, T.own + [T.way], T.week)); say("  way, beside its own drift only", slope(T.next, T.way, T.own, T.week))
    say("  way, beside whales of earlier recordings too", slope(T.next, T.way, full + [T.past], T.week)); say("  way, beside one pooled way too", slope(T.next, T.way, full + [T.pool], T.week))
    print("    {:60s} {:+.1f}% ({:+.1f} to {:+.1f})".format("less squared error than its own drift, numbers of Blake", *gain(T)))
    far = across(T.rows); F = T.part(far); say(f"  only if all neighbours are on the other side ({far.sum()}), no turn", slope(F.next, F.way, F.own, F.week))
    say("  runs of dates as units", slope(T.next, T.way, full, runs(T))); u, i = np.unique(T.week, return_inverse=True)
    heavy = heaviest(T.way, full, T.week); L = T.part(T.week != heavy); say(f"  without the week {heavy}", slope(L.next, L.way, L.own + [L.spin], L.week))
    w = 1 / np.sqrt(np.bincount(i)[i]); say("  every week alike", slope(T.next * w, T.way * w, [x * w for x in full], T.week))
    for name, same in (("of other days", False), ("of another recording of the day", True)):
        rng = np.random.default_rng(0); draw = []
        for _ in range(99 if same else DRAWS):
            x, spin, ok = T.borrowed(rng, same); draw.append(quick(T.next[ok], x[ok], [y[ok] for y in T.own] + [spin[ok]]))
        print(f"    neighbours {name + ' instead':49s} mean {np.mean(draw):+.3f}, {ok.sum()} forecasts, middle 95% {np.percentile(draw, 2.5):+.3f} to {np.percentile(draw, 97.5):+.3f}")


def score(out):
    for name, places in FAMILIES.items():
        rows = load(out, places); T = Table(rows); print(f"\n{name}: {len(rows)} forecasts, {len(T.next)} with an outcome in {len(set(T.recording))} recordings")
        s = slope(T.next, T.way, T.own + [T.spin], T.week); say("way of the neighbours, beside its own drift and a turn", s)
        print("  BY THE PLAN:", {"yes": "THE NEIGHBOURS, OR WATER THAT CARRIES THEM ALL, FORETELL IT. A TURNING RECORDER DOES NOT EXPLAIN IT", "weaker": "LESS THAN HALF OF THE SLOPE AT BLAKE ESCARPMENT",
                                 "uncertain": "TOO UNCERTAIN TO TELL"}[verdict(s)]); print("  last and long alone", np.linalg.lstsq(np.column_stack(T.own), T.next, rcond=None)[0].round(3), "at Blake", ALONE)
        report(T)
        if len(places) == 1: continue
        for what, keep in [(f"without {p}", [r["place"] != p for r in T.rows]) for p in ("Virginia Canyons", "Cape Hatteras")] + [("without " + " and ".join(HATTERAS_DOUBT), [r["recorder"] not in HATTERAS_DOUBT for r in T.rows])] \
                + [(f"only {p}", [r["place"] == p for r in T.rows]) for p in places]:
            P = T.part(np.array(keep))
            if len(set(P.week)) >= 8: say(f"  {what} ({len(P.next)})", slope(P.next, P.way, P.own + [P.spin], P.week))


if __name__ == "__main__":
    job, *more = sys.argv[1:]
    if job == "build":
        with ProcessPoolExecutor(6) as pool: print("\n".join(pool.map(build, *zip(*[(more[0], more[1], n) for n in NAMES]))))
    else: dict(fetch=fetch, count=count, dev=dev, sim=sim, gate=gate, score=score)[job](*more)
