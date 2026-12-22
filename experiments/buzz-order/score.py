"""T-1180. Keep each five-minute buzz count and marginalize over its order."""
import argparse
import contextlib
import io
import itertools
import runpy
from collections import Counter
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd


parent = runpy.run_path(str(Path(__file__).resolve().parents[1] / "buzz-within/score.py"))
fit, trials, sigmoid = (parent[k] for k in ("fit", "trials", "logistic"))
states = list(itertools.product((0, 1), repeat=2))  # newest, penultimate


def follow_up(tags, members):
    """Count loss after history screening, separately by the available cue."""
    complete = parent["complete"]
    counts = Counter()
    for a, b in itertools.permutations(members, 2):
        src, dst = tags[a], tags[b]
        for i, t in enumerate(dst.t):
            j = src.before(t, 300)
            if not (complete(dst, i) and np.isfinite(dst.z[i]) and dst.z[i] >= 20
                    and complete(src, j+1) and t-src.t[j] < 1500):
                continue
            status = ("outside" if not dst.base[i] else
                      "unknown" if not np.isfinite(dst.mark[i]) else "scored")
            counts[int(src.mark[j]), status] += 1
    print("follow-up by X", *members, dict(counts))
    return counts


def histories(tags, members, offset):
    # Shifting A later by s requires an extra s of guard in its original clock.
    data = trials(tags, members, 300 + 10*offset)
    index = {name: {row: i for i, row in enumerate(tags[name].row)} for name in members}
    rows = []
    for key, (f, x, y, ar) in data.items():
        b, br, a = key
        donor, rec = tags[a], tags[b]
        j, i = index[a][ar], index[b][br]
        start = donor.t[j] + 10*offset
        flags = donor.mark[j-4:j+1].astype(int)
        pre = rec.before(start, 0)
        lag = round(f[-1] - offset, 1)
        assert 30 <= lag < 90 and i-5 <= pre < i
        assert (sum(flags[:-1]), flags[-2], flags[-1]) == (f[13], f[14], x)
        data[key] = ((*f[:-1], lag), x, y, ar)
        rows.append(dict(a=a, ar=ar, b=b, br=br, k=sum(flags), x=x, y=y, lag=lag,
                         pre=int(rec.mark[pre]), clear=int(f[5]+f[6] == 0),
                         reverse=2*flags[0]+flags[1], actual=2*x+flags[-2]))
    return data, pd.DataFrame(rows)


def loss(p, y):
    return -np.log(np.where(y, p, 1-p))


def forecast(train, data, rows):
    own = fit(train, data, 8, 2)
    rows["h"] = sigmoid(own)
    rows["c"] = sigmoid(fit(train, data, 17, 2))
    # q sees just the count in the earlier four and the penultimate flag.
    # Pick the final two slots without replacement from k ones and 5-k zeros.
    k, y = rows.k.to_numpy(), rows.y.to_numpy()
    weights, probs = [], []
    for x, v in states:
        ways = (k if x else 5-k) * (k-x if v else 4-k+x)
        weights.append(ways / 20)
        altered = {key: [(*f[:13], f[13]+old-x, v, *f[15:])]
                   for key, (f, old, _, _) in data.items()}
        q = sigmoid(fit(train, altered, 17, 1))
        rows[f"q{x}{v}"] = q  # impossible states have zero weight
        probs.append(sigmoid(own + np.log(1.5)*(x-q)))
    w, p = np.array(weights), np.array(probs)
    assert (w >= 0).all() and np.allclose(w.sum(axis=0), 1)
    ids = np.arange(len(data))
    rows["d"] = p[rows.actual, ids]
    rows["rev"] = p[rows.reverse, ids]
    rows["m"] = (w*p).sum(axis=0)
    rows["random_loss"] = (w*loss(p, y)).sum(axis=0)
    for name in ("h", "c", "d", "m", "rev"):
        rows[name+"_loss"] = loss(rows[name], y)
    rows["gain"] = rows.m_loss - rows.d_loss
    rows["slope"] = (rows.d-rows.m)*(y-rows.m)/(rows.m*(1-rows.m))
    assert (rows.random_loss >= rows.m_loss - 1e-12).all()
    return rows.drop(columns=["actual", "reverse"])


def check_future(tags, members, data, rows):
    # Flip all subsequent flags on both tags, including B's target, in one
    # central example per direction. Compare every input used to produce D/M.
    for b in members:
        selected = rows[rows.b == b]
        r = selected.iloc[len(selected)//2]
        t = tags[b].t[tags[b].row == r.br].item()
        changed = {}
        for n in members:
            flags = tags[n].mark.copy()
            flip = (tags[n].t >= t) & np.isfinite(flags)
            flags[flip] = 1-flags[flip]
            changed[n] = replace(tags[n], mark=flags)
        with contextlib.redirect_stdout(io.StringIO()):
            alt, other = histories(changed, members, 0)
        key = (b, r.br, r.a)
        f, x, y, ar = data[key]
        assert alt[key] == (f, x, 1-y, ar)
        flag_inputs = ["k", "actual", "reverse"]
        match = other[(other.b == b) & (other.br == r.br)].iloc[0]
        assert r[flag_inputs].equals(match[flag_inputs])


metrics = ["h_loss", "c_loss", "d_loss", "m_loss", "rev_loss", "random_loss", "gain", "slope"]


def summarize(d, offset):
    scores = d.groupby("group")[metrics].mean()
    scores.loc["equal"] = scores.mean()
    print("A clock", offset, "seconds")
    print(scores.to_string(float_format="%.9f"))
    if offset:
        return scores.loc["equal", "gain"]
    print("lag", d.lag.min(), d.lag.max())
    mixed = d.k.between(1, 4)
    print(d.groupby(["group", "x"]).agg(n=("y", "size"), starts=("y", "sum"),
          before=("pre", "sum"), clear=("clear", "sum")).to_string())
    print("mixed", d[mixed].groupby("group").y.agg(["size", "sum"]).to_string())
    print("no B marks in two minutes")
    print(d[d.clear == 1].groupby("group").gain.agg(["size", "mean"]).to_string())
    print("directions", d.groupby(["group", "b"]).gain.agg(["size", "mean"]).to_string())
    print("D better/equal/worse", (d.gain > 0).sum(), (d.gain == 0).sum(), (d.gain < 0).sum())
    for func in [d.gain.idxmin, d.gain.idxmax]:
        print("example", d.loc[func(), ["a", "ar", "b", "br", "x", "k", "y", "h", "d", "m", "gain"]].to_dict())
    return scores


def decide(d, scores, stresses):
    support = d[d.k.between(1, 4)].groupby("group").y.agg(["size", "nunique"])
    gain = scores.gain.drop("equal").to_numpy()
    avg = scores.loc["equal"]
    omissions = (gain.sum() - gain) / 3
    samples = np.mean(list(itertools.product(gain, repeat=4)), axis=1)
    print("omit one", omissions, "resamples", np.quantile(samples, [.025, .975]))
    if support["size"].sum() < 100 or ((support["size"] >= 20) & (support["nunique"] == 2)).sum() < 3:
        return "INCONCLUSIVE on coverage"
    if avg.gain <= 0 or (gain > 0).sum() < 3:
        return "RETIRE"
    if (avg.gain >= .001 and avg.d_loss < min(avg.h_loss, avg.c_loss)
            and min(omissions) > 0 and min(stresses) > 0):
        return "CANDIDATE on reused data"
    return "INCONCLUSIVE on controls"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--rows", required=True, type=Path)
    args = parser.parse_args()
    tags = parent["source"]["read"](args.folder, False)
    early, late = parent["EARLY"], parent["LATE"]
    for members in (early | late).values():
        for n in members:
            t = tags[n]
            times = [datetime.fromtimestamp(x/10, timezone.utc).isoformat() for x in (t.t[0], t.t[-1]+600)]
            print(n, *times, "minutes/baseline", len(t.t), t.base.sum())
    train = {key: val for names in early.values() for key, val in trials(tags, names, 300).items()}
    runs, stresses = [], []
    for offset in [0, -15, 15]:
        groups = []
        for group, members in late.items():
            data, rows = histories(tags, members, offset)
            if not offset:
                counts = follow_up(tags, members)
                assert all(counts[x, "scored"] == (rows.x == x).sum() for x in (0, 1))
                check_future(tags, members, data, rows)
            groups.append(forecast(train, data, rows).assign(group=group, offset=offset))
        d = pd.concat(groups, ignore_index=True)
        runs.append(d)
        if not offset:
            primary = summarize(d, offset)
        else:
            joined = runs[0].merge(d, on=["group", "b", "br"], validate="one_to_one")
            print("common B/changed A/changed X", len(joined), (joined.ar_x != joined.ar_y).sum(),
                  (joined.x_x != joined.x_y).sum())
            stresses.append(summarize(d, offset))
    pd.concat(runs).to_csv(args.rows, index=False)
    print(decide(runs[0], primary, stresses))


if __name__ == "__main__":
    main()
