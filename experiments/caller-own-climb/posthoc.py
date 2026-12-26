"""Post hoc checks for caller-own-climb, written after the held result and after independent review.
They never change the plan verdict.

P1  Disputed credits excluded (experiments/README.md, "must instead exclude disputed credits"):
    an own coda is disputed if a coda with Focal != 1 starts within 1 s of it. Grid points with a
    disputed own coda in (t-5, t] are dropped on development and later dates alike; the cue and
    ownhist use the undisputed own codas only; the rotation null rotates the undisputed own codas.
P2  Rival and cue models without absolute pitch, with the rotation null (the result page had quoted
    only its gain).
Both: frozen cue C1, models fitted on development points only, 999 draws, seed 20261225.

    python3 -I experiments/caller-own-climb/posthoc.py --retag RETAG.csv --tags S06_DIR [--out FILE]
"""
import argparse
import importlib.util
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("score", Path(__file__).with_name("score.py"))
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)


def own_lists(codas):
    own = np.array([c[0] for c in codas if c[1] == 1])
    heard = np.array([c[0] for c in codas if c[1] != 1])
    disp = np.array([len(heard) > 0 and np.min(np.abs(heard - x)) <= 1.0 for x in own], bool)
    return own[~disp], own[disp]


def apply_p1(pts, codas):
    out = []
    lists = {t: own_lists(c) for t, c in codas.items()}
    for p in pts:
        ok, bad = lists[p["tag"]]
        x = p["t"]
        if S.count_in(np.sort(bad), x - S.CUE, x) > 0:
            continue
        q = dict(p)
        q["C1"] = int(S.count_in(np.sort(ok), x - S.CUE, x) > 0)
        q["ownhist"] = S.count_in(np.sort(ok), x - S.GAP, x - S.CUE)
        out.append(q)
    return out, {t: v[0] for t, v in lists.items()}


def run(label, dpts, hpts, hcov, ownmap, feats, draws):
    mb, mc = S.models(dpts, "C1", feats)
    coef = mc[2][-1] / mc[1][-1]
    sgn = 1 if coef > 0 else -1
    res = S.scores((mb, mc), hpts, "C1", feats)
    G, npos, nd, sc, K = S.summary(res)
    print(f"\n## {label}: dev points {len(dpts)} (cue {sum(p['C1'] for p in dpts)}), later points {len(hpts)} "
          f"(cue {sum(p['C1'] for p in hpts)}), frozen coefficient {coef:+.5f}")
    for d, v in res.items():
        print(f"  {d}: n={v['n']} cue+={v['cue']} gain={v['mb'] - v['mc']:+.6f} contrast={v['K']:+.4f}"
              f" {'scored' if d in sc else 'not scored'}")
    rng = np.random.default_rng(S.SEED)
    bytag = defaultdict(list)
    for p in hpts:
        bytag[p["tag"]].append(p)
    saved = [(p["C1"], p["ownhist"]) for p in hpts]
    nG, nK = [], []
    for _ in range(draws):
        for t, q in bytag.items():
            ot, _ = S.rotate(ownmap[t], np.ones(len(ownmap[t])), hcov[t], rng)
            for p in q:
                x = p["t"]
                p["C1"] = int(S.count_in(ot, x - S.CUE, x) > 0)
                p["ownhist"] = S.count_in(ot, x - S.GAP, x - S.CUE)
        r = S.scores((mb, mc), hpts, "C1", feats)
        nG.append(float(np.mean([r[d]["mb"] - r[d]["mc"] for d in sc])))
        nK.append(float(np.nanmean([r[d]["K"] for d in sc])))
    for p, s in zip(hpts, saved):
        p["C1"], p["ownhist"] = s
    nG, nK = np.array(nG), np.array(nK)
    p = (1 + int((nG >= G).sum())) / (1 + draws)
    pK = (1 + int((sgn * nK >= sgn * K).sum())) / (1 + draws)
    print(f"  gain {G:+.6f} on {npos}/{nd} scored dates; rotation null mean {nG.mean():+.6f}, p={p:.3f}; "
          f"contrast {K:+.4f}, one-sided p={pK:.3f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    ap.add_argument("--draws", type=int, default=999)
    ap.add_argument("--out")
    a = ap.parse_args()
    if a.out:
        sys.stdout = S.Tee(sys.stdout, open(a.out, "w", encoding="utf-8"))
    dpts, _, dcod = S.load_all(a, S.DEV)
    hpts, hcov, hcod = S.load_all(a, S.HELD)
    d1, _ = apply_p1(dpts, dcod)
    h1, own1 = apply_p1(hpts, hcod)
    run("P1 disputed credits excluded", d1, h1, hcov, own1, S.FEATS, a.draws)
    own_all = {t: np.array([c[0] for c in hcod[t] if c[1] == 1]) for t in hcod}
    run("P2 without absolute pitch", dpts, hpts, hcov, own_all, [f for f in S.FEATS if f != "pitch"], a.draws)


if __name__ == "__main__":
    main()
