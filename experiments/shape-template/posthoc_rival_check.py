"""POST HOC. Separately written recount of the deciding lines of posthoc_rival.txt.

Same-input rival F on H1, H2 and S03, and H1 split by units present in / absent from
development. Uses the readers, features and SciPy fit of the two earlier recounts (check.py,
addendum_check.py) and imports neither score.py nor addendum.py. Neighbours: one row at a
time, sorted on (distance, file order). Not recounted: other K, clicks 3-5 against 6-9, F+T,
the models inside S02, H3 and the repeats.

Usage: python3 -I experiments/shape-template/posthoc_rival_check.py <data-dir> --out <file>
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import addendum_check as B  # noqa: E402
import check as C  # noqa: E402


def with_units(path):
    """check.py's codas plus the unit: a row's unit is looked up by date and gaps."""
    unit = {}
    for r in C.read_rows(path):
        gaps = tuple(float(r[f"ICI{i}"]) for i in range(1, 10))
        unit.setdefault((r["Date"], gaps), r["Unit"])
    return [c + (unit[(c[2], tuple(c[0]) + (0.0,) * (10 - c[1]))],) for c in C.dominica(path)]


def five(X, k, moments):
    return np.array([(x[6:] - moments[j][0]) / moments[j][1] for x, j in zip(X, k)])


def share(P, kp, end, grp, Q, kq, own, K=50):
    out = np.empty(len(Q))
    for j in range(3, 10):
        m = np.flatnonzero(kp == j)
        for r in np.flatnonzero(kq == j):
            d = ((P[m] - Q[r]) ** 2).sum(1)
            if own is not None:
                d[grp[m] == own[r]] = np.inf
            out[r] = (end[m][np.lexsort((m, d))[:K]].sum() + 0.5) / (K + 1)
    return out


def score(dev, test, field, all_gap_share):
    """Bits per coda under R2, T and F. field: tuple position that keeps neighbours apart."""
    od, ot = B.opps(dev), B.opps(test)
    y, yt = (np.array([o[2] for o in q], float) for q in (od, ot))
    kd, kt = (np.array([o[1] for o in q]) for q in (od, ot))
    grp = np.array([dev[o[0]][field] for o in od])
    X, Z = C.feats(dev, od), C.feats(test, ot)
    mu, sd = X.mean(0), X.std(0)
    mom = {j: (X[kd == j, 6:].mean(0), X[kd == j, 6:].std(0)) for j in range(3, 10)}
    I, J = five(X, kd, mom), five(Z, kt, mom)
    pairs = {"R2": None,
             "T": (all_gap_share(dev, dev, od, 50, True), all_gap_share(dev, test, ot, 50, False)),
             "F": (share(I, kd, y, grp, I, kd, grp), share(I, kd, y, grp, J, kt, None))}
    res = {}
    for name, pq in pairs.items():
        a, b = (X - mu) / sd, (Z - mu) / sd
        if pq is not None:
            u, v = (np.log(p / (1 - p)) for p in pq)
            a = np.column_stack([a, (u - u.mean()) / u.std()])
            b = np.column_stack([b, (v - u.mean()) / u.std()])
        loss = C.bits(C.fit(a, y, 1.0), b, yt)
        res[name] = np.zeros(len(test))
        for (i, _, _), x in zip(ot, loss):
            res[name][i] += x
    return res


def line(label, test, res, a, b, keep=None):
    byd = {}
    for i, c in enumerate(test):
        if keep is None or keep[i]:
            byd.setdefault(c[2], []).append(res[a][i] - res[b][i])
    g = np.array([np.mean(byd[d]) for d in sorted(byd)])
    bs = g[np.random.default_rng(20261226).integers(0, len(g), size=(9999, len(g)))].mean(1)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return (f"{label}: codas {sum(map(len, byd.values()))} dates {len(g)} {a} - {b} "
            f"{g.mean():+.5f} 95% {lo:+.5f} to {hi:+.5f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    pac = os.path.join(a.data, "pacific_coda_data.csv")
    if not os.path.exists(pac):
        pac = os.path.join(a.data, "S02", "pacific_coda_data.csv")
    dom = with_units(os.path.join(a.data, "S01", "DominicaCodas.csv"))
    dev = [c for c in dom if c[3] <= 2009]
    h1 = [c for c in dom if 2010 <= c[3] <= 2012]
    s02 = B.s02(pac)
    s03 = B.s03(os.path.join(a.data, "S03", "codasp.galapagos.20260423.csv"))
    out = ["POST HOC recount (decides nothing)"]
    known = {c[4] for c in dev}
    for name, d, t, field, fn in (("H1", dev, h1, 2, C.knn_share), ("H2", dev, s02, 2, C.knn_share),
                                  ("S03", s02, s03, 3, B.share)):
        r = score(d, t, field, fn)
        for p, q in (("R2", "T"), ("R2", "F"), ("F", "T")):
            out.append(line(name, t, r, p, q))
        if name == "H1":
            for label, want in (("H1 units in development", True), ("H1 units absent from development", False)):
                keep = [(c[4] in known) == want for c in t]
                for p, q in (("R2", "T"), ("R2", "F"), ("F", "T")):
                    out.append(line(label, t, r, p, q, keep))
    with open(a.out, "w") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
