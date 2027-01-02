"""Do whales come nearer and go away together, and with the tide? A recorder that turns or leans cannot make that. See plan.md

    python3 together.py count        whales, pairs and dates, nothing about how whales move together
    python3 together.py power        blind: made-up movement for the real whales
    python3 together.py score        the planned score, once
    python3 together.py after        the attacks that the plan names

    A second word, degrees, takes angles between two whales from the whole degrees of the table: python3 together.py score degrees. Without it the program
    does what it did at the score. There bearings went to radians and back, and 12 degrees could come out as 11.99999999999999, so that a pair was lost
    that the plan wants (found by @DenisSergeevitch in review of #3591).

For each whale: r, its speed away from the recorder from echoes (radial.py), and t, its speed across to the right, from its change of bearing times its distance.
A turning recorder adds the same turn times distance to every t of a recording. It cannot touch any r. So products r r and r t of two whales tell a common way from a turn, t t does not."""
import csv
import gzip
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TABLE = HERE / "table"
ENTRANCE, SECOND, JORDAN = ["2022", "2023", "2024"], ["AE22023-705", "AEON2-507", "AEON2ECS-507"], ["AEON4-504", "AEON4JOB-929"]
INSIDE = SECOND + JORDAN                                                                # Wilkinson Basin is left out: distances of ships failed there
APART, LAP, AWAY, NEAR, FEW = 12, 1.0, 3, 30, 5                                         # degrees; minutes heard together; days, degrees and least number for a stranger
OWN, CUT, SPREAD = 0.5, 1.5, 2.5 ** 2 / 3                                               # m/s: usual own speed; cut of t; variance of a speed of which the echoes say nothing
TIDE = {"M2": 12.4206012, "N2": 12.65834751, "S2": 12.0, "K1": 23.93447213, "O1": 25.81933871}
GRID = 31.99                                                                            # degrees, axes of the model grid at the entrance
OVER = {"mean": 1.27 * np.exp(-1j * np.radians(18)), "top": 1.21 * np.exp(-1j * np.radians(17))}   # tide at the recorders of Jordan Basin over that at the buoy, 38 km away (#3410)
SEASON, TRIES, YEAR = 45, 4000, 365.25
DEGREES = sys.argv[-1] == "degrees"


def hour(s):
    return (np.datetime64(f"{s[:4]}-{s[4:6]}-{s[6:8]}T{s[9:11]}:{s[11:13]}:{s[13:15] or '00'}") - np.datetime64("2020-01-01")) / np.timedelta64(1, "h")


def angle(a, b):
    """degrees between two bearings given in radians"""
    if DEGREES:                                                                         # the table has whole degrees
        return abs(np.round((np.degrees(a) - np.degrees(b) + 180) % 360 - 180, 6))
    return abs(np.degrees(np.angle(np.exp(1j * (a - b)))))


class Whales:
    def __init__(self, where, sure=False, faster=1.0, lap=LAP, apart=APART, most=None, half=None):
        away = {(r["recorder"], r["recording"], r["whale"]): r for r in csv.DictReader(open(HERE / "away.csv"))}
        rows, by = [], defaultdict(list)
        for x in csv.DictReader(open(TABLE / "distances.csv")):
            if x["recorder"] not in where or not x["distance"] or not x["compass"] or (sure and x["sure"] != "yes"):
                continue
            a = away.get((x["recorder"], x["recording"], x["whale"]))
            e = float(a["away_error"]) if a else SPREAD ** 0.5
            d, lo, hi = float(x["distance"]), float(x["from"]), float(x["to"])
            if most and d > most:
                continue
            by[x["recorder"], x["recording"]].append(len(rows))
            rows.append((hour(x["recording"]) + (lo + hi) / 120, np.radians(float(x["compass"])), d, float(a["away"]) if a else 0.0, max(1 - e * e / SPREAD, 1e-4), e,
                         np.radians(float(x["turn_deg_min"])) / 60 * d, np.radians(0.4 / max(hi - lo, 1)) / 60 * d, where.index(x["recorder"]), lo, hi))
        self.h, self.b, self.d, self.r, self.rho, self.e, self.t, self.te, self.ear, lo, hi = np.array(rows).T
        self.r, self.t = self.r * faster, np.clip(self.t * faster, -CUT, CUT)
        self.day = np.floor(self.h / 24)
        self.pairs = np.array([(i, j) for v in by.values() for n, i in enumerate(v) for j in v[:n]
                               if angle(self.b[i], self.b[j]) >= apart and min(hi[i], hi[j]) - max(lo[i], lo[j]) >= lap])
        self.i, self.j = self.pairs.T
        u = np.unique(self.day[self.i])
        self.unit = np.searchsorted(u[np.r_[True, np.diff(u) > 1]], self.day[self.i], side="right") - 1
        self.units, self.dates = self.unit.max() + 1, len(u)
        self.room = np.zeros(len(rows), int)                                              # which recording
        for n, v in enumerate(by.values()):
            self.room[v] = n

    def tide(self, table="tides.json", turned=GRID):
        """the tide at the entrance, east + i north, m/s"""
        c = json.loads((HERE.parent / "tide" / table).read_text())
        u, v = (sum(c[k][n][0] * np.cos(2 * np.pi * self.h / p) + c[k][n][1] * np.sin(2 * np.pi * self.h / p) for n, p in TIDE.items()) for k in "uv")
        return (u + 1j * v) * np.exp(1j * np.radians(turned))


def away(b, w):
    return w.real * np.sin(b) + w.imag * np.cos(b)


def right(b, w):
    return w.real * np.cos(b) - w.imag * np.sin(b)


def share(W, w, r, t=None, by=None, n=4000, seed=5):
    """how much of the water the whales go along with, from r alone or from r and t. A steady current of each recorder is taken out. Weeks drawn again, the widest interval of seven week starts"""
    parts = [(r, away(W.b, w), W.rho, W.rho ** 2 * OWN ** 2 + W.rho * W.e ** 2, np.sin(W.b), np.cos(W.b))]
    if t is not None:
        parts.append((t, right(W.b, w), np.ones(len(r)), OWN ** 2 + W.te ** 2, np.cos(W.b), -np.sin(W.b)))
    ears = np.unique(W.ear)
    G = []
    for y, x, rho, var, a, b in parts:
        X = np.column_stack([rho * x] + [rho * z * (W.ear == k) for k in ears for z in (a, b)] + [y]) / np.sqrt(var)[:, None]
        G.append(X[:, :, None] * X[:, None, :])
    G, rng, ends = sum(G), np.random.default_rng(seed), []
    solve = lambda g: np.linalg.solve(g[..., :-1, :-1] + 1e-9 * np.eye(g.shape[-1] - 1), g[..., :-1, -1:])[..., 0, 0]
    for start in range(7):
        u = np.unique((W.day + start) // 7, return_inverse=True)[1]
        q = np.zeros((u.max() + 1, *G.shape[1:]))
        np.add.at(q, u, G)
        ends.append(np.percentile(solve(q[rng.integers(len(q), size=(n // 7, len(q)))].sum(1)), [2.5, 97.5]))
    ends = np.array(ends)
    return float(solve(G.sum(0))), ends[:, 0].min(), ends[:, 1].max()


def parts(W, r, t, rho, e, te, free=True):
    """numerator and denominator of the square of the common speed, by runs of dates. r, t ...: tries, pairs, sides. free: without t t, the part that a turning recorder can make"""
    s, c = np.sin(W.b[W.i] - W.b[W.j]), np.cos(W.b[W.i] - W.b[W.j])
    nr, nt = rho ** 2 * OWN ** 2 + rho * e ** 2, OWN ** 2 + te ** 2
    a, b = (..., 0), (..., 1)
    terms = [(rho[a] * rho[b] * c, r[a] * r[b], nr[a] * nr[b]), (rho[a] * s, r[a] * t[b], nr[a] * nt[b]), (-rho[b] * s, t[a] * r[b], nt[a] * nr[b])]
    if not free:
        terms.append((c, t[a] * t[b], nt[a] * nt[b]))
    put = np.eye(W.units)[W.unit]
    return sum(2 * k * x / v for k, x, v in terms) @ put, sum(k * k / v for k, _, v in terms) @ put


def real(W, free=True, r=None, t=None):
    at = lambda x: x[W.pairs][None]
    return parts(W, at(W.r if r is None else r), at(W.t if t is None else t), at(W.rho), at(W.e), at(W.te), free)


def luck(num, seed=11, n=20000):
    """how often do the runs of dates add up as high if each could as well have had the opposite sign"""
    s = np.random.default_rng(seed).choice([-1.0, 1.0], size=(n, len(num)))
    return float((1 + ((s @ num) >= num.sum() - 1e-12).sum()) / (n + 1))


def between(num, den, seed=7, n=4000):
    """95% from runs of dates drawn again, and widened for few and unequal runs (rule of #2716)"""
    k = np.random.default_rng(seed).integers(len(num), size=(n, len(num)))
    lo, hi = np.percentile(num[k].sum(1) / den[k].sum(1), [2.5, 97.5])
    mid, eff = num.sum() / den.sum(), den.sum() ** 2 / (den ** 2).sum()
    wide = STUDENT(max(eff - 1, 1)) / 1.96
    return lo, hi, mid - (mid - lo) * wide, mid + (hi - mid) * wide, eff


def STUDENT(df):
    """97.5% point of Student's t"""
    from scipy.stats import t
    return float(t.ppf(0.975, df))


class Buoy:
    """the water at the recorders of Jordan Basin: the measured tide of the hour, brought over, and the rest of the current as it was at the same hour of another day of the season"""

    def __init__(self, kind):
        r = list(csv.DictReader(gzip.open(TABLE / "M01-currents.csv.gz", "rt")))
        r = [x for x in r if x[f"{kind}_east"] and x[f"{kind}_north"]]
        h = np.array([(np.datetime64(x["hour_utc"]) - np.datetime64("2020-01-01")) / np.timedelta64(1, "h") for x in r])
        y = np.array([complex(float(x[f"{kind}_east"]), float(x[f"{kind}_north"])) for x in r]) / 100
        X = self.waves(h).astype(complex)
        self.k, self.over = np.linalg.lstsq(X, y, rcond=None)[0], OVER[kind]
        self.rest, self.where = y - X[:, 1:] @ self.k[1:], {int(round(k)): i for i, k in enumerate(h)}

    @staticmethod
    def waves(h):
        return np.column_stack([np.ones(len(h))] + [g(2 * np.pi * h / p) for p in TIDE.values() for g in (np.cos, np.sin)])

    def tide(self, h):
        return self.over * (self.waves(h)[:, 1:] @ self.k[1:])

    def flow(self, W, n, rng):
        h, out = W.h[W.i], np.empty((n, len(W.i)), complex)
        tide = self.tide(h)
        for u in range(W.units):
            k = np.flatnonzero(W.unit == u)
            days = np.array([d for d in range(-1200, 1201) if abs((d + YEAR / 2) % YEAR - YEAR / 2) <= SEASON and all(int(round(h[i])) + 24 * d in self.where for i in k)])
            d = days[rng.integers(len(days), size=n)]
            for i in k:
                out[:, i] = tide[i] + self.rest[[self.where[int(round(h[i])) + 24 * x] for x in d]]
        return out


def strangers(W):
    """for each pair and side the whales that can stand in: of the same recorder, days away, from about the same side"""
    out = []
    for i in W.pairs.ravel():
        k = np.flatnonzero((W.ear == W.ear[i]) & (abs(W.day - W.day[i]) >= AWAY))
        off = angle(W.b[k], W.b[i])
        out.append(k[off < NEAR] if (off < NEAR).sum() >= FEW else k[np.argsort(off)[:FEW]])
    return out


def carried(W, B, near, n=TRIES, seed=3, factor=1.0, free=False):
    """whales of other days in the place of both, carried by the water of the hour and by nothing else in common"""
    rng = np.random.default_rng(seed)
    k = np.stack([v[rng.integers(len(v), size=n)] for v in near], 1).reshape(n, -1, 2)
    w = factor * B.flow(W, n, rng)[..., None]
    b = W.b[W.pairs][None]
    return parts(W, W.r[k] + W.rho[k] * away(b, w), W.t[k] + right(b, w), W.rho[k], W.e[k], W.te[k], free)


def reach(a, made, leave=None, seed=9):
    """how often is water alone as strong as the real pairs, the same runs of dates drawn for both"""
    u = np.array([x for x in range(a[0].shape[1]) if x != leave])
    k, i = u[np.random.default_rng(seed).integers(len(u), size=(len(made[0]), len(u)))], np.arange(len(made[0]))[:, None]
    return float(np.mean(made[0][i, k].sum(1) / made[1][i, k].sum(1) >= a[0][0][k].sum(1) / a[1][0][k].sum(1)))


speed = lambda s: float(np.sign(s) * np.sqrt(abs(s)))


def one_way(W, **more):
    """test B: square of the common speed without t t"""
    num, den = (x[0] for x in real(W, **more))
    lo, hi, wlo, whi, eff = between(num, den)
    top = int(abs(num).argmax())
    rest = np.delete(num, top)
    return num.sum() / den.sum(), lo, hi, wlo, whi, luck(num), rest.sum() / np.delete(den, top).sum(), luck(rest), eff


def count():
    for name, where in (("entrance", ENTRANCE), ("inside", INSIDE), ("of these Jordan Basin", JORDAN)):
        W = Whales(where)
        d = sum(x for x in parts(W, *(np.zeros((1, len(W.i), 2)),) * 2, W.rho[W.pairs][None], W.e[W.pairs][None], W.te[W.pairs][None])[1])
        print(f"{name}: {len(W.h)} whales on {len(np.unique(W.day))} days, speed away known to 0.5 m/s for {(W.e < .5).sum()}, to 0.9 for {(W.e < .9).sum()}. {len(W.i)} pairs on {W.dates} days in {W.units} runs"
              f" of dates, worth {d.sum() ** 2 / (d ** 2).sum():.1f} equal ones")


def invented(W, rng, V=0.0, turn=0.0, w=0.0, part=0.0):
    """each whale gets a way of its own, one that all of its recording share, the share of a current, a turn of the recorder in degrees a minute, and the errors of measurement"""
    m, n = W.room.max() + 1, len(W.h)
    a = V * np.exp(1j * rng.uniform(0, 2 * np.pi, m))[W.room] + rng.normal(0, OWN, n) + 1j * rng.normal(0, OWN, n) + part * w
    r = W.rho * away(W.b, a) + rng.normal(0, 1, n) * np.sqrt(W.rho) * W.e
    return r, np.clip(right(W.b, a) + np.radians(rng.normal(0, turn, m)[W.room]) / 60 * W.d + rng.normal(0, 1, n) * W.te, -CUT, CUT)


def power(n=300):
    rng = np.random.default_rng(1)
    W = Whales(ENTRANCE)
    w = W.tide()
    for part in (0.0, 0.25, 0.5, 0.75):
        x = np.array([share(W, w, invented(W, rng, w=w, part=part)[0], n=700, seed=k) for k in range(n)])
        print(f"A, entrance, whales go along with {part} of the tide: found {x[:, 0].mean():.2f} +- {x[:, 0].std():.2f}, lower end above 0 in {np.mean(x[:, 1] > 0):.0%}")
    W = Whales(INSIDE)
    for V, turn in ((0, 0), (0, 0.9), (0.3, 0), (0.43, 0), (0.6, 0), (0.8, 0), (0.43, 0.9)):
        p = []
        for _ in range(n):
            num, den = (x[0] for x in real(W, True, *invented(W, rng, V, turn)))
            p.append((luck(num, n=2000), luck(np.delete(num, abs(num).argmax()), n=2000), num.sum() / den.sum()))
        p = np.array(p)
        print(f"B, inside, common way {V} m/s, recorder turns {turn} degrees a minute: p < .025 in {np.mean(p[:, 0] < .025):.0%}, also without the heaviest run p < .05 in"
              f" {np.mean((p[:, 0] < .025) & (p[:, 1] < .05)):.0%}. Square of the speed {p[:, 2].mean():.2f} +- {p[:, 2].std():.2f}")
    W = Whales(JORDAN)
    B, near = {k: Buoy(k) for k in OVER}, strangers(W)
    made = {k: carried(W, b, near, 1000) for k, b in B.items()}
    for V in (0.0, 0.43, 0.6, 0.8):
        x = []
        for _ in range(100):
            w = B["mean"].flow(W, 1, rng)[0]
            whole = np.zeros(len(W.h), complex)
            whole[W.i], whole[W.j] = w, w
            a = real(W, False, *invented(W, rng, V, w=whole, part=1.0))
            top = int(abs(a[0][0]).argmax())
            x.append(max(reach(a, m, leave) for m in made.values() for leave in (None, top)) <= 0.05)
        print(f"C, Jordan Basin, carried in full by the water and a common way of their own of {V} m/s: water alone falls short in {np.mean(x):.0%}")


def score():
    W = Whales(ENTRANCE)
    a = share(W, W.tide(), W.r)
    print(f"A. Entrance, {len(W.h)} whales: they come and go with {a[0]:.2f} ({a[1]:.2f} to {a[2]:.2f}) of the tide, from echoes alone: {'WITH THE TIDE' if a[1] > 0 else 'NOT SHOWN'}")
    W = Whales(INSIDE)
    s, lo, hi, wlo, whi, p, rest, q, eff = one_way(W)
    print(f"B. Inside, {len(W.i)} pairs in {W.units} runs of dates, worth {eff:.1f}: square of the common speed without what a turn can make {s:+.3f} ({lo:+.3f} to {hi:+.3f}), widened {wlo:+.3f} to {whi:+.3f}"
          f" m2/s2, speed {speed(s):.2f} m/s, p {p:.4f}. Without the heaviest run {rest:+.3f}, p {q:.4f}: "
          + ("NOT SHOWN" if p >= .025 else "A COMMON WAY, NO TURN" if q < .05 else "HANGS ON ONE RUN OF DATES"))
    W = Whales(JORDAN)
    B, near, a = {k: Buoy(k) for k in OVER}, strangers(W), real(W, False)
    d = share(W, B["mean"].tide(W.h), W.r, W.t)
    top, out = int(abs(a[0][0]).argmax()), {}
    for k, b in B.items():
        m = carried(W, b, near)
        out[k] = reach(a, m), reach(a, m, top), speed(np.median(m[0].sum(1) / m[1].sum(1)))
    print(f"C. Jordan Basin, {len(W.i)} pairs in {W.units} runs of dates: common speed {speed(a[0].sum() / a[1].sum()):.2f} m/s. "
          + "; ".join(f"water, {k}: {x[2]:.2f} m/s, as strong as real pairs in {x[0]:.1%}, without the heaviest run {x[1]:.1%}" for k, x in out.items())
          + f": {'WATER ALONE FALLS SHORT' if max(max(x[:2]) for x in out.values()) <= .05 else 'WATER ALONE STAYS POSSIBLE'}")
    print(f"D. Jordan Basin, {len(W.h)} whales go along with {d[0]:.2f} ({d[1]:.2f} to {d[2]:.2f}) of the measured tide, both speeds: {'WITH THE TIDE' if d[1] > 0 else 'NOT SHOWN'}")


def level(W):
    """r without the mean speed away of each recorder: whales that are followed go away more than they come (leaving.py), which the plan had not foreseen"""
    v, r = W.rho ** 2 * OWN ** 2 + W.rho * W.e ** 2, W.r.copy()
    for k in np.unique(W.ear):
        g = W.ear == k
        r[g] -= W.rho[g] * (W.rho * W.r / v)[g].sum() / (W.rho ** 2 / v)[g].sum()
    return r


def after():
    """no vote. First the four tests without the mean speed away, then the attacks that the plan names"""
    def b(name, W, r=None):
        s, lo, hi, wlo, whi, p, rest, q, eff = one_way(W, r=level(W) if r is None else r)
        print(f"  {name}: {s:+.3f} ({lo:+.3f} to {hi:+.3f}), widened {wlo:+.3f} to {whi:+.3f}, p {p:.4f}, without the heaviest run {rest:+.3f}, p {q:.4f}, {len(W.i)} pairs")

    W = Whales(ENTRANCE)
    print("A without the mean speed away: {:.2f} ({:.2f} to {:.2f}) of the tide".format(*share(W, W.tide(), level(W))))
    print("  by the second model of the tide: {:.2f} ({:.2f} to {:.2f})".format(*share(W, W.tide("tides-necofs.json", 0), level(W))))
    print("  the speed across, as known: {:.2f} ({:.2f} to {:.2f})".format(*only_t(W, W.tide())))
    h = W.h.copy()
    for k in (-3.1, -1, 1, 3.1, 6.2):
        W.h = h + k
        print("  tide of {:+.1f} hours: {:.2f} ({:.2f} to {:.2f})".format(k, *share(W, W.tide(), level(W))))
    W = Whales(INSIDE)
    print("B, square of the common speed, m2/s2")
    b("as planned", W, W.r)
    b("without the mean speed away of each recorder", W)
    for x in (20, 30):
        b(f"the same, pairs {x} degrees apart or more", Whales(INSIDE, apart=x))
    b("the same, only distances called sure", Whales(INSIDE, sure=True))
    b("the same, 85 km inside", Whales(SECOND))
    b("the same, Jordan Basin", Whales(JORDAN))
    r, s, c = level(W), np.sin(W.b[W.i] - W.b[W.j]), np.cos(W.b[W.i] - W.b[W.j])
    nr = W.rho ** 2 * OWN ** 2 + W.rho * W.e ** 2
    for name, x in (("as planned", W.r), ("without the mean", r)):
        k = (W.rho[W.i] * W.rho[W.j] * c, x[W.i] * x[W.j], nr[W.i] * nr[W.j])
        put = np.eye(W.units)[W.unit]
        num, den = (2 * k[0] * k[1] / k[2]) @ put, (k[0] ** 2 / k[2]) @ put
        print(f"  only r r, {name}: {num.sum() / den.sum():+.3f}, p {luck(num):.4f}")
    near, rng = strangers(W), np.random.default_rng(2)
    k = np.stack([v[rng.integers(len(v), size=4000)] for v in near], 1).reshape(4000, -1, 2)
    for name, x in (("as planned", W.r), ("without the mean", r)):
        n, d = parts(W, x[k], W.t[k], W.rho[k], W.e[k], W.te[k])
        a, m = real(W, r=x), n.sum(1) / d.sum(1)
        print(f"  whales of other days in the place of both, {name}: {m.mean():+.3f}, 97.5% of draws below {np.percentile(m, 97.5):+.3f}, as high as the real pairs in {np.mean(m >= a[0].sum() / a[1].sum()):.1%}")
    W = Whales(JORDAN)
    W.r = level(W)
    B, near, a = {k: Buoy(k) for k in OVER}, strangers(W), real(W, False)
    top = int(abs(a[0][0]).argmax())
    print(f"C without the mean speed away: common speed {speed(a[0].sum() / a[1].sum()):.2f} m/s; " + "; ".join(
        f"water, {k}: as strong in {reach(a, m):.1%}, without the heaviest run {reach(a, m, top):.1%}" for k, m in ((k, carried(W, x, near)) for k, x in B.items())))
    w = B["mean"].tide(W.h)
    print("D without the mean speed away: {:.2f} ({:.2f} to {:.2f}) of the measured tide, from r alone {:.2f} ({:.2f} to {:.2f}), from t alone {:.2f} ({:.2f} to {:.2f})".format(
        *share(W, w, W.r, W.t), *share(W, w, W.r), *only_t(W, w)))


def only_t(W, w):
    keep = W.rho
    W.rho = np.full(len(W.r), 1e-6)
    out = share(W, w, np.zeros(len(W.r)), W.t)
    W.rho = keep
    return out


if __name__ == "__main__":
    {"count": count, "power": power, "score": score, "after": after}[sys.argv[1]]()
