"""Six test males, 2005 and 2010: counts only, no outcome is printed. Reading of the thesis figure as T-2258 (thesis.py, test.py).

python3 -I blind.py --data DIR_WITH_p106.svg_AND_Rd --out blind.txt"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "slow-click-hunt-over"))
import numpy as np
import thesis                                 # T-2258 reader of Figure V.2
from tables import s148m

import importlib.util
spec = importlib.util.spec_from_file_location("deeprule", os.path.join(HERE, "rule.py"))
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)

GAP = {"sw05_199c": (2 * 3600 + 46, 2 * 3600 + 29 * 60 + 36)}       # seconds after tagging without sound (T-2258 rule 2)


def tables(data, fit=True):
    A, out, info = s148m(f"{data}/Manuscript_mtab_etab.Rd"), {}, {}
    for w, o in thesis.read(f"{data}/p106.svg").items():
        T = A[w]
        if w in GAP:
            T = dict(T, heard=T["heard"] & ~((T["t"] + 60 > GAP[w][0]) & (T["t"] < GAP[w][1])))
        out[w], info[w] = thesis.tag(o, T, fit)
    return out, info


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    T, info, out = *tables(a.data), []
    out.append("whale, circles placed/all, dives, moments, marked moments, dives with a mark, cases (no outcome shown)")
    tot = np.zeros(6, int)
    for w, t in T.items():
        M = R.moments(t)
        on = R.marked(t, M)
        base = R.expected(M)                       # used only to know whether a case has an alike moment; values not printed
        j = np.flatnonzero(on); j = j[np.unique(M[j, 0], return_index=True)[1]]
        row = (info[w]["used"], len(R.dives(t["t"], t["z"])), len(M), int(on.sum()), len(j), int((~np.isnan(base[j])).sum()))
        tot += row
        out.append(f"  {w}: {row[0]}/{info[w]['circles']}, {', '.join(map(str, row[1:]))}; clock shift {info[w]['shift']:.0f} s, curve-table {info[w]['difference']:.1f} m")
    out.append(f"  all: {', '.join(map(str, tot))}")
    open(a.out, "w").write("\n".join(out) + "\n")
    print("\n".join(out))
