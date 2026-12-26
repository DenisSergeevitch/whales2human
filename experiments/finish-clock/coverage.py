"""Describe the successive eligibility screens in fit.py on the real clocks."""
from collections import Counter, defaultdict
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fit import DEFAULT, Stream, ceil, coverage, load

source = load(Path(sys.argv[1]) if len(sys.argv)>1 else DEFAULT)
counts = defaultdict(Counter)
for key, b in source.items():
    pair, setting, target = key
    a = source[pair,setting,3-target]
    left, right = coverage(a,b)
    view = Stream(key,a,b,(left,right))
    ticks = view.select()
    recent = 0
    for i, item in enumerate(a):
        first = ceil(item.start)
        after = min(right+1,first+15)
        if i+1 < len(a):
            after = min(after,ceil(a[i+1].start))
        recent += max(0, after-max(first,left))
    counts[setting].update(calls=len(b),grid=right-left+1,recency=recent,
                           after_A_guard=len(view.fixed["tick"]),
                           after_both=len(ticks["y"]),hits=int(ticks["y"].sum()))
for setting in ("together","1-out","2-out"):
    print(setting,dict(counts[setting]))
