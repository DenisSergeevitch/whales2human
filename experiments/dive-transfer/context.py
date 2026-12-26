"""All comparisons here were added after seeing the locked results."""
from itertools import permutations, product
from pathlib import Path

import numpy as np
import pandas as pd

# Local proxy sunset in minutes since midnight JST, NAOJ tables linked in README.
SUN = {"18": 18*60+54, "26": 18*60+47, "27": 18*60+46, "09": 17*60+43}


def gain_matrix(n, w):
    """For depths y in chronological order, saving in MSE equals y.T @ A @ y."""
    eye = np.eye(n)
    mean = np.tril(np.ones((n, n)), -1)[2:] / np.arange(2, n)[:, None]
    err = eye[2:] - mean
    alt = err - w * (eye[1:-1] - mean)
    return (err.T @ err - alt.T @ alt) / (n - 2)


def mean_after_shuffle(y, labels, w):
    """Exact expected gain for independent uniform permutations inside each block."""
    y = np.asarray(y, float)
    labels = np.asarray(labels)
    if y.ndim != 1 or len(y) < 3 or labels.shape != y.shape or not np.isfinite(y).all():
        raise ValueError("use one finite label and depth for each of at least three dives")
    if pd.isna(labels).any():
        raise ValueError("missing block label")
    a = gain_matrix(len(y), w)
    mu, cov = np.empty_like(y), np.zeros_like(a)
    for label in np.unique(labels):
        i = np.flatnonzero(np.asarray(labels) == label)
        n = len(i)
        mu[i] = y[i].mean()
        if n > 1:
            cov[np.ix_(i, i)] = y[i].var() * (n * np.eye(n) - 1) / (n - 1)
    return float(mu @ a @ mu + np.sum(a * cov))


def ordered_japan(rows, x, folder, w, average):
    # Capped files each contain one continuous piece. No midnight crossing in JST.
    clocks = {}
    for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines():
        name = line.split()[1]
        k = name[:8]
        frame = pd.read_csv(folder / name, usecols=["time"])
        t = pd.to_datetime(frame.time, utc=True, format="ISO8601") + pd.Timedelta(hours=9)
        clocks[k] = (t.dt.hour * 60 + t.dt.minute + t.dt.second / 60).to_numpy()

    def relative(a):
        return np.array([clocks[r.tag][r.start] - SUN[r.date] for r in a.itertuples()])

    for limit in [-30, 0, 10]:
        left = x[relative(x) < limit]
        print("starts before sunset plus", limit, left.groupby("group").size().to_dict(),
              average(left, ["locked"]).locked.round(3).to_dict())
    files, series = [], {}
    for k, a in rows[rows.bottom.notna()].groupby("tag"):
        assert a.piece.nunique() == 1
        y = a.bottom.to_numpy()
        mat = gain_matrix(len(y), w)
        np.testing.assert_allclose(y @ mat @ y, x.locked[x.tag == k].mean(), atol=1e-8)
        late = relative(a) >= -30
        series[k] = (a.group.iloc[0], y, mat, late)
        i = np.arange(len(y))
        keep = (i >= 2) & (~late | (i >= sum(~late) + 2))
        paired = x.locked[x.tag == k].to_numpy()[keep[2:]]
        files.append(dict(tag=k, group=a.group.iloc[0], block=a.block.iloc[0], date=a.date.iloc[0],
                          paired=paired.mean(), n=len(paired),
                          reset=y @ reset_matrix(len(y), int(sum(~late)), w) @ y,
                          free=mean_after_shuffle(y, np.zeros(len(y)), w),
                          dusk=mean_after_shuffle(y, relative(a) >= -30, w),
                          sunset=mean_after_shuffle(y, relative(a) >= 0, w)))
    print("uniform orders and matched reset", pd.DataFrame(files).groupby("group").n.sum().to_dict())
    print(average(pd.DataFrame(files), ["free", "dusk", "sunset", "paired", "reset"]).round(3).to_string())
    # In these files Nemuro has two equal blocks with two equally weighted files each.
    observed = average(x, ["locked"]).locked.to_numpy()
    rng = np.random.default_rng(2870)
    for keep in [False, True]:
        trials = {"Nemuro": [], "Ogasawara": []}
        for k, (group, y, mat, late) in series.items():
            sets = [np.arange(len(y))]
            if keep and late.any():
                sets = [np.flatnonzero(~late), np.flatnonzero(late)]
                assert np.array_equal(np.concatenate(sets), np.arange(len(y)))
                orders = [a+b for a, b in product(*(permutations(i) for i in sets))]
                v = y[orders]
                exact = np.einsum("ij,jk,ik->i", v, mat, v)
                print(k, "positive orders", int(sum(exact > 0)), "of", len(orders))
            v = np.tile(y, (10000, 1))
            for i in sets:
                s = slice(i[0], i[-1]+1)
                v[:, s] = rng.permuted(v[:, s], axis=1)
            trials[group].append(np.einsum("ij,jk,ik->i", v, mat, v))
        both = np.stack([np.mean(a, axis=0) for a in trials.values()], axis=1)
        print("block" if keep else "free", "both positive", (both > 0).all(axis=1).sum(),
              "both >= observed", (both >= observed-1e-8).all(axis=1).sum(), "of", len(both))


def reset_gulf(rows, x, w, average):
    """Same targets, change only how much history is used."""
    samples = []
    for _, a in rows[rows.bottom.notna()].groupby(["tag", "piece"]):
        y = a.bottom.to_numpy()
        for j in range(0, len(y) - 5, 6):
            for i in range(j + 2, j + 6):
                r = a.iloc[i].to_dict()
                base, local = r["mean"], y[j:i].mean()
                def loss(m, ref):
                    return (y[i] - m - w * (ref - m)) ** 2
                r.update(full=(base - y[i]) ** 2 - loss(base, y[i-1]),
                         reset=(local - y[i]) ** 2 - loss(local, y[i-1]),
                         smooth=(base - y[i]) ** 2 - loss(base, local))
                samples.append(r)
    t = pd.DataFrame(samples)
    assert set(zip(t.tag, t.start)).issubset(set(zip(x.tag, x.start)))
    print("six-dive blocks", len(t), average(t, ["full", "reset", "smooth"]).mean().round(3).to_dict())


def pressure(parts, rows, w, score, estimates, average):
    from records import dives
    from scipy.ndimage import median_filter

    for name, fn in [("zero", lambda z: z - np.median(z[:60])),
                     ("median5", lambda z: median_filter(z, 5))]:
        new = [(*head, fn(z)) for *head, z in parts]
        q = estimates(score(pd.DataFrame(dives(new))), w)
        print(name, len(q), average(q, ["locked"]).locked.round(3).to_dict())
    drop = [average(estimates(score(rows.drop(i)), w), ["locked"]).locked
            for i in rows.index[rows.bottom.notna()]]
    print("single dive deletion minima", pd.DataFrame(drop).min().round(3).to_dict())
    for tag, _, _, _, _, z in parts:
        if tag == "7999363d":
            print(tag, "first minute median, minimum, largest step",
                  np.median(z[:60]), z.min(), abs(np.diff(z)).max())
        if tag == "da23d6e1":
            # Separate check against O5a, Aoki et al. 2012, p.291.
            depths = []
            start = None
            for i, v in enumerate(z):
                if start is None and v > 4:
                    start = i
                if start is not None and v < 4:
                    peak = z[start:i].max()
                    if start and peak > 200:
                        depths.append(peak)
                    start = None
            print("O5a capped peaks", len(depths), np.mean(depths), np.std(depths, ddof=1))


def clock_gulf(rows, x, clocks, w, average):
    """Fixed UTC−7 band. Reset history by day on exactly matched targets."""
    q = []
    for (tag, _), a in rows[rows.bottom.notna()].groupby(["tag", "piece"]):
        t = clocks[tag][a.start.to_numpy()] - 7 * 3600
        a = a.assign(day=t // 86400)
        band = (t % 86400 >= 6 * 3600) & (t % 86400 < 17.5 * 3600)
        for _, u in a[band].groupby("day"):
            y = u.bottom.to_numpy()
            for i in range(2, len(y)):
                r = u.iloc[i].to_dict()
                m = y[:i].mean()
                r.update(reset=(y[i]-m)**2 - (y[i]-m-w*(y[i-1]-m))**2, short=i < 6)
                q.append(r)
    keys = ["tag", "piece", "start"]
    paired = pd.DataFrame(q).merge(x[keys+["locked"]], on=keys, validate="1:1", how="left")
    assert paired.locked.notna().all()
    for u in [paired, paired[paired.short]]:
        g = average(u, ["locked", "reset"])
        print("Gulf clock", len(u), g.mean().round(3).to_dict(), g.reset.round(3).to_dict())


def reset_matrix(n, cut, w):
    """Only score when two prior observations are available on this side."""
    a = np.zeros((n, n))
    count = 0
    for i, j in [(0, cut), (cut, n)]:
        if j - i >= 3:
            a[i:j, i:j] = (j-i-2) * gain_matrix(j-i, w)
            count += j-i-2
    if count == 0:
        raise ValueError("no two-dive history inside either block")
    return a / count
