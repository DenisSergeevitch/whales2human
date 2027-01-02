#!/usr/bin/env python3
"""Does a hunting whale turn towards another whale's coda, pause, or change pace?

  listeners.py FOLDER NAME ... [--gate] [--before SECONDS] [--moves N]

Reads what codas.py wrote. A listener is a whale that is followed in another direction than the caller. Chance comes
from moving all codas of a recording together to another moment of it, N times.
--gate prints what the test can see, from moved codas and planted answers only. It never looks at the true moments.
--before asks the same questions that many seconds before each coda, where nobody can have heard it yet.
"""
import argparse, csv, datetime, pathlib
import numpy as np
from scipy.stats import t as student
from codas import unit

APART, HIGH = 15.0, 60.0                      # degrees of bearing between caller and listener; neither stands higher over the recorder than this
HALF, SPAN, FEW, MOVED = 10.0, 60.0, 5, 0.5   # a place is the mean direction within 10 s of a moment, 5 clicks or more; places 60 s apart; degrees moved
FRESH, BUSY = 5.0, 20                         # it hunts: the last click at most 5 s ago and 20 clicks in the last 60 s
SOON, PAUSE = 10.0, 10.0                      # a pause: no click for 10 s or more, beginning within 10 s
WIDE, LEAST, ODD = 30.0, 8, 0.3               # intervals in the 30 s before and after, 8 or more of each. A larger change of the log means missed clicks
ANSWER, SAME = 60.0, 6.0                      # an answer: a coda within 60 s from within 6 degrees of the listener
ALL = 60                                      # clicks a whale needs in the recording
KINDS = ("turn", "pause", "pace")


class Whale:
    def __init__(self, t, u, end): self.t, self.end, self.sum = t, end, np.vstack([np.zeros(3), np.cumsum(u, 0)])

    def place(self, a, b):
        i, j = np.searchsorted(self.t, (a, b)); v = self.sum[j] - self.sum[i]
        return v / np.linalg.norm(v) if j - i >= FEW else None

    def here(self, x, caller):
        """Where it was in the 20 s before moment x, if that is another direction than the caller's."""
        p = self.place(x - 2 * HALF, x)
        if p is None or np.degrees(np.arcsin(p[2])) > HIGH: return None
        b, c = (np.degrees(np.arctan2(v[1], v[0])) for v in (p, caller))
        return p if abs((b - c + 180) % 360 - 180) >= APART else None

    def measure(self, x, caller):
        """Course after and before (1: straight to the caller, -1: straight away), pause, change of pace. None where it cannot be told."""
        t = self.t; course = pause = pace = None
        if self.here(x, caller) is None: return None
        if x - SPAN - HALF >= 0 and x + SPAN + HALF <= self.end:
            a, p, z = (self.place(x + s - HALF, x + s + HALF) for s in (-SPAN, 0, SPAN))
            if a is not None and p is not None and z is not None:
                a, z, c = (v - (v @ p) * p for v in (a, z, caller)); la, lz = np.linalg.norm(a), np.linalg.norm(z)
                if min(la, lz) >= np.sin(np.radians(MOVED)): c = c / np.linalg.norm(c); course = z @ c / lz, -(a @ c) / la
        k = np.searchsorted(t, x)
        if x >= 60 and x + SOON + PAUSE <= self.end and k and x - t[k - 1] <= FRESH and k - np.searchsorted(t, x - 60) >= BUSY:
            j = np.searchsorted(t, x + SOON, "right"); chain = np.r_[t[k - 1:j], t[j] if j < len(t) else self.end]; pause = float((np.diff(chain) >= PAUSE).any())
        if x - WIDE >= 0 and x + WIDE <= self.end:
            m = [steady(np.diff(t[np.searchsorted(t, a):np.searchsorted(t, z)])) for a, z in ((x - WIDE, x), (x, x + WIDE))]
            if None not in m and abs(np.log(m[1] / m[0])) <= ODD: pace = np.log(m[1] / m[0])
        return course, pause, pace


def steady(gaps):
    """Median interval of regular clicking: 0.2 to 3 s, then within 0.6 to 1.5 times their median."""
    gaps = gaps[(gaps > 0.2) & (gaps < 3)]
    if len(gaps) < LEAST: return None
    m = np.median(gaps); gaps = gaps[(gaps > 0.6 * m) & (gaps < 1.5 * m)]
    return np.median(gaps) if len(gaps) >= LEAST else None


def load(folder, names):
    """Recordings with a coda: place, recording, last click, codas (moment, direction), whales."""
    out = []
    for name in names:
        z = np.load(folder / f"{name}.npz"); codas = {}
        for r in csv.DictReader(open(folder / f"{name}-codas.csv")):
            if r["way"] == "forward" and float(r["height"]) <= HIGH: codas.setdefault(r["recording"], []).append((float(r["second"]), unit(np.array([float(r["bearing"])]), np.array([float(r["height"])]))[0]))
        for i, rec in enumerate(z["names"]):
            t, u, w = z[f"second_{i}"], unit(z[f"bearing_{i}"], z[f"height_{i}"]), np.where(z[f"echo_{i}"], -1, z[f"whale_{i}"])
            if str(rec) in codas: out.append((name[:3], str(rec), t[-1], codas[str(rec)], [Whale(t[w == n], u[w == n], t[-1]) for n in range(w.max() + 1) if (w == n).sum() >= ALL]))
    return out


def encounters(data):
    """Days with codas at one place that are at most two days apart are one encounter."""
    seen, number = {}, -1
    for place in sorted({d[0] for d in data}):
        last = None
        for day in sorted({d[1][:8] for d in data if d[0] == place}):
            now = datetime.date(int(day[:4]), int(day[4:6]), int(day[6:])); number += last is None or (now - last).days > 2; seen[place, day] = number; last = now
    return [seen[d[0], d[1][:8]] for d in data]


def whales(data, group, shifts=None, before=0.0):
    """One row per whale and recording: encounter, course after, course before, pause, pace. Each is the mean over the codas for which it can be told."""
    rows = []
    for i, ((place, rec, end, codas, ws), g) in enumerate(zip(data, group)):
        moments = [((x + shifts[i]) % end if shifts is not None else x - before, c) for x, c in codas]
        for w in ws:
            v = [m for m in (w.measure(x, c) for x, c in moments if x >= 0) if m]; mean = lambda q: np.mean(q) if q else np.nan
            rows.append([g, mean([m[0][0] for m in v if m[0]]), mean([m[0][1] for m in v if m[0]]), mean([m[1] for m in v if m[1] is not None]), mean([m[2] for m in v if m[2] is not None])])
    return np.array(rows, float)


def total(rows, e):
    """Sum and number of whales per measure and encounter."""
    v = np.column_stack([rows[:, 1] - rows[:, 2], rows[:, 3], rows[:, 4]]); ok = np.isfinite(v); g = rows[:, 0].astype(int)
    return np.array([[np.bincount(g[ok[:, k]], v[ok[:, k], k], e), np.bincount(g[ok[:, k]], minlength=e)] for k in range(3)])


def judge(real, null):
    """Mean over whales less that of moved codas, two-sided p from the moves, 95% interval by leaving out one encounter at a time."""
    base = null[:, 0].sum(1) / null[:, 1].sum(1); chance = base.mean(); use = real[1] > 0; s, n = real[:, use]; e = len(n); k = null[:, 1][:, use].sum(0)
    usual = np.where(k > 0, null[:, 0][:, use].sum(0) / np.maximum(k, 1), chance); seen = s.sum() / n.sum(); effect = seen - chance
    left = np.array([np.delete(s - n * usual, i).sum() / np.delete(n, i).sum() for i in range(e)]) if e > 1 else np.zeros(1)
    half = student.ppf(0.975, max(e - 1, 1)) * max(np.sqrt((e - 1) / e * ((left - left.mean()) ** 2).sum()), base.std())
    return dict(whales=int(n.sum()), encounters=e, seen=seen, chance=chance, effect=effect, low=effect - half, high=effect + half, p=(1 + (np.abs(base - chance) >= abs(effect) - 1e-12).sum()) / (1 + len(base)))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folder", type=pathlib.Path); p.add_argument("name", nargs="+"); p.add_argument("--gate", action="store_true"); p.add_argument("--before", type=float, default=0.0); p.add_argument("--moves", type=int, default=999)
    a = p.parse_args(); data = load(a.folder, a.name); group = encounters(data); e = max(group) + 1; rng = np.random.default_rng(2986)
    move = lambda: whales(data, group, [rng.uniform(30, d[2] - 30) for d in data])
    null = np.array([total(move(), e) for _ in range(a.moves)])
    print(f"{len(data)} recordings with a coda, {sum(len(d[3]) for d in data)} codas, {sum(len(d[4]) for d in data)} hunting whales, {e} encounters, {a.moves} moves")
    if a.gate:
        if null[:, :, 1].sum(2).mean(0).max() < 1: print("moved codas have fewer than one listener on average: too few to tell"); return
        for k, kind in enumerate(KINDS): m = null[:, k, 0].sum(1) / null[:, k, 1].sum(1); print(f"{kind:5s} moved codas: {null[:, k, 1].sum(1).mean():6.1f} whales in {(null[:, k, 1] > 0).sum(1).mean():4.1f} encounters, mean {m.mean():+.3f}, SD {m.std():.4f}")
        for kind, sizes in (("turn", (0, 0.1, 0.2, 0.3, 0.4, 0.5)), ("pause", (0, 0.05, 0.1, 0.15, 0.2, 0.3)), ("pace", (0, 0.02, 0.03, 0.04, 0.05, 0.1))):
            k = KINDS.index(kind); line = []
            for size in sizes:
                hit = 0
                for _ in range(200):
                    r = move(); pick = rng.random(len(r)) < size
                    if kind == "turn": r[pick, 1] = np.where(np.isfinite(r[pick, 1]), 0.95, np.nan)
                    if kind == "pause": r[pick, 3] = np.where(np.isfinite(r[pick, 3]), 1.0, np.nan)
                    if kind == "pace": r[:, 4] += np.log(1 + size)
                    j = judge(total(r, e)[k], null[:, k]); hit += j["p"] <= 0.05 / 3 and j["low"] * j["high"] > 0
                line.append(f"{size:.0%}: {hit / 2:.0f}")
            print(f"{kind:5s} planted ({'share of whales that answer' if kind != 'pace' else 'change of every interval'}): found in % of tries  " + "   ".join(line))
        return
    real = total(whales(data, group, before=a.before), e)
    for k, kind in enumerate(KINDS): j = judge(real[k], null[:, k]); print(f"{kind:5s} whales {j['whales']:3d}, encounters {j['encounters']:2d}: {j['seen']:+.3f}, by chance {j['chance']:+.3f}, difference {j['effect']:+.3f} (95% {j['low']:+.3f} to {j['high']:+.3f}), p {j['p']:.3f}")
    if not a.before:
        heard = answered = 0
        for place, rec, end, codas, ws in data:
            for w in ws:
                v = [(x, w.here(x, c)) for x, c in codas]; v = [(x, q) for x, q in v if q is not None and x + ANSWER <= end]
                heard += bool(v); answered += any(x < y <= x + ANSWER and q @ d >= np.cos(np.radians(SAME)) for x, q in v for y, d in codas)
        print(f"answers: {answered} of {heard} listeners make a coda themselves within {ANSWER:.0f} s")
        by = lambda w, a, b, c: (q := w.place(a, b)) is not None and q @ c >= np.cos(np.radians(SAME))
        calls = [(x, c, ws) for place, rec, end, codas, ws in data for x, c in codas]; old, new = (sum(any(by(w, x + a, x + a + 2 * HALF, c) for w in ws) for x, c, ws in calls) for a in (-2 * HALF, 3.0))
        print(f"callers: a followed whale within {SAME:.0f} degrees of the caller in the 20 s before {old} and 3 to 23 s after {new} of {len(calls)} codas")


if __name__ == "__main__": main()
