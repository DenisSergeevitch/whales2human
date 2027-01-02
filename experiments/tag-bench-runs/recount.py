"""A second program for the thinned cue lists, read against zero, at all 29 encounters.

By the supervisor of the run, after output.txt was read. It does not import runs.py or
tools/tag_onset_bench.py. The records, the hunts, the two mappings and the scores are those of
the second program of T-5605, experiments/tag-onset-bench/recount.py, whose first part is run
here as it stands. New here: the thinning of a cue list to the first cue of each run, and a
t-test of the encounter means.

A study is one stranger drawn for each of the 29 listeners. The random streams are this file's
own, so the rates agree with output.txt within their sampling error and not to the digit.

    python3 -I experiments/tag-bench-runs/recount.py | diff experiments/tag-bench-runs/recount.txt -
"""
import contextlib
import io
import math
from pathlib import Path

import numpy as np
from scipy.stats import t as student

first = (Path(__file__).resolve().parents[1] / "tag-onset-bench" / "recount.py").read_text()
ns = {"__file__": str(Path(__file__).resolve().parents[1] / "tag-onset-bench" / "recount.py")}
with contextlib.redirect_stdout(io.StringIO()):
    exec(first[:first.index("rng = np.random.default_rng")], ns)
tags, enc, qual, W = ns["tags"], ns["enc"], ns["qual"], ns["W"]
wilson = ns["wilson"]


def thin(seconds, gap):
    """Sorted cue seconds; with a gap, only the first cue of each run."""
    s = sorted(seconds)
    if gap is None or not s:
        return s
    keep = [s[0]]
    for a, b in zip(s, s[1:]):
        if b - a > gap:
            keep.append(b)
    return keep


def on_grid(L, seconds):
    return [c for c in seconds if c - W >= L["g0"] and c + W <= L["g1"]]


def t_p(v):
    n = len(v)
    if n < 2:
        return 1.0
    sd = v.std(ddof=1)
    if sd == 0:
        return 1.0 if v.mean() == 0 else 0.0
    return float(2 * student.sf(abs(v.mean()) / (sd / math.sqrt(n)), n - 1))


rng = np.random.default_rng(20270103)
N = 2000
for world, mapper in (("W0", ns["w0"]), ("W1", ns["w1"])):
    for gap in (None, 240, 120):
        means, kept = {}, []
        for lis, grp in enc:
            for s in qual:
                if s in grp:
                    continue
                cues = thin(on_grid(tags[lis], mapper(tags[lis], tags[s])), gap)
                kept.append(len(cues))
                b = ns["scores"](tags[lis], cues)[0]
                means[lis, s] = b.mean() if len(b) else None
        zb = zt = 0
        study = []
        for _ in range(N):
            v = []
            for lis, grp in enc:
                pool = [s for s in qual if s not in grp]
                m = means[lis, pool[rng.integers(len(pool))]]
                if m is not None:
                    v.append(m)
            v = np.array(v)
            study.append(v.mean())
            draws = v[rng.integers(len(v), size=(1000, len(v)))].mean(axis=1)
            zb += min(1.0, 2 * min((draws <= 0).sum(), (draws >= 0).sum()) / 1000) <= 0.05
            zt += t_p(v) <= 0.05
        label = "as they are" if gap is None else f"thinned at {gap}"
        print(f"{world} size=29 buzz, cues {label}: {np.mean(kept) * 29:.1f} cues a study, mean score {np.mean(study):+.4f}"
              f"  Zb {zb}/{N} ({wilson(zb, N)[0]:.1f}-{wilson(zb, N)[1]:.1f})  Zt {zt}/{N} ({wilson(zt, N)[0]:.1f}-{wilson(zt, N)[1]:.1f})")
