"""Does the double click of Virginia Canyons follow the temperature at the sea floor?

python3 warmth.py water WATER            temperature at 212 and 257 m from two moorings off North Carolina, 2024 and 2025, for the power
python3 warmth.py power TRAINS WATER     what the test finds when an effect is planted. No temperature of Virginia Canyons is read
python3 warmth.py check                  can the thermometer be read? Prints yes or no, no value
python3 warmth.py read OUT               the thermometer of every hour. Only after the plan is public
python3 warmth.py score TRAINS OUT       the planned test and what is told beside it

TRAINS holds virginia-measured.csv, listed-measured.csv and fresh-measured.csv of T-3654."""
import collections, csv, datetime as dt, io, json, pathlib, re, sys, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import numpy as np

STATIONS = {"VAC2018-510": ("ar040-vac-55144", 212), "VAC2019-510": ("ar049-vac-5144", 257)}     # folder of the echosounder, depth in m
ARCHIVE, FOLDER = "https://noaa-wcsd-pds.s3.amazonaws.com/", "data/raw/Stationary_Recorder/ADEON/"
MOORINGS = "https://erddap.dataexplorer.oceanobservatories.org/erddap/tabledap/"
WEAK, STRONG = -0.030, -0.055       # change of a period per degree in the literature, weakest and strongest
BLOCK, LEVEL = 7, 14                # nights in a block of the standard error, nights with one level in step 3


def fetch(url, first=None):
    for k in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"Range": f"bytes=0-{first - 1}"} if first else {}), timeout=150).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return b""
        except OSError: pass
        time.sleep(2**k)
    raise OSError(url)


def days(text, form): return dt.datetime.strptime(text, form).replace(tzinfo=dt.timezone.utc).timestamp() / 86400


# ---- clicks

def trains(folder):
    """The double trains of March to July, each once, by recorder: time in days, night, hour from noon UTC, bearing, log of gap and pace"""
    seen, out = {}, {}
    for f in ("virginia", "listed", "fresh"):
        for r in csv.DictReader(open(pathlib.Path(folder) / f"{f}-measured.csv")):
            if r["role"] != "usual" and float(r["twin"]) > 0.2 and float(r["third"]) < 0.1 and "03" <= r["recording"][4:6] <= "07": seen[r["recorder"], r["recording"], r["first"], r["bearing"]] = r
    for n in STATIONS:
        x = [r for k, r in sorted(seen.items()) if k[0] == n]; t = np.array([days(r["recording"], "%Y%m%dT%H%M%SZ") + float(r["first"]) / 2880 for r in x]); noon = t - 0.5
        out[n] = dict(t=t, night=np.floor(noon) - np.floor(noon.min()), hour=noon % 1 * 24, bearing=np.array([float(r["bearing"]) for r in x]), gap=np.log([float(r["twin_ms"]) for r in x]), pace=np.log([float(r["interval"]) for r in x]))
    return out


# ---- the test

def season(s, first=None):
    """What is taken out before the slope: the hour, and the date as a curve or, with `first`, as one level for every 14 nights"""
    hour, d = (s["hour"] - s["hour"].mean()) / 6, (s["night"] - s["night"].mean()) / 30
    if first is None: return np.c_[np.ones(len(d)), hour, d, d * d]
    _, k = np.unique((s["night"] + first) // LEVEL, return_inverse=True); return np.c_[np.eye(k.max() + 1)[k], hour]


def rest(v, a): return v - a @ (np.linalg.pinv(a) @ v)


def slope(parts):
    """One slope for all recorders in parts, each weighted by its scatter, and 1.96 standard errors from the sums of blocks of 7 nights, the middle one of the 7 nights a block can begin with. parts: (clicks, temperature, season, night)"""
    kept = []
    for y, c, a, night in parts: y, c = rest(y, a), rest(c, a); w = (len(y) - np.linalg.matrix_rank(a)) / (y @ y); kept.append((w * y * c, w * c * c, night))
    xx = sum(v.sum() for _, v, _ in kept); b = sum(v.sum() for v, _, _ in kept) / xx; error = []
    for first in range(BLOCK):
        off = np.concatenate([np.bincount(((night + first) // BLOCK).astype(int), xy - b * x) for xy, x, night in kept]); m = sum(len(np.unique((night + first) // BLOCK)) for *_, night in kept); error.append(np.sqrt(m / (m - 1) * (off @ off)) / xx)
    return b, 1.96 * np.median(error)


def pairs(s):
    """Two trains from one direction, at most 5 degrees apart, 1 to 7 nights apart, the later one first"""
    apart = s["night"][:, None] - s["night"]; return np.nonzero((abs((s["bearing"][:, None] - s["bearing"] + 180) % 360 - 180) <= 5) & (apart >= 1) & (apart <= 7))


def moved(s, t, c):
    """Temperature at the trains on every wrong date, one column a date"""
    d = np.arange(-300, 301); return np.interp(s["t"][:, None] + d[(abs(d) >= 7) & (s["t"].min() + d >= t[0]) & (s["t"].max() + d <= t[-1])], t, c)


def wrong(ys, s, series, place=False):
    """Correlations with the temperature of each recorder moved by whole days, 7 or more, wherever its record still covers the trains, every move of one with every move of the other, and last the true one. With `place` over pairs from one direction"""
    each, true, yy = [], [], 0
    for n in s:
        z = np.c_[moved(s[n], *series[n]), np.interp(s[n]["t"], *series[n])]
        if place: i, j = pairs(s[n]); y, z, w = ys[n][i] - ys[n][j], z[i] - z[j], 1
        else: a = season(s[n]); y, z = rest(ys[n], a), rest(z, a); w = (len(y) - np.linalg.matrix_rank(a)) / (y @ y)
        xy, xx = w * (y @ z), w * (z * z).sum(0); each.append((xy[:-1], xx[:-1])); true.append((xy[-1], xx[-1])); yy += w * y @ y
    (a, b), (c, d) = each; xy, xx = np.sum(true, 0); return ((a[:, None] + c) / np.sqrt(yy * (b[:, None] + d))).ravel(), xy / np.sqrt(yy * xx)


def judge(ys, s, series):
    c = {n: np.interp(s[n]["t"], *series[n]) for n in s}; part = lambda n, first=None: (ys[n], c[n], season(s[n], first), s[n]["night"])
    curve = slope([part(n) for n in s]); level = tuple(np.median([slope([part(n, k) for n in s]) for k in range(LEVEL)], 0)); alone = {n: slope([part(n)]) for n in s}; w, r = wrong(ys, s, series); low, high = ((w <= r).mean(), (w >= r).mean()) if len(w) else (1, 1)
    if max(b + e for b, e in (curve, level)) < 0 and low < 0.05 and max(b for b, _ in alone.values()) < 0: v = "IT FOLLOWS, CLOSER TOGETHER WHEN WARMER"
    elif min(b - e for b, e in (curve, level)) > 0 and high < 0.05 and min(b for b, _ in alone.values()) > 0: v = "THE OTHER WAY ROUND, FURTHER APART WHEN WARMER"
    elif min(b - e for b, e in (curve, level)) > WEAK: v = "LESS THAN IN FISH, IF AT ALL"
    else: v = "UNCLEAR"
    return curve, level, alone, low, high, len(w), v


def same_place(ys, s, series):
    xy = xx = 0
    for n in s: i, j = pairs(s[n]); c = np.interp(s[n]["t"], *series[n]); xy += (ys[n][i] - ys[n][j]) @ (c[i] - c[j]); xx += ((c[i] - c[j]) ** 2).sum()
    w, r = wrong(ys, s, series, True); low = (w <= r).mean() if len(w) else 1; return xy / xx, low, "ALSO AMONG CALLERS OF ONE PLACE" if xy < 0 and low < 0.05 else "NOT SHOWN AMONG CALLERS OF ONE PLACE"


# ---- power, with the water of another place and other years

def water(out):
    v = "sea_water_temperature_profiler_depth_enabled"; got = collections.defaultdict(list); jobs = [(m, z, y, a) for m in ("cp14nepm", "cp14sepm") for z in (212, 257) for y in (2024, 2025) for a in range(4, 12)]
    def one(j):
        m, z, y, a = j; return j, fetch(MOORINGS + f"ooi-{m}-wfp01-03-ctdpfk000.csv?" + urllib.parse.quote(f"time,z,{v}&z>={-z - 3}&z<={-z + 3}&time>={y}-{a:02d}-01&time<{y}-{a + 1:02d}-01", safe="=&,")).decode()
    with ThreadPoolExecutor(4) as pool:
        for (m, z, y, a), text in pool.map(one, jobs):
            per = collections.defaultdict(list)
            for r in list(csv.reader(io.StringIO(text)))[2:]:
                if r[2] != "NaN": per[r[0][:16]].append(float(r[2]))
            got[m, z, y] += [(days(k, "%Y-%m-%dT%H:%M"), float(np.mean(c))) for k, c in per.items()]
    pathlib.Path(out).mkdir(exist_ok=True); json.dump([[m, z, y, sorted(x)] for (m, z, y), x in got.items()], open(pathlib.Path(out) / "water.json", "w"))
    for (m, z, y), x in sorted(got.items()): print(m, z, "m", y, len(x), "profiles, spread inside a month", " ".join(f"{np.std(c):.2f}" for a in range(4, 12) for c in [[c for t, c in x if (dt.datetime(1970, 1, 1) + dt.timedelta(days=t)).month == a]] if len(c) > 60))


def borrowed(s, sea, rng, share):
    """For each recorder the record of a mooring, begun on a random day, moved to the dates of the trains"""
    series = {}
    for n in s:
        while n not in series:
            m, z, y, x = sea[rng.integers(len(sea))]; t, c = np.array(x).T; room = np.ptp(t) - np.ptp(s[n]["t"])
            if z != STATIONS[n][1] or room < 0: continue
            t = t - t[0] - rng.uniform(0, room) + s[n]["t"].min(); i = np.searchsorted(t, s[n]["t"]).clip(1, len(t) - 1)
            if (np.minimum(abs(t[i] - s[n]["t"]), abs(t[i - 1] - s[n]["t"])) < 1).mean() > 0.9: series[n] = t, c.mean() + share * (c - c.mean())
    return series


def late(t, c, hours):
    """The same record from a thermometer that follows the water with a delay, as something inside a housing does"""
    if not hours: return t, c
    h = np.arange(t[0], t[-1], 1 / 24); v = np.interp(h, t, c); k = 1 - np.exp(-1 / hours)
    for i in range(1, len(v)): v[i] = v[i - 1] + k * (v[i] - v[i - 1])
    return h, v


def trial(job):
    seed, folder, sea, what, share, lag, effects = job; rng = np.random.default_rng(seed); s = trains(folder); out = []
    for _ in range(250):
        series = borrowed(s, sea, rng, share); shown = {n: late(*series[n], lag) for n in s}; row = []
        for e in effects:
            now, ys = {}, {}
            for n in s:
                c = np.interp(s[n]["t"], *series[n]); y = s[n][what] + e * (c - c.mean()); keep = (y >= np.log(1.5)) & (y < np.log(3)) if what == "pace" else np.ones(len(y), bool); now[n] = {k: v[keep] for k, v in s[n].items()}; ys[n] = y[keep]     # a train outside 1.5 to 3 s would not be in the list
            j = judge(ys, now, shown); row.append((*j[0], j[-1], same_place(ys, now, shown)[2][:4] == "ALSO"))
        out.append(row)
    return out


def power(folder, out):
    sea = json.load(open(pathlib.Path(out) / "water.json")); s = trains(folder); effects = (0, -0.015, WEAK, -0.04, STRONG, 0.03)
    for n in s: print(n, len(s[n]["t"]), "double trains from March to July on", len(set(s[n]["night"])), "nights")
    for what, share, lag in (("gap", 1, 0), ("gap", 0.6, 0), ("gap", 1, 12), ("gap", 1, 24), ("pace", 1, 0), ("pace", 0.6, 0)):
        with ProcessPoolExecutor(4) as pool: rows = [r for v in pool.map(trial, [(k, folder, sea, what, share, lag, effects) for k in range(4)]) for r in v]
        print(f"\n{what}, spread of the borrowed water x {share}{f', thermometer {lag} hours late' if lag else ''}, {len(rows)} trials")
        for j, e in enumerate(effects):
            c = collections.Counter(r[j][2] for r in rows); print(f"  planted {100 * e:+.1f}% per degree: slope found {100 * np.median([r[j][0] for r in rows]):+.1f} +- {100 * np.median([r[j][1] for r in rows]):.1f} | " + ", ".join(f"{k} {v / len(rows):.0%}" for k, v in c.most_common()) + f" | also among callers of one place {np.mean([r[j][3] for r in rows]):.0%}", flush=True)


# ---- the thermometer

def celsius(head):
    """Temperature from the head of the first ping of a file (ASL AZFP), after echosounder.py of T-2135"""
    if len(head) < 124 or head[:2] != b"\xfd\x02": return None
    v = 2.5 * int.from_bytes(head[118:120], "big") / 65535; r = np.log((525 + 3000 * v) / (1.874 - v)); return float(1 / (1.466e-3 + 2.38809e-4 * r + 1.00335e-7 * r**3) - 273.15)


def files(folder):
    out, token = [], None
    while True:
        q = {"list-type": "2", "prefix": f"{FOLDER}{folder}/AZFP/", **({"continuation-token": token} if token else {})}; x = fetch(ARCHIVE + "?" + urllib.parse.urlencode(q)).decode()
        out += re.findall(r"<Key>([^<]*/\d{8}\.01A)</Key>", x); m = re.search(r"<NextContinuationToken>([^<]*)", x)
        if not m: return sorted(out)
        token = m.group(1)


def check():
    for n, (folder, _) in STATIONS.items():
        k = files(folder); good = 0
        for f in k[100:2100:200]:
            h = fetch(ARCHIVE + urllib.parse.quote(f), 124); c = celsius(h); good += c is not None and 0 < c < 30 and "".join(f"{int.from_bytes(h[i:i + 2], 'big') % 100:02d}" for i in (12, 14, 16, 18)) == f[-12:-4]
        print(n, len(k), "files, one an hour;", good, "of 10 heads can be read, carry the hour of their name and give 0 to 30 degrees")


def when(head):
    """Minute of the first ping and temperature"""
    return int.from_bytes(head[20:22], "big"), celsius(head)


def read(out):
    pathlib.Path(out).mkdir(exist_ok=True)
    for n, (folder, _) in STATIONS.items():
        k = files(folder)
        with ThreadPoolExecutor(16) as pool: c = list(pool.map(lambda f: when(fetch(ARCHIVE + urllib.parse.quote(f), 124)), k))
        with open(pathlib.Path(out) / f"{n}-floor.csv", "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n"); w.writerow(["hour", "minute", "celsius"]); w.writerows((f"20{a[-12:-4]}", m, f"{b:.3f}") for a, (m, b) in zip(k, c) if b is not None)
        print(n, len(k), "files,", sum(b is None for _, b in c), "without a temperature, first ping in minute", collections.Counter(m for m, _ in c).most_common(3))


def score(folder, out):
    s, series = trains(folder), {}; show = lambda b, e: f"{100 * b:+.2f}% per degree ({100 * (b - e):+.2f} to {100 * (b + e):+.2f})"
    for n in s:
        r = list(csv.DictReader(open(pathlib.Path(out) / f"{n}-floor.csv"))); series[n] = np.array([days(x["hour"], "%Y%m%d%H") + int(x["minute"]) / 1440 for x in r]), np.array([float(x["celsius"]) for x in r]); c = np.interp(s[n]["t"], *series[n])
        print(f"{n}: {len(c)} double trains on {len(set(s[n]['night']))} nights, temperature 10/50/90% {np.percentile(c, 10):.1f}/{np.median(c):.1f}/{np.percentile(c, 90):.1f}, spread left after season and hour {rest(c, season(s[n])).std():.2f}, in the middle of the wrong dates {np.median(rest(moved(s[n], *series[n]), season(s[n])).std(0)):.2f}")
    for what in ("gap", "pace"):
        ys = {n: s[n][what] for n in s}; curve, level, alone, low, high, m, v = judge(ys, s, series); print(f"\n{what}: {show(*curve)}\n  a level for every {LEVEL} nights: {show(*level)}\n  " + "\n  ".join(f"{n} alone: {show(*x)}" for n, x in alone.items()) + f"\n  of {m} pairs of wrong dates {low:.1%} give a correlation as low, {high:.1%} one as high")
        b, w, place = same_place(ys, s, series); print(f"  pairs from one direction, 1 to 7 nights apart, {sum(len(pairs(s[n])[0]) for n in s)}: {100 * b:+.2f}% per degree, a correlation as low on {w:.1%} of the wrong dates")
        if what == "gap": print(f"  PLANNED TEST: {v}. The fish of the plan, {100 * WEAK:.1f} to {100 * STRONG:.1f}%, " + ("touch the interval" if curve[0] - curve[1] <= WEAK and curve[0] + curve[1] >= STRONG else "lie outside the interval") + (f". {place}" if v.startswith("IT FOLLOWS") else ""))
        for h in (6, 12, 24): print(f"  temperature {h} hours before the train: {show(*slope([(ys[n], np.interp(s[n]['t'] - h / 24, *series[n]), season(s[n]), s[n]['night']) for n in s]))}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("water", "power", "check", "read", "score"): sys.exit(__doc__)
    globals()[a[0]](*a[1:])
