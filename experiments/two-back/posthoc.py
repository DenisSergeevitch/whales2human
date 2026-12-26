"""POST HOC (after the frozen S04 result, not in the plan). Sensitivity of the two-back verdict to the rival.

(a) Rival without the recent-five mix x4 (three rival terms only: repeat-last with time,
    whole-record repertoire, class time slopes); cue = that rival + [c = type(t-2)].
(b) Same with x4 kept but the whole-record repertoire x3 dropped.
Everything else as run.py (same rows, dev fit, S04 score, file bootstrap).
Usage: python3 -I posthoc.py --retag RETAG.csv --may S04_DIR
"""
import argparse, os, sys
from collections import Counter
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run as R  # noqa: E402

ap = argparse.ArgumentParser(); ap.add_argument("--retag", required=True); ap.add_argument("--may", required=True)
a = ap.parse_args()
s19 = R.load_retag(a.retag); fl = R.dispute_flags(s19, lambda c: c["rec"])
allc = R.build_cases(s19, fl, True, True, Counter())
dev = [c for c in allc if c["date"] in R.DEV]; later = [c for c in allc if c["date"] in R.LATER]
may, _ = R.load_may(a.may); test = R.build_cases(may, R.dispute_flags(may, lambda c: c["tag"]), True, False, Counter())
pi = np.bincount([c["y"] for c in dev], minlength=R.K) + 0.5; pi = pi / pi.sum()
base = 2 * (R.K - 1)  # x1 at base, x2 base+1, x3 base+2, x4 base+3, extra base+4


def run(drop, label):
    def D(cases, extra):
        X = R.design(cases, pi, True, extra)
        return np.delete(X, drop, axis=2)
    yd = np.array([c["y"] for c in dev])
    wR = R.fit(D(dev, None), yd); wC = R.fit(D(dev, "t2"), yd)
    for name, rows, grp in (("S04", test, "rec"), ("S19A later", later, "date")):
        y = np.array([c["y"] for c in rows])
        g = R.logp2(D(rows, "t2"), y, wC) - R.logp2(D(rows, None), y, wR)
        lo, hi = R.boot(g, [c[grp] for c in rows])
        print(f"{label} | {name}: n {len(rows)}, gain {g.mean():+.4f}, bootstrap [{lo:+.4f}, {hi:+.4f}], theta {wC[-1]:+.3f}")
    y = np.array([c["y"] for c in test]); g = R.logp2(D(test, "t2"), y, wC) - R.logp2(D(test, None), y, wR)
    print("   per tag: " + ", ".join(f"{t} {g[np.array([c['tag']==t for c in test])].mean():+.4f}" for t in ("sw140a", "sw140b", "sw143a")))


run([base + 3], "(a) no recent-five mix")
run([base + 2], "(b) no whole-record repertoire")

# (c) Does the recent-five mix x4 itself add beyond the three-term rival (no x4, no cue)?
yd = np.array([c["y"] for c in dev])
D0 = lambda cases: np.delete(R.design(cases, pi, True, None), [base + 3], axis=2)
D1 = lambda cases: R.design(cases, pi, True, None)
w0 = R.fit(D0(dev), yd); w1 = R.fit(D1(dev), yd)
for name, rows, grp in (("S04", test, "rec"), ("S19A later", later, "date")):
    y = np.array([c["y"] for c in rows])
    g = R.logp2(D1(rows), y, w1) - R.logp2(D0(rows), y, w0)
    lo, hi = R.boot(g, [c[grp] for c in rows])
    print(f"(c) recent-five mix over the three-term rival | {name}: n {len(rows)}, gain {g.mean():+.4f}, bootstrap [{lo:+.4f}, {hi:+.4f}]")
