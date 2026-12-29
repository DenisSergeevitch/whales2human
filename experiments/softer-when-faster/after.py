"""Looks after the count, none of them planned

    python3 after.py height               does the slope hang on how high above the horizon a whale is heard, and on how deep it is (tools/whale-minutes.md)?
    python3 after.py size                 how much of the ups and downs of the level goes with pace
    python3 after.py fade                 does a whale click faster while it grows faint?
    python3 after.py pull CLICKS          take every second click away from half of the half minutes: soft ones drop out. How much slope does that alone make?"""

import sys

import numpy as np
import pandas as pd
import softer as S

KEY = ["recorder", "recording", "whale"]


def every():
    t = pd.read_csv(S.HERE / "blocks.csv.gz", dtype={"recorder": str})
    return t[t.recorder != S.TRIAL]


def height():
    rng = np.random.default_rng(1)
    k = S.tracks(S.counted(every())).merge(S.whales()[[*KEY, "height", "depth"]], on=KEY)
    for a, b in ((-90, -2), (-2, 2), (2, 5), (5, 10), (10, 20), (20, 40), (40, 90)):
        S.tell(f"heard from {a} to {b} degrees", k[(k.height > a) & (k.height <= b)], rng)
    for place, q in (("all places", k), ("Blake Escarpment", k[k.recorder.str[:2] == "BL"])):
        for name, x in (("within 10 degrees", q[q.height.abs() <= S.LEVEL]), ("higher", q[q.height > S.LEVEL])):
            S.tell(f"{place}, {name}", x, rng)
            S.tell(f"{place}, {name}, 200 m deep or more", x[x.depth >= 200], rng)
            S.tell(f"{place}, {name}, shallower", x[x.depth < 200], rng)
            S.tell(f"{place}, {name}, depth unknown", x[x.depth.isna()], rng)


def size():
    """How much whales change their pace inside a track, and how much of the ups and downs of the level goes with it"""
    t = S.counted(every())
    k = S.tracks(t).merge(S.whales()[[*KEY, "height"]].query("abs(height) <= 10"), on=KEY)
    g = t.merge(k[KEY]).groupby(KEY).gap
    span = np.log2(g.max() / g.min())
    print(f"{len(k)} tracks, slowest over fastest half minute: middle {2 ** span.median():.2f} times, twice or more in {(span >= 1).sum()}")
    print(f"level round its straight line: sd {(k.yy.sum() / k.n.sum()) ** 0.5:.1f} dB. Of its square {k.xy.sum() ** 2 / k.xx.sum() / k.yy.sum():.1%} goes with pace")
    one = k.groupby(S.weeks(k))[["xy", "xx"]].sum()
    print(f"weeks with 3 tracks or more and a slope above zero: {((one.xy > 0) & (S.weeks(k).value_counts() >= 3)).sum()} of {(S.weeks(k).value_counts() >= 3).sum()}")


def fade():
    """The other way round: by how much is the gap shorter when a whale is 10 dB fainter than elsewhere in its track?"""
    rng = np.random.default_rng(1)
    t = pd.read_csv(S.HERE / "blocks.csv.gz", dtype={"recorder": str})
    k = S.tracks(S.counted(t)).merge(S.whales()[[*KEY, "height", "pulses"]].query("abs(height) <= 10"), on=KEY)
    e = k[k.recorder.isin(["2022", "2023", "2024"]) & (k.pulses >= 5)]
    for name, q in (("the 18 recorders", k[k.recorder != S.TRIAL]), ("large whales at the entrance of the Gulf of Maine, with the trial recorder", e), ("the same without it", e[e.recorder != S.TRIAL])):
        g = q.groupby(S.weeks(q))[["xy", "yy"]].sum().to_numpy()
        b = g[rng.integers(len(g), size=(10000, len(g)))].sum(1)
        s = [100 * (2 ** (-10 * x) - 1) for x in (g[:, 0].sum() / g[:, 1].sum(), *np.percentile(b[:, 0] / b[:, 1], [97.5, 2.5]))]
        print(f"10 dB fainter inside a track, {name}: gap {s[0]:+.1f}% ({s[1]:+.1f} to {s[2]:+.1f}), {len(q)} tracks in {len(g)} weeks")


def pull(clicks, draws=200):
    """A half minute that is thinned out keeps the level it had. So any slope comes from which ones are left"""
    rng = np.random.default_rng(489)
    flat = S.whales()[[*KEY, "height"]].query("abs(height) <= 10")
    t = S.counted(every()).merge(flat[KEY])
    parts = []
    for recorder, r in t.groupby("recorder"):
        c = pd.read_parquet(f"{clicks}/{recorder}.parquet", columns=["recording", "second", "whale"]).astype({"recording": str})
        own = {k: d.second.to_numpy(float) for k, d in c[c.whale >= 0].merge(r[["recording", "whale"]].drop_duplicates()).groupby(["recording", "whale"])}
        for key, k in r.groupby(["recording", "whale"]):
            s, thin = own[key], []
            for h in k.half:
                x = s[(s >= s[0] + h * S.HALF) & (s < s[0] + (h + 1) * S.HALF)]
                ok = []
                for first in (0, 1):
                    y = x[first::2]
                    g = S.steady(y)
                    ok.append(len(g) >= 5 and S.HEARD[0] <= len(y) * np.median(g) / S.HALF <= S.HEARD[1])
                thin.append(ok)
            parts.append((k.half.to_numpy(float), k.level.to_numpy(), k.gap.to_numpy(), np.array(thin)))
    slopes = []
    for _ in range(draws):
        xy = xx = 0
        for h, level, gap, thin in parts:
            can = np.isfinite(gap) & (gap <= 1)  # twice that is the longest gap that counts
            pick = can & (rng.random(len(h)) < 0.5)
            left = can & (~pick | thin[np.arange(len(h)), rng.integers(2, size=len(h))])
            if left.sum() < S.LEAST:
                continue
            x = np.c_[pick[left].astype(float), level[left]]
            base = np.c_[np.ones(left.sum()), h[left]]
            e = x - base @ np.linalg.lstsq(base, x, rcond=None)[0]
            xy, xx = xy + e[:, 0] @ e[:, 1], xx + e[:, 0] @ e[:, 0]
        slopes.append(xy / xx)
    share = np.mean(np.concatenate([p[3].mean(1)[np.isfinite(p[2]) & (p[2] <= 1)] for p in parts]))
    print(f"half minutes that still count with every second click gone: {share:.0%}. Slope that this alone makes: {np.mean(slopes):+.2f} dB ({np.percentile(slopes, 2.5):+.2f} to {np.percentile(slopes, 97.5):+.2f}, {draws} draws)")


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    if step in ("height", "size", "fade") and not rest:
        {"height": height, "size": size, "fade": fade}[step]()
    elif step == "pull" and len(rest) == 1:
        pull(*rest)
    else:
        sys.exit(__doc__)
