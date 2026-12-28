"""One-sided integer enclosures for worst mixed errors in ordered binary blocks."""
from collections import Counter
import csv
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

SCALE = 10**9
DIGEST = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
REG = Path(__file__).resolve().parents[2] / "tools" / "encounters.csv"


def changes(word):
    return sum(a != b for a, b in zip(word, word[1:]))


def data(path):
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Check file version")
    with REG.open(encoding="utf-8-sig", newline="") as src:
        tags = [v[0] for row in csv.DictReader(src) if
                (v := [t.split(":")[1] for t in row["views"].split()
                       if t.startswith("S19A:")])]
    with path.open(encoding="utf-8-sig", newline="") as src:
        records = list(csv.DictReader(src))
    panel = []
    for tag in tags:
        records_here = [(Decimal(r["TsTo"]), r) for r in records
                        if r["Tag"] == "sw"+tag]
        freq = Counter(t for t, _ in records_here)
        day = []
        last = None
        for t, r in sorted(records_here, key=lambda a: a[0]):
            if freq[t] != 1 or Decimal(r["Focal"]) not in (0, 1):
                last = None
                continue
            if last is None or t-last[0] > 10 or r["REC"] != last[1]:
                day.append([])
            day[-1].append(int(Decimal(r["Focal"])))
            last = t, r["REC"]
        panel.append([tuple(w) for w in day])
    words = sum(panel, [])
    assert (len(panel), len(words), sum(map(len, words)),
            sum(map(changes, words))) == (14, 221, 2888, 1278)
    return panel


def local(w, E, M):
    """Minimum at each exact flip cost and exact omission count.
    Complementing the corrected word allows truncating flips at n//2.
    """
    n = len(w)
    assert 0 < n and n+M < 30000 and E >= 0
    e = min(E, n//2)
    # (last bit, flips, corrected ones) -> fewest changes
    inf = 10**6
    now = np.full((2, e+1, n+1), inf, dtype=np.int32)
    now[:, 0, 0] = 0
    for bit in w:
        nxt = np.full_like(now, inf)
        for last in (0, 1):
            f = last ^ bit
            reach = np.minimum(now[last], now[1-last]+1)
            nxt[last, f:, last:] = reach[:e+1-f, :n+1-last]
        now = nxt
    best = now.min(axis=0).astype(np.int64)
    misses = np.arange(M+1, dtype=np.int64)[None, :]
    size = n + misses
    a = np.arange(n+1, dtype=np.int64)[:, None]
    b = np.maximum(a, np.minimum(a+misses, size//2))
    debit = (-2*SCALE*b*(size-b)) // size
    # For constants a mixed completion costs one change,
    # and staying constant is always possible.
    for i in (0, n):
        debit[i] = np.minimum(0, SCALE + debit[i])
    return np.array([np.min(s[:, None]*SCALE + debit, axis=0)
                     for s in best])


def combine(dp, opt):
    """Two budget ceilings, therefore dominated choices may be dropped."""
    prev = np.minimum.accumulate(opt, axis=0)
    out = dp + opt[0, 0]
    for e, row in enumerate(opt):
        dst = out[e:]
        src = dp[:len(dp)-e]
        for m, cost in enumerate(row):
            if (not e and not m) or (e and cost >= prev[e-1, m]):
                continue
            if m and cost >= row[m-1]:
                continue
            k = dp.shape[1]-m
            np.minimum(dst[:, m:], src[:, :k] + cost, out=dst[:, m:])
    return out


def solve(words, E, M, initial=None):
    """dp is a lower bound. Increase by <1 tick per block for the upper bound."""
    dp = np.zeros((E+1, M+1), dtype=np.int64) if initial is None else initial.copy()
    for word in words:
        dp = combine(dp, local(word, E, M))
    assert np.all(np.diff(dp, axis=0) <= 0) and np.all(np.diff(dp, axis=1) <= 0)
    return dp


def summarize(label, words, dp):
    n, count = sum(map(len, words)), len(words)
    print(label, "N blocks changes", n, count, sum(map(changes, words)))
    print("minimum at zero budgets", dp[0, 0]/SCALE)
    assert (dp[:, -1] < -count).all() and dp[-1, 0] < -count
    first = np.argmax(dp <= 0, axis=1)
    end = int(np.argmax(first == 0))
    assert end > 0
    m0 = int(first[0])
    frontier = list(map(int, first[:end+1]))
    for e, m in enumerate(frontier):
        assert dp[e, m] <= -count and (not m or dp[e, m-1] > 0)
    print("first destructive M, starting at E=0 through", end)
    print(*frontier)
    line = [(m*end + e*m0 - end*m0, e, m) for e, m in enumerate(frontier)]
    print("strictly below line", sum(v[0] < 0 for v in line),
          "out of", len(line))
    for label2, (v, e, m) in zip(("most below", "most above"), (min(line), max(line))):
        print(label2, e, m, "difference in misses", round(v/end, 6))
    probe = n//100, n//20
    print("nominal E M and lower limit", *probe, dp[probe]/SCALE)
    e0 = probe[0]
    print("most E with positive minimum at nominal M",
          int(np.count_nonzero(dp[:, probe[1]] > 0))-1)
    assert not np.any((dp[:, probe[1]] <= 0) & (dp[:, probe[1]] > -count))
    print("E, first destructive M, previous and current lower limits")
    for e in sorted({0, e0, end//2, min(line)[1], end-1, end}):
        m = frontier[e]
        print(e, m, dp[e, m-1]/SCALE if m else "-", dp[e, m]/SCALE)
    print("max enclosure width in ticks", count)
    return frontier


if __name__ == "__main__":
    panel = data(Path(sys.argv[1]))
    largest = max(panel, key=lambda x: sum(map(len, x)))
    rest = sum((d for d in panel if d is not largest), [])
    small = solve(rest, 104, 211)
    full = solve(largest, 104, 211, small)
    front = summarize("all dates", rest+largest, full)
    assert len(front) == 105 and front[0] == 211
    summarize("apart from largest", rest, small)
