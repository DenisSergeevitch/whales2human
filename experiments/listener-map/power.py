"""Plan mode: slid records only. Smallest visible effects, false alarms, made-up effects in every cell, and a control on each whale's own sounds."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

import data as d
import listener_map as m

N = 200


def world(a):
    """One slid sea, scored like the real one, with an effect added to the real moves in one cell.

    Moves of both whales stay as recorded: events are added at (e^size - 1) times the forecast after the cue, or removed; minutes are moved by size metres."""
    seed, move, cue, size = a
    rng = np.random.default_rng([2, seed])
    by = m.slide(rng)

    def extra(r, w, X):
        on = X[:, cue] > 0
        if move > 1:
            return r + w * size * on
        p = .5 - np.sqrt(np.maximum(.25 - w, 0))
        if size > 0:
            return r + on * (rng.random(len(r)) < np.expm1(size) * p)
        return r - on * (r + p > .5) * (rng.random(len(r)) > np.exp(size))
    return np.array([m.cells(q, by, extra=extra if q == move and size else None)[:2] for q in range(5)])


def scaled(r, mu, s):
    return (r[:, :, 0] / np.sqrt(r[:, :, 1] + 1e-9) - mu) / s


def main(ex, null):
    z = null[:, :, 0] / np.sqrt(null[:, :, 1] + 1e-9)
    mu, s = z.mean(0), z.std(0)
    crit = np.quantile(np.abs((z - mu) / s).reshape(len(z), -1).max(1), .95)
    fresh = scaled(np.array(list(ex.map(world, [(10**6 + n, 0, 0, 0) for n in range(999)], chunksize=20))), mu, s)
    print(f"largest |z| of 45 cells by chance, 95%: {crit:.2f}; on 999 fresh slid seas the map gives a false alarm in {np.mean(np.abs(fresh).reshape(999, -1).max(1) > crit):.1%}, a single cell in {np.mean(np.abs(fresh) > 1.96):.1%}")
    J = [(q, c, v) for q in range(5) for c in range(9) for v in ((np.log(3), -np.log(3), np.log(2)) if q < 2 else (10., 5., 2.))]
    R = np.array(list(ex.map(world, [(n, *j) for j in J for n in range(N)], chunksize=25))).reshape(len(J), N, 5, 2, 9)
    seen = np.zeros((5, 9))
    print("share of made-up effects found: by the cell alone / by the whole map")
    for i in range(0, len(J), 3):
        q, c, _ = J[i]
        a = [scaled(R[i + k], mu, s) for k in range(3)]
        alone = [np.mean(np.abs(x[:, q, c]) > 1.96) for x in a]
        whole = [np.mean(np.abs(x).reshape(N, -1).max(1) > crit) for x in a]
        seen[q, c] = alone[0]
        if c == 0:
            print(m.MOVES[q], "| threefold, a third, twofold" if q < 2 else "| 10 m, 5 m, 2 m")
        print(f"   {d.CUES[c]:27s} " + "   ".join(f"{x:4.0%} /{y:4.0%}" for x, y in zip(alone, whole)))
    Path(__file__).with_name("seen.json").write_text(json.dumps(seen.round(3).tolist()) + "\n")
    print("control: each whale's own sounds against its own next move, own sounds left out of the forecast")
    a = [x for x in sys.argv[1:] if x != "--plan"]
    m.load(*a, sound=False)
    with ProcessPoolExecutor(8, initializer=m.start, initargs=(*a, False)) as own:
        nul = np.array(list(own.map(alone_, range(999), chunksize=20)))
    real = np.array([m.cells(q, None, self_=True)[:2] for q in range(4)])
    b, se, zz, p, top, need = m.summary(real, nul)
    for q in range(4):
        print("   " + m.MOVES[q] + ": " + "; ".join(f"{d.CUES[c]} z {zz[q, c]:+.1f}" + (f" ({b[q, c]:+.0f} m)" if q > 1 else "") for c in np.argsort(-np.abs(zz[q]))[:3]))
    print(f"   largest |z| {np.abs(zz).max():.1f}, needed {need:.2f}, p {top:.4f}")


def alone_(seed):
    by = m.slide(np.random.default_rng([4, seed]))
    return np.array([m.cells(q, by, self_=True)[:2] for q in range(4)])
