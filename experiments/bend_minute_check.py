"""Independent time-key join and doubled-gradient check."""
import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
import rdata


def main(path):
    if sha256(path.read_bytes()).hexdigest() != (
            "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"):
        raise ValueError("S148M")
    m = rdata.read_rda(path)["mtab"]
    for pair in ("182", "186"):
        losses, marks = [], 0
        grids = []
        for tag in "ab":
            selected = m[(m.Tag_ID == "sw17_"+pair+tag) & (m.Session == "Baseline")]
            grids.append({round(r.Start_UTC*10): (r.depth_first, r.depth_mean, r.nBUZZ)
                          for r in selected.itertuples()})
        for a, b in [grids, grids[::-1]]:
            for t in b:
                u = t-(t-min(a)) % 600
                try:
                    x = np.array([a[u-600*i] for i in range(5)])
                    z = np.array([b[t-600*i] for i in range(-1, 5)])
                except KeyError:
                    continue
                if (not np.isfinite(x[:, 0]).all() or not np.isfinite(x[1:, 2]).all()
                        or not np.isfinite(z[:, 0]).all() or not np.isfinite(z[1:, 1]).all()
                        or not np.isfinite(z[2:, 2]).all() or min(x[0, 0], z[1, 0]) < 100):
                    continue
                direction = z[1, 0]-z[2, 0]
                if abs(direction) < 20:
                    continue
                s = 2 if direction > 0 else -2
                obs = z[1, 1]-(z[0, 0]+z[1, 0])/2
                base = (2*z[2, 1]-z[1, 0]-z[2, 0])/4
                marks += x[2, 2] > 0
                losses.append(abs(np.array([base, base+s*(x[2, 2] > 0), 0, base+s,
                                            base+s*(x[4, 2] > 0)])-obs))
        print(pair, len(losses), marks, np.round(np.mean(losses, axis=0), 6))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
