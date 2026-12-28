"""POST HOC, added after the independent review (not in the plan; the frozen verdict is unchanged).

(d) S04 history spanning the tag: the repertoire x3 and recent mix x4 also count the wearer's codas on
    earlier worksheets of the same tag (worksheets ordered by their Coda number, assumed chronological).
    The scored rows stay the same, because t-1 and t-2 must still be in the same worksheet within 120 s.
(e) Development fit without 2015-03-02 (373 of 890 rows).
(f) Symmetric placebo: rival, cue and t-3 placebo all fitted on development rows that have a t-3.
Usage: python3 -I review_posthoc.py --retag RETAG.csv --may S04_DIR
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
dev = [c for c in allc if c["date"] in R.DEV]
may, _ = R.load_may(a.may); flm = R.dispute_flags(may, lambda c: c["tag"])
test = R.build_cases(may, flm, True, False, Counter())
pi = np.bincount([c["y"] for c in dev], minlength=R.K) + 0.5; pi = pi / pi.sum()


def score(dv, ts, extra="t2"):
    yd = np.array([c["y"] for c in dv]); yt = np.array([c["y"] for c in ts])
    wR = R.fit(R.design(dv, pi, True, None), yd); wC = R.fit(R.design(dv, pi, True, extra), yd)
    return R.logp2(R.design(ts, pi, True, extra), yt, wC) - R.logp2(R.design(ts, pi, True, None), yt, wR), wR, wC


# (d) concatenate worksheets of one tag: offset times so the 120 s gap rule never spans worksheets
span = []
for c in may:
    num = int(c["rec"].split("_")[-1])
    span.append(dict(c, rec=c["tag"], t=c["t"] + num * 1e6))
cnt = Counter(); test_d = R.build_cases(span, flm, True, False, cnt)
g, _, _ = score(dev, test_d)
lo, hi = R.boot(g, [f"{c['tag']}" for c in test_d])
print(f"(d) tag-spanning history: scored {len(test_d)} ({dict(cnt)}), S04 gain {g.mean():+.4f}; "
      + ", ".join(f"{t} {g[np.array([c['tag']==t for c in test_d])].mean():+.4f}" for t in ("sw140a", "sw140b", "sw143a")))

# (e) without 2015-03-02
dv = [c for c in dev if c["date"] != "2015-03-02"]
g, _, wC = score(dv, test)
lo, hi = R.boot(g, [c["rec"] for c in test])
print(f"(e) dev without 2015-03-02 ({len(dv)} rows): S04 gain {g.mean():+.4f}, worksheet bootstrap [{lo:+.4f}, {hi:+.4f}], theta {wC[-1]:+.3f}")

# (f) symmetric placebo
d3 = [c for c in dev if c["l3"] is not None]; t3 = [c for c in test if c["l3"] is not None]
gc, _, _ = score(d3, t3, "t2"); gp, _, _ = score(d3, t3, "t3")
print(f"(f) symmetric placebo, all fitted on {len(d3)} dev rows with t-3, scored on {len(t3)}: cue {gc.mean():+.4f}, t-3 placebo {gp.mean():+.4f}")
