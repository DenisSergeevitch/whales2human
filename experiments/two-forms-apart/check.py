"""A second count of plan.md without code from apart.py, by listing every pair of calls. Usage: python3 -I check.py codas.csv (NumPy, pandas)"""
import hashlib
import pathlib
import sys

import numpy as np
import pandas as pd

raw = pathlib.Path(sys.argv[1]).read_bytes()
print("SHA-256", hashlib.sha256(raw).hexdigest())
t = pd.read_csv(sys.argv[1], encoding="utf-8-sig", keep_default_na=False)
t = t[(t["loc"] == "HEL") & (t.nclicks == 4)].copy()
first = t.ICI1 + t.ICI2
t = t[(t[["ICI1", "ICI2", "ICI3"]].min(axis=1) > 0) & (t.ICI3 > t[["ICI1", "ICI2"]].max(axis=1)) & ((first < .1) | (first > .2))]
t["close"] = (t.ICI1 + t.ICI2 < .1).astype(int)
size = t.groupby(["grpvar", "file"]).close.transform("size")
total, shut = t.groupby("grpvar").close.transform("size"), t.groupby("grpvar").close.transform("sum")
t = t[(shut >= 3) & (total - shut >= 3) & (size >= 3)]
t = t[t.groupby("grpvar").file.transform("nunique") >= 2].sort_values(["grpvar", "file", "codanum"])
print(len(t), "calls,", t.grpvar.nunique(), "days,", t.groupby(["grpvar", "file"]).ngroups, "files,", t.socunit.nunique(), "families")


def pairs(g, form):
    i, j = np.triu_indices(len(g), 1)
    f = g.file.values
    same, unlike = f[i] == f[j], form[i] != form[j]
    return unlike[same].mean(), unlike[~same].mean()


groups = [g for _, g in t.groupby("grpvar")]


def k(forms):
    x = np.array([pairs(g, f) for g, f in zip(groups, forms)])
    return 1 - x[:, 0].mean() / x[:, 1].mean()


rng, forms = np.random.default_rng(7), [g.close.values for g in groups]
real = k(forms)
null = np.array([k([rng.permutation(f) for f in forms]) for _ in range(2000)])
print(f"K {real:+.3f}, p {(1 + (null >= real - 1e-12).sum()) / 2001:.4f}")
near = []
for _, f in t.groupby(["grpvar", "file"]).close:
    v = f.values
    if len(v) >= 5 and 0 < v.sum() < len(v):
        near.append((v[1:] == v[:-1]).mean() - np.mean([(s[1:] == s[:-1]).mean() for s in (rng.permutation(v) for _ in range(4000))]))
print(f"neighbours alike beyond a shuffle {np.mean(near):+.3f} in {len(near)} files")
