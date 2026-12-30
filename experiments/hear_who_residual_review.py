"""Post hoc, after independent review: recording-file pairs as the unit. Not gates.

Excerpt pairs (REC pairs) are segments of fewer recording files. Here the unit is
the recording-file pair (REC with its trailing _<seconds> removed, on both tags).
For the frozen rule and three variants: decided/agree, number of file pairs,
file-pair bootstrap (2000, seed 1) and an exact sign-flip null over file pairs.
Usage: python3 -I experiments/hear_who_residual_review.py RETAG_CSV OUT_TXT
"""
import itertools
import os
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hear_who_residual as H  # noqa: E402
import hear_who_residual_posthoc as P  # noqa: E402


def fpair(m):
    return (m["X"], m["Y"], m["e"][0].rsplit("_", 1)[0], m["e"][1].rsplit("_", 1)[0])


def evaluate(name, held, tau, key):
    dec = [m for m in held if m["cred"] in ("X", "Y") and H.call(m[key], tau) in ("X", "Y")]
    g = defaultdict(lambda: [0, 0])
    for m in dec:
        g[fpair(m)][0] += H.call(m[key], tau) == m["cred"]
        g[fpair(m)][1] += 1
    ks = sorted(g)
    a = np.array([g[k][0] for k in ks]); t = np.array([g[k][1] for k in ks])
    rng = np.random.default_rng(1)
    bs = [a[i].sum() / t[i].sum() for i in (rng.integers(0, len(ks), len(ks)) for _ in range(2000))]
    lo, hi = np.percentile(bs, [2.5, 97.5])
    obs = a.sum() / t.sum()
    # exact sign flip over file pairs: flipping a group turns agree k of n into n-k
    ge = tot = 0
    for s in itertools.product([0, 1], repeat=len(ks)):
        v = sum((t[i] - a[i]) if s[i] else a[i] for i in range(len(ks))) / t.sum()
        tot += 1
        ge += v >= obs - 1e-12
    maj = sum(1 for k in ks if 2 * g[k][0] > g[k][1])
    dates = defaultdict(int)
    for m in dec:
        dates[m["date"]] += 1
    H.say("%s: decided %d agree %d (%.3f), file pairs %d (majority agree %d), file-pair bootstrap %.3f-%.3f, exact flip p %d/%d = %.3f, dates %s"
          % (name, len(dec), int(a.sum()), obs, len(ks), maj, lo, hi, ge, tot, ge / tot, dict(dates)))
    for k in ks:
        H.say("   ", k, "agree %d of %d" % tuple(g[k]))


def main():
    rows = H.load(sys.argv[1])
    pairs = H.match(rows)
    for ms in pairs.values():
        H.loo_ols(ms)
        H.loo_interp(ms)
        P.theil_sen_loo(ms)
        for m in ms:
            m["X"], m["Y"] = m["X"], m["Y"]
    held_pairs = [k for k in pairs if k != H.DEV and len(set(m["e"] for m in pairs[k])) >= 3]
    held = [m for k in held_pairs for m in pairs[k]]
    H.say("POST HOC after independent review: unit = recording-file pair.")
    for k in [H.DEV] + held_pairs:
        H.say(k, "excerpt pairs", len(set(m["e"] for m in pairs[k])),
              "file pairs", len(set(fpair(m) for m in pairs[k])))
    evaluate("Frozen OLS tau 2.0", held, 2.0, "r")
    evaluate("OLS tau 1.5", held, 1.5, "r")
    evaluate("Interpolated tau 2.0", held, 2.0, "r1")
    evaluate("Theil-Sen tau 2.0", held, 2.0, "r2")
    nsingle = sum(1 for m in held if m["cred"] in ("X", "Y"))
    H.say("held-out single credits", nsingle, "matched", len(held))
    with open(sys.argv[2], "w") as f:
        f.write("\n".join(H.OUT) + "\n")


if __name__ == "__main__":
    main()
