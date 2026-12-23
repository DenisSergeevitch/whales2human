"""Does the distance between two whales shrink after one of them feeds?

come_closer.py DIR --plan   support and power; the true alignment is never scored
come_closer.py DIR          the score

DIR holds latte.pdf (S344L) and swss.pdf (S174G). Rules: plan.md. Counts and rates only.
"""
import contextlib
import io
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from experiments import measured_companion as mc, trio_choice  # noqa: E402

DEEP, WAIT, AHEAD, BACK = 300, 1, 5, 4      # metres, then minutes
PAIRS = ((0, 1), (1, 2), (0, 2))
SEED = 1710


def load(root):
    """Depth and horizontal distance on the minute grid of the marks, and the marks, all in the order A, B, C."""
    with contextlib.redirect_stdout(io.StringIO()):
        arr = mc.plots(root / "latte.pdf")
        slant = mc.audit(arr)
        gulf = trio_choice.gulf(root / "swss.pdf")
        perm, offset = mc.align(arr, gulf)
    flat = np.array([np.sqrt(np.maximum(slant[i] ** 2 - (arr[a] - arr[b]) ** 2, 0)) for i, (a, b) in enumerate(PAIRS)])
    j = (mc.CLOCK - offset - mc.TIMES[0]) // 3
    marks = np.zeros((3, len(j)))
    for panel, whale in zip(mc.PANELS, perm):
        marks[whale] = [gulf[panel][t][1] for t in mc.CLOCK]
    return arr[:3], flat, j, marks


def at(x, j, minute=0):
    k = j + 20 * minute
    ok = (k >= 0) & (k < x.shape[-1])
    return np.where(ok, x[..., np.clip(k, 0, x.shape[-1] - 1)], np.nan)


def rows(z, flat, j, wait=WAIT, ahead=AHEAD, deep=DEEP):
    """One row for each minute, feeding whale and companion: closing speed after, and what was known before."""
    out, start = [], min(0, wait)               # what was known before ends no later than the window begins
    down = at(z, j) >= deep
    since = np.zeros(down.shape)
    for m in range(1, down.shape[1]):
        since[:, m] = np.where(down[:, m], since[:, m - 1] + 1, 0)
    for p, pair in enumerate(PAIRS):
        for s, l in (pair, pair[::-1]):
            h = [at(flat[p], j, m) for m in (start - BACK, start, wait, wait + ahead)]
            y = (h[2] - h[3]) / (60 * ahead)
            before = (h[0] - h[1]) / (60 * BACK)
            ok = np.isfinite(y + before + at(z[l], j)) & (at(z[s], j) >= deep)
            for m in np.flatnonzero(ok):
                out.append((p, s, l, m, y[m], before[m], h[1][m] / 1000, down[l, m], since[s, m]))
    return np.array(out, float)


def design(r, last=8):
    """Residual maker for pair, earlier closing speed, distance, and whether the companion is deep."""
    x = np.c_[[(r[:, 0] == p).astype(float) for p in range(3)]].T
    x = np.c_[x, r[:, 5:last]]
    return np.eye(len(r)) - x @ np.linalg.pinv(x)


def turned(marks, z, j, rng, n, deep=DEEP):
    """Marks turned round within the deep minutes of the whale that made them, by at least ten such minutes."""
    out = np.repeat(marks[None], n, 0)
    for w in range(3):
        d = np.flatnonzero(at(z[w], j) >= deep)
        for k in range(n):
            out[k, w, d] = np.roll(marks[w, d], rng.integers(10, len(d) - 9))
    return out


def cues(r, marks):
    return marks[..., r[:, 1].astype(int), r[:, 3].astype(int)]


def gain(y, x, m):
    """Extra closing speed after a mark, m/s."""
    xm = x @ m
    return xm @ y / (xm * x).sum(-1)


def score(r, marks, null, last=8):
    m = design(r, last)
    got = gain(r[:, 4], cues(r, marks), m)
    by = gain(r[:, 4], cues(r, null), m)
    n = len(by) + 1
    return got, by, (1 + (by >= got).sum()) / n, (1 + (abs(by) >= abs(got)).sum()) / n


def line(name, r, marks, null, last=8):
    g, by, one, two = score(r, marks, null, last)
    c = cues(r, marks)
    print(f"{name}: {len(r)} rows, {int(c.sum())} after a mark; extra closing {g:+.3f} m/s, turned marks {by.mean():+.3f} "
          f"(sd {by.std():.3f}); p closer {one:.4f}, p either way {two:.4f}")


def main():
    z, flat, j, marks = load(Path(sys.argv[1]))
    rng = np.random.default_rng(SEED)
    r = rows(z, flat, j)
    if sys.argv[2:] == ["--plan"]:
        print("rows", len(r), "pairs", [int((r[:, 0] == p).sum()) for p in range(3)], "minutes with a row", len(set(r[:, 3])))
        for w in range(3):
            d = at(z[w], j) >= DEEP
            print(f"whale {'ABC'[w]}: deep minutes {d.sum()}, marks {int(marks[w].sum())}, marks while deep {int(marks[w, d].sum())}")
        null = turned(marks, z, j, rng, 2000)
        m = design(r)
        x = cues(r, null)
        xm = x @ m
        den = (xm * x).sum(1)
        for effect in (0, .05, .1, .15, .2, .3):
            hit = []
            for k in range(1000):
                y = r[:, 4] + effect * x[k]
                b = xm @ y / den
                hit.append(np.mean(np.delete(b, k) >= b[k]) <= .05)
            print(f"planted {effect:.2f} m/s: found in {np.mean(hit):.0%}")
        return
    null = turned(marks, z, j, rng, 9999)
    line("planned", r, marks, null)
    print("no decision")
    for w in range(3):
        line(f"  only marks of {'ABC'[w]}", r[r[:, 1] == w], marks, null)
        line(f"  without whale {'ABC'[w]}", r[(r[:, 1] != w) & (r[:, 2] != w)], marks, null)
    mid = np.median(r[:, 3])
    line("  first half", r[r[:, 3] <= mid], marks, null)
    line("  second half", r[r[:, 3] > mid], marks, null)
    line("  companion deep", r[r[:, 7] == 1], marks, null)
    line("  companion not deep", r[r[:, 7] == 0], marks, null)
    line("  minutes since the feeding whale went deep held", r, marks, null, 9)
    for a in (3, 10):
        line(f"  next {a} min", rows(z, flat, j, ahead=a), marks, null)
    line("  placebo: the five minutes that end before the mark", rows(z, flat, j, wait=-AHEAD), marks, null)


if __name__ == "__main__":
    main()
