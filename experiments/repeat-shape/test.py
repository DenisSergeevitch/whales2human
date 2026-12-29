"""No input files. Compare both recurrences to all choices in two short runs."""
from itertools import product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import BASIS, GRID, coefficients, shapes, stress_day
from edits import search

# A made-up sequence with 7 allowed versions per call, split after call 4.
z = np.array([[340, 320, 120, 110], [350, 335, 121, 119], [356, 310, 120, 107],
              [310, 327, 112, 106], [330, 340, 126, 109], [333, 343, 119, 111],
              [328, 321, 125, 105]]) * 1_000_000
np.testing.assert_allclose(BASIS @ np.stack([np.ones(4), np.arange(4)], 1), 0, atol=1e-12)
np.testing.assert_allclose(BASIS @ BASIS.T, np.eye(2), atol=1e-12)
seqs = [[shapes(r) for r in rows] for rows in (z[:4], z[4:])]
terms, brute = [], []
for seq in seqs:
    terms.append((0, seq, [coefficients(*seq[i:i+3]) for i in range(len(seq)-2)]))
    choices = np.array(list(product(range(7), repeat=len(seq))))
    x = np.array(seq)[np.arange(len(seq)), choices]
    a, b, c = x[:, :-2], x[:, 1:-1], x[:, 2:]
    def loss(w):
        return np.sum((c-(1-w)*a-w*b)**2, axis=(1, 2))
    scores = np.stack([.95*loss(.5)-loss(.5+t) for t in GRID] +
                      [loss(0)-loss(1), loss(1)-loss(0)])
    brute.append(np.stack([scores[:, np.count_nonzero(choices, axis=1)==k].max(axis=1)
                           for k in range(len(seq)+1)], axis=1))
joint = np.stack([np.maximum.reduce([brute[0][:, i]+brute[1][:, j]
                  for i in range(5) for j in range(4) if i+j == k]) for k in range(8)], axis=1)
found, _ = search(terms, GRID, 7)
np.testing.assert_allclose(found, joint[:-2], atol=1e-12, rtol=0)
actual, _ = stress_day(seqs)
np.testing.assert_allclose(actual[[0,1,3]], [joint[:,:2].max(axis=1)/3,
                           joint.max(axis=1)/3, joint[:,0]/3], atol=1e-12, rtol=0)
print("Two runs, every edit count and grid weight: exhaustive check passed")
