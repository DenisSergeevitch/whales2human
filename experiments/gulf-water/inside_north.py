"""If the tide carries the whales 85 km inside the Gulf of Maine, where must north be at the recorder of 2023, AMAR705? See plan-inside-north.md.

    python3 inside_north.py power                  how sharply its whales can say it. Prints widths and misses only, never an angle
    python3 inside_north.py predict                the forecast, for either sense of the bearings, in the bearings of T-2986 (AE22023-705)
    python3 inside_north.py score NORTH:SENSE      the rule. NORTH: bearing of T-2986 at which ships put true north. SENSE: 1 clockwise, -1 anticlockwise

The fit is that of north.py. The tide is fitted here to currents.csv.gz at the place itself, already in true east and north."""
import collections
import csv
import gzip
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
import north as N

T, F = N.T, N.T.F
TRACKS, SITE, UNIT = HERE.parent / "aeon" / "sides-tracks.csv.gz", "aeon2-ecs", "AMAR705"
THEIRS = HERE.parent / "whale-minutes" / "minutes" / "AE22023-705.csv.gz"
WITH, AGAINST = 60, 120                             # degrees between ships and forecast


def tide(kind="mean"):
    """steady part and five tides of the model at the second place"""
    r = [x for x in csv.DictReader(gzip.open(HERE / "currents.csv.gz", "rt")) if x["place"] == "second"]
    t = np.array([(np.datetime64(x["time"]) - np.datetime64("2020-01-01")) / np.timedelta64(1, "h") for x in r])
    X = np.column_stack([np.ones(len(t))] + [g(2 * np.pi * t / p) for p in T.HOURS.values() for g in (np.cos, np.sin)])
    out = {}
    for u, n in (("u", "east"), ("v", "north")):
        y = np.array([float(x[f"{kind}_{n}"]) for x in r])
        ok = np.isfinite(y)
        b = np.linalg.lstsq(X[ok], y[ok], rcond=None)[0]
        out[u] = {"steady": b[0], **{k: [b[1 + 2 * i], b[2 + 2 * i]] for i, k in enumerate(T.HOURS)}}
    return out


def whales():
    """hour, bearing and drift of every whale with four minutes or more, and the recordings with a single whale"""
    W, one = [], {}
    for (name, day), found in F.read(TRACKS)[0].items():
        unit, s = name.split(".")
        if unit == UNIT and day[:-8] == SITE:
            h = (np.datetime64(f"{s[:4]}-{s[4:6]}-{s[6:8]}T{s[9:11]}:{s[11:13]}:{s[13:15]}") - np.datetime64("2020-01-01")) / np.timedelta64(1, "h")
            W += [(h + w[:, 0].mean() / 3600, w[:, 1].mean(), F.drift(w)[0]) for w in found if len(w) >= 4]
            if len(found) == 1:
                one[s] = found[0]
    return *np.array(W).T, one


def frame(one):
    """our bearings to those of T-2986, theirs = sign * ours + turn, as in north.py"""
    theirs = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in csv.DictReader(gzip.open(THEIRS, "rt")):
        theirs[r["recording"]][r["whale"]].append(float(r["bearing"]))
    mean = lambda a: np.angle(np.exp(1j * np.radians(a)).mean())
    p = np.array([(mean(one[s][:, 1]), mean(next(iter(v.values())))) for s, v in theirs.items() if len(v) == 1 and s in one])
    best = None
    for sign in (1, -1):
        d = np.exp(1j * (p[:, 1] - sign * p[:, 0]))
        m = np.angle(d.mean())
        for _ in range(20):
            near = abs(np.angle(d * np.exp(-1j * m))) < np.radians(20)
            m = np.angle(d[near].mean()) if near.any() else m
        off = abs(np.degrees(np.angle(d * np.exp(-1j * m))))
        if best is None or np.median(off) < best[2]:
            best = (sign, float(np.degrees(m)), float(np.median(off)), len(p), float((off < 10).mean()))
    return best


def north(turn, sense, fr):
    """bearing of true north in T-2986, as north.py with MIRROR 1"""
    return float(N.turned(fr[0] * (90 - turn if sense == 1 else -90 - turn) + fr[1]))


def way(sense, fr):
    """1 if the bearings of T-2986 grow clockwise under this sense"""
    return 1 if -sense * fr[0] > 0 else -1


if __name__ == "__main__":
    h, b, z, one = whales()
    fr = frame(one)
    weeks = len(np.unique(h // 168))
    if sys.argv[1] == "power":
        print(f"{len(h)} whales in {weeks} weeks. Bearings of both tables: middle miss {fr[2]:.1f} degrees, {fr[3]} recordings with one whale in both, {fr[4]:.0%} within 10")
        for kind in ("mean", "top"):
            t = tide(kind)
            print(f"{kind}: M2 east {np.hypot(*t['u']['M2']):.2f}, north {np.hypot(*t['v']['M2']):.2f} m/s")
            for sense in (1, -1):
                d = abs(N.spread(h, b, z, t, sense)[2])
                print(f"    sense {sense:+d}: 95% of draws of weeks within {np.percentile(d, 95):.0f} degrees, {np.mean(d <= WITH):.0%} within {WITH}, {np.mean(d >= AGAINST):.1%} beyond {AGAINST}")
        t, rng = tide(), np.random.default_rng(705)
        for share in (.01, .02, .04):
            for lean in (0, 30):
                miss = []
                for _ in range(2000):
                    a = rng.uniform(-180, 180)
                    f = T.across(b, *T.flow(t, list(T.HOURS), h, 1)) @ [np.cos(np.radians(a)), -np.sin(np.radians(a))]
                    y = rng.permutation(z)
                    y = np.clip(y + f / f.std() * y.std() * np.sqrt(share / (1 - share)), -F.CUT, F.CUT)
                    miss.append(abs(N.turned(N.fit(h, b, y, t, 1)[0] - a + rng.choice((-1, 1)) * lean)))
                m = np.array(miss)
                print(f"tide makes {share:.0%} of the spread, model off by {lean} degrees: WITH in {np.mean(m <= WITH):.0%}, NEITHER in {np.mean((m > WITH) & (m < AGAINST)):.0%}, AGAINST in {np.mean(m >= AGAINST):.0%}, middle miss {np.median(m):.0f}")
        sys.exit()
    want = None if sys.argv[1] == "predict" else [float(x) for x in sys.argv[2].split(":")]
    for kind, label in (("mean", "mean of 100 to 200 m, THE VOTE"), ("top", "strongest level, no vote")):
        t = tide(kind)
        for sense in (1, -1):
            w = way(sense, fr)
            if want and w != int(want[1]):
                continue
            a, _, d = N.spread(h, b, z, t, sense)
            n = north(a, sense, fr)
            line = f"{label}: bearings grow {'clockwise' if w == 1 else 'ANTICLOCKWISE'}: NORTH AT {n:+.0f} if whales go with the tide, 95% within {np.percentile(abs(d), 95):.0f} degrees"
            if want:
                k = float(N.turned(want[0] - n))
                line += f". Ships {want[0]:+.0f}, apart {k:+.0f}: " + ("WITH THE TIDE" if abs(k) <= WITH else "AGAINST THE TIDE" if abs(k) >= AGAINST else "NEITHER")
            print(line)
