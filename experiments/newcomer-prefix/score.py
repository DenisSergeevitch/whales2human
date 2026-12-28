"""Paired scoring of the private ledger built from the four verified detection tables."""
from collections import defaultdict
import csv
from pathlib import Path
import sys

import numpy as np

COEF = .6255097052952243
SEPT = {"20180909", "20180910", "20180911"}


def load(path):
    data = defaultdict(lambda: defaultdict(dict))
    with path.open(newline="") as f:
        for row in csv.DictReader(f):
            key = row["deployment"], row["stamp"], int(row["newcomer"]), row["run"]
            a = row["arm"]
            slot = int(row["whale"]), int(row["k"])
            assert slot not in data[key][a]
            data[key][a][slot] = row
    eligible = [k for k in data if "F" in data[k]]
    if (len(eligible) < 40 or len({k[3] for k in eligible}) < 8 or
            sum(k[1][:8] not in SEPT for k in eligible) < 15):
        raise ValueError("insufficient coverage")
    return data


def measure(r):
    p, q, ep, eq, b, dist = [float(r[x]) for x in ("along", "across", "error_along",
                                                      "error_across", "bearing", "range")]
    theta = np.deg2rad(b)
    c, s = np.cos(theta), np.sin(theta)
    u = np.array([[c, s], [-s, c]])
    w = np.array([ep**2 + (.05 + dist/10000)**2, eq**2 + .05**2])
    if abs(p) > 4:
        p, w[0] = 0., 81.
    precision = u.T @ np.diag(1 / (.4 + w)) @ u
    vel = u.T @ [p, q]
    return precision, vel


def velocity(rows):
    a, h = 4*np.eye(2), np.zeros(2)
    for r in rows.values():
        mat, v = measure(r)
        a += mat
        h += mat @ v
    return np.linalg.solve(a, h)


def per_case(rows, arm):
    (target,) = rows["B"].values()
    a, y = measure(target)
    m, old = velocity(rows[arm]), velocity(rows["H"])
    delta = m - old
    error = y - COEF*m
    return [m @ a @ y, m @ a @ m, y @ a @ y, error @ a @ error,
            delta @ a @ delta, np.trace(a)], a, y, m


def stats(x):
    n, d, z, loss, rms, wt = np.moveaxis(x, -1, 0)
    if np.any(d <= 0) or np.any(z <= 0) or np.any(wt <= 0):
        raise ValueError("undefined ratio")
    return n/d, 100*(1-loss/z), np.sqrt(rms/wt)


def rotation(a, y, m, order, slope):
    rng = np.random.default_rng(0)
    hits = 0
    for _ in range(50):
        ang = rng.uniform(0, 2*np.pi, (200, order.max()+1))[:, order]
        c, s = np.cos(ang), np.sin(ang)
        z = np.stack([c*m[:, 0]-s*m[:, 1], s*m[:, 0]+c*m[:, 1]], axis=-1)
        numer = np.einsum("dki,kij,kj->d", z, a, y)
        den = np.einsum("dki,kij,dkj->d", z, a, z)
        if not np.all(den > 0):
            raise ValueError("undefined rotation")
        hits += np.sum(numer / den >= slope)
    return (1+hits)/10001


def interval(draw):
    return "[%.6f,%.6f]" % tuple(np.percentile(draw, (2.5, 97.5)))


def fits(arms, keys, data):
    days = np.array([key[1][:8] for key in keys])
    runs, order = np.unique([key[3] for key in keys], return_inverse=True)
    n = len(runs)
    take = np.random.default_rng(3175).integers(n, size=(10000, n))
    print("\n" + arms, "B/recordings/dates/runs", len(keys), len({k[:2] for k in keys}), len(set(days)), n)
    agg, verdict = {}, {}
    for arm in arms:
        x, a, y, m = map(np.array, zip(*(per_case(data[k], arm) for k in keys)))
        agg[arm] = x
        groups = np.array([x[order == i].sum(0) for i in range(n)])
        summ = groups.sum(0)
        slope, saved, rms = stats(summ)
        p = rotation(a, y, m, order, slope)
        boot, sav, size = stats(groups[take].sum(1))
        if arm == "H":
            ref, ref_draw = saved, sav
        print(arm, "slope %.8f" % slope, interval(boot), "p %.5f" % p,
              "saved %.8f" % saved, interval(sav), "loss %.6f zero %.6f" % (summ[3], summ[2]))
        left = stats(summ - groups)
        print("  omitted slope %.6f to %.6f, saved %.6f to %.6f" %
              (left[0].min(), left[0].max(), left[1].min(), left[1].max()))
        verdict[arm] = (saved, p, left[1].min())
        if arm == "H":
            continue
        print("  change %.8f pp" % (saved-ref), interval(sav-ref_draw),
              "weighted component RMS %.8f" % rms, interval(size))
        change = agg["H"][:, 3] - x[:, 3]
        by_slot = []
        for k in keys:
            h, g = data[k]["H"], data[k][arm]
            assert h.keys() == g.keys()
            for slot in h:
                diff = tuple(float(h[slot][name]) != float(g[slot][name]) for name in ("along", "across"))
                by_slot.append((slot[1], *diff))
        for j, name in enumerate(("near", "early")):
            flags = np.array([x[1:] for x in by_slot if x[0] == j], dtype=bool).reshape(-1, 2)
            print(" ", name, "changed either/along/across of", np.any(flags, 1).sum(),
                  *flags.sum(0), len(flags))
        print("  cases improved/worse/unchanged", (change>0).sum(), (change<0).sum(), (change==0).sum())
        for i in (np.argmax(change), np.argmin(change)):
            print("  extreme", *keys[i][:3], "H %.8f cut %.8f" % (agg["H"][i, 3], x[i, 3]))
    if arms == "HF":
        h, (f, p, lowest) = verdict["H"][0], verdict["F"]
        print("Primary rule", "unresolved" if h <= 0 else "passed" if f >= .5*h and p < .025 and lowest > 0 else "failed")
    if arms in ("HF", "HM", "HR"):
        print("group cases  H slope  saved%   cut slope  saved%  change pp  RMS")
        for names, sign in ((days, "date"), (runs[order], "omit")):
            for name in sorted(set(names)):
                mask = names == name if sign == "date" else names != name
                sh, gh, _ = stats(agg["H"][mask].sum(0))
                s, g, r = stats(agg[arms[1]][mask].sum(0))
                print(sign, name, mask.sum(), "%.6f %.6f %.6f %.6f %.6f %.6f" % (sh, gh, s, g, g-gh, r))


if __name__ == "__main__":
    data = load(Path(sys.argv[1]))
    for arms in ("H", "HF", "HM", "HR", "HFMR"):
        keys = sorted(k for k in data if set(arms) <= data[k].keys())
        if keys:
            fits(arms, keys, data)

    # After the planned comparison, account for the contribution of
    # the missing forecasts in units of the original total zero loss.
    base = np.sum([per_case(v, "H")[0] for v in data.values()], axis=0)
    print("\nPost hoc. All H cases, zero velocity at abstentions")
    for arm in "FMR":
        supported = [v for v in data.values() if arm in v]
        if not supported:
            continue
        old, new = (np.sum([per_case(v, k)[0] for v in supported], axis=0) for k in ("H", arm))
        factor = 100/base[2]
        within = (old[3] - new[3])*factor
        dropped = ((old[2]-old[3]) - (base[2]-base[3]))*factor
        print(arm, "saved %.6f change within %.6f lost coverage %.6f pp" %
              ((new[2]-new[3])*factor, within, dropped))
