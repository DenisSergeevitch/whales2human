"""After the score (post hoc, not deciding): same-day overlap of marks and the cases of each whale.

python3 -I after.py --data DIR --out after.txt"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from blind import tables
import surface as S

R = S.R

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    T, _ = tables(a.data)
    out = ["1. Same-day tags 199a, 199b, 199c: placed slow clicks (UTC) of one tag within 10 s of a placed slow click of another"]
    day = ["sw05_199a", "sw05_199b", "sw05_199c"]
    utc = {w: T[w]["slow"] + T[w]["utc"] for w in day}
    for i, w in enumerate(day):
        for v in day[i + 1:]:
            near = sum(np.min(abs(utc[v] - s)) <= 10 for s in utc[w]) if len(utc[v]) else 0
            out.append(f"  {w} ({len(utc[w])}) vs {v} ({len(utc[v])}): {near}")
    out.append("\n2. Each case: whale, surfacing, minutes since surfacing, minutes of the dive before, minutes left seen, expected")
    for w, t in T.items():
        M = S.moments(t); base = S.expected(M); on = R.marked(t, M)
        j = np.flatnonzero(on); j = j[np.unique(M[j, 0], return_index=True)[1]]
        for k in j:
            out.append(f"  {w} {int(M[k, 0])} {int(M[k, 2])} {np.exp(M[k, 3]):.0f} {int(M[k, 7])} {base[k]:.1f}")
    out.append("\n3. Share of cases with fewer minutes left than expected, by whale")
    for w, t in T.items():
        M = S.moments(t); base = S.expected(M); on = R.marked(t, M)
        j = np.flatnonzero(on); j = j[np.unique(M[j, 0], return_index=True)[1]]
        if len(j):
            out.append(f"  {w}: {(M[j, 7] < base[j]).sum()} of {len(j)} sooner, {(M[j, 7] > base[j]).sum()} later")
    out.append("\n4. Post hoc scores (chosen after seeing item 2), same rotation as the rule, 200,000 draws, seed 1")
    out.append(R.HEAD)
    sign, logs = {}, {}
    for w, t in T.items():
        M = S.moments(t); base = S.expected(M); on = R.marked(t, M)
        Ms = M.copy(); Ms[:, 7] = 1 - np.sign(base - M[:, 7]); bs = np.where(np.isnan(base), np.nan, 1.)
        sign[w] = Ms, bs, on                                  # each case counts +1 sooner, -1 later, 0 equal
        Ml = M.copy(); Ml[:, 7] = np.log(M[:, 7])
        logs[w] = Ml, S.expected(Ml), on                      # ln minutes left, expected = mean ln of the alike moments
    R.line("each case +1 sooner / -1 later (score = sooner minus later)", R.score(sign), out)
    R.line("ln minutes left (score in ln units)", R.score(logs), out)
    first = sum(int((lambda M, on: (M[on, 2] == 0).sum())(S.moments(t), R.marked(t, S.moments(t)))) for t in T.values())
    allm = sum(int(R.marked(t, S.moments(t)).sum()) for t in T.values())
    out.append(f"\n5. Marked surface minutes that are the first minute of their surfacing: {first} of {allm}")
    open(a.out, "w").write("\n".join(out) + "\n")
    print("\n".join(out))
