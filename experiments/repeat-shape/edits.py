"""Post hoc. Bound the number of calls whose internal marks have to move."""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import EPS, coefficients, runs, shapes


def tables(chains, pace=False):
    data = []
    for day, seqs in chains.items():
        scale = 1 / (len(chains) * sum(len(s)-2 for s in seqs))
        for seq in seqs:
            x = [shapes(c.gaps, pace) for c in seq]
            terms = [tuple(u*scale for u in coefficients(*x[i:i+3]))
                     for i in range(len(x)-2)]
            data.append((day, seq, terms))
    return data


def search(data, ts, cap, trace=False):
    """Maxima for each t and exact edit count. Last array axis is budget."""
    ts = np.asarray(ts)[:, None, None, None]
    carry = np.full((len(ts), cap+1), -np.inf)
    carry[:, 0] = 0.
    history = []
    for day, seq, terms in data:
        m = terms[0][0].shape[0]
        state = np.full((len(ts), m, m, cap+1), -np.inf)
        state[:, 0, 0] = carry
        state[:, 1:, 0, 1:] = state[:, 0, 1:, 1:] = carry[:, None, :-1]
        state[:, 1:, 1:, 2:] = carry[:, None, None, :-2]
        back = []
        for l, d, q in terms:
            gain = ts*(d-ts*q) - .05*l
            step = state[:, :, :, None, :] + gain[..., None]
            best = step.max(axis=1)
            if trace:
                back.append(step[0].argmax(axis=0).astype(np.uint8))
            state[:, :, 0] = best[:, :, 0]
            state[:, :, 1:, 1:] = best[:, :, 1:, :-1]
            state[:, :, 1:, 0] = -np.inf
        carry = state.max(axis=(1, 2))
        if trace:
            ends = state[0].reshape(m*m, cap+1).argmax(axis=0)
            history.append((day, seq, terms, ends, back, m))
    return carry, history


def witness(data, t, k, expected):
    _, history = search(data, [t], k, True)
    edits = Counter()
    totals = np.zeros(3)
    for day, seq, terms, ends, back, m in reversed(history):
        b, c = divmod(int(ends[k]), m)
        choices = [c, b]
        for pointers in reversed(back):
            k -= int(c != 0)
            a = int(pointers[b, c, k])
            choices.append(a)
            b, c = a, b
        k -= int(b != 0) + int(c != 0)
        choices.reverse()
        edits[day] += sum(i != 0 for i in choices)
        for i, (l, d, q) in enumerate(terms):
            a, b, c = choices[i:i+3]
            totals += [l[a,b,c], d[a,b,c], q[a,b,0]]
    l, d, q = totals
    assert k == 0 and abs(t*(d-t*q)-.05*l-expected) < EPS
    print("Witness by date", {str(day): edits[day] for day in sorted(edits)})
    print("t %.9f, baseline %.10f, weighted %.10f, saving %.6f%%" %
          (t, l, l-t*(d-t*q), 100*t*(d-t*q)/l))


def min_edits(data):
    max_q = sum(q.max() for _, _, terms in data for _, _, q in terms)
    n = sum(len(seq) for _, seq, _ in data)
    print("Distinct calls", n, "Q upper bound", max_q)
    cap = min(n, 64)
    for resolution in [64, 128, 256, 512, 1024]:
        grid = np.arange(resolution//2+1)/resolution
        error = max_q/(4*resolution**2)
        while True:
            margins, _ = search(data, grid, cap)
            best = margins.max(axis=0)
            if best.max() > EPS or cap >= n:
                break
            cap = min(n, 2*cap)
        possible = np.flatnonzero(best+error >= -EPS)
        feasible = np.flatnonzero(best > EPS)
        if not len(possible):
            print("5% excluded even with unrestricted edits")
            return
        lower = int(possible[0])
        print("spacing", 1/resolution, "minimum", lower, "to",
              int(feasible[0]) if len(feasible) else "unknown")
        if len(feasible):
            cap = int(feasible[0])
            if lower == cap or resolution == 1024:
                t = grid[margins[:, cap].argmax()]
                print("margin %.10f, upper below minimum %.10f" %
                      (best[cap], max(best[:lower]+error, default=-np.inf)))
                witness(data, t, cap, best[cap])
                return


def min_pace(data):
    minimum = 0
    for _, _, terms in data:
        state = 0.
        for l, d, q in terms:
            state = (np.asarray(state)[..., None] + .25*(d-.25*q)).min(axis=0)
        minimum += state.min()
    print("Minimum pace saving in squared log units: %.10f" % minimum)


if __name__ == "__main__":
    chains = runs(sys.argv[1])
    min_pace(tables(chains, pace=True))
    min_edits(tables(chains))
