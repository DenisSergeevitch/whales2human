#!/usr/bin/env python3
"""A second program for plan.md, written from its text alone. It shares no code with heard.py.

  second.py FOLDER                 count and score the real pairs
  second.py FOLDER --strangers N   the same with whale A taken from the recording N places further on, on another day (no real pair is compared)

FOLDER holds the click tables that "heard.py fetch FOLDER --keep" downloads. Prints the estimate of every set of pair-minutes; --rows FILE writes one line for each pair-minute.
"""
import argparse, csv, datetime, gzip, math, pathlib, statistics
from collections import defaultdict
import duckdb
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
PLACES = ["BLE2017-501", "BLE2018-508", "BLE2018-384", "BLE2019-705"]
SHIFTS = [0.0] + [sign * step for step in [5 + 2.5 * i for i in range(23)] for sign in (1, -1)]


def text(path): return csv.DictReader(gzip.open(path, "rt") if str(path).endswith(".gz") else open(path))


def beats(clicks):
    """Runs of the beat: lists of (time, beats since the last one)."""
    runs, here = [], 0
    while here + 3 < len(clicks):
        three = [clicks[here + i + 1] - clicks[here + i] for i in range(3)]; middle = statistics.median(three)
        if not (0.2 < middle < 2.5 and min(three) > 0.75 * middle and max(three) < 1.25 * middle): here += 1; continue
        run, last, known = [(clicks[here], 0)], here, [middle]
        while True:
            beat = statistics.median_high(known[-7:]); choice = None
            for ahead in (1, 2, 3):
                due = clicks[last] + ahead * beat; lo, hi = np.searchsorted(clicks, [due - beat / 4, due + beat / 4]); near = [(abs(clicks[i] - due), i) for i in range(max(lo - 1, last + 1), min(hi + 2, len(clicks))) if abs(clicks[i] - due) < beat / 4]
                if near: choice = (ahead, min(near)[1]); break
            if choice is None: break
            known.append((clicks[choice[1]] - clicks[last]) / choice[0]); run.append((clicks[choice[1]], choice[0])); last = choice[1]
        runs.append(run); here = max(last, here + 1)
    return runs


class Animal:
    def __init__(self, clicks, bearings, known):
        self.clicks = clicks; self.runs = beats(clicks); self.place, self.bearing, self.change = {}, {}, {}
        # filled beats, run by run: times with the beat that follows (0 at the end of a run)
        self.filled = []
        for run in self.runs:
            times = [run[0][0]]
            for (a, _), (b, n) in zip(run, run[1:]): times += [a + (b - a) * i / n for i in range(1, n)] + [b]
            self.filled.append(times)
        self.start = np.array([r[0] for r in self.filled]); self.any = np.array(sorted(set(clicks.tolist()) | {t for r in self.filled for t in r}))
        for minute in sorted({int(t // 60) for t in clicks}):
            inside = (clicks // 60).astype(int) == minute
            if inside.sum() < 30: continue
            direction = math.atan2(np.sin(np.radians(bearings[inside])).mean(), np.cos(np.radians(bearings[inside])).mean()); near = sorted((abs(m - minute), m) for m in known if abs(m - minute) <= 5)
            if near: far, deep = known[near[0][1]]; self.bearing[minute] = direction; self.place[minute] = (far * math.cos(direction), far * math.sin(direction), deep)
        found = defaultdict(list)
        for r, run in enumerate(self.runs):
            count = 0
            for i in range(len(run)):
                count += run[i][1]
                if 0 < i < len(run) - 1 and run[i][1] == 1 and run[i + 1][1] == 1:
                    before, after = run[i][0] - run[i - 1][0], run[i + 1][0] - run[i][0]; c = math.log(after / before)
                    if abs(c) < math.log(1.5): found[int(run[i][0] // 60)].append((c, after, r, count, run[i - 1][0], run[i][0], run[i + 1][0]))
        for minute, rows in found.items():
            if minute not in self.place or len(rows) < 10: continue
            c = np.array([row[0] for row in rows]); c = c - np.median(c); spread = 1.4826 * np.median(np.abs(c)); usual = np.median([row[1] for row in rows])
            if spread == 0: continue
            spread = max(spread, 0.015 / usual); c = c / spread; share = np.mean(np.abs(c) < 1.5); c = np.clip(c, -1.5, 1.5); c = c - c.mean(); V = max(np.mean(c * c), 0.5)
            self.change[minute] = (c, V, spread * usual * 1000 / share, [(row[2], row[3]) for row in rows], np.array([row[4:] for row in rows]))

    def phase(self, t):
        """Where t falls between two beats of one run, in turns of the circle; nan outside."""
        r = np.searchsorted(self.start, t, "right") - 1; out = np.full(len(t), np.nan)
        for k in np.unique(r[r >= 0]):
            run = np.array(self.filled[k]); here = np.flatnonzero(r == k); i = np.searchsorted(run, t[here], "right") - 1; good = i < len(run) - 1
            out[here[good]] = 2 * math.pi * (t[here[good]] - run[i[good]]) / (run[i[good] + 1] - run[i[good]])
        return out


def read(folder):
    closed = {".".join(r["path"].rsplit("/", 1)[-1].replace("AMAR", "").split(".")[:2]) for r in text(HERE.parent / "adeon-coupling-files.csv") if r["split"] == "held"}; coda = {r["recorder"] + r["recording"] for r in text(HERE / "left-out.csv")}; tables = HERE.parent / "whale-minutes"; sea = []
    for name in PLACES:
        fits = {r["recording"] for r in text(tables / "recordings" / f"{name}.csv.gz") if r["fit"] not in ("",) and float(r["fit"]) >= 70}; other = {r["day"] for r in text(tables / "days.csv") if r["recorder"] == name and r["kind"] == "other"}
        known = defaultdict(lambda: defaultdict(dict))
        for r in text(tables / "minutes" / f"{name}.csv.gz"):
            if r["range"] and r["depth"]: known[r["recording"]][int(r["whale"])][int(r["minute"])] = (float(r["range"]), float(r["depth"]))
        data = duckdb.sql(f"select recording, whale, second::double as second, bearing::double as bearing from '{folder / (name + '.parquet')}' where not echo and whale is not null").df()
        for recording, part in data.groupby("recording", sort=True):
            if recording not in fits or recording[:8] in other or recording not in known or f"{name.split('-')[1]}.{recording}" in closed or name + recording in coda or (name == "BLE2018-384" and recording >= "20191028T143956Z"): continue
            animals = {}
            for number, rows in part.groupby("whale"):
                if len(rows) < 30 or int(number) not in known[recording]: continue
                rows = rows.sort_values("second", kind="stable"); animal = Animal(rows.second.to_numpy(), rows.bearing.to_numpy(), known[recording][int(number)])
                if animal.place: animals[int(number)] = animal
            if animals: sea.append((name, recording, animals))
    return sea


def memory(sea):
    """rho(1) to rho(6) of each recorder."""
    out = {}
    for name in {s[0] for s in sea}:
        top, bottom = [0.0] * 7, [0.0] * 7
        for n, _, animals in sea:
            for animal in animals.values() if n == name else ():
                for c, V, u, spot, _ in animal.change.values():
                    w = 1 / (V * u * u) ** 2; where = {s: i for i, s in enumerate(spot)}
                    for d in range(7):
                        for (run, count), i in where.items():
                            j = where.get((run, count + d))
                            if j is not None: top[d] += w * c[i] * c[j] / V; bottom[d] += w
        out[name] = [t / b / (top[0] / bottom[0]) for t, b in zip(top, bottom)]
    return out


def is_echo(one, two):
    for lead, follow in ((one, two), (two, one)):
        lags = [(t, t - lead[i - 1]) for t in follow for i in [int(np.searchsorted(lead, t, "right"))] if i > 0]
        if len(lags) < 10: continue
        t, lag = np.array(lags).T
        for drift in np.arange(-12, 13) * 0.0005:
            x = np.sort(lag - drift * (t - t[0]))
            if max(np.searchsorted(x, x + 0.010, "right") - np.arange(len(x))) >= len(x) / 3: return True
    return False


def score(A, B, minute, rho):
    c, V, u, spot, three = B.change[minute]; a, b, r = np.array(A.place[minute]), np.array(B.place[minute]), np.array([0, 0, 868.0]); apart = np.linalg.norm(a - b); late = (apart + np.linalg.norm(b - r) - np.linalg.norm(a - r)) / 1500
    inside = lambda times: np.array([t for t in times if 60 * minute <= t < 60 * minute + 60]); firsts = sorted({t for run in B.runs for t, _ in run})
    if not A.filled or is_echo(inside(sorted({t for run in A.filled for t in run})), inside(firsts)): return None
    gap = lambda x: np.min([np.abs(x - A.any[np.clip(np.searchsorted(A.any, x) - k, 0, len(A.any) - 1)]) for k in (0, 1)], axis=0); usable = (gap(three) > 0.015).all(1)
    if usable.sum() < 10: return None
    result = []
    for shift in SHIFTS:
        f, g = A.phase(three[:, 1] - late - shift), A.phase(three[:, 0] - late - shift); ok = usable & np.isfinite(f) & np.isfinite(g) & ((gap(three - shift) > 0.015).all(1))
        if ok.sum() < 10: result.append((np.nan, np.nan)); continue
        Z = np.stack([np.cos(f[ok]) - np.cos(g[ok]), np.sin(f[ok]) - np.sin(g[ok])], 1); Z = Z - Z.mean(0); y = c[ok] - c[ok].mean(); S = Z.T @ Z
        if np.linalg.eigvalsh(S)[0] < 0.1 * ok.sum(): result.append((np.nan, np.nan)); continue
        chosen = [s for s, o in zip(spot, ok) if o]; where = {s: i for i, s in enumerate(chosen)}; expected = np.trace(S)
        for (run, count), i in where.items():
            for d in range(1, 7):
                j = where.get((run, count + d))
                if j is not None: expected += 2 * rho[d] * (Z[i] @ Z[j])
        result.append((((Z.T @ y) @ (Z.T @ y) / V - expected) / (V * u * u), (S * S).sum() / (2 * V * V * u ** 4)))
    usual = lambda W: statistics.median([b - a for run in W.filled for a, b in zip(run, run[1:]) if a // 60 == minute] or [math.nan])
    return (apart, result, abs(math.log(usual(A) / usual(B)))) if np.isfinite(result[0][0]) else None


def estimate(rows, rng, sets=20000):
    rows = list(rows)
    if not rows: return "none"
    recordings = sorted({r[0] for r in rows}); top, bottom = np.zeros((len(recordings), len(SHIFTS))), np.zeros((len(recordings), len(SHIFTS)))
    for r in rows: i = recordings.index(r[0]); x = np.nan_to_num(np.array(r[6])); top[i] += x[:, 0]; bottom[i] += x[:, 1]
    pick = rng.integers(0, len(SHIFTS), (sets, len(recordings))); luck = top[np.arange(len(recordings)), pick].sum(1) / bottom[np.arange(len(recordings)), pick].sum(1); real = top[:, 0].sum() / bottom[:, 0].sum()
    return f"{len(rows)} pair-minutes, raw {real:.4f}, estimate {real - luck.mean():+.4f}, SD {luck.std():.4f}, p {(1 + (luck >= real - 1e-9).sum()) / (1 + sets):.4f}"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("folder", type=pathlib.Path); p.add_argument("--strangers", type=int, default=0); p.add_argument("--rows", type=pathlib.Path); a = p.parse_args()
    sea = read(a.folder); rho = memory(sea); rows = []; print("rho", {k: [round(float(x), 4) for x in v] for k, v in sorted(rho.items())})
    for i, (name, recording, animals) in enumerate(sea):
        others = animals
        if a.strangers:
            j = (i + a.strangers) % len(sea); others = sea[j][2] if sea[j][0] == name and sea[j][1][:8] != recording[:8] else {}
        for n, B in animals.items():
            for m, A in others.items():
                if m == n and not a.strangers: continue
                for minute in B.change:
                    if minute not in A.place or abs(math.remainder(A.bearing[minute] - B.bearing[minute], 2 * math.pi)) < math.radians(15): continue
                    s = score(A, B, minute, rho[name])
                    if s: rows.append((name + " " + recording, name, n, m, minute, *s))
    best = {}
    for r in rows: k = (r[0], r[2], r[4]); best[k] = r if k not in best or r[5] < best[k][5] else best[k]
    day = lambda r: datetime.datetime.strptime(r[0].split()[1][:8], "%Y%m%d").date()  # date.fromisoformat reads 20180910 only since Python 3.11
    dates = sorted({day(r) for r in rows}); group, start = {}, None
    for before, date in zip([None] + dates, dates): start = date if before is None or (date - before).days > 2 else start; group[date] = start
    met = lambda r: group[day(r)]; load = defaultdict(float)
    for r in rows: load[met(r)] += r[6][0][1]
    top = max(load, key=load.get); rng = np.random.default_rng(1); print("whale-minutes", sum(len(x.change) for s in sea for x in s[2].values()), "recordings", len(sea), "encounters", len(load), "the heaviest from", top)
    for label, part in (("all", rows), ("nearest", best.values()), ("all, without the heaviest encounter", [r for r in rows if met(r) != top]), ("all, without like beats", [r for r in rows if not r[7] < math.log(1.1)]), ("all, on 501 and 508", [r for r in rows if r[1] in PLACES[:2]]), ("all, on 384 and 705", [r for r in rows if r[1] in PLACES[2:]])): print(f"{label}: {estimate(part, rng)}")
    if a.rows: a.rows.write_text("recording,whale B,whale A,minute,metres,score,weight\n" + "".join(f"{r[0]},{r[2]},{r[3]},{r[4]},{r[5]:.1f},{r[6][0][0]:.6g},{r[6][0][1]:.6g}\n" for r in rows))


if __name__ == "__main__": main()
