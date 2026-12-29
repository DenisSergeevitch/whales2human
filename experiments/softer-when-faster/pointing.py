"""How much of the slope would whales make that click always alike, and only point elsewhere when they are fast? plan-pointing.md says what is counted

    python3 pointing.py made                       made-up whales: pointing without a tie to pace, and with one
    python3 pointing.py score CLICKS S06 NORWAY    tags off Dominica (click times of S429C, posture of S06) and off Norway (S299R). None of the three is in this repository
    python3 pointing.py echo CLICKS S06            the second question: and the echo off the surface?

Needs numpy, pandas and scipy"""

import hashlib
import pathlib
import sys

import numpy as np
import pandas as pd
import softer as S
from scipy.special import j1

DOMINICA = ["sw14_106a", "sw14_106b", "sw14_114a", "sw14_114b", "sw14_119a", "sw14_119b", "sw15_061a", "sw15_061b", "sw15_061c", "sw15_078a", "sw15_078b", "sw15_078c", "sw15_085a", "sw15_090a",
            "sw15_090b", "sw15_090c", "sw15_091a", "sw15_091b", "sw15_097a", "sw15_100a", "sw15_100b", "sw16_103a", "sw16_133a"]
NORWAY = ["sw17_180a", "sw17_182a", "sw17_182b", "sw17_186a", "sw17_186b", "sw17_188a", "sw17_191a"]  # with a heading of the whale itself (SOURCES.md, S299R)
# who wore them, by the focal calls of S19A. The other four are not known
WHALE = {"sw15_061b": 5586, "sw15_078a": 5151, "sw15_078b": 5133, "sw15_078c": 6070, "sw15_085a": 5151, "sw15_090a": 5560, "sw15_090b": 5151, "sw15_091a": 5759, "sw15_091b": 5726, "sw15_097a": 5759,
         "sw15_100a": 5981, "sw15_100b": 5979, "sw14_106a": 5720, "sw14_106b": 5719, "sw14_114a": 5979, "sw14_114b": 5987, "sw14_119a": 6052, "sw14_119b": 5759, "sw16_133a": 5987}
TRACK, LOUD = 420.0, 0.28  # s, and the share of tracks with a pace in five half minutes that reach 20 dB at the 18 recorders
SIDES = np.radians(np.arange(0, 360, 10))


def beam(wide=0.77, floor=-24.0):
    """dB against the angle off the axis, 2 to 7.6 kHz: a round piston, and what goes out to all sides"""
    angle = np.radians(np.arange(0, 180.5, 0.5))
    x = np.pi * wide / 1500 * np.linspace(2000, 7600, 57)[:, None] * np.sin(np.minimum(angle, np.pi / 2)) + 1e-9
    power = ((2 * j1(x) / x) ** 2).mean(0)
    power[angle > np.pi / 2] = 0
    level = 10 * np.log10(power + 10 ** (floor / 10))
    return lambda cosine: np.interp(np.degrees(np.arccos(np.clip(cosine, -1, 1))), np.degrees(angle), level)


def axis(pitch, heading):
    return np.stack([np.cos(pitch) * np.cos(heading), np.cos(pitch) * np.sin(heading), np.sin(pitch)], 1)


def clicks(t, pitch, heading):
    """Tracks of seven minutes one after the other, each from a click on, cut and chosen as in the count: half minutes with a pace and 50 to 110% of the clicks, five or more of them"""
    out, i = [], 0
    while i < len(t):
        j = np.searchsorted(t, t[i] + TRACK)
        rows = []
        for h in range(int(TRACK / S.HALF)):
            a, b = np.searchsorted(t, (t[i] + h * S.HALF, t[i] + (h + 1) * S.HALF))
            g = S.steady(t[a:b])
            if len(g) >= 5 and S.HEARD[0] <= (b - a) * np.median(g) / S.HALF <= S.HEARD[1]:
                rows.append((h, np.log2(np.median(g)), pitch[a:b], heading[a:b]))
        if len(rows) >= S.LEAST:
            out.append(rows)
        i = j
    return out


def dominica(path, folder):
    sys.path.insert(0, str(S.HERE.parents[1] / "tools"))
    import s06

    c = pd.read_csv(path, names=["row", "sss", "tag", "z"], usecols=["sss", "tag"], skiprows=1, sep=" ")
    out = {}
    for tag, k in c[c.tag.isin(DOMINICA)].groupby("tag"):
        m = s06.loadmat(str(pathlib.Path(folder) / f"{tag}prh10.mat"), repair=s06.ALL + ("posture",))
        pitch, heading = np.ravel(m["pitch"]).astype(float), np.ravel(m["head"]).astype(float)
        t = np.sort(k.sss.to_numpy())
        t = t[(t >= 0) & (t * 10 < len(pitch) - 1)]
        i = np.round(t * 10).astype(int)
        ok = np.isfinite(pitch[i]) & np.isfinite(heading[i])
        out[tag] = clicks(t[ok], pitch[i[ok]], heading[i[ok]])
    return out


def norway(path):
    """Here one row is a train of clicks, with its usual gap, its mean pitch and the heading where it begins. A half minute counts with 15 s of trains"""
    assert hashlib.sha256(open(path, "rb").read()).hexdigest() == "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
    d = pd.read_csv(path).drop_duplicates(["ind", "sfromtot"])
    d = d[d.ind.isin(NORWAY) & (d.label == "RC") & (d.ExposureType == "BP") & d.ICI_med.between(0.35, 2) & (d.ClickN >= 5) & d.pitch_mean.notna() & d.heading_whale.notna()]
    out = {}
    for tag, k in d.sort_values("sfromtot").groupby("ind"):
        start, end, gap, pitch = k.sfromtot.to_numpy(), (k.sfromtot + k.duration).to_numpy(), np.log2(k.ICI_med.to_numpy()), k.pitch_mean.to_numpy()
        turn, out[tag], at = np.unwrap(np.radians(k.heading_whale.to_numpy())), [], -1.0
        for first in start:
            if first < at:
                continue
            at, rows = first + TRACK, []
            for h in range(int(TRACK / S.HALF)):
                t = first + h * S.HALF + np.arange(2.5, S.HALF, 5)
                i = np.searchsorted(start, t, "right") - 1
                i, t = i[t < end[i]], t[t < end[i]]
                if len(t) >= 3:
                    rows.append((h, gap[i].mean(), pitch[i], np.interp(t, start, turn)))
            if len(rows) >= S.LEAST:
                out[tag].append(rows)
    return out


def heights():
    """From how far below the whale the 18 recorders hear the tracks of the count, degrees. Upside down: a whale 4 degrees above the horizon of the recorder has the recorder 4 degrees below its own"""
    t = S.counted(pd.read_csv(S.HERE / "blocks.csv.gz", dtype={"recorder": str}))
    k = S.tracks(t[t.recorder != S.TRIAL]).merge(S.whales()[["recorder", "recording", "whale", "height"]], on=["recorder", "recording", "whale"])
    return -k.height[k.height.abs() <= S.LEVEL].to_numpy(float)


def sums(found, level, rng, tilt, below):
    """For each track and each side of a recorder: how loud it is there, and the products of what is left of level and gap once a straight line in time is off"""
    out = [np.zeros((0, 3))]
    for rows in found:
        h, x = np.array([r[0] for r in rows], float), np.array([r[1] for r in rows])
        up = np.radians(rng.choice(below, len(SIDES)))
        toward = np.stack([np.cos(up) * np.cos(SIDES), np.cos(up) * np.sin(SIDES), np.sin(up)])
        y = np.stack([np.median(level(axis(p + tilt, a) @ toward), 0) for _, _, p, a in rows])  # half minutes by sides
        q = np.linalg.qr(np.c_[np.ones(len(h)), h])[0]
        x, e = x - q @ (q.T @ x), y - q @ (q.T @ y)
        far = 10 * np.sqrt(rng.uniform(0.01, 1, (20, len(SIDES))))  # km, 1 to 10, as many as there is area
        loud = np.median(y, 0) - 20 * np.log10(far) - 0.35 * far
        out += [np.stack([v, e.T @ x, np.full(len(SIDES), x @ x)], 1) for v in loud]
    return np.concatenate(out)


def score(by_tag, level, name, tilt=0.0, below=(0.0,)):
    rng = np.random.default_rng(1)
    s = [sums(found, level, rng, tilt, np.array(below)) for found in by_tag.values()]
    line = np.quantile(np.concatenate(s)[:, 0], 1 - LOUD)
    g = np.array([v[v[:, 0] >= line][:, 1:].sum(0) for v in s])
    b = g[rng.integers(len(g), size=(10000, len(g)))].sum(1)
    value, (low, high) = g[:, 0].sum() / g[:, 1].sum(), np.percentile(b[:, 0] / b[:, 1], [2.5, 97.5])
    print(f"{name}: {value:+.2f} dB for twice the gap ({low:+.2f} to {high:+.2f}), {sum(map(len, by_tag.values()))} tracks of {len(g)} tags, {(g[:, 0] > 0).sum()} tags above zero")
    return low, high


def main(path, folder, table):
    a = dominica(path, folder)
    low, high = score(a, beam(), "ONLY WHERE THE WHALE POINTS, Dominica")
    print("ANSWER:", "pointing alone makes less than half of our 1.54 dB" if high < 0.77 else "pointing alone can make half of it or more" if low > 0.77 else "cannot tell")
    print("beside it")
    for wide, floor in ((0.6, -24), (1.0, -24), (0.77, -15), (0.77, -30)):
        score(a, beam(wide, floor), f"  a beam from a source {wide} m wide, {floor} dB to all sides")
    for tilt in (-10, 10):
        score(a, beam(), f"  the beam {abs(tilt)} degrees {'below' if tilt < 0 else 'above'} the axis of the body", np.radians(tilt))
    males = norway(table)
    score(males, beam(), "  males off Norway, train by train")
    print("after the count: the beam that Zimmer and others 2005 fitted, 1.1 m wide")
    score(a, beam(1.1), "  Dominica")
    score(males, beam(1.1), "  males off Norway, train by train")
    print("after the count: recorders as far below the whale as ours, not at its own height")
    h = heights()
    print(f"  middle {np.median(h):+.1f} degrees, half of them {np.percentile(h, 25):+.1f} to {np.percentile(h, 75):+.1f}")
    for wide in (0.77, 1.1):
        score(a, beam(wide), f"  Dominica, {wide} m", below=h)
        score(males, beam(wide), f"  males off Norway, {wide} m", below=h)
    for e in (-8, -4, 4, 8):
        score(a, beam(1.1), f"  Dominica, 1.1 m, all recorders {abs(e)} degrees {'below' if e < 0 else 'above'} the whale", below=[e])


def heard():
    """The tracks within 10 degrees of the horizon with echoes, as in echoes.py: the products of level and gap for the click, its echo and the first less the second, and the angles and loudness of each"""
    e = pd.read_csv(S.HERE / "echoes.csv.gz", dtype={"recorder": str})
    key = ["recorder", "recording", "whale"]
    t = S.counted(pd.read_csv(S.HERE / "blocks.csv.gz", dtype={"recorder": str})).merge(e, on=[*key, "half"])
    w = S.whales()
    t = t.merge(w[w.height.abs() <= S.LEVEL][key])
    k = {c: S.tracks(t.assign(level=t[c])) for c in ("click", "echo", "less")}
    angles = k["click"][key].merge(t.groupby(key)[["down", "up", "over"]].median().reset_index())[["down", "up", "over"]].to_numpy()
    return k, angles


def pair(rows, level, angles, rng):
    """For each side of a recorder: is the track loud, and the products for the click, the echo and the first less the second, over the clicks whose echo is heard too"""
    down, up, over = angles[rng.integers(len(angles), size=len(SIDES))].T
    way = lambda e: np.stack([np.cos(np.radians(e)) * np.cos(SIDES), np.cos(np.radians(e)) * np.sin(SIDES), np.sin(np.radians(e))])
    a, b = [level(axis(p, h) @ way(-down)) for _, _, p, h in rows], [level(axis(p, h) @ way(up)) for _, _, p, h in rows]
    usual = np.median(np.concatenate(a), 0)
    base = over - usual  # so loud is the click over the background
    lost = 20 * np.log10(np.cos(np.radians(down)) / np.cos(np.radians(up))) + 3  # the longer way, and the surface
    both = [(x + base > 11.8) & (y + base - lost > 11.8) for x, y in zip(a, b)]
    far = 10 * np.sqrt(rng.uniform(0.01, 1, len(SIDES)))
    h, gap = np.array([r[0] for r in rows], float), np.array([r[1] for r in rows])
    out = np.full((len(SIDES), 5), np.nan)
    out[:, 0] = usual - 20 * np.log10(far) - 0.35 * far
    for j in range(len(SIDES)):
        ok = [i for i in range(len(rows)) if both[i][:, j].sum() >= 8]
        if len(ok) >= S.LEAST:
            y = np.array([[np.median(v[both[i][:, j]]) for v in (a[i][:, j], b[i][:, j], a[i][:, j] - b[i][:, j])] for i in ok])
            q = np.linalg.qr(np.c_[np.ones(len(ok)), h[ok]])[0]
            x = gap[ok] - q @ (q.T @ gap[ok])
            out[j, 1:] = *((y - q @ (q.T @ y)).T @ x), x @ x
    return out


def echo(path, folder):
    rng = np.random.default_rng(1)
    k, angles = heard()
    print(f"{len(angles)} tracks with echoes. The click comes from {np.median(angles[:, 0]):.0f} degrees above the horizon in the middle, its echo from {np.median(angles[:, 1]):.0f}")
    by_tag = dominica(path, folder)
    names = ("the click", "its echo off the surface", "the click less its echo")
    for wide, floor in ((1.1, -24), (0.77, -24), (1.1, -15), (1.1, -30)):
        level = beam(wide, floor)
        s = {tag: np.concatenate([pair(rows, level, angles, rng) for rows in found for _ in range(3)]) for tag, found in by_tag.items()}
        line = np.quantile(np.concatenate(list(s.values()))[:, 0], 1 - LOUD)
        g = {}
        for tag, v in s.items():
            v = v[(v[:, 0] >= line) & np.isfinite(v[:, 1])][:, 1:].sum(0)
            g[WHALE.get(tag, tag)] = g.get(WHALE.get(tag, tag), 0) + v
        g = np.array(list(g.values()))
        b = g[rng.integers(len(g), size=(10000, len(g)))].sum(1)
        print(f"a beam {wide} m wide, {floor} dB to all sides, {len(g)} whales at most")
        for i, (name, c) in enumerate(zip(names, ("click", "echo", "less"))):
            o = k[c].groupby(S.weeks(k[c]))[["xy", "xx"]].sum().to_numpy()
            d = o[rng.integers(len(o), size=(10000, len(o)))].sum(1)
            seen, alone = o[:, 0].sum() / o[:, 1].sum(), g[:, i].sum() / g[:, 3].sum()
            low, high = np.percentile(b[:, i] / b[:, 3], [2.5, 97.5])
            more = np.percentile(d[:, 0] / d[:, 1] - b[:, i] / b[:, 3], [2.5, 97.5])
            print(f"  {name}: heard {seen:+.2f} dB, pointing alone {alone:+.2f} ({low:+.2f} to {high:+.2f}), heard less pointing {seen - alone:+.2f} ({more[0]:+.2f} to {more[1]:+.2f})")
            if wide == 1.1 and floor == -24 and c == "echo":
                print("  ANSWER:", "pointing alone cannot make what we heard" if more[0] > 0 else "cannot tell")


def made():
    rng = np.random.default_rng(5)
    for name, tie in (("pointing without a tie to pace", 0.0), ("a whale that clicks twice as fast points 20 degrees farther down", 20.0)):
        by_tag = {}
        for tag in DOMINICA:
            slow = np.cumsum(rng.normal(0, 0.006, 20000))
            slow -= pd.Series(slow).rolling(2000, center=True, min_periods=1).mean().to_numpy()
            t = np.cumsum(0.7 * 2 ** (slow + rng.normal(0, 0.03, len(slow))))
            swing = lambda size: size * pd.Series(rng.normal(0, 1, len(t))).ewm(span=60).mean().to_numpy() * 5.5
            pitch = swing(12.0)
            by_tag[tag] = clicks(t, np.radians(np.where(tie, -np.abs(pitch) + tie * np.minimum(slow, 0), pitch)), np.radians(np.cumsum(rng.normal(0, 2, len(t))) + swing(15.0)))
        score(by_tag, beam(), name)


if __name__ == "__main__":
    step, *rest = sys.argv[1:] or [""]
    if step == "made" and not rest:
        made()
    elif step == "score" and len(rest) == 3:
        main(*rest)
    elif step == "echo" and len(rest) == 2:
        echo(*rest)
    else:
        sys.exit(__doc__)
