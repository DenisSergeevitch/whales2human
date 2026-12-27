"""Post hoc after review (26 December 2026), not deciding. Earlier outputs are left unchanged.

1. A null that compares marked first surface minutes only with the same whale's other first surface minutes: marks rolled
   along each whale's list of first minutes (minute 0 of each kept surfacing), expected values unchanged.
2. Where the marked slow clicks of the cases lie: seconds after the start of the row and table depth at the placed second.
3. The planned minute score without the single 105-minute stay of sw05_199b. WRONG, corrected on 26 December 2026 by
   second_review.py, part 1: the row of the case is dropped here only after the expected values are computed, so the stay
   still raises the expected values of the whale's other cases, and its later rows stay in the rotation.

python3 -I after_review.py --data DIR --out after_review.txt"""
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
    out = ["1. Marks rolled only among first surface minutes (minute 0), 200,000 draws, seed 1", R.HEAD]
    mins, signs, secs, deps, drop = {}, {}, [], [], {}
    for w, t in T.items():
        M = S.moments(t); base = S.expected(M); on = R.marked(t, M)
        z0 = M[:, 2] == 0
        mins[w] = M[z0], base[z0], on[z0]
        Ms = M[z0].copy(); Ms[:, 7] = 1 - np.sign(base[z0] - M[z0, 7])
        signs[w] = Ms, np.where(np.isnan(base[z0]), np.nan, 1.), on[z0]
        j = np.flatnonzero(on); j = j[np.unique(M[j, 0], return_index=True)[1]]
        for k in j:
            r = int(M[k, 1]); s = t["slow"][(t["slow"] >= t["t"][r]) & (t["slow"] < t["t"][r] + 60)]
            secs += list(s - t["t"][r]); deps += list(np.interp(s, t["t"], t["z"]))
        keep = ~((M[:, 7] == 105) & (w == "sw05_199b"))
        drop[w] = M[keep], base[keep], on[keep]
    R.line("minutes, the planned score", R.score(mins), out)
    R.line("each case +1 sooner / -1 later", R.score(signs), out)
    secs, deps = np.array(secs), np.array(deps)
    out.append(f"\n2. Slow clicks placed in the 46 case minutes: {len(secs)}; seconds after the row start: median {np.median(secs):.0f}, "
               f"{(secs < 20).sum()} in the first 20 s; table depth at the placed second: median {np.median(deps):.1f} m, "
               f"{(deps > 10).sum()} deeper than 10 m, max {deps.max():.1f} m")
    out.append("\n3. Planned minute score without the 105-minute stay of sw05_199b (expected 7.3), same rotation" + "\n" + R.HEAD)
    R.line("without that one surfacing", R.score(drop), out)
    out.append("   ^ Wrong, corrected on 26 December 2026: the stay is still in the expected values here. See second_review.txt, part 1.")
    open(a.out, "w").write("\n".join(out) + "\n")
    print("\n".join(out))
