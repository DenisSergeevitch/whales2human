"""Validate phase-blind lower and upper bounds by exhaustive enumeration."""
from itertools import product
from fractions import Fraction
from pathlib import Path
from runpy import run_path
f = run_path(str(Path(__file__).with_name("fixed.py")))
h = f["H"]
for mask in range(8):
    inputs = [(1, 1, 2, 2), (1, 2, 3, 3), (2, 2, 3, 1)]
    labels = [(mask >> n)&1 for n in range(3)]
    keys = [[("day",labels[i],t*h/4,(t+1)*h/4) for i in range(3) for t in range(4)
             if inputs[i][t] == k] for k in range(1,4)]
    lo, hi = f["bounds"](keys,[i*h/4 for i in range(4)], None)
    all_scores = [[sum(policy[inputs[i][p]-1] != labels[i] for i in range(3))
                   for p in range(4)] for policy in product([0,1],repeat=3)]
    assert min(Fraction(sum(s),4) for s in all_scores) == lo
    assert lo <= min(max(s) for s in all_scores) <= hi
print("all eight label assignments agree with exhaustive scoring")
