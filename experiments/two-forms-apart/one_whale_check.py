"""A second count of plan-3.md without code from one_whale.py. Needs pandas, NumPy and SciPy.
Usage: python3 -I experiments/two-forms-apart/one_whale_check.py retag.csv DominicaCodas.csv S06_DIR"""
import hashlib
import pathlib
import random
import sys

import numpy as np
import pandas as pd
import scipy.io

for path, digest in zip(sys.argv[1:3], ("17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45")):
    if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() != digest:
        sys.exit("unexpected input file")
s = pd.read_csv(sys.argv[2], encoding="utf-8-sig")
s = s[~s.CodaType.str.contains("NOISE") & (s.nClicks >= 3) & (s.Duration > 0)]
s = np.log(s.Duration / (s.nClicks - 1)).groupby(s.CodaType).agg(["size", "median"])
pace = s[s["size"] >= 30]["median"]

t = pd.read_csv(sys.argv[1], low_memory=False)
t = t[(t.Focal == 1) & (t.nClicks >= 3) & ~((t.Tag == "sw106a") & (t.TsTo >= 30625))].reset_index(drop=True)
gap = t[[f"ICI{i}" for i in range(1, 41)]].fillna(0).values
drop = set()
for _, day in t.groupby(t.Tag.str[:-1]):
    names = sorted(day.Tag.unique())
    for x in range(len(names)):
        for y in range(x + 1, len(names)):
            a, b = day.index[day.Tag == names[x]], day.index[day.Tag == names[y]]
            near = (np.abs(gap[a][:, None] - gap[b][None]).max(2) < .003) & (t.nClicks.values[a][:, None] == t.nClicks.values[b][None])
            i, j = np.nonzero(near)
            shift = t.TsTo.values[b[j]] - t.TsTo.values[a[i]]
            if len(shift):
                votes = (np.abs(shift[:, None] - shift[None]) < 3).sum(0)
                ok = np.abs(shift - shift[votes.argmax()]) < 3
                if ok.sum() >= 3:
                    drop |= set(a[i[ok]]) | set(b[j[ok]])
t = t[~t.index.isin(drop) & t.guy_coda_type.isin(pace.index)].sort_values(["Tag", "TsTo"], kind="stable")
listed = {line.split()[1].split("/")[-1]: line.split()[0] for line in open(pathlib.Path(__file__).parents[1] / "memory-or-dive/S06.sha256")}
stage = pd.Series(index=t.index, dtype=object)
for f in sorted(pathlib.Path(sys.argv[3]).glob("*.mat")):
    if hashlib.sha256(f.read_bytes()).hexdigest() != listed[f.name]:
        sys.exit("unexpected depth file")
    m = scipy.io.loadmat(f)
    p, tilt, fs = m["p"].ravel(), np.degrees(m["pitch"].ravel()), m["fs"].item()
    mine = t[t.Tag.str[2:].str.lstrip("0") == f.name.split("_")[1].split("prh")[0].lstrip("0")]
    for i, at in mine.TsTo.items():
        now, ago = int(at * fs), int(at * fs) - int(10 * fs)
        sink, nose = p[now] - p[ago], np.nanmedian(tilt[ago:now + 1])
        stage[i] = "down" if sink > 5 and nose < -45 else "up" if sink < -5 and nose > 45 else "shallow" if p[now] < 30 else "deep"
t = t[["Tag", "TsTo", "guy_coda_type"]].copy()
t["stage"], t["v"] = stage, t.guy_coda_type.map(pace)
t["bout"] = ((t.Tag != t.Tag.shift()) | (t.stage != t.stage.shift()) | (t.TsTo.diff() > 300)).cumsum()
t = t[t.groupby("bout").v.transform("size") >= 3]
t = t[t.groupby("Tag").bout.transform("nunique") >= 2]


def c(values, same, only=None):
    inside, between = [], []
    for tag, idx in where.items():
        if only and tag not in only:
            continue
        v, b, q = values[idx], bout[idx], phase[idx]
        far = np.abs(v[:, None] - v[None])
        names = list(dict.fromkeys(b))
        first = {k: q[b == k][0] for k in names}
        ins = {k: far[np.ix_(b == k, b == k)].sum() / ((b == k).sum() * ((b == k).sum() - 1)) for k in names}
        bet = [(k, l, far[np.ix_(b == k, b == l)].mean()) for i, k in enumerate(names) for l in names[i + 1:] if not same or first[k] == first[l]]
        if bet:
            inside.append(np.mean([ins[k] for k in names if not same or any(k in x[:2] for x in bet)]))
            between.append(np.mean([x[2] for x in bet]))
            seen.add(tag)
    return 1 - sum(inside) / sum(between)


values, bout, phase = t.v.values, t.bout.values, t.stage.values.astype(str)
where = {tag: np.flatnonzero(t.Tag.values == tag) for tag in t.Tag.unique()}
rng = random.Random(3)
print(f"{len(t)} calls, {t.bout.nunique()} bouts, {len(where)} tags")
for same in (False, True):
    seen = set()
    real, hit = c(values, same), 0
    blocks = [np.flatnonzero((t.Tag.values == tag) & ((phase == q) if same else True)) for tag in where for q in (sorted(set(phase[where[tag]])) if same else [0])]
    for _ in range(1000):
        new = values.copy()
        for idx in blocks:
            order = list(idx)
            rng.shuffle(order)
            new[idx] = values[order]
        hit += c(new, same) >= real - 1e-12
    print("one stage:" if same else "all:", f"{real:+.3f}, p {(hit + 1) / 1001:.3f}, {len(seen)} tags")
print(f"all bouts, on the {len(seen)} tags of the second line only: {c(values, False, set(seen)):+.3f}")
