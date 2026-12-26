"""Audit one fixed 090b ascent. See plan.md for the decision rule."""
import sys
from decimal import Decimal
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paired_stay as ps


def recount(raw, start, end):
    """Independently locate the visit and count runs with scalar medians."""
    low = float("inf")
    shallow = current = longest = total = 0
    history = []
    for i in range(start, end):
        depth = sorted(raw[i-4:i+1])[2]
        low = min(low, depth)
        current = current + 1 if depth > low else 0
        total += int(depth > low)
        longest = max(longest, current)
        history.append((i - start, longest, total))
        shallow = shallow + 1 if depth <= 10 else 0
        if shallow == 50:
            return history[-50]
    raise ValueError("No complete visit")


def audit(offset, lead=0):
    first = row["times"][0] + offset
    start = ps.k(row["times"][4] + offset - lead)
    prior = ps.k(first - lead - 6)
    if prior < 4 or not tag.deep(start):
        raise ValueError("Unusable start")
    visits = np.flatnonzero(tag.visit_start[start:tag.end-49])
    if not len(visits):
        raise ValueError("Missing follow-up")
    t = int(visits[0])
    if not np.isfinite(raw[prior-4:start+t+50]).all():
        raise ValueError("Pressure gap")
    depth = tag.depth[start:start+t+1]
    excess = depth - np.minimum.accumulate(depth)
    edges = np.diff(np.r_[False, excess > 0, False].astype(int))
    starts = np.flatnonzero(edges == 1)
    lengths = np.flatnonzero(edges == -1) - starts
    a = int(starts[lengths.argmax()]) if len(starts) else 0
    length = int(max(lengths, default=0))
    total = int(np.count_nonzero(excess))
    # Post-score: is a second large reversal enough, or only many small ones?
    order = np.argsort(-lengths, kind="stable")[:2]
    print("two largest (start_s, duration_s, excess_m)", [
        (float(j/10), float(n/10), round(float(max(excess[j:j+n])), 2))
        for j, n in zip(starts[order], lengths[order])])
    peak = excess[a:a+length].max(initial=0)
    if recount(raw, start, tag.end) != (t, length, total):
        raise ValueError("Independent count differs")
    if not lead:
        speed = tag.descending(first)
        state = int(speed or tag.depth[ps.k(first-1)] > 50)
        fast = int(row["times"][4] - row["times"][0] < Decimal(".5"))
        print("fast/speed/state/stay", fast, speed, state, int(t >= 12000))
    print(offset, lead, start, t/10, a/10, length/10, round(float(peak), 2),
          (t-length)/10, (t-total)/10)


root = Path(sys.argv[1])
row = next(r for r in ps.dialogues(root) if r["row"] == 2061)
assert row["tag"] == "090a" and row["role"] == 1
tag = ps.Tag(root, "090b", "15")
raw = loadmat(root / "S06/sw15_090bprh10.mat", variable_names=["p"], squeeze_me=True)["p"]
nominal = Decimal("-1449.7139")
print("offset lead sample return start longest peak_m minus_longest minus_all")
for delta in [nominal, *range(-1452, -1447)]:
    audit(delta)
audit(nominal, 60)
