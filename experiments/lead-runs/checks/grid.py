"""Compare phase integration with a separate uniform grid on each time axis."""

import sys
from collections import Counter
from itertools import pairwise
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from before import outcomes
from clocks import shifted
from direction import score as entry
from phase import integrate, score
from runs import S, prepare, read, selected, windows


def check(v, mover, mode, n):
    period = v[-1].t - v[0].t + round(median(b.t - a.t for a, b in pairwise(v)))
    t0, duration = (0, period) if mode == "circle" else (-2 * S, 4 * S)
    estimates = [Counter(), Counter()]
    for j in range(n):
        dx = t0 + duration * (2 * j + 1) // (2 * n)

        def move(t, dx=dx):
            if mode == "circle":
                return (t - v[0].t + dx) % period + v[0].t
            return t + dx

        stream = sorted((2 * (move(c.t) if c.who == mover else c.t), c.who) for c in v)
        a = score(stream)
        b = entry(stream)
        estimates[0][a] += 1
        estimates[1][b] += 1
        if j % 127 == 0:
            seq = shifted(v, mover, dx, period if mode == "circle" else None)
            if not seq:
                continue
            full = [e for e in windows({0: seq}, 4) if len(e.calls) == 8]
            assert tuple(outcomes(full, "entry")) == b
            assert (
                sum(e.switch for e in full),
                sum(e.switch and e.held() for e in full),
            ) == a[:2]
    out = []
    for approx, fn in zip(estimates, [score, entry]):
        exact = integrate(v, mover, mode, scorer=fn)
        tv = (
            sum(
                abs(approx[k] / n - exact[k] / duration)
                for k in approx.keys() | exact.keys()
            )
            / 2
        )
        out.append(tv)
    return out


def main(root, n=4096):
    raw = read(root, "S19A")
    seq, _ = prepare(raw, selected(raw))
    for mode, index in [("circle", 0), ("circle", 1), ("rigid", 0)]:
        test = []
        fine = []
        for k, v in seq.items():
            if (
                k[1] != 2
                or len(v) != len(raw[k[0]])
                or min(Counter(c.who for c in v).values()) < 4
            ):
                continue
            test.append(check(v, sorted({c.who for c in v})[index], mode, n))
            if max(test[-1]) > 0.008:
                fine.append(check(v, sorted({c.who for c in v})[index], mode, n * 8))
                print(
                    "refined",
                    k[0],
                    "grid",
                    n * 8,
                    "coarse and refined",
                    *[tuple(round(a, 7) for a in d) for d in (test[-1], fine[-1])],
                )
                assert max(fine[-1]) < 0.008
        assert len(test) == 42
        print(
            mode,
            index,
            "blocks",
            len(test),
            "grid",
            n,
            "maximum total variation",
            *[round(max(col), 7) for col in zip(*test)],
        )
        print("refined records", len(fine), "checked bound", 0.008)


if __name__ == "__main__":
    main(sys.argv[1])
