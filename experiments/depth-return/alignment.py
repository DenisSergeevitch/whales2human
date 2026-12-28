"""Post hoc checks. See alignment.md."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from returns import choose, dated, load, report, score, solve


def matched(v, date, name):
    for label, group in (("day", date), ("recorder-day", np.char.add(name, date))):
        unit, tab = dated(v, group)
        both = (tab[:, 2] > 0) & (tab[:, 5] > 0)
        each = solve(tab[both])[0]
        print(label, "units in both orders", len(each), "positive", (each > 0).sum(),
              "mean of intercepts", f"{each.mean():+.8f}")
        keep = np.isin(group, unit[both])
        report("Common " + label, v[keep], group[keep])
    for key in sorted(set(name)):
        keep = name != key
        report("Drop " + key, v[keep], date[keep])


def timing(z, y, t, pairs, days):
    a, b, c, d = pairs.T
    assert len(np.unique(pairs)) == pairs.size
    original = score(z, y, t, pairs)
    D, G = solve(dated(original, days)[1].sum(axis=0))[:2]
    speed = np.zeros(len(z))
    for i, j in ((a, b), (c, d)):
        speed[i] = speed[j] = z[j]-z[i]
    for h in (-30, -15, 0, 15, 30):
        hypothetical = z + speed*h/60
        v = score(z, -.001*hypothetical, t, pairs)
        print("Min projected depth", float(hypothetical[pairs].min()))
        q = report("Depth-only h=" + str(h), v, days)
    h = D/(q[0]/30)
    print(f"Same D at h={h:+.6f} seconds, slope times h={-.001*h:+.9f} s/m")
    projected = z + speed*h/60
    print("Min at required offset", float(projected[pairs].min()))
    for g in (0., G):
        y0 = -.001 * projected + g*t
        q = report("Depth plus drift " + str(round(g, 8)), score(z, y0, t, pairs), days)
        assert abs(q[0]-D) < 1e-12
        if g == 0:
            induced = q[1]
    # Additional construction after seeing the primary.
    extra = G - induced
    exact = score(z, -.001*projected + extra*t, t, pairs)
    print("Additional common trend needed to match both", f"{extra:+.8f}")
    q = report("Two parameters for two order means", exact, days)
    assert np.allclose(q[:2], [D, G], atol=1e-12, rtol=0)
    lo = np.maximum(np.minimum(z[a], z[b]), np.minimum(z[c], z[d]))
    hi = np.minimum(np.maximum(z[a], z[b]), np.maximum(z[c], z[d]))
    margin = np.full(len(a), 60.)
    dy = np.zeros(len(y))
    for i, j in ((a, b), (c, d)):
        dy[i] = dy[j] = y[j]-y[i]
        for k in (i, j):
            margin = np.minimum(margin, 30*abs(lo+hi-2*z[k])/abs(z[j]-z[i]))
    for sec in (5, 10, 15):
        m = margin >= sec
        for shift in (-sec, 0, sec):
            v = score(z, y + dy*shift/60, t, pairs[m])
            report(f"Margin {sec} move pace {shift}", v, days[m])


def noisy(z, y, t, edges, owners, selected):
    for size in (10, 20):
        rng = np.random.default_rng(37782)
        result = []
        for _ in range(1000):
            zz = z + size*(2*rng.integers(0, 2, size=len(z))-1)
            bad = np.r_[0, np.cumsum(zz <= 0)]
            good = np.flatnonzero(bad[edges[:, 3]+1] == bad[edges[:, 0]])
            pick = good[choose(zz, edges[good], [owners[k] for k in good], t)]
            value = score(zz, y, t, edges[pick])
            _, tab = dated(value, [owners[k][1][:8] for k in pick])
            result.append((solve(tab.sum(axis=0))[0], len(pick),
                           len(np.intersect1d(selected, pick))/len(selected)))
        print("Stress", size, "m, undefined", (~np.isfinite(np.array(result)[:, 0])).sum())
        for key, vals in zip(("D", "count", "retained fraction"), np.array(result).T):
            print(key, *(f"{x:.7f}" for x in np.nanpercentile(vals, [2.5, 50, 97.5])))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    _, _, _, (t, z, y, _), edges, owners = load()
    selected = choose(z, edges, owners, t)
    days = np.array([owners[k][1][:8] for k in selected])
    names = np.array([owners[k][0] for k in selected])
    pairs = edges[selected]
    matched(score(z, y, t, pairs), days, names)
    timing(z, y, t, pairs, days)
    noisy(z, y, t, edges, owners, selected)
