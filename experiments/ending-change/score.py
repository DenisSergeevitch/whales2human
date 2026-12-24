"""Does the ending of a call change when something happens? See plan.md.

Usage: python3 -I experiments/ending-change/score.py S19A.csv S06_DIR --planted | --real
Needs NumPy, SciPy and pandas.
"""
import hashlib
import pathlib
import sys

import numpy as np
import pandas as pd
import scipy.io
import scipy.stats

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
NAMES = ["Ending", "Opening"]


def disputed(d):
    """Rows of one coda credited to the wearers of two tags on one date: same clicks, one clock offset."""
    own = d[(d.Tag != "sw133b") & (d.Focal == 1)]
    gaps, skip = own[[f"ICI{k}" for k in range(1, 41)]].fillna(0), set()
    for _, g in own.groupby(own.Tag.str[:-1]):
        tags = sorted(g.Tag.unique())
        for i, one in enumerate(tags):
            for two in tags[i + 1:]:
                a, b = g.index[g.Tag == one], g.index[g.Tag == two]
                r, c = np.nonzero(np.abs(gaps.loc[a].values[:, None] - gaps.loc[b].values).max(2) < .002)
                if len(r):
                    lag = d.TsTo[a[r]].values - d.TsTo[b[c]].values
                    ok = np.abs(lag - np.median(lag)) < 1
                    skip |= set(a[r[ok]]) | set(b[c[ok]])
    return sorted(skip)


def read(path):
    if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() != SHA:
        sys.exit("unexpected S19A version")
    d = pd.read_csv(path)
    d = d.drop(index=disputed(d))
    d = d[(d.Tag != "sw133b") & d.Focal.notna()]
    day = d.Tag.str[:-1]
    keep = d.groupby([day.rename("day"), "Tag"]).size().reset_index(name="n").sort_values("n").groupby("day").tail(1).Tag
    d = d[d.Tag.isin(keep)].copy()
    for name in NAMES:
        d[name] = np.nan
    use = d[d.nClicks.between(4, 10) & ~d.guy_coda_type.astype(str).str.endswith("i")]
    for (_tag, _kind, n), g in use.groupby(["Tag", "guy_coda_type", "nClicks"]):
        x = 1000 * g[[f"ICI{k}" for k in range(1, int(n))]].to_numpy(float)
        ok = (x > 0).all(1) & (np.abs(x / np.median(x, 0) - 1) <= .5).all(1)
        if ok.sum() >= 8:
            o, l = np.log(x[ok, :-1].mean(1)), np.log(x[ok, -1])
            o = o - o.mean()
            e = l - l.mean() - (o @ l) / (o @ o) * o
            d.loc[g.index[ok], "Ending"], d.loc[g.index[ok], "Opening"] = e / e.std(), o / o.std()
    return d.sort_values(["Tag", "REC", "TsTo"]).reset_index(drop=True)


def pairs(d):
    """Row numbers (A1, A2, last call between or -1), time apart and pool of far calls of others."""
    out = []
    good = d.Ending.notna().values
    t, who = d.TsTo.values, d.Whale.values
    for (tag, _rec), idx in d.groupby(["Tag", "REC"]).indices.items():
        for whale in np.unique(who[idx]):
            mine = idx[who[idx] == whale]
            for a, b in zip(mine, mine[1:]):
                if good[a] and good[b] and 2 <= t[b] - t[a] <= 30:
                    between = [k for k in idx if t[a] < t[k] < t[b] and who[k] != whale]
                    pool = [k for k in idx if who[k] != whale and good[k] and min(abs(t[k] - t[a]), abs(t[k] - t[b])) >= 30]
                    out.append((tag, a, b, between[-1] if between else -1, t[b] - t[a], np.array(pool, int)))
    return out


def flip(v, rng, k=20000):
    v = np.asarray(v)
    return (1 + np.sum(np.abs(rng.choice([-1, 1], (k, len(v))) @ v) >= abs(v.sum()) - 1e-15)) / (k + 1)


def by_tag(rows, least=5):
    r = pd.DataFrame(rows, columns=["tag", "v"]).groupby("tag").v.agg(["mean", "size"])
    return r["mean"][r["size"] >= least].values, int(r["size"][r["size"] >= least].sum())


def reset(ps, z):
    rows = []
    plain = {}
    for tag, a, b, k, gap, _ in ps:
        if k < 0:
            plain.setdefault(tag, []).append((gap, (z[b] - z[a]) ** 2))
    plain = {t: np.array(v) for t, v in plain.items()}
    for tag, a, b, k, gap, _ in ps:
        if k >= 0 and tag in plain:
            near = np.abs(plain[tag][:, 0] / gap - 1) < .25
            if near.any():
                rows.append((tag, (z[b] - z[a]) ** 2 - plain[tag][near, 1].mean()))
    return by_tag(rows)


def pull(d, ps, z, good, rng, draws=2000):
    """C2: (A2 - A1)(B - A1) against B taken from another caller at one shifted time per tag and draw."""
    t, who = d.TsTo.values, d.Whale.values
    real, null, size = [], [], []
    tags = d.Tag.values
    for tag in sorted({p[0] for p in ps}):
        use = [(a, b, k) for g, a, b, k, _, _ in ps if g == tag and k >= 0 and good[k]]
        if len(use) < 5:
            continue
        a, b, k = np.array(use).T
        pool = np.flatnonzero((tags == tag) & good)
        pool = pool[np.argsort(t[pool])]
        step = z[b] - z[a]
        shift = rng.uniform(30, 600, draws) * rng.choice([-1, 1], draws)
        at = np.searchsorted(t[pool], t[k][None] + shift[:, None]) % len(pool)
        for _ in range(12):  # move on to the next call that is not A's own
            own = who[pool[at]] == who[a][None]
            at = np.where(own, (at + 1) % len(pool), at)
        ok = who[pool[at]] != who[a][None]
        other = np.where(ok, z[pool[at]], 0)
        real.append((step * z[k]).mean())
        null.append((step * other).sum(1) / np.maximum(ok.sum(1), 1))
        size.append(len(use))
    w = np.sqrt(size) / np.sqrt(size).sum()
    real, null = np.array(real), np.array(null)
    each = real - null.mean(1)
    total, spread = w @ real, w @ null
    p = (1 + np.sum(np.abs(spread - spread.mean()) >= abs(total - spread.mean()))) / (draws + 1)
    return total - spread.mean(), p, each, sum(size)


def moves(d, folder, rng, name):
    """C3 by tag: correlation with the change of vertical speed, and the same after shifts."""
    real, null = [], []
    for tag, g in d[(d.Focal == 1) & d.Ending.notna()].groupby("Tag"):
        m = scipy.io.loadmat(next(pathlib.Path(folder).glob(f"sw??_{tag[2:]}prh*.mat")), variable_names=["p", "fs"])
        fs = float(m["fs"].squeeze())
        p = m["p"].ravel()[np.round(np.arange(0, int(len(m["p"]) / fs)) * fs).astype(int)]
        change = np.full(len(p), np.nan)
        change[30:-30] = (p[60:] - 2 * p[30:-30] + p[:-60]) / 30
        t, z = np.round(g.TsTo.values).astype(int), g[name].values

        def like(offset):
            q = t + offset
            ok = (q >= 0) & (q < len(p))
            ok[ok] &= np.isfinite(change[q[ok]])
            return np.corrcoef(z[ok], change[q[ok]])[0, 1] if ok.sum() >= 10 and change[q[ok]].std() > 0 else np.nan
        if len(g) >= 10:
            real.append(like(0))
            null.append([like(int(s)) for s in rng.uniform(60, 600, 400) * rng.choice([-1, 1], 400)])
    real, null = np.array(real), np.array(null)
    ok = np.isfinite(real)
    draws = np.array([np.nanmean([rng.choice(r[np.isfinite(r)]) for r in null[ok]]) for _ in range(4000)])
    centre = draws.mean()
    return real[ok], (1 + np.sum(np.abs(draws - centre) >= abs(real[ok].mean() - centre))) / 4001, centre


def planted(d, ps):
    rng = np.random.default_rng(1)
    good = d.Ending.notna().values
    calls = [np.array(i)[good[i]] for i in d.groupby(["Tag", "REC", "Whale"]).indices.values()]
    broken = [(a, b, k) for _, a, b, k, _, _ in ps if k >= 0 and good[k]]
    for w in (0, .1, .2, .3, .5):
        found = []
        for _ in range(100):
            z = d.Ending.values.copy()
            for i in calls:
                if len(i) > 1:
                    z[i] = np.roll(z[i], rng.integers(1, len(i)))
            for a, b, k in broken:
                z[b] += w * (z[k] - z[b])
            effect, p, each, _ = pull(d, ps, z, good, rng, 400)
            found.append(p < .0167 and effect > 0 and np.mean(each > 0) > .5)
        print(f"pull of {w:.1f} found in {np.mean(found):.2f} of sets", flush=True)


def real(d, ps, folder):
    rng = np.random.default_rng(2)
    good = d.Ending.notna().values
    print("pairs", len(ps), "broken", sum(p[3] >= 0 for p in ps), "tags", len({p[0] for p in ps}))
    for name in NAMES:
        z = d[name].values
        v, n = reset(ps, z)
        half = scipy.stats.t.ppf(.975, len(v) - 1) * v.std(ddof=1) / len(v) ** .5
        print(f"C1 reset {name:7} {v.mean():+.3f} ({v.mean() - half:+.3f} to {v.mean() + half:+.3f})  p {flip(v, rng):.4f}  dates {len(v)}  above 0 {np.sum(v > 0)}  pairs {n}")
        effect, p, each, n = pull(d, ps, z, good, rng)
        print(f"C2 pull  {name:7} {effect:+.3f}  p {p:.4f}  dates {len(each)}  above 0 {np.sum(each > 0)}  pairs {n}  by date {each.round(2).tolist()}")
        r, p, centre = moves(d, folder, rng, name)
        print(f"C3 move  {name:7} mean correlation {r.mean():+.3f}, shifted {centre:+.3f}  p {p:.4f}  tags {len(r)}  above 0 {np.sum(r > 0)}")


if __name__ == "__main__":
    table = read(sys.argv[1])
    found = pairs(table)
    planted(table, found) if "--planted" in sys.argv else real(table, found, sys.argv[2])
