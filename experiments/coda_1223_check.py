"""Independent T-1223 detector using integer nanoseconds."""
from bisect import bisect_left, bisect_right
from functools import lru_cache


@lru_cache(maxsize=2)
def _possible(times, start, stop):
    """Save only marks where at least one preset could expire."""
    first = bisect_left(times, start)
    limit = bisect_right(times, stop)
    marks = []
    gaps = []
    for j in range(first + 1, limit):
        t = int(times[j])
        gap = t - int(times[j - 1])
        if not 200_000_000 <= gap <= 1_500_000_000:
            gaps.clear()
            continue
        gaps.append(gap)
        if len(gaps) > 7:
            gaps.pop(0)
        if len(gaps) < 7:
            continue
        # A detection at expiry cancels the alarm. The right boundary is inclusive.
        available = (int(times[j + 1]) - 1 if j + 1 < limit else stop) - t
        median = sorted(gaps)[3]
        if available >= min(500_000_000, median):
            marks.append((t, median, available))
    return marks


def _inside(expiries, intervals):
    # Count each alarm once, including when annotations overlap.
    left = sorted(int(a) for a,b in intervals if b > a)
    right = sorted(int(b) for a,b in intervals if b > a)
    return sum(bisect_left(left, t) > bisect_right(right, t) for t in expiries)


def score(times, start, stop, trains, buzz, partners, family, param):
    """Return sent, inside RC, inside BUZZ, scored RC, penalized ns, before B."""
    if family not in ("fixed", "local"):
        raise ValueError(family)
    assert len(partners) == len(trains)
    param = int(param)
    fixed = param * 100_000_000 if family == "fixed" else None
    sent, origins = [], []
    for t, median, available in _possible(tuple(times), int(start), int(stop)):
        wait = fixed if fixed is not None else (param * median + 5) // 10
        if wait <= available:
            origins.append(t)
            sent.append(t + wait)

    # Uncancelled expiries precede the next mark, so both lists are ordered.
    # Look up the first expiry at or beyond each annotated end. Any later
    # alarm would have been triggered strictly after that end.
    caught = before = 0
    penalty = 10_000_000_000
    loss = penalty * len(trains)
    for (a,b), other in zip(trains, partners):
        a,b = int(a),int(b)
        j = bisect_left(sent, b)
        if j == len(sent) or origins[j] < a or origins[j] > b:
            continue
        elapsed = sent[j] - b
        if elapsed <= penalty:
            caught += 1
            loss += elapsed - penalty
            if other is not None and sent[j] < int(other):
                before += 1
    return len(sent), _inside(sent, trains), _inside(sent, buzz), caught, loss, before


if __name__=='__main__':
    from pathlib import Path
    import runpy
    program = runpy.run_path(str(Path(__file__).with_name('coda_1223.py')))
    program["main"](score)
