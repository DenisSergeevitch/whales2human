"""Independent S160W exact-grid join and nearest-neighbour calculation."""
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import rdata

PAIRS = ("241a 241b", "244a 245a", "255b 255c", "259a 259b")


def main(path):
    if sha256(path.read_bytes()).hexdigest() != (
            "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"):
        raise ValueError("S160W")
    data = rdata.read_rda(path)
    table = data["mtab"]
    table["usable"] = data["fitBool_baseline"]
    series = {}
    for tag in " ".join(PAIRS).split():
        sub = table[table.ind == "sw19_"+tag]
        series[tag] = {round(row.datetime*10): (row.depth_first, row.fluken, row.BUZZ_pres)
                       for row in sub.itertuples() if row.usable}
    samples = []
    for name in PAIRS:
        ids = name.split()
        for b in ids:
            B, A = series[b], series[ids[1-ids.index(b)]]
            grid = min(A)
            for t in sorted(B):
                u = t-(t-grid) % 600
                try:
                    bh = [B[t-i*600] for i in (4, 3, 2, 1)]
                    ah = [A[u-i*600] for i in (4, 3, 2, 1)]
                    depth = [A[u][0], B[t][0]]
                    f = [B[t+600*i][1] for i in range(4)]
                except KeyError:
                    continue
                if (min(depth) < 100 or sum(f) == 0 or not np.isfinite(bh+ah).all()
                        or not np.isfinite(f+depth).all()):
                    continue
                x = [v/500 for v in depth] + [(v-h[0][0])/200 for v, h in zip(depth, [ah, bh])]
                x += [r[1]/5 for r in bh]+[r[2] for r in bh]+[sum(r[1] for r in ah)/20]
                samples.append((name, x, sum(f[:2])/sum(f), ah[2][2], ah[0][2]))
    scores = []
    for group in PAIRS:
        train = [(r[1], r[2]) for r in samples if r[0] != group]
        X, Y = map(np.array, zip(*train))
        losses = []
        for name, x, y, cue, old in samples:
            if name == group:
                d = sum(abs(col-val) for col, val in zip(X.T, x))
                chosen = np.lexsort((np.arange(len(d)), d))[:25]
                base = sum(Y[chosen])/25
                losses.append(abs(np.minimum(1, base+.04*np.array([0, cue, 1, old]))-y))
        scores.append(np.mean(losses, axis=0))
        print(group, len(losses), np.round(scores[-1], 7))
    print("pairs", np.round(np.mean(scores, axis=0), 7))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
