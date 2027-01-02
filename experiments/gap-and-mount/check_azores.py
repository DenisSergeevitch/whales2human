"""Scalar Azores check with explicit interpolation at half-samples."""
from collections import Counter
from pathlib import Path
from statistics import mean
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_before
import check_tags
import inputs


def audit(root):
    one = inputs.verified(root / "sw17_196a_data.mat",
                          "8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004")
    two = inputs.verified(root / "sw17_196a_dive.mat",
                          "64d3215e9371f0be5f4d45cfd1ec08420a4d6ce36d41f40a360b8918383f7ce6")
    w = loadmat(one, simplify_cells=True)["whale"]
    d = loadmat(two, simplify_cells=True)["diving"]
    counts, matched, uses = Counter(), [], 0
    assert len(w) == len(d) == 27
    for no, (marks, dive) in enumerate(zip(w, d), 1):
        p = dive["depth_data"]
        base = dive["dive_start"]
        dur = dive["dive_end"]-base
        assert dive["depth_fs"] == 25 and marks["dive_no"] == no
        assert len(p) == len(dive["pitch_data"]) and dive["name"] == "sw17_196a"
        if abs(round(dur*25)+1-len(p)) > 1:
            assert no == 27
            continue
        # The first native sample of dive 1 is missing, outside every trimmed block.
        assert np.flatnonzero(~np.isfinite(p)).tolist() == ([0] if no == 1 else [])
        depth = [p[i] if j == 0 else (p[i]+p[i+1])/2
                 for t in range((len(p)-1)*2//5+1) for i, j in [divmod(5*t, 2)]]
        times = sorted({round((float(x)-base)*10**9) for x in marks["CLclean"] if np.isfinite(x)})
        counts["marks"] += len(times)
        rows = []
        for j in range(5, len(times)-1):
            t = times[j]
            history = check_before.prior(times, j)
            if not history:
                continue
            h, jitter = history
            if t < 62*10**9 or 5*t+11*h >= (dur-30)*5*10**9:
                continue
            i = t//10**8-1
            g = times[j+1]-t
            if abs(g-h) <= h//5:
                label = "O"
            elif abs(g-2*h) <= h//5:
                label = "R"
            elif 5*g > 11*h:
                label = "L"
            else:
                counts["other"] += 1
                continue
            slope = (sum(depth[i-115:i-104])-sum(depth[i-165:i-154]))/55
            rows.append((label, t, i, h, jitter, slope))
            counts[label] += 1
        for kind, t, i, h, spread, rate in rows:
            if kind != "R":
                continue
            comp = [k for typ, u, k, b, jitter, slope in rows if typ == "O"
                    and 32*10**9 <= abs(t-u) <= 180*10**9 and abs(h-b) <= 50000000
                    and abs(jitter-spread) <= .05 and abs(depth[i]-depth[k]) <= 25
                    and abs(rate-slope) <= .2]
            if comp:
                uses += len(comp)
                vals = []
                for lag in (55, 255):
                    y = check_tags.bends(depth, i-lag)
                    q = [check_tags.bends(depth, k-lag) for k in comp]
                    vals.append(mean(1 if y > v else .5 if y == v else 0 for v in q))
                matched.append((no, *vals))
    print("counts", sorted(counts.items()))
    print("dives", sorted(Counter(n for n, _, _ in matched).items()))
    print("matched uses main early", len(matched), uses,
          *(f"{mean(v):.6f}" for v in list(zip(*matched))[1:]))


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
