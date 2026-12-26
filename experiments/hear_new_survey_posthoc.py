"""POST HOC diagnostics for experiments/hear_new_survey.py, written after its
primary verdict (BROKEN, coverage 0.7588) had been printed. Nothing here
changes that verdict.

D1  Reference coverage on unlabelled-equivalent DSWP rows: all S01 rows of
    2005-2012 including NOISE labels, and S01 rows of 2014-2016 (later DSWP
    years, all labels), same frozen library.
D2  Rhythm-only and tempo-only libraries (radius rule unchanged), to see
    whether the 2019-2020 shortfall is in rhythm or in tempo.
D3  For uncovered 2019-2020 codas with a template count: nearest type by
    d2/r2 and the tempo difference ln D - template mean ln D.
D4  Coverage by FVUnit.

Correction, 26 December 2026 (this text only, code and output unchanged): S01
writes 2014-2016 dates in two formats, so D1 counts 18 dates where there are
14. The interval by true dates is in hear_new_survey_posthoc3.py, part F.
"""
import argparse
import os
import sys
from collections import Counter, defaultdict

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hear_new_survey as m  # noqa: E402


class Sub(m.Library):
    """Same rule, features restricted to a column subset."""

    def __init__(self, labels, glist, cols):
        self.cols = cols
        m_feat = m.feat
        m.feat = lambda g: m_feat(g)[cols(len(g))]
        try:
            super().__init__(labels, glist)
        finally:
            self._f = m.feat
            m.feat = m_feat

    def assign(self, g):
        m_feat = m.feat
        m.feat = self._f
        try:
            return super().assign(g)
        finally:
            m.feat = m_feat


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dominica", required=True)
    ap.add_argument("--s28v", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    m.check(a.dominica, "dominica")
    m.check(a.s28v, "s28v")
    out = []
    say = out.append
    say("POST HOC diagnostics (written after the primary verdict)")

    d = pd.read_csv(a.dominica)
    d["Y"] = d["Date"].str[-4:].astype(int)
    tr = d[(d.Y >= 2005) & (d.Y <= 2012) & ~d.CodaType.str.contains("NOISE")].reset_index(drop=True)
    gtr = m.gaps(tr, "nClicks")
    lib = m.Library(list(tr.CodaType), gtr)

    say("")
    say("D1 reference coverage, frozen library")
    for title, sub in [("S01 2005-2012 all rows incl. NOISE", d[(d.Y <= 2012)]),
                       ("S01 2005-2012 NOISE rows only", d[(d.Y <= 2012) & d.CodaType.str.contains("NOISE")]),
                       ("S01 2014-2016 all rows", d[d.Y >= 2014]),
                       ("S01 2014-2016 without NOISE", d[(d.Y >= 2014) & ~d.CodaType.str.contains("NOISE")])]:
        sub = sub.reset_index(drop=True)
        g = m.gaps(sub, "nClicks")
        c = np.array([lib.assign(x) is not None for x in g], float)
        bydate = defaultdict(list)
        for dt, x in zip(sub.Date, c):
            bydate[dt].append(x)
        num = np.array([sum(v) for v in bydate.values()]); den = np.array([len(v) for v in bydate.values()], float)
        lo, hi = m.boot_share(num, den)
        say(f"  {title}: n={len(sub)} dates={len(bydate)} coverage {c.mean():.4f} [{lo:.4f}, {hi:.4f}]")

    f = pd.read_excel(a.s28v, "FULL")
    f["FVUnit"] = f["FVUnit"].astype(str)
    h = f[f.Year.isin([2019, 2020])].reset_index(drop=True)
    gh = m.gaps(h, "NumClicks")
    ok = [bool(np.all(g > 0)) for g in gh]
    cov = np.array([lib.assign(g) is not None if o else False for g, o in zip(gh, ok)], float)
    say(f"  S28V 2019-2020 (primary, repeated): coverage {cov.mean():.4f}")

    say("")
    say("D2 rhythm-only and tempo-only libraries (same radius rule)")
    rhy = Sub(list(tr.CodaType), gtr, lambda k: np.arange(k))
    tem = Sub(list(tr.CodaType), gtr, lambda k: np.array([k]))
    for title, L in [("rhythm only (g/D)", rhy), ("tempo only (ln D)", tem)]:
        c_tr = np.mean([L.assign(g) is not None for g in gtr])
        c_h = np.mean([L.assign(g) is not None if o else False for g, o in zip(gh, ok)])
        say(f"  {title}: training {c_tr:.4f}; 2019-2020 {c_h:.4f}")

    say("")
    say("D3 uncovered 2019-2020 codas with a template count: nearest type and tempo shift")
    rows = []
    for g, o, c in zip(gh, ok, cov):
        n = len(g) + 1
        if c or not o or n not in lib.by_n:
            continue
        fx = m.feat(g)
        best = min((float((((fx - lib.mean[t]) / lib.scale[n]) ** 2).sum()) / lib.r2[t], t)
                   for t in lib.by_n[n])
        t = best[1]
        rows.append((t, n, np.log(g.sum()) - lib.mean[t][-1],
                     rhy.assign(g) is not None))
    cnt = Counter(r[0] for r in rows)
    say(f"  uncovered with a template count: {len(rows)}; inside the rhythm-only region: "
        f"{sum(r[3] for r in rows)}")
    for t, k in cnt.most_common(8):
        sh = np.array([r[2] for r in rows if r[0] == t])
        say(f"  nearest {t}: {k} codas; median ln D - template ln D = {np.median(sh):+.3f} "
            f"(x{np.exp(np.median(sh)):.3f} duration); share longer {np.mean(sh > 0):.3f}")

    say("")
    say("D4 coverage by FVUnit (2019-2020)")
    t = pd.DataFrame({"u": h.FVUnit, "c": cov}).groupby("u")["c"].agg(["size", "mean"]).sort_values("mean")
    for u, r in t.iterrows():
        say(f"  unit {u}: n={int(r['size'])} coverage {r['mean']:.4f}")

    open(a.out, "w").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
