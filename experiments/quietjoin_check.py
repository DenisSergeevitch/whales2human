"""Integer pixel replay and exact joint tail with fixed endpoints."""
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate, pairwise, product
from math import prod
from pathlib import Path
import runpy
from statistics import mean
import sys


def lists(x, reverse):
    gaps = [b-a for a,b in pairwise(x)]
    orders = [gaps,gaps[::-1]] if reverse else [gaps[i:]+gaps[:i] for i in range(len(gaps))]
    for v in orders:
        yield list(accumulate(v,initial=x[0]))


def longest(x, y):
    return max(b-a for a,b in pairwise(sorted(x+y)))


def extract(pdf, details):
    module = Path(__file__).with_name("sparring_level.py")
    if sha256(module.read_bytes()).hexdigest()!="1ac1a5b477c97d7b55a632552b7ba6fb1fd7c7594435d05fbf26f64582d459c5":
        raise ValueError("detector")
    if sha256(pdf.read_bytes()).hexdigest()!="7488d49345b84da6364e8e38933ccd4db3ac206b452c4ff6d4b494ed068e38aa":
        raise ValueError("PDF")
    with details.open(newline="") as f:
        raw = list(csv.DictReader(f,delimiter="\t"))
    rows = {(int(r["scene"]),int(F(r["start"]))):r for r in raw}
    if len(rows)!=len(raw):
        raise ValueError("duplicate window")
    source = runpy.run_path(str(module))
    windows = defaultdict(list)
    for panel,marks in sorted(source["read"](pdf,False).items()):
        _,_,(x0,t0),(x1,t1),_ = source["PLOTS"][panel]
        scale = F(t1-t0)/(F(x1)-F(x0))
        for start in range(t0,t1-1,2):
            x,y = [[int(p) for p in marks[name][0] if start<=t0+(int(p)-F(x0))*scale<start+2]
                   for name in ("Ali","Daren")]
            if min(len(x),len(y))>=3:
                windows[panel].append((scale,x,y,rows.pop((panel,start))))
    if rows:
        raise ValueError("extra windows")
    return windows


def combine(a,b):
    scores = Counter()
    for (i,c),(j,n) in product(a.items(),b.items()):
        scores[i+j] += c*n
    return scores


def verify(windows, reverse=False):
    distributions = []
    real = F(0)
    expected = F(0)
    total_rotations = 0
    for scene,rows in windows.items():
        panel = Counter({0:1})
        for scale,x,y,saved in rows:
            values = [longest(i,j) for i,j in product(lists(x,reverse),lists(y,reverse))]
            actual = longest(x,y)
            average = F(sum(values),len(values))
            if not reverse:
                total_rotations += len(values)
                if [len(x),len(y),len(values)] != [int(saved[k]) for k in ("Ali","Daren","rotations")]:
                    raise ValueError("count disagreement")
                if abs(float(actual*scale)-float(saved["actual"]))>1e-12 or abs(
                        float(average*scale)-float(saved["expected"]))>1e-12:
                    raise ValueError("gap disagreement")
            panel = combine(panel,Counter(values))
            real += actual*scale/len(rows)
            expected += average*scale/len(rows)
        distributions.append({k*scale/len(rows):c for k,c in panel.items()})
    # Split the convolution into two halves and count sums at or below the
    # observed value, keeping exact multiplicities and all equal outcomes.
    left = combine(*distributions[:2])
    right = combine(*distributions[2:])
    scores = sorted(right)
    cumulative = list(accumulate((right[k] for k in scores),initial=0))
    tail = sum(n*cumulative[bisect_right(scores,real-v)] for v,n in left.items())
    total = prod(sum(d.values()) for d in distributions)
    print("post hoc reversal" if reverse else "cyclic", "observed expected ms reduction",
          float(real*1000/4),float(expected*1000/4),float(1-real/expected))
    print("as small or smaller",tail,total,float(F(tail,total)))
    if not reverse:
        print("verified windows and combinations",sum(map(len,windows.values())),total_rotations)


windows = extract(Path(sys.argv[1]),Path(sys.argv[2]))
verify(windows)
# Post hoc sensitivity to artificial breaks in a rotated gap sequence.
# Reverse the entire gap sequence or retain it with probability one half.
verify(windows,True)
