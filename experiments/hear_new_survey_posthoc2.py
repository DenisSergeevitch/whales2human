"""POST HOC, after an independent review of the branch (26 December 2026).
Nothing here changes the planned verdict of hear_new_survey.py.

R1  Same-table control: coverage of S28V rows of 2005-2012 with 3-10 clicks
    (DSWP codas in the S28V table, NOISE rows not removed), with a date
    bootstrap, against S01 2005-2012 all rows incl. NOISE (the same codas in
    the S01 table) and against S28V 2019-2020 rows with 3-10 clicks.
R2  Dominant units: coverage of 2019-2020 without unit 16, and the range of
    leave-one-unit-out coverage.

Correction, 26 December 2026 (this text only, code and output unchanged): the
two 2005-2012 rows of R1 are not the same codas (4,534 of 4,681 are in both),
and most of them are training codas. See hear_new_survey_posthoc3.py, part C.
"""
import argparse
import os
import sys
from collections import defaultdict

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hear_new_survey as m  # noqa: E402


def cov_boot(lib, glist, dates):
    c = np.array([bool(np.all(g > 0)) and lib.assign(g) is not None for g in glist], float)
    by = defaultdict(list)
    for d, x in zip(dates, c):
        by[d].append(x)
    num = np.array([sum(v) for v in by.values()])
    den = np.array([len(v) for v in by.values()], float)
    lo, hi = m.boot_share(num, den)
    return c, len(by), lo, hi


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dominica", required=True)
    ap.add_argument("--s28v", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    m.check(a.dominica, "dominica")
    m.check(a.s28v, "s28v")
    out = ["POST HOC after independent review (planned verdict unchanged)"]
    say = out.append

    d = pd.read_csv(a.dominica)
    d["Y"] = d["Date"].str[-4:].astype(int)
    tr = d[(d.Y >= 2005) & (d.Y <= 2012) & ~d.CodaType.str.contains("NOISE")].reset_index(drop=True)
    lib = m.Library(list(tr.CodaType), m.gaps(tr, "nClicks"))

    f = pd.read_excel(a.s28v, "FULL")
    f["FVUnit"] = f["FVUnit"].astype(str)
    f["date"] = f.Year.astype(str) + "-" + f.Month.astype(str) + "-" + f.Day.astype(str)

    say("")
    say("R1 same-table control")
    s01 = d[d.Y <= 2012].reset_index(drop=True)
    c, nd, lo, hi = cov_boot(lib, m.gaps(s01, "nClicks"), list(s01.Date))
    say(f"  S01 2005-2012 all rows incl. NOISE: n={len(s01)} dates={nd} coverage {c.mean():.4f} [{lo:.4f}, {hi:.4f}]")
    old = f[(f.Year >= 2005) & (f.Year <= 2012) & (f.NumClicks <= 10)].reset_index(drop=True)
    c_old, nd, lo, hi = cov_boot(lib, m.gaps(old, "NumClicks"), list(old.date))
    say(f"  S28V 2005-2012, 3-10 clicks: n={len(old)} dates={nd} coverage {c_old.mean():.4f} [{lo:.4f}, {hi:.4f}]")
    new = f[f.Year.isin([2019, 2020]) & (f.NumClicks <= 10)].reset_index(drop=True)
    c_new, nd, lo, hi = cov_boot(lib, m.gaps(new, "NumClicks"), list(new.date))
    say(f"  S28V 2019-2020, 3-10 clicks: n={len(new)} dates={nd} coverage {c_new.mean():.4f} [{lo:.4f}, {hi:.4f}]")
    say(f"  difference 2019-2020 minus 2005-2012 in the same table: {c_new.mean() - c_old.mean():+.4f}")

    say("")
    say("R2 dominant units (2019-2020, all click counts)")
    h = f[f.Year.isin([2019, 2020])].reset_index(drop=True)
    c_h = np.array([bool(np.all(g > 0)) and lib.assign(g) is not None for g in m.gaps(h, "NumClicks")], float)
    keep = (h.FVUnit != "16").values
    by = defaultdict(list)
    for dd, x in zip(h.date[keep], c_h[keep]):
        by[dd].append(x)
    num = np.array([sum(v) for v in by.values()]); den = np.array([len(v) for v in by.values()], float)
    lo, hi = m.boot_share(num, den)
    say(f"  without unit 16: n={int(keep.sum())} dates={len(by)} coverage {c_h[keep].mean():.4f} [{lo:.4f}, {hi:.4f}]")
    loo = {u: c_h[(h.FVUnit != u).values].mean() for u in sorted(h.FVUnit.unique())}
    umin = min(loo, key=loo.get); umax = max(loo, key=loo.get)
    say(f"  leave-one-unit-out coverage: {loo[umin]:.4f} (without {umin}) to {loo[umax]:.4f} (without {umax}); units {len(loo)}")

    open(a.out, "w").write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
