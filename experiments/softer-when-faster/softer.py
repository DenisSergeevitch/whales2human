"""Is a sperm whale heard softer when it clicks faster? plan.md says what is counted and what each answer means

    python3 softer.py blocks CLICKS OUT blocks.csv.gz      half minutes of the loud tracks: the clicks of the release whale-minutes, and the noise of each second that
                                                           ../whale-minutes/listen.py keeps for each recording
    python3 softer.py range DISTANCES NEW HALVED like-range.csv      whales with a distance, from ../whale-distances and the halves of ../whale-minutes
    python3 softer.py made                            made-up whales through the same reading
    python3 softer.py trial | score                   the recorder of 2022, or the 18 others, once

Needs numpy and pandas, for `blocks` pyarrow too"""

import glob
import gzip
import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
TRIAL, HALF, LOUD, LEAST, LEVEL = "2022", 30.0, 20.0, 5, 10  # recorder, s, dB over the background, half minutes that count, degrees
HALVES = ["half", "clicks", "gap", "level", "over", "spread", "bearing", "swap"]
HEARD = 0.5, 1.1  # clicks heard of those that the pace promises. With fewer the pace is not to be trusted, with more there is a second train
NORTH = {"2022": 231.9, "2023": 326.8, "2024": 232.8, "AE22023-705": 3.2}  # tools/whale-north.md, bearings run anticlockwise at these four
PLACE = {"20": "Entrance of the Gulf of Maine", "AE": "85 km inside", "BL": "Blake Escarpment", "CH": "Charleston Bump", "HA": "Cape Hatteras", "JA": "Jacksonville", "SA": "Savannah Deep", "VA": "Virginia Canyons", "WI": "Wilmington"}


def steady(t):
    """The intervals that follow one of nearly the same length, as in the tables"""
    g = np.diff(t)
    ok = (g >= 0.35) & (g <= 2)
    return g[1:][ok[1:] & ok[:-1] & (np.abs(g[1:] - g[:-1]) < 0.2 * np.minimum(g[1:], g[:-1]))]


def halves(t, level, over, bearing):
    """For each half minute from the first click on: clicks, gap in s, level and loudness (middle values), spread of the levels, bearing, and by how much more two neighbouring clicks differ
    in level than two with one between them. If every second click is an echo, or another whale, that is several dB"""
    for b in range(int((t[-1] - t[0]) // HALF)):
        k = (t >= t[0] + b * HALF) & (t < t[0] + (b + 1) * HALF)
        g, v = steady(t[k]), level[k]
        if len(g) < 5:
            yield (b, k.sum(), *[np.nan] * 6)
        else:
            swap = np.median(np.abs(v[1:] - v[:-1])) - np.median(np.abs(v[2:] - v[:-2]))
            yield b, k.sum(), np.median(g), np.median(v), np.median(over[k]), np.std(v), np.median(bearing[k]), swap


def whales():
    """The tracks good for questions of pace (tools/whale-minutes.md), without the double clicks of Virginia Canyons (#3654)"""
    base = HERE.parent / "whale-minutes"
    w = pd.concat([pd.read_csv(f).assign(recorder=pathlib.Path(f).name[:-7]) for f in sorted(glob.glob(f"{base}/whales/*.csv.gz"))])
    r = pd.concat([pd.read_csv(f).assign(recorder=pathlib.Path(f).name[:-7]) for f in sorted(glob.glob(f"{base}/recordings/*.csv.gz"))])
    w = w.merge(r[["recorder", "recording", "fit", "whales"]], on=["recorder", "recording"]).assign(day=lambda x: x.recording.str[:8])
    days = pd.read_csv(base / "days.csv", dtype={"day": str})
    w = w.merge(days[["recorder", "day", "kind"]], on=["recorder", "day"], how="left")
    return w[(w.kind != "other") & (w.fit >= 70) & w.uneven.between(0.5, 10, inclusive="left") & (w.steady >= 60) & ~((w.interval >= 1.4) & (w.low >= 0.9))]


def blocks(clicks, out, target):
    """The whale of each click is the one of the table: listen.py numbers its own tracks, and tables.py leaves some out and counts anew"""
    good, rows = whales(), []
    for recorder, k in good[good.recorder.isin([pathlib.Path(f).stem for f in glob.glob(f"{clicks}/*.parquet")])].groupby("recorder"):
        c = pd.read_parquet(f"{clicks}/{recorder}.parquet", columns=["recording", "second", "whale", "loud", "bearing"]).astype({"recording": str})
        for (recording, whale), d in c[c.whale >= 0].merge(k[["recording", "whale"]]).groupby(["recording", "whale"]):
            t, over = d.second.to_numpy(float), d.loud.to_numpy(float)
            noise = np.load(glob.glob(f"{out}/{recorder}/*.{recording}.npz")[0])["noise"][t.astype(int)]
            a = np.array(list(halves(t, over + noise, over, np.degrees(np.unwrap(np.radians(d.bearing.to_numpy(float)))))))
            if len(a) and np.isfinite(a[:, 2]).sum() >= LEAST and np.nanmedian(a[:, 4]) >= LOUD:
                rows += [(recorder, recording, whale, *x) for x in a]
    t = pd.DataFrame(rows, columns=["recorder", "recording", "whale", *HALVES]).astype({"half": int, "clicks": int})
    with gzip.GzipFile(target, "wb", mtime=0) as g:
        g.write(t.round({"gap": 4, "level": 2, "over": 2, "spread": 2, "bearing": 2, "swap": 2}).to_csv(index=False).encode())
    print(len(t), "half minutes of", t.groupby(["recorder", "recording", "whale"]).ngroups, "tracks")


def like_range(distances, new, halved, target):
    """Whales whose distance is sure, joined to the tables by recording, time and side. `kept`: with every second click taken away, once the even and once the odd ones, how often the
    tracker still finds a fast whale so well that it is good for questions of pace: 0, 0.5 or 1"""
    d = pd.concat([pd.read_csv(distances, dtype={"recorder": str}), pd.read_csv(new, dtype={"recorder": str})])
    d = d[d.recorder.isin(NORTH) & (d.sure == "yes") & d.interval_s.between(0.35, 2) & (d.clicks >= 60)]
    w = whales()[["recorder", "recording", "whale", "first", "last", "bearing", "interval", "pulses"]]
    j = d.merge(w, on=["recorder", "recording"], suffixes=("", "_w"))
    j = j[(60 * j["from"] == j["first"]) & (60 * j["to"] == j["last"]) & (((j.compass - j.recorder.map(NORTH) + j.bearing_w + 180) % 360 - 180).abs() < 3)]
    assert not j.duplicated(["recorder", "recording", "whale"]).any() and not j.duplicated(["recorder", "recording", "whale_w"]).any()
    h = pd.read_csv(halved, dtype={"recorder": str})
    h["kept"] = (h.found == "yes") & (h.steady >= 60) & h.uneven.between(0.5, 10, inclusive="left")
    h = h.groupby(["recorder", "recording", "whale"]).kept.mean().reset_index()
    j = j.merge(h.rename(columns={"whale": "whale_w"}), on=["recorder", "recording", "whale_w"], how="left")
    j = j[["recorder", "recording", "whale_w", "interval", "pulses", "loud", "noise", "compass", "distance", "low", "high", "kept"]].rename(columns={"whale_w": "whale"})
    j.sort_values(["recorder", "recording", "whale"]).to_csv(target, index=False)
    print(len(j), "whales")


# ---------------------------------------------------------------- the first reading: inside a track
def counted(t, heard=HEARD):
    """Half minutes in which most of the promised clicks are there keep their pace, the others lose it"""
    return t.assign(gap=t.gap.where((t.clicks * t.gap / HALF).between(*heard)))


def tracks(t, line=True, whole=False):
    """For each track: the products of what is left of level and log2 of the gap once a straight line in time is taken off both"""
    out = []
    for key, k in t.groupby(["recorder", "recording", "whale"]):
        ok = np.isfinite(k.gap.to_numpy())
        if ok.sum() < LEAST or (whole and not ok.all()):
            continue
        x = np.c_[np.log2(k.gap), k.level, k.spread][ok]
        b = k.half.to_numpy()[ok].astype(float)
        base = np.c_[np.ones(len(b)), b] if line else np.ones((len(b), 1))
        e = x - base @ np.linalg.lstsq(base, x, rcond=None)[0]
        out.append((*key, len(b), e[:, 0] @ e[:, 0], e[:, 0] @ e[:, 1], e[:, 1] @ e[:, 1], e[:, 0] @ e[:, 2]))
    return pd.DataFrame(out, columns=["recorder", "recording", "whale", "n", "xx", "xy", "yy", "xs"])


def single(t):
    """Tracks that look like one whale without echoes: in every half minute that counts the bearing is within 1 degree of a straight line, and the clicks are not loud and soft by turns (1 dB)"""
    out = []
    for key, k in t[np.isfinite(t.gap)].groupby(["recorder", "recording", "whale"]):
        if len(k) >= LEAST and k.swap.max() < 1 and np.abs(k.bearing - np.polyval(np.polyfit(k.half, k.bearing, 1), k.half)).max() < 1:
            out.append(key)
    return pd.DataFrame(out, columns=["recorder", "recording", "whale"])


def weeks(k):
    """A week at a place. The two recorders at Blake Escarpment heard the same whales in the autumn of 2019 (tools/whale-minutes.md)"""
    return k.recorder.str[:2] + pd.to_datetime(k.recording.str[:8]).dt.strftime("%G%V")


def slope(k, rng, top="xy"):
    """dB for twice the gap, with the weeks drawn anew"""
    g = k.groupby(weeks(k))[[top, "xx"]].sum().to_numpy()
    b = g[rng.integers(len(g), size=(10000, len(g)))].sum(1)
    return g[:, 0].sum() / g[:, 1].sum(), *np.percentile(b[:, 0] / b[:, 1], [2.5, 97.5])


def tell(name, k, rng, top="xy"):
    if len(k) < 20:
        print(f"  {name}: {len(k)} tracks, too few")
        return None
    s = slope(k, rng, top)
    print(f"  {name}: {s[0]:+.2f} dB ({s[1]:+.2f} to {s[2]:+.2f}), {len(k)} tracks in {weeks(k).nunique()} weeks, {(k[top] > 0).mean():.0%} of them above zero")
    return s


def shifted(t, rng, times=1000):
    """The level of a half minute against the pace of another one of the same track: what is left if the two have nothing to do with each other"""
    parts = []
    for _, k in t.groupby(["recorder", "recording", "whale"]):
        k = k[np.isfinite(k.gap)]
        if len(k) < LEAST:
            continue
        x = np.c_[np.log2(k.gap), k.level]
        base = np.c_[np.ones(len(k)), k.half.astype(float)]
        parts.append(x - base @ np.linalg.lstsq(base, x, rcond=None)[0])
    xx = sum(e[:, 0] @ e[:, 0] for e in parts)
    return np.array([sum(e[:, 0] @ np.roll(e[:, 1], rng.integers(1, len(e))) for e in parts) / xx for _ in range(times)])


# ---------------------------------------------------------------- the second reading: whales at like range
def ranges(q, rng, side=True):
    """dB by which slow whales (0.8 s or more) are louder than fast ones (0.6 or less) at like range, noise and side. A fast one counts as far as its halves are still found"""
    q = q[(q.interval >= 0.8) | ((q.interval <= 0.6) & (q.kept > 0))].copy()
    km, slow = q.distance / 1000, q.interval >= 0.8
    x = [slow, np.log10(km), km, q.noise]
    group = q.recorder + "/" + ((q.compass // 45).astype(int).astype(str) if side else "")
    x = np.stack([v.to_numpy(float) for v in x] + [(group == g).to_numpy(float) for g in sorted(group.unique())], 1)
    y, w, day = (q.loud + q.noise).to_numpy(), np.sqrt(np.where(slow, 1.0, q.kept)), weeks(q).to_numpy()
    own = [np.flatnonzero(day == d) for d in np.unique(day)]
    fit = lambda i: np.linalg.lstsq(x[i] * w[i, None], y[i] * w[i], rcond=None)[0][0]
    b = [fit(np.concatenate([own[j] for j in rng.integers(len(own), size=len(own))])) for _ in range(2000)]
    print(f"  {fit(np.arange(len(y))):+.2f} dB ({np.percentile(b, 2.5):+.2f} to {np.percentile(b, 97.5):+.2f}), {int((~slow).sum())} fast and {int(slow.sum())} slow whales in {len(own)} weeks")


def count(recorders_wanted):
    rng = np.random.default_rng(1)
    every = pd.read_csv(HERE / "blocks.csv.gz", dtype={"recorder": str})
    every = every[recorders_wanted(every.recorder)]
    w = whales()[["recorder", "recording", "whale", "height", "pulses", "whales", "interval"]].merge(every.groupby(["recorder", "recording", "whale"]).over.median().reset_index())
    both = lambda k: k.merge(w, on=["recorder", "recording", "whale"])
    flat = lambda k: both(k)[lambda x: x.height.abs() <= LEVEL]
    t = counted(every)
    k = flat(tracks(t))
    print("FIRST READING. Level of the clicks when the time between them doubles, inside a track, whales within 10 degrees of the horizon, half minutes with most of their clicks")
    s = tell("all", k, rng)
    print("  ANSWER:", "softer when faster" if s[1] > 0 and s[0] >= 1 else "softer by 1 dB or more is ruled out" if s[2] < 1 else "cannot tell")
    print("beside it")
    z = shifted(t.merge(k[["recorder", "recording", "whale"]]), rng)
    print(f"  level and pace of other half minutes of the track: {z.mean():+.2f} dB, 95% of 1,000 draws {np.percentile(z, 2.5):+.2f} to {np.percentile(z, 97.5):+.2f}, as high as ours {(z >= s[0]).mean():.1%}")
    tell("half minutes with 70 to 110% of their clicks", flat(tracks(counted(every, (0.7, 1.1)))), rng)
    tell("every half minute with a pace, however few clicks", flat(tracks(every)), rng)
    tell("bearing on a straight line and no clicks loud and soft by turns", k.merge(single(t)), rng)
    tell("without Blake Escarpment, half of the data", k[k.recorder.str[:2] != "BL"], rng)
    tell("whales more than 10 degrees above the horizon", both(tracks(t))[lambda x: x.height > LEVEL], rng)
    tell("no straight line taken off", flat(tracks(t, line=False)), rng)
    tell("without BLE2019-705 from 28 October to 16 November 2019", k[~((k.recorder == "BLE2019-705") & k.recording.str[:8].between("20191028", "20191116"))], rng)
    tell("the only whale followed in its recording", k[k.whales == 1], rng)
    tell("25 dB or more over the background", k[k.over >= 25], rng)
    tell("large whales, pulses of 5 ms or more", k[k.pulses >= 5], rng)
    tell("smaller whales, pulses under 5 ms", k[k.pulses < 5], rng)
    [tell(f"usual pace {a} to {b} s", k[k.interval.between(a, b, inclusive="left")], rng) for a, b in ((0.35, 0.6), (0.6, 0.8), (0.8, 2))]
    tell("spread of the levels (more if a faster whale turned more: below zero)", k, rng, "xs")
    [tell(name, k[k.recorder.str[:2] == key], rng) for key, name in PLACE.items() if (k.recorder.str[:2] == key).any()]
    print("SECOND READING. Slow whales against fast ones at like range, noise and side")
    q = pd.read_csv(HERE / "like-range.csv", dtype={"recorder": str})
    q = q[recorders_wanted(q.recorder)]
    ranges(q, rng)
    print("beside it: every fast whale counts fully")
    ranges(q.assign(kept=1.0), rng)


def made():
    """True slopes of 0 and 2 dB. The level wanders by 4 dB in some 40 s and scatters by 3 dB from click to click, the pace wanders by 13%, a seventh of the time is silent, clicks under 11.8 dB are lost"""
    rng = np.random.default_rng(7)
    for true in (0, 2):
        sums = []
        while len(sums) < 3000:
            n = 1400
            slow = np.cumsum(rng.normal(0, 0.012, n))
            t = np.cumsum(rng.choice([0.5, 0.7, 1.0]) * np.exp(slow - slow.mean() + rng.normal(0, 0.03, n)))
            far = np.zeros(n)
            far[0] = rng.normal(0, 4)
            for i in range(1, n):
                far[i] = 0.985 * far[i - 1] + rng.normal(0, 0.7)
            level = rng.uniform(12, 32) + far + rng.normal(0, 3, n) + true * (slow - slow.mean()) / np.log(2)
            keep = (t < 420) & (level > 11.8)
            for s in rng.uniform(0, 420, rng.poisson(3.4)):
                keep &= (t <= s) | (t >= s + 15)
            if keep.sum() < 60:
                continue
            a = pd.DataFrame(list(halves(t[keep], level[keep], level[keep], 0 * t[keep])), columns=HALVES)
            a = counted(a.assign(recorder="x", recording="20220101", whale=0))
            if a.over.median() >= LOUD and a.gap.notna().sum() >= LEAST:
                k = tracks(a)
                sums.append((k.xy[0], k.xx[0]))
        g = np.array(sums)
        b = g[rng.integers(len(g), size=(2000, len(g)))].sum(1)
        print(f"put in {true} dB, read {g[:, 0].sum() / g[:, 1].sum():+.2f} ({np.percentile(b[:, 0] / b[:, 1], 2.5):+.2f} to {np.percentile(b[:, 0] / b[:, 1], 97.5):+.2f})")


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    if step == "blocks" and len(rest) == 3:
        blocks(*rest)
    elif step == "range" and len(rest) == 4:
        like_range(*rest)
    elif step == "made":
        made()
    elif step == "trial":
        count(lambda r: r == TRIAL)
    elif step == "score":
        count(lambda r: r != TRIAL)
    else:
        sys.exit(__doc__)
