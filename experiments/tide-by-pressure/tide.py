"""Does the main tide move the depth at which whales hunt where depth is read from pressure? See plan.md. NumPy and SciPy.

    python3 -I tide.py GULF.zip BEHAV.csv BLAKE_DIR --blake      the old site by the rule of this plan (known data)
    python3 -I tide.py GULF.zip BEHAV.csv BLAKE_DIR --count      records and dives, nothing by the tide
    python3 -I tide.py GULF.zip BEHAV.csv BLAKE_DIR --control    made-up whales
    python3 -I tide.py GULF.zip BEHAV.csv BLAKE_DIR --score      once
"""
import calendar
import csv
import datetime as dt
import hashlib
import sys
import zipfile

import numpy as np
from scipy.optimize import brentq
from scipy.stats import chi2, ncx2

M2, HALF = 12.4206012, 12.0                        # hours
DEEP, PART, DAYS, DIVES = 250.0, 0.7, 5.0, 50      # m, share of the greatest depth, least days and dives of a record
SIZE = 30.0                                        # m, the swing at Blake Escarpment in the planned test of T-1977
SHA = {"gulf": "6189e85a2c33d2a70dde7e7e1666cbbc0c2d52c9218fcbd075e5893dce0fc36c", "bahamas": "f91db731fad20c6118d8bfb57067253fad2b2dc7a5182c54ecbc4c087cfc0ef5"}


def gulf(path):
    """hunting depth and middle time (hours since 1970) of every dive. A dive is a stretch at 10 m or deeper without a gap over 60 s"""
    z = zipfile.ZipFile(path)
    name = [x for x in z.namelist() if x.endswith("accessory.csv") and not x.startswith("__")][0]
    s, day = {}, {}
    with z.open(name) as f:
        next(f)
        for line in f:
            c = line.split(b",")
            d = c[2][:10]
            if d not in day:
                day[d] = calendar.timegm((int(d[:4]), int(d[5:7]), int(d[8:10]), 0, 0, 0))
            if c[3]:
                s.setdefault(c[7].decode().strip('"'), []).append((day[d] + int(c[2][11:13]) * 3600 + int(c[2][14:16]) * 60 + int(c[2][17:19]), -float(c[3])))
    out = {}
    for k, v in s.items():
        v = np.array(sorted(v))
        t, d = v[:, 0], v[:, 1]
        cut = np.flatnonzero((np.diff(t) > 60) | (np.diff((d >= 10).astype(int)) != 0)) + 1
        dives = []
        for i in np.split(np.arange(len(t)), cut):
            if d[i[0]] < 10 or d[i].max() < DEEP:
                continue
            j = i[d[i] >= PART * d[i].max()]
            z = np.median(d[j])
            if z > DEEP:
                dives.append((np.median(t[j]) / 3600, z))
        out[k] = np.array(dives).reshape(-1, 2)
    return out


def bahamas(path):
    """greatest depth and middle time of every dive in the lists sent by satellite"""
    out = {}
    h = lambda x: dt.datetime.strptime(x, "%m/%d/%Y %H:%M").replace(tzinfo=dt.timezone.utc).timestamp() / 3600
    for r in csv.DictReader(open(path)):
        if r["Species"] == "Sperm whale" and r["What"] == "Dive" and float(r["DepthMin"] or 0) > DEEP:
            out.setdefault(r["Ptt"], []).append(((h(r["Start"]) + h(r["End"])) / 2, float(r["DepthMin"])))
    return {k: np.array(sorted(set(v))) for k, v in out.items()}


def blake(folder):
    out = {}
    for f in ("tide-depth-development.csv", "tide-depth-test.csv"):
        g = {}
        for r in csv.DictReader(open(folder + "/" + f)):
            g.setdefault((r["deployment"], float(r["hours"])), []).append(float(r["depth"]))
        for (name, t), z in sorted(g.items()):
            out.setdefault(name, []).append((t, np.mean(z)))
    return {k: np.array(v) for k, v in out.items()}


def wave(t, p):
    a = 2 * np.pi * t / p
    return np.c_[np.cos(a), np.sin(a)]


class Record:
    """One whale. The mean and a daily and a half-daily rhythm of any form are taken out of everything first."""

    def __init__(self, t):
        self.t, self.days = t, (t.max() - t.min()) / 24
        self.Q = np.linalg.qr(np.c_[np.ones(len(t)), wave(t, 24.0), wave(t, HALF)])[0]
        reach = 1 / (24 * self.days)
        f = np.arange(1 / 16, 1 / 9.5, min(reach / 2, 0.002))
        self.f = f[(abs(f - 1 / M2) > reach) & (abs(f - 1 / HALF) > reach)]
        self.main = self.basis(M2)
        x = self.clean(wave(t, M2))
        self.unit = (x**2).sum() / 2                  # energy of a tide of 1 m, mean over its phases
        self.others = [self.basis(1 / q) for q in self.f]

    def clean(self, x):
        return x - self.Q @ (self.Q.T @ x)

    def basis(self, p):
        return np.linalg.qr(self.clean(wave(self.t, p)))[0]

    def look(self, y):
        """energy at the tide, and the usual energy per axis at the other periods from 9.5 to 16 h"""
        y = self.clean(y)
        return ((self.main.T @ y) ** 2).sum(), np.mean([((b.T @ y) ** 2).sum() for b in self.others]) / 2


def pool(R, Y):
    """strength T, its p by chi square, the common swing in m, its 95% interval, the strength of every whale"""
    e = np.array([r.look(y) for r, y in zip(R, Y)])
    x = e[:, 0] / e[:, 1]
    info = sum(r.unit / s for r, s in zip(R, e[:, 1]))
    T, k = x.sum(), 2 * len(R)
    swing = lambda q: 0.0 if ncx2.cdf(T, k, 1e-9) < q else np.sqrt(brentq(lambda v: ncx2.cdf(T, k, v) - q, 1e-9, 5000) / info)
    return T, chi2.sf(T, k), np.sqrt(max(0, T - k) / info), swing(0.975), swing(0.025), x


def periods(R, Y):
    """share of other periods, the same for every whale, at which the whales together are as strong as at the tide"""
    e = [(r, r.clean(y)) for r, y in zip(R, Y)]
    s = [r.look(y)[1] for r, y in zip(R, Y)]
    T = sum(((r.main.T @ y) ** 2).sum() / q for (r, y), q in zip(e, s))
    reach = max(1 / (24 * r.days) for r in R)
    f = np.arange(1 / 16, 1 / 9.5, 0.0005)
    f = f[(abs(f - 1 / M2) > reach) & (abs(f - 1 / HALF) > reach)]
    v = np.array([sum(((r.basis(1 / g).T @ y) ** 2).sum() / q for (r, y), q in zip(e, s)) for g in f])
    return np.mean(v >= T), len(f)


def sun(R, Y):
    """how much stronger the whales together are at the tide than at 12.0 hours, when only the daily rhythm is taken out"""
    v = 0
    for r, y in zip(R, Y):
        Q = np.linalg.qr(np.c_[np.ones(len(r.t)), wave(r.t, 24.0)])[0]
        u = lambda x: x - Q @ (Q.T @ x)
        e = [((np.linalg.qr(u(wave(r.t, p)))[0].T @ u(y)) ** 2).sum() for p in (M2, HALF)]
        v += (e[0] - e[1]) / r.look(y)[1]
    return v


def chance(R, Y, rng, n=1000):
    """strength of whales without a tide: all together, and without the one that carries most"""
    v = [np.sort(pool(R, made(R, Y, rng))[5]) for _ in range(n)]
    return np.array([x.sum() for x in v]), np.array([x[:-1].sum() for x in v])


def verdict(R, Y, null):
    T, _, a, low, high, x = pool(R, Y)
    p, rest = ((1 + (n >= v).sum()) / (1 + len(n)) for n, v in zip(null, (T, T - x.max())))
    share, more = periods(R, Y)[0], sun(R, Y)
    word = "HELD" if p <= 0.05 and rest <= 0.10 and share <= 0.10 and more > 0 else "NOT HELD" if p > 0.05 and high < SIZE else "UNDECIDED"
    return word, p, a, low, high, rest, share, more


def made(R, Y, rng, tide=0.0, turn=0.0, noon=0.0, lose=3.0):
    """Whales without a tide: what is left after the daily rhythm is dealt out in stretches of 6 hours, each turned upside down or not.
    tide: a planted swing in m, each whale with its own phase, which wanders by `turn` radians (sd) a day.
    noon: a rhythm of 12.0 hours by the sun, in m, whose phase is drawn anew every `lose` days."""
    out = []
    for r, y in zip(R, Y):
        left = r.clean(y)
        b = np.floor((r.t - r.t[0]) / 6 + rng.random()).astype(int)
        z = np.concatenate([left[b == i] * rng.choice([-1, 1]) for i in rng.permutation(np.unique(b))]) + (y - left)
        d = (r.t - r.t[0]) / 24
        if tide:
            step = np.cumsum(np.r_[0, rng.normal(0, turn, int(d.max()) + 2)])
            z = z + tide * np.cos(2 * np.pi * r.t / M2 + rng.uniform(0, 2 * np.pi) + np.interp(d, np.arange(len(step)), step))
        if noon:
            z = z + noon * np.cos(2 * np.pi * r.t / HALF + rng.uniform(0, 2 * np.pi, int(d.max() / lose) + 1)[(d / lose).astype(int)])
        out.append(z)
    return out


def main():
    for f, h in zip(sys.argv[1:3], SHA.values()):
        if hashlib.sha256(open(f, "rb").read()).hexdigest() != h:
            sys.exit(f"another version of {f}")
    old = {k: v for k, v in blake(sys.argv[3]).items()}
    if "--blake" in sys.argv:
        R = {k: Record(v[:, 0]) for k, v in old.items()}
        for name, ks in (("first season", [k for k in old if "384" in k]), ("test seasons", [k for k in old if "384" not in k]), ("all", list(old))):
            T, p, a, low, high, x = pool([R[k] for k in ks], [old[k][:, 1] for k in ks])
            r, y, rng = [R[k] for k in ks], [old[k][:, 1] for k in ks], np.random.default_rng(1)
            limit = np.quantile([pool(r, made(r, y, rng))[0] for _ in range(300)], 0.95)
            seen = np.mean([pool(r, made(r, y, rng, tide=SIZE))[0] > limit for _ in range(300)])
            print(f"Blake Escarpment, {name}: {', '.join(ks)}: swing {a:.0f} m ({low:.0f} to {high:.0f}), p {p:.3f}. A swing of {SIZE:.0f} m would be seen here in {seen:.0%}")
        return
    sea = {"Gulf of California": gulf(sys.argv[1]), "Bahamas": bahamas(sys.argv[2])}
    use = []
    for s, w in sea.items():
        for k, v in sorted(w.items()):
            days = (v[:, 0].max() - v[:, 0].min()) / 24 if len(v) else 0
            ok = days >= DAYS and len(v) >= DIVES
            if ok:
                use.append((s, k, v))
            if "--count" in sys.argv:
                print(f"{s:20s} {k:9s} from {dt.datetime.fromtimestamp(v[0, 0] * 3600, dt.timezone.utc):%Y-%m-%d}, {days:5.1f} days, {len(v):4d} dives, middle depth {np.median(v[:, 1]):4.0f} m, spread {v[:, 1].std():4.0f} m, {'used' if ok else 'too short'}")
    R, Y = [Record(v[:, 0]) for _, _, v in use], [v[:, 1] for _, _, v in use]
    if "--count" in sys.argv:
        e = np.array([r.unit / r.look(y)[1] for r, y in zip(R, Y)])
        print("share of each whale in what the pool can see:", ", ".join(f"{k} {q:.0%}" for (_, k, _), q in zip(use, e / e.sum())), f"\nother periods by whale: {[len(r.f) for r in R]}")
    if "--control" in sys.argv:
        rng = np.random.default_rng(20261224)
        n = int(sys.argv[sys.argv.index("--control") + 1]) if len(sys.argv) > sys.argv.index("--control") + 1 else 400
        null = chance(R, Y, rng)
        for word, k in (("no tide", {}), ("no tide, a 60 m rhythm of 12 h by the sun that slips every 3 days", dict(noon=60)), ("the same, slips every 1.5 days", dict(noon=60, lose=1.5)), ("the same, never slips", dict(noon=60, lose=99)),
                        ("tide 15 m", dict(tide=15)), ("tide 20 m", dict(tide=20)), ("tide 30 m, as at Blake", dict(tide=30)), ("tide 30 m, phase wanders 0.3 rad a day", dict(tide=30, turn=.3)), ("tide 30 m, phase wanders 0.6 rad a day", dict(tide=30, turn=.6)), ("tide 54 m", dict(tide=54))):
            v = [verdict(R, made(R, Y, rng, **k), null) for _ in range(n)]
            c = [np.mean([x[0] == q for x in v]) for q in ("HELD", "UNDECIDED", "NOT HELD")]
            print(f"{word:68s} HELD {c[0]:6.1%}  UNDECIDED {c[1]:6.1%}  NOT HELD {c[2]:6.1%}  p<=.05 {np.mean([x[1] <= .05 for x in v]):6.1%}  middle swing {np.median([x[2] for x in v]):3.0f} m, middle upper end {np.median([x[4] for x in v]):3.0f} m, range holds the truth {np.mean([x[3] <= k.get('tide', 0) <= x[4] for x in v]):.0%}", flush=True)
    if "--score" in sys.argv:
        word, p, a, low, high, rest, share, more = verdict(R, Y, chance(R, Y, np.random.default_rng(1), 5000))
        x = pool(R, Y)[5]
        print(f"VERDICT {word}\nall {len(R)} whales: swing {a:.0f} m (95% {low:.0f} to {high:.0f}), p {p:.4f}; without the whale that carries most p {rest:.4f}; other periods as strong {share:.1%} of {periods(R, Y)[1]}; stronger than at 12.0 h by {more:+.1f}")
        for s in sea:
            i = [j for j, u in enumerate(use) if u[0] == s]
            T, p, a, low, high, _ = pool([R[j] for j in i], [Y[j] for j in i])
            print(f"{s}, {len(i)} whales: swing {a:.0f} m ({low:.0f} to {high:.0f}), p {p:.4f}")
        for (s, k, v), r, y, q in zip(use, R, Y, x):
            T, p, a, low, high, _ = pool([r], [y])
            c = np.linalg.lstsq(np.c_[np.ones(len(y)), wave(r.t, 24.0), wave(r.t, HALF), wave(r.t, M2)], y, rcond=None)[0][-2:]
            print(f"  {k}: raw swing {np.hypot(*c):.0f} m, deepest {np.arctan2(c[1], c[0]) % (2 * np.pi) / 2 / np.pi * M2:.1f} h; freed of noise {a:.0f} m ({low:.0f} to {high:.0f}), p {p:.3f}, {len(y)} dives")


if __name__ == "__main__":
    main()
