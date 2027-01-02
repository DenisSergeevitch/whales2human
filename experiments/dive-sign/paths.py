"""Exact forward tree for the synthetic transmission example. Standard library only."""
from collections import defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import product

N = 1200
TIMES = (0, 150, 300, 450, 600)
C = F(1, 64), F(1, 4)
HORIZONS = (60, 120)


def emission(k):
    return min(F(1), F(2, 7) + F(k, 420)) / 8


@cache
def chances(s, k):
    a = emission(k)
    b = a * (emission(61) / a) ** s if k <= 60 else a
    high = (b - C[0]) / (C[1] - C[0])
    calls = [c * a / b for c in C]
    assert all(0 < v < 1 for v in [high, *calls])
    return high, calls


def fade():
    """Reference with D drawn first. A key includes exactly the opportunities before D."""
    law = {}
    for d in range(1, N + 1):
        probs = [emission(d - t) for t in TIMES if t < d]
        for string in product(range(2), repeat=len(probs)):
            p = F(1, N)
            for x, a in zip(string, probs):
                p *= a if x else 1 - a
            law[d, string] = p
    return law


def forward(s):
    """Generate one symbol at a time. Weights index possible D values, not realized D."""
    observed = defaultdict(F)
    # Every node is a full (L,A) history. Sum out L only in the output.
    def visit(t, mass, history, weights):
        normal = sum(weights)
        for state in range(2):
            w = []
            calls = []
            for lag, prior in enumerate(weights, 1):
                high, chance = chances(s, lag)
                w.append(prior * (high if state else 1 - high))
                calls.append(chance[state])
            total = sum(w)
            branch = mass * (total / normal)
            for a in range(2):
                post = [v * (r if a else 1 - r) for v, r in zip(w, calls)]
                left = sum(post)
                alive = branch * (left / total)
                stop = 150 if t < TIMES[-1] else N - t
                string = history + (a,)
                for k in range(1, stop + 1):
                    hazard = post[k - 1] / left
                    assert 0 < hazard <= 1
                    event = alive * hazard
                    observed[t + k, string] += event
                    alive -= event
                    left -= post[k - 1]
                if t < TIMES[-1]:
                    visit(t + stop, alive, string, post[stop:])
                else:
                    assert alive == left == 0
    visit(0, F(1), (), [F(1)] * N)
    return observed


def risks(s):
    """Intervene on reception among E=1 at t=0. No second opportunity before +150."""
    out = {h: [F(0), F(0)] for h in HORIZONS}
    n = F(0)
    for state in range(2):
        w = [[], []]
        for d in range(1, N + 1):
            high, rates = chances(s, d)
            m = high if state else 1 - high
            for a in range(2):
                w[a].append(m * (rates[state] if a else 1 - rates[state]))
        totals = list(map(sum, w))
        n += totals[1]
        survivor = [F(1), F(1)]
        left = totals[:]
        for k in range(1, 151):
            hazards = [w[a][k - 1] / left[a] for a in range(2)]
            if k <= 60:
                assert (hazards[0] > hazards[1]) - (hazards[0] < hazards[1]) == s
            else:
                assert hazards[0] == hazards[1]
            for a in range(2):
                survivor[a] *= 1 - hazards[a]
                left[a] -= w[a][k - 1]
                if k in out:
                    out[k][a] += totals[1] * (1 - survivor[a])
        for h in HORIZONS:
            r0, r1 = (sum(v[:h]) / z for v, z in zip(w, totals))
            assert (r0 > r1) - (r0 < r1) == s
    return {h: (x / n, y / n) for h, (x, y) in out.items()}


def main():
    ref = fade()
    assert sum(ref.values()) == 1
    print("Observable atoms", len(ref), "reference mass 1")
    natural = {}
    for h in HORIZONS:
        def risk(a):
            return (sum(p for (d, x), p in ref.items() if d <= h and x[0] == a)
                    / sum(p for (d, x), p in ref.items() if x[0] == a))
        natural[h] = risk(1)
        assert natural[h] < risk(0)
        print(f"F {h:3d} arrived {float(natural[h]):.10f} quiet {float(risk(0)):.10f}"
              " path difference 0")
    for s in (1, 0, -1):
        table = forward(s)
        assert table == ref and sum(table.values()) == 1
        print(f"H {s:+d} same atoms and masses, total 1")
        for h, (off, on) in risks(s).items():
            assert on == natural[h]
            print(f"  {h:3d} blocked {float(off):.10f} difference {float(on - off):+.10f}")
            # Balanced actual path conditions. Condition on the reported path.
            diffs = []
            for error in (0, F(1, 10), F(1, 2), 1):
                seen_on = (1 - error) * on + error * off
                seen_off = (1 - error) * off + error * on
                diffs.append(seen_on - seen_off)
            assert diffs[2] == 0 and diffs[-1] == -diffs[0]
            print("  flips 0 .1 .5 1", *(f"{float(x):+.10f}" for x in diffs))
            # Recorder coin with Pr(recorded)=1/2 and transmission always open.
            p = F(1, 2)
            assert p * on / p == (1 - p) * on / (1 - p)
    print("Recorder loss only: 0 in every model and horizon")


if __name__ == "__main__":
    main()
