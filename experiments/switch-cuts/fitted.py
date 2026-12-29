"""Post hoc exact enumeration using the T-1752 fit. No recording data."""
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
import sys

import numpy as np


def model():
    base = Path("experiments")
    for name, digest in (
        ("agreement_scale.py", "1da8953135b642e11ded87a1276262473910296b42184cfae319491730a9fea7"),
        ("joint_switch.py", "b86353d866330eb9fe8fe838ef3ef367f0cd1921bcca32ffa57f44e938977cf9"),
    ):
        if sha256((base / name).read_bytes()).hexdigest() != digest:
            raise ValueError("check the version of " + name)
    sys.path.insert(0, str(base.resolve()))
    from joint_switch import Steps
    return Steps


def exact(Steps, extra):
    rows, labels = [], []
    ring = [0, 0, 1, 1]
    for file in range(4):
        for who, times, x in [
            (1, [0, 1, 2, 3, 5, 8][:4+extra], ring+[0]*extra),
            (2, [.1, 1.1, 2.1, 3.1], ring),
        ]:
            rows.extend(dict(rec=file, who=who, date=file, t=t) for t in times)
            labels.extend(x)
    fit = Steps(rows)
    assert fit.turn == [1, 3, 5, 7]
    assert fit.pairs.shape == (2, 12)
    assert np.allclose(fit.t0[fit.pairs[1]] - fit.t0[fit.pairs[0]], .1)
    origins = list(product(range(4), repeat=4))
    scores, rank, hits = {}, set(), {}
    patterns = [tuple(np.abs(np.diff(np.roll(ring, k)))) for k in range(4)]
    for origin in origins:
        code = np.array(labels)
        for v, shift in zip(fit.turn, origin):
            code[fit.voices[v]] = np.roll(ring, shift)
        changes = code[fit.a] != code[fit.b]
        rate = (np.bincount(fit.owner, changes) + .5) / (np.bincount(fit.owner) + 1)
        X = np.column_stack([fit.X, np.log(rate / (1-rate))[fit.owner]])
        rank.add(int(np.linalg.matrix_rank(X)))
        scores[origin] = fit.score(code, each=True).mean()
        hits[origin] = sum(patterns[j] == (0, 1, 0) for j in origin)
    print("anchor calls", 4+extra, "steps", len(fit.a), "pairs", fit.pairs.shape[1],
          "design ranks", sorted(rank))
    for h in range(5):
        x = [s for k, s in scores.items() if hits[k] == h]
        print(f"010 voices {h} worlds {len(x)} score {min(x):+.8f} to {max(x):+.8f}")
    for rule in ("nonzero", "all", "conditional"):
        choices = {}
        for k in range(4):
            choices[k] = [j for j in range(4) if
                          (rule != "nonzero" or j != k) and
                          (rule != "conditional" or sum(patterns[j]) == sum(patterns[k]))]
        tail = {}
        for k in origins:
            worlds = list(product(*(choices[j] for j in k)))
            tail[k] = Fraction(sum(scores[w] >= scores[k]-1e-12 for w in worlds), len(worlds))
        p = [tail[k] for k in origins if hits[k] == 4]
        print(rule, "rejected", sum(20*x < 1 for x in tail.values()), "of", len(tail),
              "tail at four 010", str(min(p)), "to", str(max(p)))


if __name__ == "__main__":
    steps = model()
    for extra in (0, 2):
        exact(steps, extra)
