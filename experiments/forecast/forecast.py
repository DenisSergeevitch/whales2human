"""How much do the clicks of one hunting whale tell about the next minutes of another? See plan.md.

    python3 forecast.py development     fit on the development seasons and score them, each week with the coefficients of the others
    python3 forecast.py plant           the same with a whale that closes a share of the gap to the other whale
    python3 forecast.py test            the planned score, once: coefficients of the development seasons on all other seasons

Forecast at minute m of a recording from minutes m-2 and m-1, of minutes m+1 and m+2. Skill is the share of the squared error that goes when the
forecast is made, against naming what is usual at the place: 1 is a perfect forecast, 0 no help, below 0 harm.

Corrected on 27 December 2026. Bearings on both sides of 180 degrees were averaged as plain numbers. And whales heard exactly 20 minutes earlier were left out in part, because
hours were compared as rounded numbers. The outputs as first published are made with ANGLES=plain CLOCK=float."""
import csv
import gzip
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
APART, HOUR = 15.0, (20 / 60, 1.5)   # degrees between two whales, hours back for a whale of another recording
SEASON, FEW = 720.0, 5               # h back for what is usual at the place, and whales needed
CUT = 0.7                            # log pace
FILES = {"development": (("2018-2019",), ("adeon-2018-2020", "northeast-2022")),
         "test": (("2017-2018", "2019-2020"), ("escarpment-2017", "adeon-other", "northeast-2023", "northeast-2024", "gulf"))}
WHO = ("another whale", "all the others", "its own", "its own and another's", "a whale of the hour", "a whale of another day")
BOTH = WHO[3]
REPS = 4000
PLAIN = os.environ.get("ANGLES") == "plain"
ROUGH = os.environ.get("CLOCK") == "float"


def turn(x):
    return (x + 180) % 360 - 180


def unroll(b):
    """bearings of one track without the jump at 180 degrees: the circle is cut where the track has its largest gap, so plain means and medians are right"""
    b = b.copy()
    for x in b:
        k = np.flatnonzero(np.isfinite(x))
        if len(k) > 1 and np.ptp(x[k]) > 180:
            s = np.sort(x[k])
            gap = np.diff(np.r_[s, s[0] + 360])
            n = int(np.argmax(gap))
            if n < len(s) - 1:
                x[k[x[k] <= s[n]]] += 360
    return b


def stamp(names):
    t = np.array([f"{s[:4]}-{s[4:6]}-{s[6:8]}T{s[9:11]}:{s[11:13]}:{s[13:15]}" for s in (n.split(".")[1] for n in names)], "datetime64[s]")
    return (t - np.datetime64("2017-01-01")) / np.timedelta64(1, "h")


def earlier(back, rough=ROUGH):
    """is a recording that began back hours before in the window HOUR? In whole seconds, both ends counted"""
    if rough:
        return (back >= HOUR[0]) & (back <= HOUR[1])
    back = np.rint(np.asarray(back) * 3600)
    return (back >= round(HOUR[0] * 3600)) & (back <= round(HOUR[1] * 3600))


def draw(rng, again, back, choices):
    """one of the choices (a function of the window). Where the exact clock changes the window, a second row of random numbers draws from the right one, so all other draws stay as published"""
    a, b = choices(earlier(back, True)), choices(earlier(back))
    x = rng.choice(a) if len(a) else -1
    return x if np.array_equal(a, b) else again.choice(b) if len(b) else -1


def table(kind, name):
    """whales by minutes: value, bearing, error of the value. And recording, site and hour of each whale"""
    if kind == "pace":
        w = {(r["recording"], r["whale"]): r for r in csv.DictReader(gzip.open(HERE.parent / "leaders" / f"whales-{name}.csv.gz", "rt"))}
        key = {k: n for n, k in enumerate(w)}
        v = np.full((len(w), 60), np.nan)
        for r in csv.DictReader(gzip.open(HERE.parent / "leaders" / f"series-{name}.csv.gz", "rt")):
            if int(r["n"]) >= 5 and int(r["bin"]) < 60:
                v[key[r["recording"], r["whale"]], int(r["bin"])] = np.log(float(r["interval"]))
        two = v.reshape(len(v), 30, 2)
        n = np.isfinite(two).sum(2)
        v = np.where(n, np.nansum(two, 2) / np.maximum(n, 1), np.nan)
        b = np.repeat(np.array([float(r["bearing"]) for r in w.values()])[:, None], 30, 1)
        site = np.array([r["station_day"][:-8] + r["recording"].split(".")[0] for r in w.values()])
        return v, b, np.zeros_like(v), np.array([r["recording"] for r in w.values()]), site
    r = list(csv.DictReader(gzip.open(HERE / f"{name}.csv.gz", "rt")))
    key = {}
    for x in r:
        key.setdefault((x["recording"], x["whale"]), len(key))
    v, b, e = (np.full((len(key), 30), np.nan) for _ in range(3))
    for x in r:
        i, m = key[x["recording"], x["whale"]], int(x["minute"])
        if m < 30 and x[kind]:
            v[i, m], b[i, m], e[i, m] = float(x[kind]), float(x["bearing"]), float(x["error"] or 0) if kind == "side" else 0
    site = {(x["recording"], x["whale"]): x["site"] for x in r}
    return v, b if PLAIN else unroll(b), e, np.array([k[0] for k in key]), np.array([site[k] + k[0].split(".")[0] for k in key])


def window(v, a, b):
    """mean of the minutes a to b after each minute m, one is enough"""
    n = v.shape[1]
    s = np.stack([np.pad(v, ((0, 0), (9, 9)), constant_values=np.nan)[:, 9 + k:9 + k + n] for k in range(a, b + 1)])
    c = np.isfinite(s).sum(0)
    return np.where(c, np.nansum(s, 0) / np.maximum(c, 1), np.nan)


def usual(v, hour, rec, site):
    """mean of the whales of other recordings at the place in the 30 days before, the past only"""
    own = np.nanmean(np.where(np.isfinite(v), v, np.nan), 1, where=np.isfinite(v)) if len(v) else v
    out = np.full(len(v), np.nan)
    for i in range(len(v)):
        k = (site == site[i]) & (hour < hour[i] - 1e-6) & (hour >= hour[i] - SEASON) & np.isfinite(own)
        if k.sum() >= FEW:
            out[i] = own[k].mean()
    return out


def cases(kind, names):
    """One row per forecast of whale i from whale j: what came, and what the five sources say. NaN where a source is missing"""
    out = []
    for name in names:
        v, b, e, rec, site = table(kind, name)
        with np.errstate(all="ignore"):
            import warnings
            warnings.simplefilter("ignore")
            hour = stamp(rec)
            if kind in ("pace", "depth"):
                v = v - usual(v, hour, rec, site)[:, None]
            if kind == "pace":
                v = np.clip(v, -CUT, CUT)
            past, nxt = window(v, -2, -1), window(v, 1, 2)
            bp, bn, whole = window(b, -2, -1), window(b, 1, 2), np.nanmean(v, 1)
            mid = np.nanmedian(b, 1)
        day = np.array([s + r.split(".")[1][:8] for s, r in zip(site, rec)])
        rng, again = np.random.default_rng(1), np.random.default_rng(11)
        for s in np.unique(site):
            S = np.flatnonzero((site == s) & np.isfinite(whole))
            for i in S:
                here = S[(rec[S] == rec[i]) & (S != i) & (abs(turn(mid[S] - mid[i])) >= APART)]
                M = np.flatnonzero(np.isfinite(past[i]) & np.isfinite(nxt[i]))
                if not len(here) or not len(M):
                    continue
                back = hour[i] - hour[S]
                away = abs(turn(mid[S] - mid[i])) >= APART
                far = S[abs(back) >= 72]
                for m in M:
                    J = here[np.isfinite(past[here, m])]
                    if not len(J):
                        continue
                    see = (lambda x, a: x * np.cos(np.radians(a - bn[i, m]))) if kind == "side" else (lambda x, a: x)
                    h = draw(rng, again, back, lambda k: S[k & away])
                    f = rng.choice(far) if len(far) else -1
                    group = np.mean([see(past[j, m], bp[j, m]) for j in J])
                    for j in J:
                        out.append((name, rec[i], day[i], hour[i], i, m, 1 / len(J), nxt[i, m], see(past[j, m], bp[j, m]), group, past[i, m],
                                    see(whole[h], mid[h]) if h >= 0 else np.nan, see(whole[f], mid[f]) if f >= 0 else np.nan))
    k = "name rec day hour whale minute share y another group own hour_mate stranger".split()
    return {a: np.array(x) for a, x in zip(k, zip(*out))}


def design(c, who):
    x = {"another whale": ("another",), "all the others": ("group",), "its own": ("own",), BOTH: ("own", "another"), "a whale of the hour": ("hour_mate",), "a whale of another day": ("stranger",)}[who]
    return np.stack([c[a] for a in x], 1)


def weights(c, how="recording"):
    """every forecast of a whale counts by its share, then every recording, day or forecast alike"""
    if how == "forecast":
        return c["share"]
    g = np.unique(c["rec" if how == "recording" else "day"], return_inverse=True)[1]
    return c["share"] / np.bincount(g, c["share"])[g]


def fit(c, who, w):
    X = design(c, who)
    k = np.isfinite(X).all(1)
    return np.linalg.solve((X[k] * w[k, None]).T @ X[k], (X[k] * w[k, None]).T @ c["y"][k])


def skill(c, guess, w, reps=REPS, other=None):
    """1 - error of the guess / error of the usual, with whole days drawn. With other: how much more the guess explains than the other"""
    k = np.isfinite(guess) & (np.isfinite(other) if other is not None else True)
    g = np.unique(c["day"][k], return_inverse=True)[1]
    y, w = c["y"][k], w[k]
    a = np.bincount(g, w * (y - guess[k]) ** 2)
    b = np.bincount(g, w * (y - (other[k] if other is not None else 0)) ** 2)
    n = np.bincount(g, w * y ** 2)
    r = np.random.default_rng(0).integers(len(n), size=(reps, len(n)))
    boot = (b if other is not None else n)[r].sum(1) / n[r].sum(1) - a[r].sum(1) / n[r].sum(1)
    return ((b if other is not None else n).sum() - a.sum()) / n.sum(), np.percentile(boot, [2.5, 97.5]), k.sum(), len(n)


def say(label, v):
    print(f"  {label:44s} {100 * v[0]:+5.1f}% ({100 * v[1][0]:+.1f} to {100 * v[1][1]:+.1f}), {v[2]} forecasts, {v[3]} days")


if __name__ == "__main__":
    for n, kind in enumerate(("side", "depth", "rate", "pace")):
        c = cases(kind, FILES["development"][kind == "pace"])
        week = np.array([f"{a} {int(h // 168)}" for a, h in zip(c["name"], c["hour"])])
        if sys.argv[1] == "plant":
            k = np.isfinite(c["another"] + c["own"])
            c = {a: x[k] for a, x in c.items()}
            y = c["y"]
            for share in (0, .05, .1, .2, .3, .5):
                c["y"] = y + share * (c["another"] - c["own"])
                guess = {who: np.full(len(y), np.nan) for who in ("its own", BOTH)}
                for u in np.unique(week[k]):
                    w = week[k] == u
                    rest = {a: x[~w] for a, x in c.items()}
                    for who in guess:
                        guess[who][w] = design(c, who)[w] @ fit(rest, who, weights(rest))
                say(f"{kind}, {share:.0%} of the gap closed, another adds", skill(c, guess[BOTH], weights(c), other=guess["its own"]))
            continue
        beta = {who: fit(c, who, weights(c)) for who in WHO}
        print({"side": "SIDEWAYS SPEED", "depth": "DEPTH", "rate": "SPEED UP OR DOWN", "pace": "CLICK PACE"}[kind], "coefficients", {a: np.round(b, 3).tolist() for a, b in beta.items()})
        if sys.argv[1] == "development":
            guess = {who: np.full(len(week), np.nan) for who in WHO}
            for u in np.unique(week):
                k = week == u
                rest = {a: x[~k] for a, x in c.items()}
                for who in WHO:
                    guess[who][k] = design(c, who)[k] @ fit(rest, who, weights(rest))
        else:
            c = cases(kind, FILES["test"][kind == "pace"])
            guess = {who: design(c, who) @ beta[who] for who in WHO}
        print(f"  spread of what came: {np.sqrt(np.average(c['y'] ** 2, weights=weights(c))):.3f}")
        for how in ("recording", "forecast", "day"):
            print(f"  -- every {how} alike")
            for who in WHO if how == "recording" else WHO[:1]:
                say(who, skill(c, guess[who], weights(c, how)))
            say("what another whale adds to its own", skill(c, guess[BOTH], weights(c, how), other=guess["its own"]))
        if sys.argv[1] == "test":
            for name in np.unique(c["name"]):
                k = c["name"] == name
                d = {a: x[k] for a, x in c.items()}
                if len(set(d["day"])) > 4:
                    say(f"another whale, {name}", skill(d, guess["another whale"][k], weights(d)))
