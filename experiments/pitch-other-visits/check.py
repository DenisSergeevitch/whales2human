"""Remove the pitch dependence on angle using only other Blake visits."""
from hashlib import sha256
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.interpolate import BSpline
from scipy.linalg import lstsq
from scipy.stats import rankdata

BASE = Path(__file__).resolve().parents[1] / "click-pitch"
PINS = {
    "half-minutes.csv.gz": "ec63698d03a645da3bd6ce1cc986e11444d5f4930d31ff27bdb40d9af6d4d348",
    "tracks.csv": "76beb6ad829ce4bf1247c4cea8ef42c0c8becdbdb84cab3d10a8b0d5d57a8e64",
}
UNITS = ["BLE2017-501", "BLE2018-508"]
WAYS = {"straight": ("", 9, .49), "by way of the surface": ("echo_", 5, .41)}
TRACK = ["lander", "recording", "whale"]
KEY = TRACK + ["way"]


def read(name):
    f = BASE / name
    data = f.read_bytes()
    if name.endswith(".csv"):
        data = data.replace(b"\r\n", b"\n")
    assert sha256(data).hexdigest() == PINS[name]
    rows = pd.read_csv(f, dtype={"recording": str})
    return rows.loc[rows.lander.isin(UNITS)].copy()


def eligible():
    q = read("half-minutes.csv.gz")
    assert not q.duplicated(TRACK + ["second"]).any()
    H = 868
    length = 1.5 * q.delay_ms
    a, b = [np.sin(np.radians(x)) for x in [q.height, q.height_echo]]
    numerator = 4 * H**2 - length**2
    one = numerator * np.sqrt(1-a*a) / (4*H*a + 2*length)
    two = numerator * np.sqrt(1-b*b) / (4*H*b - 2*length)
    keep = ((q.usual == 1) & (q["copy"] < .25) & ((q.depth-q.depth_echo).abs() < 50)
            & (q.distance < 5000) & (length < 2*H) & (one > 0) & (two > 0))
    q = q.assign(one=one, two=two, length=length)[keep]
    q = q[q.groupby(TRACK).second.transform("size") >= 4].sort_values(TRACK + ["second"])
    days = pd.to_datetime(q.recording.str[:8], format="%Y%m%d")
    ordered = days.drop_duplicates().sort_values()
    q["visit"] = days.map(dict(zip(ordered, (ordered.diff().dt.days > 1).cumsum())))
    t = q.second.to_numpy() / 300 - 1
    d = np.empty(len(q))
    for indices in q.groupby(TRACK).indices.values():
        measurements = q.iloc[indices]
        v = np.r_[1 / measurements.one, 1 / measurements.two]
        fit = np.polyfit(np.tile(t[indices], 2), v, 2)
        d[indices] = 1 / np.maximum(np.polyval(fit, t[indices]), .0001)
    z = q.length / 2 * np.sqrt(1 + d**2 / (H**2 - q.length**2 / 4))
    parts = []
    for way, (prefix, lower, _) in WAYS.items():
        edge, loud = q[prefix+"edge"], q[prefix+"loud"]
        ok = (loud >= lower) & edge.notna()
        up = np.degrees(np.arctan2(H+z if prefix else H-z, d))
        rows = q[TRACK+["visit", "second"]].assign(way=way, up=up, z=z, level=loud,
                                                   pitch=np.log2(edge))[ok]
        parts.append(rows[rows.groupby(TRACK).second.transform("size") >= 4])
    return pd.concat(parts, ignore_index=True)


def basis(x, width):
    low, high = min(x), max(x)
    if high <= low:
        raise ValueError("zero training range")
    n = max(1, int(np.ceil((high-low)/width)))
    knots = np.r_[[low]*3, np.linspace(low, high, n+1), [high]*3]

    def evaluate(values):
        clipped = np.clip(values, low, high - 1e-9*(high-low))
        return BSpline.design_matrix(clipped, knots, 3).toarray()

    return evaluate


def fit(train):
    angle, depth = basis(train.up, 5), basis(train.z, 100)
    a = angle(train.up)
    block = np.column_stack((a, depth(train.z), train.pitch))
    for m in train.groupby(TRACK).indices.values():
        block[m] -= block[m].mean(axis=0)
    X, y = block[:, :-1], block[:, -1]
    u, s, vh = np.linalg.svd(X, full_matrices=False)
    good = s > .02*s[0]
    directions = vh[good]
    coefficients = directions.T @ ((u[:, good].T @ y) / s[good])
    oracle = lstsq(X, y, cond=.02, lapack_driver="gelss")[0]
    np.testing.assert_allclose(coefficients, oracle, atol=1e-9, rtol=1e-9)
    return angle, coefficients[:a.shape[1]], directions


def change(x, k):
    return np.median(x[-k:]) - np.median(x[:k])


def evaluate(train, test):
    angle, beta, directions = fit(train)
    A = angle(test.up)
    effect = A @ beta
    clips = ((test.up < train.up.min()) | (test.up > train.up.max())).to_numpy()
    tracks = []
    for key, m in test.groupby(TRACK).indices.items():
        part = test.iloc[m]
        k = len(m)//3
        assert k > 0 and part.second.is_monotonic_increasing and part.visit.nunique() == 1
        delta = np.zeros(directions.shape[1])
        delta[:len(beta)] = A[m[-k:]].mean(0) - A[m[:k]].mean(0)
        missing = delta - directions.T @ (directions @ delta)
        ok = np.linalg.norm(missing) <= .05*np.linalg.norm(delta)
        y = part.pitch.to_numpy()
        tracks.append(dict(zip(TRACK, key), way=part.way.iloc[0], visit=part.visit.iloc[0],
                           n=len(m), clips=int(clips[m].sum()), usable=bool(ok),
                           deeper=change(part.z.to_numpy(), k), louder=change(part.level.to_numpy(), k),
                           raw=change(y, k), adjusted=change(y-effect[m], k)))
    return tracks


def fold(rows, visit):
    train, held = rows[rows.visit != visit], rows[rows.visit == visit]
    assert not set(train.recording.str[:8]) & set(held.recording.str[:8])
    if not len(train) or train.up.nunique() < 2 or train.z.nunique() < 2:
        return []
    return evaluate(train, held)


def correlation(rows, k):
    ranks = rankdata(rows[["deeper", k, "louder"]].to_numpy(), axis=0)
    w = rows.groupby("visit").visit.transform("size").to_numpy() ** -.5
    unit = np.sqrt(w)[:, None]
    X = np.column_stack((np.ones(len(w)), ranks[:, 2])) * unit
    y = ranks[:, :2] * unit
    residual = y - X @ np.linalg.lstsq(X, y, rcond=None)[0]
    a, b = residual.T
    score = a @ b / np.sqrt((a @ a)*(b @ b))
    # Independent partial correlation from weighted covariances.
    cov = np.cov(ranks.T, aweights=w)
    partial = cov[:2, :2] - np.outer(cov[:2, 2], cov[2, :2])/cov[2, 2]
    assert abs(score - partial[0, 1]/np.sqrt(partial[0, 0]*partial[1, 1])) < 1e-9
    return float(score)


def parent(groups, original):
    replay = pd.DataFrame([row for g in groups for row in evaluate(g, g)])
    old = original[KEY + ["visit", "half_minutes", "freed", "told"]]
    merged = replay.merge(old, on=KEY, validate="1:1", suffixes=("", "_old"))
    assert len(merged) == len(original) == len(replay)
    assert (merged.visit == merged.visit_old).all() and (merged.n == merged.half_minutes).all()
    assert (merged.usable == merged.told).all()
    error = (merged.adjusted - merged.freed).abs().max()
    print("replayed tracks", len(replay), "max rounding gap", error)
    assert error <= .00051
    for way, expected in zip(WAYS, [(57, 66, .32), (37, 45, .28)]):
        rows = merged[(merged.way == way) & merged.usable]
        deep = rows[rows.deeper >= 100]
        result = int((deep.adjusted > 0).sum()), len(deep), round(float(deep.adjusted.median()), 2)
        r = correlation(rows, "adjusted")
        print("parent", way, len(rows), result, round(r, 4))
        assert result == expected and round(r, 2) == WAYS[way][2]


def signs(rows):
    return len(rows), int((rows.adjusted > 0).sum()), int((rows.raw > 0).sum()), \
        round(float(rows.adjusted.median()), 4), round(float(rows.raw.median()), 4)


def summary(x, primary=False):
    if len(x) < 5:
        print("too few", len(x))
        return
    deep, flat = x[x.deeper >= 100], x[x.deeper.abs() <= 50]
    raw = correlation(x, "raw")
    corrected = correlation(x, "adjusted")
    print("tracks visits r(adjusted) r(raw)", len(x), x.visit.nunique(),
          round(corrected, 5), round(raw, 5))
    print("descending visits", deep.visit.nunique(), "descending", signs(deep), "level", signs(flat))
    if not primary:
        return
    for unit, g in x.groupby("lander"):
        print(unit, "descending", signs(g[g.deeper >= 100]), "level", signs(g[g.deeper.abs() <= 50]))
    drops = [correlation(x[x.visit != v], "adjusted") for v in x.visit.unique()]
    print("omit one visit", round(min(drops), 5), round(max(drops), 5))
    for v, g in deep.groupby("visit"):
        print("visit", v, g.recording.min()[:8], g.recording.max()[:8], signs(g))
    largest = deep.assign(offset=(deep.adjusted - deep.raw).abs()).nlargest(1, "offset")
    print("largest correction", largest[TRACK+["raw", "adjusted", "clips"]].to_dict("records"))
    bad = deep[deep.adjusted <= 0].sort_values("adjusted").head(1)
    if len(bad):
        print("miss", bad[TRACK+["deeper", "raw", "adjusted"]].to_dict("records"))
    if len(deep) < 20 or deep.visit.nunique() < 5:
        print("unresolved")
    else:
        print("passes", corrected >= .75*WAYS[x.way.iloc[0]][2] and corrected > raw
              and 3*int((deep.adjusted > 0).sum()) >= 2*len(deep) and deep.adjusted.median() > .05)


def synthetic():
    rng = np.random.default_rng(412)
    k = np.arange(120)
    sample = pd.DataFrame(dict(lander="a", way="straight", visit=k//24, whale=k//6,
                               recording=np.where(k < 24, "20200101", "20200110"),
                               second=k*30, up=rng.uniform(5, 22, len(k)),
                               z=rng.uniform(50, 400, len(k)), level=10,
                               pitch=rng.normal(size=len(k))))
    a = fold(sample, 0)
    sample.loc[sample.visit == 0, "pitch"] += np.where(k[:24] % 6 < 3, 0, 1)
    b = fold(sample, 0)
    assert len(a) == len(b) == 4
    for old, new in zip(a, b, strict=True):
        assert old["usable"] == new["usable"]
        assert abs(new["adjusted"] - old["adjusted"] - 1) < 1e-12


def main():
    synthetic()
    original = read("tracks.csv")
    groups = [g for _, g in eligible().groupby(["way", "lander"])]
    parent(groups, original)
    out = [r for g in groups for visit in sorted(g.visit.unique()) for r in fold(g, visit)]
    held = pd.DataFrame(out).merge(original[KEY+["told"]], on=KEY, validate="1:1")
    print("fitted", len(held), "of", len(original))
    print("signs show total, adjusted up, raw up, median adjusted, median raw")
    for way in WAYS:
        x = held[held.way == way]
        primary = x[x.usable]
        print(way, "parent support by fold support")
        print(pd.crosstab(x.told, x.usable))
        print("beyond angle range, rows/tracks, fitted and primary",
              [(int(g.clips.sum()), int(g.n.sum()), int((g.clips > 0).sum()), len(g))
               for g in (x, primary)])
        summary(primary, True)
        print("all originally supported")
        summary(x[x.told == 1])
        print("no clipping")
        summary(primary[primary.clips == 0])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions for parent and held checks")
    main()
