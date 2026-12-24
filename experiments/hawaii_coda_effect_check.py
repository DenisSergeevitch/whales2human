"""Usage: python3 -I experiments/hawaii_coda_effect_check.py TABLES [--held-out] [--moves N] [--test]

Second scorer for hawaii-coda-effect-plan.md, written from the plan's text. It shares no code with the first: its own
tracker, coda finder, windows and random moves. Prints counts, the change after and before a coda, and p. Needs numpy.
"""

import argparse
from pathlib import Path

import numpy as np

DEVELOPMENT = {"2017-07-16", "2017-07-18", "2017-07-19", "2017-07-31", "2017-08-01", "2017-09-18", "2017-10-28"}


def chains(t, z):
    """Tracks by direction: a constant-velocity Kalman filter, written with matrices."""
    noise, live, dead = 0.02**2, [], []
    for i in range(len(t)):
        kept, choice, lowest = [], None, 1.0
        for c in live:
            h = t[i] - c["t"]
            if h > 12:
                dead.append(c["who"])
                continue
            kept.append(c)
            F = np.array([[1, h], [0, 1]])
            Qh = 0.08**2 * np.array([[h**3 / 3, h**2 / 2], [h**2 / 2, h]])
            m, P = F @ c["m"], F @ c["P"] @ F.T + Qh
            ratio = abs(z[i] - m[0]) / min(4 * np.sqrt(P[0, 0] + noise), 0.25)
            if ratio < lowest:
                lowest, choice, new = ratio, c, (m, P)
        live = kept
        if choice is None:
            live.append({"t": t[i], "m": np.array([z[i], 0.0]), "P": noise * np.eye(2), "who": [i]})
        else:
            m, P = new
            K = P[:, 0] / (P[0, 0] + noise)
            choice.update(t=t[i], m=m + K * (z[i] - m[0]), P=P - np.outer(K, P[0]))
            choice["who"].append(i)
    return [np.array(w) for w in dead + [c["who"] for c in live] if len(w) >= 18]


def whale(t, z):
    keep = np.concatenate([[True], np.diff(t) > 0.03])
    t, z = t[keep], z[keep]
    gap = np.diff(t)
    middle = np.array([np.median(gap[max(k - 5, 0) : k + 6]) for k in range(len(gap))])
    good = (np.abs(gap / middle - 1) < 0.25) & (middle > 0.3) & (middle < 2)
    return {"t": t, "z": z, "start": t[:-1][good], "stop": t[1:][good], "gap": gap[good]}


def groups(t, z):
    """Runs from one direction: a click joins the run whose last four clicks have the nearest median, within 0.12 ms."""
    active, all_runs = [], []
    for i in range(len(t)):
        active = [r for r in active if t[i] - t[r[-1]] <= 0.45]
        near = [abs(np.median(z[r[-4:]]) - z[i]) for r in active]
        if near and min(near) <= 0.12:
            active[near.index(min(near))].append(i)
        else:
            active.append([i])
            all_runs.append(active[-1])
    return all_runs


def coda_list(t, z):
    sorts, big = {}, [r for r in groups(t, z) if len(r) >= 3]
    for n, r in enumerate(big):
        g, m = np.diff(t[r]), np.median(z[r])
        side = t[np.abs(z - m) <= 0.15]
        before, after = side[side < t[r[0]] - 1e-6], side[side > t[r[-1]] + 1e-6]
        alone = min(t[r[0]] - before.max(initial=-np.inf), after.min(initial=np.inf) - t[r[-1]])
        size, span = len(r), t[r[-1]] - t[r[0]]
        ratio = g[1:] / g[:-1]
        even = np.mean((ratio > 0.75) & (ratio < 4 / 3)) >= 0.7
        if np.median(g) < 0.06:
            sorts[n] = "burst"
        elif np.median(g) > 0.33:
            sorts[n] = "slow"
        elif (size > 12 or span > 2.5) and (size > 25 or span > 4 or not even):
            sorts[n] = "long"
        elif alone < 1.5 * g.max():
            sorts[n] = "crowded"
        else:
            sorts[n] = "coda" if size > 3 else "three"
    loose = np.ones(len(t), bool)
    for n, r in enumerate(big):
        if sorts[n] in ("burst", "coda", "three"):
            loose[r] = False
    out = []
    for n, r in enumerate(big):
        m = np.median(z[r])
        stray = (loose & (np.abs(z - m) <= 0.5) & (t >= t[r[0]] - 10) & (t <= t[r[-1]])).sum()
        if sorts[n] == "coda" and stray <= 8 and abs(m) <= np.abs(z).max() - 0.4:
            out.append((t[r[0]], t[r[-1]], m))
    return sorted(out)


def level(w, lo, hi):
    inside = w["gap"][(w["start"] >= lo) & (w["stop"] <= hi)]
    return np.log(np.median(inside)) if len(inside) >= 8 else None


def outcome(whales, bouts, move, before=False):
    """Mean change of each bout that has at least one second whale."""
    means, pairs = [], 0
    for t0, t1, m in bouts:
        t0, t1, values = t0 + move, t1 + move, []
        for w in whales:
            if w["t"][-1] < t0 - 15 or w["t"][0] > t0:
                continue
            way = w["z"][(w["t"] >= t0 - 15) & (w["t"] < t0)]
            if not len(way) or abs(np.median(way) - m) < 1:
                continue
            one = level(w, t0 - 31, t0 - 16) if before else level(w, t0 - 15, t0)
            two = level(w, t0 - 15, t0) if before else level(w, t1 + 1, t1 + 16)
            if one is not None and two is not None and abs(two - one) <= 0.3:
                values.append(two - one)
        if values:
            means.append(np.mean(values))
            pairs += len(values)
    return sum(means), len(means), pairs


def compare(files, moves, before):
    rng = np.random.default_rng(77)
    days = sorted({d for d, *_ in files})
    real, null = np.zeros((len(days), 3)), np.zeros((moves, len(days), 3))
    for d, whales, bouts in files:
        real[days.index(d)] += outcome(whales, bouts, 0, before)
        for k in range(moves):
            null[k, days.index(d)] += outcome(whales, bouts, rng.uniform(60, 600) * rng.choice([-1, 1]), before)
    usual = null[:, :, 0].sum(0) / np.maximum(null[:, :, 1].sum(0), 1)
    value = lambda x: (x[:, 0] - x[:, 1] * usual).sum() / max(x[:, 1].sum(), 1)
    chance = np.array([value(x) for x in null])
    p = (1 + (np.abs(chance) >= abs(value(real))).sum()) / (moves + 1)
    print(
        f"{'before' if before else 'after'} a coda: {int(real[:, 1].sum())} bouts, {int(real[:, 2].sum())} pairs, "
        f"{(real[:, 1] > 0).sum()} dates, change {value(real):+.4f}, p {p:.4f}, SD of moves {chance.std():.4f}"
    )


def test():
    t = np.concatenate([np.arange(0, 30, 0.5), 30 + 0.6 * np.arange(60)])
    w = whale(t, np.zeros(len(t)))
    total, n, pairs = outcome([w], [(29.0, 30.0, 5.0)], 0)
    assert (n, pairs) == (1, 1) and abs(total - np.log(1.2)) < 1e-9
    assert outcome([w], [(29.0, 30.0, 0.5)], 0)[1] == 0
    z = np.append(np.full(6, 5.0), 9.0)
    calls = coda_list(np.array([1, 1.2, 1.4, 1.6, 1.8, 2.0, 40]), z)
    assert len(calls) == 1 and calls[0][:2] == (1.0, 2.0)
    steady = np.arange(0, 60, 0.5)
    both = np.concatenate([steady, steady + 0.2])
    way = np.concatenate([np.zeros(120), np.full(120, 3.0)])
    o = np.argsort(both)
    assert sorted(len(c) for c in chains(both[o], way[o])) == [120, 120]
    print("self-tests passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tables", type=Path)
    ap.add_argument("--held-out", action="store_true")
    ap.add_argument("--moves", type=int, default=999)
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return test()
    files = []
    for path in sorted(a.tables.glob("20*.npy")):
        day = path.name[:10]
        if (day in DEVELOPMENT) == a.held_out:
            continue
        raw = np.load(path, allow_pickle=False)
        t, z = raw[:, 0] / 1e5, raw[:, 1] / 1e4
        calls = coda_list(t, z)
        bouts = [c for i, c in enumerate(calls) if i == 0 or c[0] - calls[i - 1][0] > 30]
        whales = [whale(t[i], z[i]) for i in chains(t, z)]
        print(f"{path.stem}: {len(calls)} codas, {len(bouts)} bouts, {len(whales)} tracks", flush=True)
        files.append((day, whales, bouts))
    compare(files, a.moves, False)
    compare(files, a.moves, True)


if __name__ == "__main__":
    main()
