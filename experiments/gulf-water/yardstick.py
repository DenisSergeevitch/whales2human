"""The tide as a yardstick: how much does water move the bearings of the whales inside the Gulf? See plan-yardstick.md

    python3 yardstick.py frames SITE=WORK [...]       hydrophones to compass: for each recorder the bearing in our tables of the arms of hydrophones 2 and 4 (frames.json)
    python3 yardstick.py check                        the same step at the entrance, where another way to north is known
    python3 yardstick.py limits                       blind: how far would all whales have to be before water alone falls short
    python3 yardstick.py power                        blind: what answer would whales carried in full give, at 1 to 3 times the measured distances (yardstick-expected.json)
    python3 yardstick.py score RECORDER=NORTH:SWAPPED [...]     the planned score

A whale that water carries turns its bearing by current / distance. The tide is known to the hour, so the whales' answer to it gives the mean of 1 / distance,
with nothing assumed about distance, depth or speed. If the tide moves them little, no other water of the model moves them much.

With --distances: ranges of @lemonleks, and in power a whale has its own range where there is one. The others are dealt one as before."""
import csv
import gzip
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
import north as N                                                                     # noqa: E402
from carry import DEG, PLACE, model, rate                                             # noqa: E402
from near_water import ALIKE, FAST, LIMIT, THEIRS, TRIES, Measured, ranges, whales                    # noqa: E402

T, HOURS = N.T, N.T.HOURS
CURRENTS, FRAMES, EXPECTED = HERE / "currents.csv.gz", HERE / "frames.json", HERE / ("yardstick-expected-theirs.json" if THEIRS else "yardstick-expected.json")
KEY = {("aeon2", "AMAR507"): "2022-507", ("aeon2-ecs", "AMAR507"): "2024-507", ("aeon4", "AMAR504"): "2022-504", ("aeon4-job", "AMAR929"): "2023-929", ("aeon5-wib", "AMAR696"): "2023-696"}
ENTRANCE = {"aeon1/AMAR511": ("AMAR511", -141.9, "yes"), "aeon1-nec/AMAR700": ("AMAR700", 123.0, "yes"), "aeon1-nec/AMAR370": ("AMAR370", -142.8, "yes")}
FACTORS = (1, 1.5, 2, 3)
OFF = 0.8                                             # at the entrance the model is off by 28 degrees and 0.8 hours: cos 28 x cos 23 = 0.81 of the tide is seen


def hours(s):
    return (np.datetime64(f"{s[:4]}-{s[4:6]}-{s[6:8]}T{s[9:11]}:{s[11:13]}:{s[13:15]}") - np.datetime64("2020-01-01")) / np.timedelta64(1, "h")


def tide(place, kind):
    """steady part and five tides of the model there, true east and north"""
    r = [x for x in csv.DictReader(gzip.open(CURRENTS, "rt")) if x["place"] == place]
    t = np.array([(np.datetime64(x["time"]) - np.datetime64("2020-01-01")) / np.timedelta64(1, "h") for x in r])
    X = np.column_stack([np.ones(len(t))] + [g(2 * np.pi * t / p) for p in HOURS.values() for g in (np.cos, np.sin)])
    out = {}
    for u, n in (("u", "east"), ("v", "north")):
        y = np.array([float(x[f"{kind}_{n}"]) for x in r])
        ok = np.isfinite(y)
        b = np.linalg.lstsq(X[ok], y[ok], rcond=None)[0]
        out[u] = {"steady": b[0], **{k: [b[1 + 2 * i], b[2 + 2 * i]] for i, k in enumerate(HOURS)}}
    return out


def tracks(path=None):
    """(site, recorder) -> hour, bearing, drift (degrees a minute) and its error, of whales with four minutes or more"""
    import near_water
    keep, near_water.TRACKS = near_water.TRACKS, path or near_water.TRACKS
    out = {}
    for (name, day), v in whales().items():
        unit, s = name.split(".")
        out.setdefault((day[:-8], unit), []).extend((hours(s) + w[:, 0].mean() / 3600, w[:, 1].mean(), *rate(w)) for _, w in v if len(w) >= 4)
    near_water.TRACKS = keep
    return {k: np.array(v).T for k, v in out.items()}


def compass(b, frame, north, swapped):
    """bearing of our tables to degrees from true north, clockwise. In #3158 a bearing runs from the arm of hydrophone 2 to that of 4, or from 4 to 2 where they are
    swapped, and north is taken off"""
    x = frame["four" if swapped == "yes" else "two"]
    return N.turned(sense(frame, swapped) * (np.asarray(b) - x) - north)


def sense(frame, swapped):
    """1 if bearings of our tables grow clockwise on the compass, -1 if not. Drifts change sign with it"""
    return (1 if N.turned(frame["four"] - frame["two"]) > 0 else -1) * (-1 if swapped == "yes" else 1)


def fit(h, b, d, e, flow, weight=None):
    """mean of 1 / distance, per km, from the drifts. b in degrees from true north. Same nuisance as in carried.py; far-off drifts are cut at four spreads"""
    sd = 1.4826 * np.median(abs(d - np.median(d)))
    w = 1 / (e ** 2 + sd ** 2) * (1 if weight is None else weight)
    a = np.radians(b)
    f = DEG * (flow[:, 0] * np.cos(a) - flow[:, 1] * np.sin(a)) / 1000               # water to the right of the line of sight makes a bearing from north grow
    X = np.column_stack([T.columns(h, b)[:, :5], f])
    A = (X * w[:, None]).T @ X
    return np.linalg.solve(A, (X * w[:, None]).T @ np.clip(d, -4 * sd, 4 * sd))[5], A[5, 5]


def water(t, h):
    return np.stack([sum(t[k][p][0] * np.cos(2 * np.pi * h / HOURS[p]) + t[k][p][1] * np.sin(2 * np.pi * h / HOURS[p]) for p in HOURS) for k in "uv"], 1)


def pooled(parts, kind, reps=2000, seed=0):
    """parts: list of (place, h, b, d, e). Whole weeks are drawn, each recorder by itself. Recorders are weighed by the inverse square of their error"""
    rng, best, se, draws = np.random.default_rng(seed), [], [], []
    for place, h, b, d, e in parts:
        f = water(tide(place, kind), h)
        x = np.array([fit(h, b, d, e, f, N.drawn(h, rng))[0] for _ in range(reps)])
        best.append(fit(h, b, d, e, f)[0]), se.append(x.std()), draws.append(x)
    w = 1 / np.array(se) ** 2
    all_ = np.array(draws).T @ w / w.sum()
    return np.array(best), np.array(se), np.array(best) @ w / w.sum(), np.percentile(all_, [2.5, 97.5]), all_


def alone(P, W, scale, tries=TRIES):
    """as near_water.py: how often water alone makes the pairs as much alike as the real ones, with and without the heaviest run of dates. A distance twice as long
    is the same as water half as strong"""
    from near_water import SEASON, z
    top, out = int(np.bincount(P.unit, abs(P.real)).argmax()), []
    for name, k in (("mean of 100 to 200 m", "mean"), ("strongest level below 50 m", "top")):
        for f in (1, FAST):
            rng, made = np.random.default_rng(3), np.zeros((tries, len(P.rows)))
            when_ = [np.flatnonzero(abs((W[k][PLACE[r[0][:5]]][:, 0] - s + 182) % 365 - 182) <= SEASON) for r, s in zip(P.rows, P.season)]
            for t in range(tries):
                turn, moment = {}, {}
                for i, ((day, c, side), m) in enumerate(zip(P.rows, when_)):
                    g, w = turn.setdefault(day[:-8], rng.uniform(0, 2 * np.pi)), W[k][PLACE[day[:5]]]
                    if day not in moment:
                        moment[day] = w[m[rng.integers(len(m))], 1:]
                    e, swap, x = moment[day] * f / scale[k][i], rng.integers(2), c
                    for s, (b, d, err, r, near, same) in enumerate(side):
                        if s == swap:
                            _, _, d, err, r = P.pool[near[rng.integers(len(near))]]
                        elif r is None:
                            r = same[rng.integers(len(same))]
                        q = np.radians(b) + g
                        x *= z((d + DEG * (e[1] * np.cos(q) - e[0] * np.sin(q)) / r) / err)
                    made[t, i] = x
            out.append((f"{name}, times {f}", made.sum(1) / abs(made).sum(1), P.reach(made), P.reach(made, leave=top)))
    return out


def made_up(a):
    """whales carried in full by the tide, with the distances of near_water.py times some factor. Hours and bearings are those of the recorder, drift, error and
    distance those of another of its whales near the same bearing. North is drawn at random, so nothing is learnt about the real answer"""
    key, label, sets = a
    pool, rng, out = Measured().pool, np.random.default_rng(3), {}
    h, b, d, e = tracks()[key]
    r = np.array([pool[rng.choice(np.argsort(abs(abs(pool[:, 2]) - abs(x)))[:ALIKE], size=sets), 4] for x in d])
    if THEIRS:
        far = ranges()
        own = [far.get((name, i)) for (name, day), v in whales().items() if (day[:-8], name.split(".")[0]) == key for i, w in v if len(w) >= 4]
        r = np.array([row if x is None else np.full(sets, x) for x, row in zip(own, r, strict=True)])
    near = [np.flatnonzero(abs(N.turned(b - x)) < 30) for x in b]
    for kind in ("mean", "top"):
        w = water(tide(PLACE[key[0][:5]], kind), h)
        for by in FACTORS:
            k = []
            for n in range(sets):
                north = rng.uniform(0, 360)
                q = np.radians(b + north)
                f, o = DEG * (w[:, 0] * np.cos(q) - w[:, 1] * np.sin(q)), np.array([rng.choice(x) for x in near])
                k.append(fit(h, b + north, d[o] + f / (r[o, n] * by), e[o], w)[0])
            out[f"{kind} {by}"] = [round(float(np.mean(k)), 4), round(float(np.std(k)), 4)]
    return label, len(h), float(np.mean(1000 / r)), out


def times_as_far(upper, expected):
    """by what factor the distances must grow at least, so that whales carried in full answer no more than this. Straight lines in 1 / factor"""
    x, y = np.array([0] + [1 / k for k in FACTORS[::-1]]), np.array([0] + [expected[k] for k in FACTORS[::-1]])
    if upper <= 0:
        return np.inf
    return y[-1] / upper if upper >= y[-1] else 1 / np.interp(upper, y, x)


def limit(by):
    P = Measured()
    s = np.full(len(P.rows), by)
    return by, [(n, a, b) for n, _, a, b in alone(P, model(CURRENTS), {"mean": s, "top": s}, 2000)]


if __name__ == "__main__":
    what = sys.argv[1]
    if what == "frames":
        import late as L
        lander, out = L.lander, {}
        for a in sys.argv[2:]:
            site, work = a.split("=")
            with Pool(4) as p:
                cal, arms, good = L.as_built(np.concatenate(p.map(L.loud, sorted(Path(work, "clicks").glob("*.npz")), chunksize=32)))
            unit = next(Path(work, "clicks").glob("*.npz")).name.split(".")[0]
            b, _ = lander.azel(np.eye(3), cal["up"])                                  # axes of the frame: hydrophones 1, 2 and 4 seen from hydrophone 3
            out[f"{site}/{unit}"] = dict(two=round(float(b[1]), 2), four=round(float(b[2]), 2), up=round(float(cal["up"][0]), 3))
            print(site, unit, out[f"{site}/{unit}"], f"{good:.0%} of loud clicks fit", flush=True)
        json.dump(out, open(FRAMES, "w"), indent=1)
    elif what == "check":
        F, N.TRACKS = json.load(open(FRAMES)), [HERE.parent / "aeon" / "built-entrance.csv.gz"]
        fr = N.frames()
        for k, (unit, north, swapped) in ENTRANCE.items():
            sign, off, *_ = fr[unit]
            b = np.arange(0, 360, 30.)
            table = (90 - north) - (sign * b + off)                                   # through the whales of T-2986, whose bearings run from the arm of 2 to that of 4
            print(k, "compass by hydrophones minus compass by the whales of T-2986:", np.round(N.turned(compass(b, F[k], north, swapped) - table), 1))
        parts = [("entrance", h, compass(b, F[f"{s}/{u}"], *ENTRANCE[f"{s}/{u}"][1:]), d * sense(F[f"{s}/{u}"], ENTRANCE[f"{s}/{u}"][2]), e)
                 for (s, u), (h, b, d, e) in tracks(HERE.parent / "aeon" / "built-entrance.csv.gz").items()]
        for kind in ("mean", "top"):
            k, se, all_, ci, _ = pooled(parts, kind)
            print(f"entrance, {kind}: mean of 1/distance per km", " ".join(f"{a:+.3f} ± {s:.3f}" for a, s in zip(k, se)), f"| together {all_:+.3f} ({ci[0]:+.3f} to {ci[1]:+.3f})")
    elif what == "limits":
        P = Measured()
        place = np.array([PLACE[r[0][:5]] for r in P.rows])
        for p in sorted(set(place)):
            print(f"{p}: {(place == p).sum()} pairs, {abs(P.real[place == p]).sum() / abs(P.real).sum():.0%} of the weight")
        print(f"mean of 1/distance of the {len(P.pool)} whales with a distance: {np.mean(1000 / P.pool[:, 4]):.3f} per km")
        with Pool(4) as p:
            for by, rows in p.imap(limit, (1, 1.5, 2, 3)):
                print(f"all whales {by} times as far, 1/distance {np.mean(1000 / P.pool[:, 4]) / by:.3f} per km:", "; ".join(f"{n} {a:.1%} / {b:.1%}" for n, a, b in rows), flush=True)
    elif what == "power":
        jobs, out = [(k, v, 200) for k, v in KEY.items()], {}
        with Pool(4) as p:
            for label, n, mean, x in p.imap(made_up, jobs):
                out[label] = x
                print(f"{label}: {n} whales, mean of 1/distance put in {mean:.3f} per km. Found, with error of one set:", "; ".join(f"{k} {a:.3f} ± {s:.3f}" for k, (a, s) in x.items()), flush=True)
        json.dump(out, open(EXPECTED, "w"), indent=1)
    elif what == "score":
        F, E, tr = json.load(open(FRAMES)), json.load(open(EXPECTED)), tracks()
        given, name = dict(x.split("=") for x in sys.argv[2:]), {v: k for k, v in KEY.items()}
        parts, labels = [], sorted(given)
        for g in labels:
            (site, unit), (north, swapped) = name[g], given[g].split(":")
            h, b, d, e = tr[site, unit]
            f = F[f"{site}/{unit}"]
            parts.append((PLACE[site[:5]], h, compass(b, f, float(north), swapped), d * sense(f, swapped), e))
        P, W, scale = Measured(), model(CURRENTS), {}
        where = np.array([PLACE[r[0][:5]] for r in P.rows])
        pool_scale = {}
        for kind in ("mean", "top"):
            print({"mean": "tide as mean of 100 to 200 m", "top": "tide at the strongest level"}[kind])
            by = {}
            for group in ("jordan", "second", "all"):
                some = [i for i, p in enumerate(parts) if group in (p[0], "all")]
                if not some:
                    continue
                k, se, best, ci, _ = pooled([parts[i] for i in some], kind)
                w = 1 / se ** 2 / (1 / se ** 2).sum()
                want = {f: float(sum(a * E[labels[i]][f"{kind} {f}"][0] for a, i in zip(w, some))) for f in FACTORS}
                by[group] = times_as_far(ci[1] / OFF, want)
                print(f"    {group:7s}", ", ".join(f"{labels[i]} {a:+.3f} ± {s:.3f}" for i, a, s in zip(some, k, se)), f"| together {best:+.3f} ({ci[0]:+.3f} to {ci[1]:+.3f}) per km, whales carried in full {want[1]:.3f}."
                      f" So at least {by[group]:.1f} times as far as measured")
            scale[kind] = np.array([by.get(p, by["all"]) for p in where])
            pool_scale[kind] = np.full(len(where), by["all"])
        for label, s in (("THE VOTE, each place with its own yardstick", scale), ("no vote, one yardstick for all places", pool_scale)):
            rows = alone(P, W, s)
            print(label)
            for n, x, a, b in rows:
                print(f"    {n:44s} {x.mean():+.3f} ({np.percentile(x, 2.5):+.2f} to {np.percentile(x, 97.5):+.2f}), real {P.real.sum() / abs(P.real).sum():+.3f}, as much alike in {a:.1%}, without the heaviest run {b:.1%}")
            good = np.array([(a < LIMIT, b < LIMIT) for _, _, a, b in rows])
            print("    BY THE RULE:" if s is scale else "    the same rule:", "WATER ALONE DOES NOT MAKE IT" if good.all() else "WATER ALONE STAYS POSSIBLE", f"({good[:, 0].sum()} and {good[:, 1].sum()} of 4 cases below 5%)", flush=True)
