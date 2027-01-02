"""Post hoc checks after review (26 December 2026). Not in the plan.

Usage: python3 -I experiments/tempo-momentum/review_fix.py D --out FILE
P1  S04 dispute screen widened: a wearer coda is dropped-as-disputed when ANY other
    S04 clip of the same date (same tag or other tag) has a wearer coda with the same
    click count and every interval within TOL; TOL = 2, 5, 10, 20 ms. Primary models
    (fitted on dev as in score.py) rescored; clip bootstrap.
P2  Development fit without 2015-03-02 (39% of dev targets), scored on S04.
P3  Detectability: plant momentum e_true in the outcome of dev and S04 alike
    (y' = y + e_true * D), refit, score S04 gain and clip bootstrap.
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as S  # noqa: E402

OUT = []


def say(*a):
    OUT.append(" ".join(str(x) for x in a))


def screen_any_clip(rows, tol):
    for a in rows:
        a["disp"] = False
        for b in rows:
            if b is a or b["date"] != a["date"] or b["rec"] == a["rec"] or b["n"] != a["n"] or a["n"] < 2:
                continue
            if max(abs(x - y) for x, y in zip(a["icis"], b["icis"])) < tol:
                a["disp"] = True
                break


def gain_ci(dev, t, rng, plant=0.0):
    if plant:
        dev = [dict(x, y=x["y"] + plant * x["D"]) for x in dev]
        t = [dict(x, y=x["y"] + plant * x["D"]) for x in t]
    MO = S.RIV + ["D"]
    bR, sR = S.fit(dev, S.RIV)
    bM, sM = S.fit(dev, MO)
    g = S.ll(t, MO, bM, sM) - S.ll(t, S.RIV, bR, sR)
    ci = S.boot(g, [x["rec"] for x in t], rng)
    return bM[-1], g.mean(), ci


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    pins = S.pinned(repo)
    p19 = os.path.join(a.data, "S19A", "dswp-2014-2016-retagged-maor-2025.csv")
    if S.sha(p19) != S.S19A_SHA:
        sys.exit("S19A checksum mismatch")
    s19 = S.load_s19a(p19)
    S.mark_disputed(s19)
    dev_rows = [r for r in s19 if r["date"] in S.DEV]
    dev0, _ = S.targets(dev_rows)
    cm = {}
    for x in dev0:
        cm.setdefault(x["n"], []).append(x["y"])
    cm = {k: float(np.mean(v)) for k, v in cm.items()}
    am = float(np.mean([x["y"] for x in dev0]))
    dev, _ = S.targets(dev_rows, cm, am)
    say("# Post hoc checks after review (not in the plan)")
    rng = np.random.default_rng(S.SEED)
    for tol in [0.002, 0.005, 0.010, 0.020]:
        s04, _ = S.load_s04(os.path.join(a.data, "S04"), pins)
        screen_any_clip(s04, tol)
        t, st = S.targets(s04, cm, am)
        e, g, ci = gain_ci(dev, t, rng)
        say(f"P1 tol {tol * 1000:.0f} ms: S04 wearer codas disputed {sum(r['disp'] for r in s04)}, "
            f"targets {len(t)} (dropped {st['disputed']}), clips {len({x['rec'] for x in t})}, "
            f"gain {g:+.5f} nats [{ci[0]:+.5f}, {ci[1]:+.5f}]")
    s04, _ = S.load_s04(os.path.join(a.data, "S04"), pins)
    S.mark_disputed(s04)
    s4, _ = S.targets(s04, cm, am)
    d2 = [x for x in dev if x["date"] != "2015-03-02"]
    e, g, ci = gain_ci(d2, s4, rng)
    say(f"P2 dev without 2015-03-02 (n={len(d2)}): e={e:+.4f}, S04 gain {g:+.5f} [{ci[0]:+.5f}, {ci[1]:+.5f}]")
    for pl in [0.05, 0.10, 0.20, 0.30]:
        e, g, ci = gain_ci(dev, s4, rng, plant=pl)
        say(f"P3 planted e_true={pl:.2f}: fitted e={e:+.4f}, S04 gain {g:+.5f} [{ci[0]:+.5f}, {ci[1]:+.5f}], "
            f"detected (CI>0) {ci[0] > 0}")
    # P4 descriptive: momentum coefficient fitted inside each set (no held-out score)
    lat_rows = [r for r in s19 if r["date"] in S.LATER]
    lat, _ = S.targets(lat_rows, cm, am)
    for name, t in [("dev S19A", dev), ("later S19A", lat), ("S04", s4)]:
        b, _ = S.fit(t, S.RIV + ["D"])
        X = S.design(t, S.RIV)
        bR, _ = S.fit(t, S.RIV)
        res = np.array([x["y"] for x in t]) - X @ bR
        D = np.array([x["D"] for x in t])
        say(f"P4 in-set fit {name}: e={b[-1]:+.4f}; SD of D {D.std():.4f}; "
            f"corr(D, rival residual) {np.corrcoef(D, res)[0, 1]:+.3f}")
    with open(a.out, "w") as f:
        f.write("\n".join(OUT) + "\n")
    print("\n".join(OUT))


if __name__ == "__main__":
    main()
