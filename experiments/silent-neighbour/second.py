#!/usr/bin/env python3
"""A second program for plan.md, written from its text alone and sharing no code with silent.py.

  second.py FOLDER OUT NAME ...    count silences and listeners and score them, whale by whale and moment by moment, from the
                                   tables that silent.py fetch FOLDER ... --keep has left there; one file per recorder in OUT
  second.py --sum OUT              put the recorders together: votes, chance, intervals, p

It goes through the clicks with plain loops and works with angles on the sphere, where silent.py uses arrays and vectors.
Moves: 200 for each recording, from its own random numbers. The name "tested" stands for the 31 recorders of the test.
"""
import csv, datetime, gzip, json, math, pathlib, random, statistics, sys
from bisect import bisect_left, bisect_right

HERE = pathlib.Path(__file__).parent
MOVES = 200


def table(path):
    data = path.read_bytes(); return csv.DictReader((gzip.decompress(data) if path.suffix == ".gz" else data).decode().splitlines())


def mean_direction(clicks, sums, lo, hi):
    """Bearing and height in radians of the mean direction of clicks lo to hi - 1, from running sums of x, y, z."""
    x, y, z = (sums[hi][i] - sums[lo][i] for i in range(3)); return math.atan2(y, x), math.atan2(z, math.hypot(x, y))


def away(p, q):
    """Great circle from p to q: angle between them and compass course at p, in radians."""
    db = q[0] - p[0]; y = math.sin(db) * math.cos(q[1]); x = math.cos(p[1]) * math.sin(q[1]) - math.sin(p[1]) * math.cos(q[1]) * math.cos(db)
    return math.atan2(math.hypot(x, y), math.sin(p[1]) * math.sin(q[1]) + math.cos(p[1]) * math.cos(q[1]) * math.cos(db)), math.atan2(y, x)


def running(clicks):
    out = [(0.0, 0.0, 0.0)]
    for _, b, h in clicks: x, y, z = out[-1]; out.append((x + math.cos(h) * math.cos(b), y + math.cos(h) * math.sin(b), z + math.sin(h)))
    return out


class Whale:
    def __init__(self, clicks): self.clicks, self.t, self.sums, self.known = clicks, [c[0] for c in clicks], running(clicks), {}

    def place(self, moment):
        """Mean direction within 10 s of a moment that is a whole number of 2 s, or None."""
        if moment not in self.known:
            lo, hi = bisect_left(self.t, moment - 10), bisect_right(self.t, moment + 10)
            self.known[moment] = mean_direction(self.clicks, self.sums, lo, hi) if hi - lo >= 5 else None
        return self.known[moment]


def silences(whale, everyone, times, end):
    t = whale.t; out = []
    for i, c in enumerate(t):
        if i + 1 < len(t) and t[i + 1] < c + 8 or c + 8 > end or i < 14: continue
        if sum(1 for x in t[max(0, i - 400):i + 1] if x >= c - 60) < 20: continue
        gaps = [t[k + 1] - t[k] for k in range(max(0, i - 30), i)]; steady = [g for g in gaps if 0.2 < g < 3]
        if len(steady) < 10: continue
        way = mean_direction(whale.clicks, whale.sums, bisect_left(t, c - 20), i + 1)
        if any(away(way, everyone[k][1:])[0] <= math.radians(4) for k in range(bisect_right(times, c), bisect_left(times, c + 8))): continue
        out.append((c, way, statistics.median(gaps[-4:]) < 0.9 * statistics.median(steady)))
    return out


def score(listener, moment, way, end):
    """Course after less 0.3 of the course before, or None if this whale is no listener at this moment."""
    m = 2 * round(moment / 2)
    if m - 60 < 0 or m + 60 > end + 2: return None
    a, p, z = (listener.place(m + s) for s in (-60, 0, 60))
    if a is None or p is None or z is None: return None
    if abs(math.remainder(p[0] - way[0], 2 * math.pi)) < math.radians(15) or p[1] > math.radians(60): return None
    (da, ca), (dz, cz), (_, target) = away(p, a), away(p, z), away(p, way)
    if min(da, dz) < math.radians(0.5): return None
    return math.cos(cz - target) + 0.3 * math.cos(ca - target)


def recorder(folder, out, name):
    import duckdb
    fit = {r["recording"] for r in table(folder / f"recordings-{name}.csv.gz") if r["fit"] and float(r["fit"]) >= 70}
    other = {r["day"] for r in table(folder / "days.csv") if r["recorder"] == name and r["kind"] == "other"}
    codas = {r["recording"] for r in table(HERE / "left-out.csv") if r["recorder"] == name}; spots = {}
    for r in table(folder / f"minutes-{name}.csv.gz"):
        if r["range"] and r["depth"]: spots[r["recording"], int(r["whale"]), int(r["minute"])] = float(r["range"]), float(r["depth"])
    rows, result = duckdb.connect().execute(f"from '{folder / (name + '.parquet')}' select recording, second, bearing, height, whale where not echo order by recording, second"), []
    recordings, now, bag = 0, None, []
    def finish(rec, bag):
        nonlocal recordings
        if not bag or rec not in fit or rec[:8] in other or rec in codas or name == "BLE2019-705" and rec < "20191115": return
        by = {}
        for s, b, h, w in bag:
            if w is not None and w >= 0: by.setdefault(w, []).append((s, b, h))
        whales = {w: Whale(c) for w, c in by.items() if len(c) >= 60}
        if len(whales) < 2: return
        recordings += 1; everyone = [(s, b, h) for s, b, h, _ in bag]; times = [c[0] for c in everyone]; end = times[-1]
        found = [(w, *s) for w, whale in whales.items() for s in silences(whale, everyone, times, end)]
        if not found: return
        dice = random.Random(f"{name} {rec}"); shifts = [None] + [dice.uniform(30, end - 30) for _ in range(MOVES)]; rows = {}
        def spot(w, moment):
            for m in range(int(moment // 60), int(moment // 60) - 3, -1):
                if (rec, w, m) in spots: return spots[rec, w, m]
        for n, shift in enumerate(shifts):
            for w, whale in whales.items():
                sums = [[0, 0.0] for _ in range(3)]
                for own, c, way, fast in found:
                    if own == w: continue
                    x = c + 8 if shift is None else (c + 8 + shift) % end; s = score(whale, x, way, end)
                    if s is None: continue
                    one, two = spot(own, c), spot(w, c + 8); at = whale.place(2 * round((c + 8) / 2)); near = False
                    if one and two and at:
                        d = math.sqrt(one[0] ** 2 + two[0] ** 2 - 2 * one[0] * two[0] * math.cos(way[0] - at[0]) + (one[1] - two[1]) ** 2); near = d <= 1000
                    for q, use in enumerate((True, fast, near)):
                        if use: sums[q][0] += 1; sums[q][1] += s
                for q in range(3):
                    if sums[q][0]: rows.setdefault((w, q), {})[n] = sums[q][1] / sums[q][0]
        result.append(dict(recording=rec, silences=len(found), fast=sum(f[3] for f in found), votes=[[w, q, sorted(v.items())] for (w, q), v in rows.items()]))
    while part := rows.fetchmany(200000):
        for rec, s, b, h, w in part:
            if rec != now: finish(now, bag); now, bag = rec, []
            bag.append((s, math.radians(b), math.radians(h), w))
    finish(now, bag); (out / f"{name}.json").write_text(json.dumps(dict(recordings=recordings, result=result))); print(f"{name}: {recordings} recordings, {sum(r['silences'] for r in result)} silences, {sum(r['fast'] for r in result)} after a speed-up", flush=True)


def together(out):
    from scipy.stats import t as student
    files = sorted(out.glob("*.json")); all_ = {f.stem: json.loads(f.read_text()) for f in files}
    print(f"{sum(a['recordings'] for a in all_.values())} recordings, {sum(r['silences'] for a in all_.values() for r in a['result'])} silences, {sum(r['fast'] for a in all_.values() for r in a['result'])} after a speed-up")
    for q, title in enumerate(("any silence", "after a speed-up", "within 1,000 m")):
        sums = [[0, 0.0] for _ in range(MOVES + 1)]; week = {}
        for name, a in all_.items():
            for r in a["result"]:
                day = datetime.date(int(r["recording"][:4]), int(r["recording"][4:6]), int(r["recording"][6:8])).isocalendar(); key = name[:3], day[0], day[1]
                for w, question, votes in r["votes"]:
                    if question != q: continue
                    for n, v in votes:
                        sums[n][0] += 1; sums[n][1] += v
                        if n == 0: k = week.setdefault(key, [0, 0.0]); k[0] += 1; k[1] += v
        if not sums[0][0]: continue
        chance = [s / n for n, s in sums[1:]]; middle, spread = statistics.fmean(chance), statistics.pstdev(chance); n, s = sums[0]; effect = s / n - middle
        left = [(s - b) / (n - a) for a, b in week.values()]; e = len(left); m = statistics.fmean(left); error = math.sqrt((e - 1) / e * sum((x - m) ** 2 for x in left))
        half = student.ppf(0.975, e - 1) * max(error, spread); p = (1 + sum(abs(c - middle) >= abs(effect) for c in chance)) / (1 + MOVES)
        print(f"{title:17s} {n} listeners, {e} weeks: {effect:+.4f} (95% {effect - half:+.4f} to {effect + half:+.4f}), p {p:.3f}; moves: mean {middle:+.3f}, SD {spread:.4f}")


if __name__ == "__main__":
    if len(sys.argv) < 3 or "--help" in sys.argv: print(__doc__)
    elif sys.argv[1] == "--sum": together(pathlib.Path(sys.argv[2]))
    else:
        folder, out = map(pathlib.Path, sys.argv[1:3]); out.mkdir(parents=True, exist_ok=True)
        every = sorted(r["file"][:-8] for r in table(HERE / "inputs.csv") if r["file"].endswith(".parquet") and r["file"] != "BLE2018-384.parquet")
        for name in (n for a in sys.argv[3:] for n in (every if a == "tested" else [a])): recorder(folder, out, name)
