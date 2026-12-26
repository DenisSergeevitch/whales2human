"""Do whales that hunt together in Jordan Basin move faster than the water that was measured there? See plan-hour-by-hour.md

    python3 hour_by_hour.py water                  the buoy against the model, nothing about whales
    python3 hour_by_hour.py count                  whales, pairs and dates, nothing about how they move
    python3 hour_by_hour.py power                  blind: made-up pairs with a common speed of their own
    python3 hour_by_hour.py score                  the planned score, once
    python3 hour_by_hour.py attacks                the attacks that the plan names, after the score

A whale's change of bearing times its distance is its speed across the line of sight. If two whales go along with something common, their speeds agree with the
difference of their bearings. The square of the common speed is S = 2 sum(c v w) / sum(c c), c the cosine of that difference. Water alone gives S too: both whales
of a pair are replaced by whales of other days at the same recorder, near the same bearings, and carried by the water of that hour."""
import csv
import gzip
import sys
from collections import defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import far as F                                                                       # noqa: E402,F401
import near_water as N                                                                # noqa: E402
import yardstick as Y                                                                 # noqa: E402
from again import AWAY, NEAR, when                                                    # noqa: E402
from carry import DEG, SEASON, rate                                                   # noqa: E402

RANGES, BUOY, MODEL = HERE / "measured" / "ranges.csv", HERE / "measured" / "M01-currents.csv.gz", HERE / "buoy-model.csv.gz"
NORTH = {"2022-504": (12.9, "yes"), "2023-929": (-9.6, "no")}                         # @lemonleks, #3158, as in test 5
OWN, CUT, FEW, FASTER, TRIES, LIMIT = 0.5, 1.5, 5, 1.5, 4000, 0.05                    # m/s: usual own speed across, speeds beyond are cut; strangers wanted; water 1.5 times as strong
YEAR = 365.25 * 24


def tides(h):
    return np.column_stack([np.ones(len(h))] + [g(2 * np.pi * h / p) for p in Y.HOURS.values() for g in (np.cos, np.sin)])


def hour(s):
    return (np.datetime64(s) - np.datetime64("2020-01-01")) / np.timedelta64(1, "h")


def across(b, w):
    """water w (east + i north) to the right of the line of sight, which makes a bearing from north grow"""
    a = np.radians(b)
    return w.real * np.cos(a) - w.imag * np.sin(a)


class Water:
    """at the recorder: the tide measured at the buoy, brought over with the model, and the rest of the current as the buoy has it at some moment"""

    def __init__(self, kind):
        r = list(csv.DictReader(gzip.open(BUOY, "rt")))
        self.h = np.array([hour(x["hour_utc"]) for x in r])
        y = np.array([complex(float(x[f"{kind}_east"]), float(x[f"{kind}_north"])) for x in r]) / 100
        self.b = np.linalg.lstsq(tides(self.h).astype(complex), y, rcond=None)[0]
        self.rest = y - tides(self.h)[:, 1:] @ self.b[1:]
        at = defaultdict(dict)
        for x in csv.DictReader(gzip.open(MODEL, "rt")):
            at[x["time"]][x["place"]] = complex(float(x[f"{kind}_east"]), float(x[f"{kind}_north"]))
        t = sorted(k for k in at if len(at[k]) == 2)
        X = tides(np.array([hour(k) for k in t])).astype(complex)
        p, q = (X[:, 1:] @ np.linalg.lstsq(X, np.array([at[k][w] for k in t]), rcond=None)[0][1:] for w in ("buoy", "jordan"))
        self.over = (np.conj(p) @ q) / (np.conj(p) @ p)                               # tide at the recorder over tide at the buoy, in the model
        self.model = at
        self.where = {int(round(k)): i for i, k in enumerate(self.h)}

    def tide(self, h):
        return self.over * (tides(np.atleast_1d(h))[:, 1:] @ self.b[1:])


class Pairs:
    def __init__(self, column="range_m", nearer=1.0, sure=False):
        far = {(r["recording"], int(r["whale"])): float(r[column] or r["range_m"]) / nearer for r in csv.DictReader(open(RANGES)) if r["sure"] == "yes" or not sure}
        frames, pool, rows = Y.json.loads(Y.FRAMES.read_text()), defaultdict(list), []
        for (name, day), v in N.whales().items():
            place = (day[:-8], name.split(".")[0])
            ear, frame = Y.KEY.get(place), frames.get("/".join(place))
            if ear not in NORTH:
                continue
            to = lambda x, f=frame, k=NORTH[ear]: float(Y.compass(x, f, *k))
            s, t0 = Y.sense(frame, NORTH[ear][1]), Y.hours(name.split(".")[1])

            def move(x, r):
                d, e = rate(x)
                return to(x[:, 1].mean()), s * d * r / DEG, e * r / DEG

            for i, x in v:
                if (name, i) in far and len(x) >= 4:
                    pool[ear].append((when(day), *move(x, far[name, i]), t0 + x[:, 0].mean() / 3600))
            for a, (i, one) in enumerate(v):
                for j, two in v[:a]:
                    lo, hi = max(one[0, 0], two[0, 0]), min(one[-1, 0], two[-1, 0])
                    p, q = (x[(x[:, 0] >= lo) & (x[:, 0] <= hi)] for x in (one, two))
                    if hi - lo < F.OVERLAP or min(len(p), len(q)) < 4 or abs(float(F.turn(p[:, 1].mean() - q[:, 1].mean()))) < F.APART or (name, i) not in far or (name, j) not in far:
                        continue
                    rows.append((ear, when(day), t0 + (lo + hi) / 7200, move(p, far[name, i]), move(q, far[name, j])))
        self.ear, self.day, self.h = [r[0] for r in rows], np.array([r[1] for r in rows]), np.array([r[2] for r in rows])
        x = np.array([[r[3], r[4]] for r in rows])
        self.b, self.v, self.e = x[..., 0], x[..., 1], x[..., 2]
        self.c = np.cos(np.radians(self.b[:, 0] - self.b[:, 1]))
        u = np.unique(self.day)
        self.unit = np.searchsorted(u[np.r_[True, np.diff(u) > 1]], self.day, side="right") - 1
        self.pool, start = np.concatenate([np.array(pool[k]) for k in NORTH]), dict(zip(NORTH, np.cumsum([0] + [len(pool[k]) for k in NORTH])))
        self.at = np.repeat(np.arange(len(NORTH)), [len(pool[k]) for k in NORTH])
        self.near = []
        for i, k in enumerate(self.ear):
            mine = np.arange(start[k], start[k] + len(pool[k]))
            mine = mine[abs(self.pool[mine, 0] - self.day[i]) >= AWAY]
            for s in (0, 1):
                off = abs(F.turn(self.pool[mine, 1] - self.b[i, s]))
                self.near.append(mine[off < NEAR] if (off < NEAR).sum() >= FEW else mine[np.argsort(off)[:FEW]])

    def strangers(self, rng, n):
        """for n tries, each pair and side: number of a stranger"""
        return np.stack([k[rng.integers(len(k), size=n)] for k in self.near], 1).reshape(n, -1, 2)

    def flow(self, W, rng, n):
        """water of n tries at each pair: the tide of its hour and the rest of another moment within 45 days of the season, the same shift for all pairs of a run of dates"""
        out, tide = np.empty((n, len(self.h)), complex), W.tide(self.h)
        for u in np.unique(self.unit):
            k = np.flatnonzero(self.unit == u)
            days = np.array([d for d in range(-1200, 1201) if abs((d + 182.6) % 365.25 - 182.6) <= SEASON and all(int(round(self.h[i])) + 24 * d in W.where for i in k)])
            d = days[rng.integers(len(days), size=n)]
            for i in k:
                out[:, i] = tide[i] + W.rest[[W.where[int(round(self.h[i])) + 24 * x] for x in d]]
        return out

    def parts(self, v, e):
        """numerator and denominator of S by runs of dates; v, e: tries, pairs, sides"""
        w = 1 / ((OWN ** 2 + e ** 2).prod(-1))
        num, den = 2 * w * self.c * np.clip(v, -CUT, CUT).prod(-1), w * self.c ** 2
        put = np.eye(self.unit.max() + 1)[self.unit]
        return num @ put, den @ put

    def water(self, W, factor, n, seed=3):
        rng = np.random.default_rng(seed)
        k, flow = self.strangers(rng, n), factor * self.flow(W, rng, n)
        return self.parts(self.pool[k, 2] + across(self.b[None], flow[..., None]), self.pool[k, 3])

    def reach(self, real, made, seed=9, leave=None):
        """how often is water alone as strong as the real pairs, the same runs of dates drawn for both"""
        rng, units = np.random.default_rng(seed), np.array([u for u in range(self.unit.max() + 1) if u != leave])
        k = units[rng.integers(len(units), size=(len(made[0]), len(units)))]
        t = np.arange(len(made[0]))[:, None]
        return float(np.mean(made[0][t, k].sum(1) / made[1][t, k].sum(1) >= real[0][0][k].sum(1) / real[1][0][k].sum(1)))


def answer(P, W, v, e, n=2000, seed=5):
    """share of the measured tide that the whales go along with: slope of speed across the line of sight, weeks drawn again, the widest interval of seven week starts"""
    x = across(P.pool[:, 1], W.tide(P.pool[:, 4]))
    w = 1 / (OWN ** 2 + e ** 2)
    num, den, rng, ends = w * x * np.clip(v, -CUT, CUT), w * x * x, np.random.default_rng(seed), []
    for start in range(7):
        u = np.unique((P.pool[:, 0] + start) // 7, return_inverse=True)[1]
        p, q = np.bincount(u, num), np.bincount(u, den)
        k = rng.integers(len(p), size=(n, len(p)))
        ends.append(np.percentile(p[k].sum(1) / q[k].sum(1), [2.5, 97.5]))
    ends = np.array(ends)
    return num.sum() / den.sum(), ends[:, 0].min(), ends[:, 1].max()


def carried(a):
    """whales whose own way has nothing to do with the tide: speeds dealt out again among whales of one recorder, days apart, then carried in part"""
    seed, share = a
    P, rng, W = Pairs(), np.random.default_rng(seed), Water("mean")
    day, ear = P.pool[:, 0], P.at
    k = np.array([rng.choice(np.flatnonzero((ear == ear[i]) & (abs(day - day[i]) >= AWAY))) for i in range(len(day))])
    return answer(P, W, P.pool[k, 2] + share * across(P.pool[:, 1], W.tide(P.pool[:, 4])), P.pool[k, 3], 400, seed)


def cases(P, waters, v, n, seed=3):
    real = P.parts(v[None], P.e[None])
    top = int(abs(real[0][0]).argmax())
    out = []
    for kind, W in waters.items():
        for f in (1, FASTER):
            made = P.water(W, f, n, seed)
            out.append((kind, f, P.reach(real, made), P.reach(real, made, leave=top), np.median(made[0].sum(1) / made[1].sum(1))))
    return real, top, out


def verdict(out):
    return "WATER ALONE FALLS SHORT" if all(max(a, b) <= LIMIT for _, f, a, b, _ in out if f == 1) else "WATER ALONE STAYS POSSIBLE"


def speed(s):
    return float(np.sign(s) * np.sqrt(abs(s)))


def report(P, waters, n):
    for k, W in waters.items():
        print("whales go along with {:.2f} ({:.2f} to {:.2f}) of the tide, ".format(*answer(P, W, P.pool[:, 2], P.pool[:, 3])) + WATERS[k])
    real, top, out = cases(P, waters, P.v, n)
    rng, m = np.random.default_rng(11), P.unit.max() + 1
    k = rng.integers(m, size=(4000, m))
    lo, hi = np.percentile(real[0][0][k].sum(1) / real[1][0][k].sum(1), [2.5, 97.5])
    print(f"common speed of pairs {speed(real[0].sum() / real[1].sum()):.2f} m/s ({speed(lo):.2f} to {speed(hi):.2f})")
    for kind, f, a, b, s in out:
        print(f"    water {f} times {WATERS[kind]}: gives {speed(s):.2f} m/s, as strong as real pairs in {a:.1%}, without the heaviest run of dates {b:.1%}")
    a = answer(P, waters["mean"], P.pool[:, 2], P.pool[:, 3])
    print("    BY THE RULE:", "NOT SHOWN TO GO WITH THE TIDE" if a[1] <= 0 else "WITH THE TIDE, " + ("LESS THAN IN FULL" if a[2] < 1 else "PERHAPS IN FULL"), "|", verdict(out), flush=True)


WATERS = {"mean": "mean of 100 to 200 m", "top": "strongest level below 50 m"}


def world(a):
    """strangers in both places, the water of that hour, and a way that all whales of a run of dates or of a recording swim"""
    seed, common, whole = a
    P, rng = Pairs(), np.random.default_rng(seed)
    waters = {k: Water(k) for k in WATERS}
    k = P.strangers(rng, 1)[0]
    v, P.e = P.pool[k, 2] + across(P.b, P.flow(waters["mean"], rng, 1)[0][:, None]), P.pool[k, 3]
    g = P.unit if whole else np.unique(P.h.round(1), return_inverse=True)[1]
    v = v + across(P.b, (common * np.exp(2j * np.pi * rng.random(g.max() + 1)))[g][:, None])
    real, _, out = cases(P, waters, v, 800, seed)
    return speed(real[0].sum() / real[1].sum()), verdict(out) == "WATER ALONE FALLS SHORT", [max(q[2], q[3]) for q in out], [speed(q[4]) for q in out]


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "water":
        for k, name in WATERS.items():
            W = Water(k)
            t = tides(W.h)[:, 1:] @ W.b[1:]
            m = Y.water(Y.tide("jordan", k), W.h) @ [1, 1j]
            s = (np.conj(m) @ W.tide(W.h)) / (np.conj(m) @ m)
            r = [W.model[q]["buoy"] for q in W.model if len(W.model[q]) == 2]
            X = tides(np.array([hour(q) for q in W.model if len(W.model[q]) == 2]))
            part = X[:, 1:] @ np.linalg.lstsq(X.astype(complex), np.array(r), rcond=None)[0][1:]
            print(f"{name}: model at the buoy, 2025: {np.sqrt((abs(np.array(r)) ** 2).mean()):.3f} m/s, tide {np.sqrt((abs(part) ** 2).mean()):.3f}, rest {np.sqrt((abs(np.array(r) - part) ** 2).mean()):.3f}")
            print(f"{name}: buoy measured {np.sqrt((abs(t + W.rest) ** 2).mean()):.3f} m/s, tide {np.sqrt((abs(t) ** 2).mean()):.3f}, rest {np.sqrt((abs(W.rest) ** 2).mean()):.3f}. "
                  f"Tide at the recorder over tide at the buoy, by the model: {abs(W.over):.2f}, turned {np.degrees(np.angle(W.over)):.0f}. So water at the recorder {np.sqrt((abs(W.tide(W.h) + W.rest) ** 2).mean()):.3f} m/s. "
                  f"Its tide, measured and brought over, against that of the model alone: {abs(s):.2f} times, turned {np.degrees(np.angle(s)):.0f}, alike {abs(np.vdot(m, W.tide(W.h))) / np.linalg.norm(m) / np.linalg.norm(W.tide(W.h)):.2f}")
        sys.exit()
    if what == "power":
        with Pool(4) as pool:
            for share in (0, 0.5, 1):
                q = np.array(pool.map(carried, [(s, share) for s in range(200)]))
                print(f"whales carried by {share} of the tide: share found {np.median(q[:, 0]):.2f}, eight in ten {np.percentile(q[:, 0], 10):.2f} to {np.percentile(q[:, 0], 90):.2f}, "
                      f"middle interval {np.median(q[:, 1]):.2f} to {np.median(q[:, 2]):.2f} | holds the truth {np.mean((q[:, 1] <= share) & (q[:, 2] >= share)):.0%}, above 0 {np.mean(q[:, 1] > 0):.0%}, below 1 {np.mean(q[:, 2] < 1):.0%}", flush=True)
            for whole in (True, False):
                for common in (0, 0.3, 0.45, 0.6, 0.8):
                    q = pool.map(world, [(s, common, whole) for s in range(100)])
                    s = np.array([x[0] for x in q])
                    print(f"own common way of {common} m/s for each {'run of dates' if whole else 'recording'}: common speed found {np.median(s):.2f}, eight in ten {np.percentile(s, 10):.2f} to {np.percentile(s, 90):.2f} | water alone falls short in {np.mean([x[1] for x in q]):.0%}, "
                          f"with water {FASTER} times as strong {np.mean([max(x[2]) <= LIMIT for x in q]):.0%} | common speed that water gives, by case {np.median([x[3] for x in q], 0).round(2)}", flush=True)
        sys.exit()
    P = Pairs()
    print(f"{len(P.pool)} whales with a distance, {len(P.h)} pairs in {P.unit.max() + 1} runs of dates, {len(set(P.day))} days; strangers for a side {np.percentile([len(k) for k in P.near], [0, 50])}")
    waters = {k: Water(k) for k in WATERS}
    if what == "score":
        report(P, waters, TRIES)
    if what == "attacks":
        for label, column, times in (("distances of our own, 1.3 times as far", "range_m", 1 / 1.3), ("distances 1.3 times nearer", "range_m", 1.3), ("the nearest distance that fits", "low_m", 1), ("the farthest distance that fits", "high_m", 1)):
            print(f"-- {label}")
            report(Pairs(column, times), waters, 1000)
        print("-- only whales with a sure distance")
        report(Pairs(sure=True), waters, 1000)
        for i, k in enumerate(NORTH):
            print(f"-- share of the tide, {k} alone:", end=" ")
            keep = P.at == i
            Q = Pairs()
            Q.pool = P.pool[keep]
            print("{:.2f} ({:.2f} to {:.2f})".format(*answer(Q, waters["mean"], Q.pool[:, 2], Q.pool[:, 3])))
        for t in (-3, -2, -1, 1, 2, 3, 6.2):
            Q = Pairs()
            Q.pool[:, 4] += t
            print(f"-- share of the tide {t:+} hours away: " + "{:.2f} ({:.2f} to {:.2f})".format(*answer(Q, waters["mean"], P.pool[:, 2], P.pool[:, 3])))
        for own, cut in ((1, CUT), (OWN, 1), (OWN, 3)):
            globals().update(OWN=own, CUT=cut)
            print(f"-- own speed {own}, speeds cut at {cut} m/s")
            report(P, waters, 1000)
