"""Checks chosen AFTER the score and after two reviews. None can change the frozen verdict.

1. Hours that carry both labels: take away label B, label A, or both, and count again.
2. How often would a fixed rule, "the 95% interval lies wholly below 1", find avoidance when some
   labels are wrong? For the planned ratio, the stricter one (after.py) and the cleaned one.

python3 -I labels.py DATA 300
"""
import sys, zlib
from pathlib import Path
import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).parent
part = {"__name__": "after", "__file__": str(HERE / "after.py")}
text = (HERE / "after.py").read_text()
assert text.rstrip().endswith("\nmain()")
exec(compile(text.rstrip()[:-len("main()")], "after.py", "exec"), part)     # after.py without its last line
ap, strict = part["ap"], part["clean"]
SITES = ap.SITES


def without(w, which):
    """The table after label A, label B or both are taken away from every hour that has both."""
    out = {}
    for s in SITES:
        rec, a, b = w[s]
        m = (a > 0) & (b > 0)
        out[s] = (rec, np.where(m, 0, a) if "A" in which else a, np.where(m, 0, b) if "B" in which else b)
    return out


def show(name, rows, rng):
    q = ap.ratio(rows, rng)
    print(f"{name:42s} visits {len(rows)}, heard {rows[:, 2].sum():.0f}, expected {rows[:, 3].sum():.1f}, "
          f"ratio {q[0]:.2f} ({q[1]:.2f} to {q[2]:.2f})")
    return q[0]


def main():
    real, n = ap.load(sys.argv[1]), int(sys.argv[2])
    rng = np.random.default_rng(4)
    obs = [show("as published", ap.table(real)[0], rng)]
    for which in ("B", "A", "AB"):
        obs.append(show(f"label {' and '.join(which)} taken from mixed hours", ap.table(without(real, which))[0], rng))
    obs.append(show("stricter ratio of after.py", strict(real), rng))
    base = ap.calibrate(real, 1.0, "real")
    days = {s: len(set(np.flatnonzero(real[s][2]) // 24)) for s in SITES}
    print(f"\n{n} made-up worlds each. Median ratio, share at or above the real one, share with the interval wholly below 1")
    print("for: as published | B taken from mixed hours | A taken | both taken | stricter ratio")
    grid = [("no error", 0, x) for x in (0, .5, .65)]
    grid += [(k, e, x) for k in ("also B", "B instead") for e in (.002, .01, .02) for x in (0, .5, .65)]
    grid += [("also A", e, x) for e in (.02, .05) for x in (0, .5)]
    for kind, err, apart in grid:
        rng = np.random.default_rng(zlib.crc32(f"labels {kind} {err} {apart}".encode()))
        got = []
        for _ in range(n):
            b2 = {}
            for s in SITES:
                la, lb, ca, cb = base[s]
                wrong = err * (real[s][1] > 0).sum() if "B" in kind else 0
                b2[s] = (la, lb, ca, cb * max(.05, 1 - wrong / days[s]))
            w = ap.world(real, b2, rng, "apart", apart, "real", 1.0)
            for s in SITES:
                _, a, b = w[s]
                x, y = (b, a) if kind == "also A" else (a, b)     # hours of x are written as y too
                h = np.flatnonzero(x > 0)
                h = h[rng.random(len(h)) < err]
                y[h] = np.maximum(y[h], x[h])
                if kind == "B instead":
                    x[h] = 0
            t = [ap.table(w)[0]] + [ap.table(without(w, q))[0] for q in ("B", "A", "AB")] + [strict(w)]
            got.append([ap.ratio(r, rng)[::2] for r in t])
        g = np.array(got)
        print(f"{kind:9s} {err:.1%}, A cancelled {apart:.0%} | " + " | ".join(
            f"{np.median(g[:, i, 0]):.2f} {np.mean(g[:, i, 0] >= obs[i]):.1%} {np.mean(g[:, i, 1] < 1):.0%}" for i in range(5)), flush=True)


main()
