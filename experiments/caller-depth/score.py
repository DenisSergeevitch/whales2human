"""Can one coda tell whether its caller is deep or near the surface, for later dates and unheard whales?

Page: theories/current/caller-depth.md. Rule: experiments/caller-depth/plan.md. Needs numpy and scipy.
  python3 -I experiments/caller-depth/score.py --timing S19A.csv --vowels codamd.csv
Depths come from the derived table already in this repository (retag_context.csv). Nothing is written.
"""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

SHA = {
    "timing": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "vowels": "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899",
}
TRAIN = ("sw106", "sw114", "sw119", "sw061", "sw078", "sw085", "sw090")  # 2014 and 2015 to 31 March
DEPTH = Path(__file__).resolve().parents[1] / "galapagos-ocean/extensions/dominica/retag_context.csv"
COUNTS = (3, 4, 5, 6, 7, 8)


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load(timing, vowels):
    depth = {int(r["row"]): r for r in read(DEPTH)}
    vowel = {int(r["codanum"]): r["handv"] for r in read(vowels)}
    out = []
    for row, r in enumerate(read(timing), 2):
        d = depth[row]
        assert d["tag"] == r["Tag"]
        if not r["Focal"].startswith("1") or d["motion"] != "ok" or d["dual_credit"] != "0" or not d["depth_m"]:
            continue
        gaps = [float(r[f"ICI{k}"]) for k in range(1, 41)]
        gaps = [g for g in gaps if g > 0]
        n, m = int(r["nClicks"]), float(d["depth_m"])
        if n < 3 or len(gaps) < 2 or 20 <= m < 40:
            continue
        num = int(float(r["codaNUM2018"])) if r["codaNUM2018"] else None
        out.append(dict(tag=r["Tag"], whale=r["Name"], t=float(r["TsTo"]), n=n, gaps=gaps,
                        vowel=vowel.get(num, ""), deep=int(m >= 40), train=r["Tag"][:5] in TRAIN))
    return sorted(out, key=lambda x: (x["tag"], x["t"]))


def rhythm(x):
    total = sum(x["gaps"])
    share = np.array(x["gaps"]) / total * len(x["gaps"])
    shape = np.interp(np.linspace(0, 1, 6), np.linspace(0, 1, len(share)), share)
    return [float(x["n"] == k) for k in COUNTS] + [float(x["n"] >= 9), np.log(total), *shape]


def vowel(x):
    return [float(x["vowel"] == "a")]


def fit(X, y, w):
    """Ridge logistic, penalty 1 on every coefficient but the intercept."""
    def loss(b):
        z = X @ b
        return (np.sum(w * (np.logaddexp(0, z) - y * z)) + np.sum(b[1:] ** 2) / 2,
                X.T @ (w * (1 / (1 + np.exp(-z)) - y)) + np.r_[0, b[1:]])
    return minimize(loss, np.zeros(X.shape[1]), jac=True, method="L-BFGS-B").x


def auc(s, y):
    a, b = s[y == 1], s[y == 0]
    return ((a[:, None] > b).mean() + 0.5 * (a[:, None] == b).mean()) if len(a) and len(b) else np.nan


def balanced(s, y):
    return ((s[y == 1] > 0).mean() + (s[y == 0] <= 0).mean()) / 2


def run(label, rows, features, labelled):
    rows = [x for x in rows if not labelled or x["vowel"] in ("a", "i")]
    tr, te = [x for x in rows if x["train"]], [x for x in rows if not x["train"]]
    X = np.array([features(x) for x in tr], float)
    mu, sd = X.mean(0), X.std(0)
    sd[sd < 1e-9] = 1
    size = Counter((x["whale"], x["deep"]) for x in tr)  # each whale and state weighs the same
    w = np.array([50 / size[x["whale"], x["deep"]] for x in tr])
    b = fit(np.c_[np.ones(len(X)), (X - mu) / sd], np.array([x["deep"] for x in tr], float), w)
    s = np.c_[np.ones(len(te)), (np.array([features(x) for x in te], float) - mu) / sd] @ b
    y, tag = np.array([x["deep"] for x in te]), np.array([x["tag"] for x in te])
    whale = np.array([x["whale"] for x in te])
    print(f"\n{label}: train {len(tr)}, test {len(te)}")
    print(f"  deep right {(s[y == 1] > 0).sum()}/{(y == 1).sum()}, surface right {(s[y == 0] <= 0).sum()}/{(y == 0).sum()}, "
          f"balanced accuracy {balanced(s, y):.3f}")
    both = [t for t in sorted(set(tag)) if min((y[tag == t] == 1).sum(), (y[tag == t] == 0).sum()) >= 5]
    per = {t: auc(s[tag == t], y[tag == t]) for t in both}
    m = np.mean(list(per.values()))
    # every circular shift of the depth labels within each tag, combined exactly
    shifts = [[auc(s[tag == t], np.roll(y[tag == t], k)) for k in range((tag == t).sum())] for t in both]
    null = np.array([sum(z) / len(z) for z in product(*shifts)])
    print("  within-tag AUC " + ", ".join(f"{t} {v:.2f}" for t, v in per.items()) +
          f"; mean {m:.3f}, exact rotation p {np.mean(null >= m - 1e-12):.5f}")
    new = ~np.isin(whale, [x["whale"] for x in tr])
    print(f"  whales absent from training {sorted(set(whale[new].tolist()))}: {new.sum()} codas, balanced accuracy {balanced(s[new], y[new]):.3f}")
    print("  by tag, right/total: " + ", ".join(
        f"{t} deep {(s[(tag == t) & (y == 1)] > 0).sum()}/{((tag == t) & (y == 1)).sum()} "
        f"surface {(s[(tag == t) & (y == 0)] <= 0).sum()}/{((tag == t) & (y == 0)).sum()}" for t in sorted(set(tag))))
    last, hit, n, same, pairs = {}, 0, 0, 0, 0
    for x, v in zip(te, s):
        if x["tag"] in last:
            pairs += 1
            same += last[x["tag"]] == x["deep"]
            if last[x["tag"]] != x["deep"]:
                n += 1
                hit += (v > 0) == x["deep"]
        last[x["tag"]] = x["deep"]
    print(f"  first coda after a change of state {hit}/{n}; the previous coda's true state would be right {same}/{pairs}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--timing", type=Path, required=True)
    p.add_argument("--vowels", type=Path, required=True)
    a = p.parse_args()
    for key, path in (("timing", a.timing), ("vowels", a.vowels)):
        got = hashlib.sha256(path.read_bytes()).hexdigest()
        print(key, got)
        if got != SHA[key]:
            raise SystemExit(f"{key}: file differs from the release in SOURCES.md")
    rows = load(a.timing, a.vowels)
    run("PRIMARY rhythm and vowel", rows, lambda x: rhythm(x) + vowel(x), True)
    run("Vowel only", rows, vowel, True)
    run("Rhythm only, same codas", rows, rhythm, True)
    run("Rhythm only, all codas", rows, rhythm, False)


if __name__ == "__main__":
    main()
