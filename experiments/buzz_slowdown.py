"""T-1197. Can A's buzz predict coincidence of B's new buzz and smaller depth step?"""

import argparse
from collections import Counter
from pathlib import Path
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from repeated_buzz import TEST, TRAIN, Tag, load

SIGN = np.array([1., -1., -1., 1.])  # 00, 01, 10, 11
SCORES = ["H", "C", "F", "Hjoint", "Cjoint", "Fjoint", "gain", "joint_gain"]


def prefix(tag, i):
    # At the boundary we have first depth, but no totals for the new minute.
    return Tag(tag.time[:i+1], tag.row[:i+1], tag.depth[:i+1],
               tag.strokes[:i], tag.buzz[:i], tag.use[:i+1])


def issue(a, b, i, shift):
    if not b.covered(i):
        return "B history"
    step = b.depth[i] - b.depth[i-1]
    if b.depth[i] < 100 or abs(step) < 10:
        return "B depth/step"
    if b.buzz[i-1]:
        return "B prior start"
    j = a.time.searchsorted(b.time[i] - 60 - shift, side="right") - 1
    if not a.covered(j) or b.time[i] - a.time[j] - shift >= 120:
        return "A clock/history"
    gap = a.depth[j] - b.depth[i]
    features = b.history(i) + a.history(j, donor=True) + [abs(gap), float(gap*step > 0)]
    return j, int(a.buzz[j-1]), features


def outcome(b, i):
    before, after = np.abs(np.diff(b.depth[i-1:i+2]))
    return 2*int(b.buzz[i]) + int(2*after <= before)


def cases(tags, groups, shift=0):
    rows = []
    for group, names in groups.items():
        audit = Counter()
        for src, dst in zip(names, names[1:] + names[:1]):
            a, b = tags[src], tags[dst]
            for i, t in enumerate(b.time):
                result = issue(a, b, i, shift)
                if isinstance(result, str):
                    audit[result] += 1
                    continue
                j, x, features = result
                assert issue(prefix(a, j), prefix(b, i), i, shift) == result
                if (i+1 == len(b.time) or not b.use[i+1] or
                        not np.isfinite([b.depth[i+1], b.buzz[i]]).all()):
                    audit[f"lost {x}"] += 1
                    continue
                audit[f"kept {x}"] += 1
                rows.append(dict(group=group, A=src, B=dst, ar=a.row[j-1], br=b.row[i],
                                 lag=t-a.time[j]-shift, block=int(t//1800),
                                 x=x, y=outcome(b, i), pre=outcome(b, i-4),
                                 recent=outcome(b, i-1) % 2, features=features))
        assert sum(audit.values()) == sum(len(tags[name].time) for name in names)
        print(group, sum(audit.values()), dict(audit))
    return pd.DataFrame(rows)


def forecast(train, test):
    d = test.copy()
    fit, query = np.stack(train.features), np.stack(d.pop("features"))
    mean, sd = fit.mean(axis=0), fit.std(axis=0)
    sd[sd == 0] = 1
    z, v = (fit-mean)/sd, (query-mean)/sd
    labels = np.eye(4)[train.y]
    probs = {}
    for name, n in [("H", 10), ("C", 21)]:
        idx = [np.argsort(((z[:, :n]-row[:n])**2).sum(axis=1), kind="stable")[:40]
               for row in v]
        probs[name] = (1 + labels[idx].sum(axis=1))/44
    d["q"] = train.x.to_numpy()[idx].mean(axis=1)
    c = probs["C"]
    d["scale"] = c.min(axis=1)
    delta = ((d.x-d.q)*d.scale).to_numpy()[:, None] * SIGN
    probs["F"] = c + .5*delta
    for cols in [[1, 3], [2, 3]]:
        np.testing.assert_allclose(probs["F"][:, cols].sum(1), c[:, cols].sum(1))
    y = np.eye(4)[d.y]
    for name, p in probs.items():
        assert p.min() >= 0 and np.allclose(p.sum(1), 1)
        d[[name+str(k) for k in range(4)]] = p
        d[name] = ((p-y)**2).sum(axis=1)
        d[name+"joint"] = (p[:, 3]-y[:, 3])**2
        d[name+"pick"] = p.argmax(axis=1)
        d[name+"miss"] = d[name+"pick"] != d.y
    d["gain"] = d.C-d.F
    d["joint_gain"] = d.Cjoint-d.Fjoint
    # At multiplier k the gain is k * linear - k² * quadratic.
    d["slope"] = 2*((y-c) @ SIGN)*d.scale
    d["linear"] = d.slope*(d.x-d.q)
    d["quadratic"] = 4*(d.scale*(d.x-d.q))**2
    np.testing.assert_allclose(d.gain, .5*d.linear-.25*d.quadratic, atol=1e-14)
    return d


def pairs(d):
    by_b = d.groupby(["group", "B"])[SCORES + ["linear", "quadratic"]].mean()
    return by_b.groupby("group").mean()


def rotate(d):
    # Eight directions carry equal weight. Only X moves inside each local block.
    rng = np.random.default_rng(581)
    null = np.zeros(1999)
    joint_null = np.zeros_like(null)
    size = d.groupby("B").size()
    movable = 0
    for (b, _), g in d.groupby(["B", "block"], sort=True):
        n = len(g)
        if g.x.nunique() > 1:
            movable += n
        ix = (np.arange(n) - rng.integers(n, size=(len(null), 1))) % n
        r = g.x.to_numpy()[ix] - g.q.to_numpy()
        gain = .5*g.slope.to_numpy()*r - (g.scale.to_numpy()*r)**2
        null += gain.sum(axis=1)/(size[b]*len(size))
        # Post hoc. Does the smaller 11 error require the right minute?
        error = (g.y.to_numpy() == 3) - g.C3.to_numpy()
        update = .5*g.scale.to_numpy()*r
        joint_null += (error**2 - (error-update)**2).sum(axis=1)/(size[b]*len(size))
    hits = (null >= pairs(d).gain.mean()-1e-12).sum()
    print("mixed-block cases, null mean, p95, hits, tail", movable, null.mean(),
          np.quantile(null, .95), hits, (hits+1)/2000)
    count = (joint_null >= pairs(d).joint_gain.mean()-1e-12).sum()
    print("post hoc 11 null mean, hits, tail", joint_null.mean(), count, (count+1)/2000)
    return (hits+1)/2000


def diagnose(d):
    """Post hoc after the two scores disagreed. No new forecast or threshold."""
    print("post hoc 11 gain deleting each pair",
          {k: pairs(d).drop(k).joint_gain.mean() for k in TEST})
    loss = {}
    for i in range(4):
        y = (d.y == i).astype(float)
        loss[i] = (d[f"C{i}"]-y)**2 - (d[f"F{i}"]-y)**2
    print("gain by cell", pd.DataFrame(loss).groupby(d.B).mean().mean().to_dict())
    # Average the forecast over all local rotations. This uses future X.
    local = d.groupby(["B", "block"]).x.transform("mean")
    prob = d.C3 + .5*(local-d.q)*d.scale
    gain = d.Cjoint - (prob - (d.y == 3).astype(float))**2
    print("11 gain with block mean replacing X", gain.groupby(d.B).mean().mean())
    print("choices", pd.crosstab(d.Cmiss, d.Fmiss), sep="\n")
    for data in [d[d.x == 1], d[d.y == 3]]:
        cols = ["A", "ar", "B", "br", "x", "y", "Cpick", "Fpick", "C3", "F3", "gain"]
        print(data.nsmallest(1, "gain")[cols].to_string(index=False))


def stress(d, alt, shift, out):
    key = ["group", "A", "B", "br"]
    columns = key + ["ar", "x", "Fpick", "F0", "F1", "F2", "F3"]
    join = d[columns].merge(alt[columns], on=key, how="outer", indicator=True,
                            suffixes=("", "_alt"), validate="one_to_one")
    join[join.ar != join.ar_alt].to_csv(out.with_name(f"{out.stem}.{shift:+d}.csv"), index=False)
    g = join[join._merge == "both"]
    fields = ["ar", "x", "Fpick", "F0", "F1", "F2", "F3"]
    changed = g[fields].to_numpy() != g[[k+"_alt" for k in fields]].to_numpy()
    print("shift", shift, join._merge.value_counts().to_dict(), "A, X, choice, distribution",
          *changed[:, :3].sum(axis=0), changed[:, 3:].any(axis=1).sum())
    gain = pairs(alt).gain
    print("gains", gain.to_dict(), gain.mean())
    return gain.mean()


def run(folder, out):
    train = cases(load(folder, False), TRAIN)
    tags = load(folder, True)
    test = cases(tags, TEST)
    print("train/test", len(train), len(test))
    if (len(train) < 40 or test.empty or test.B.nunique() != 8 or
            any((g.x == x).sum() < 10 for _, g in test.groupby("group") for x in (0, 1))):
        raise SystemExit("Inconclusive: insufficient support")
    d = forecast(train, test)
    d.to_csv(out, index=False)
    print("lag", d.lag.min(), d.lag.max())
    print(pd.crosstab([d.group, d.x], d.y))
    print("pre", pd.crosstab(d.x, d.pre), "recent", pd.crosstab(d.x, d.recent), sep="\n")
    print(d.groupby("B")[SCORES].mean().to_string())
    p = pairs(d)
    avg = p.mean()
    delete = (p.gain.sum()-p.gain)/(len(p)-1)
    print(p.to_string(), "\nmeans", avg.to_dict(), "\ndeletions", delete.to_dict())
    for name, row in [*p.iterrows(), ("all", avg)]:
        k = np.clip(row.linear/(2*row.quadratic), 0, 1) if row.quadratic else 0
        print(name, "best k, gain", k, k*row.linear-k*k*row.quadratic)
    print("misses", d[["Hmiss", "Cmiss", "Fmiss"]].sum().to_dict())
    print("helped, tied, hurt", (d.gain > 0).sum(), (d.gain == 0).sum(), (d.gain < 0).sum())
    steady = d[d.recent == 0]
    print("no recent slowdown", len(steady), pairs(steady).gain.to_dict(), pairs(steady).gain.mean())
    tail = rotate(d)
    diagnose(d)
    shifts = [stress(d, forecast(train, cases(tags, TEST, s)), s, out) for s in (-15, 15)]
    if avg.F >= min(avg.H, avg.C) or (p.gain > 0).sum() < 3 or avg.joint_gain <= 0:
        print("Retire")
    elif (avg.F <= .99*min(avg.H, avg.C) and p.loc["19-1", "gain"] > 0
          and delete.min() > 0 and min(shifts) > 0 and tail <= .05):
        print("Candidate")
    else:
        print("Inconclusive")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    run(args.folder, args.out)
