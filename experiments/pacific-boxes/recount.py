"""Second program for the first question, written from the words of plan.md before the test table existed. Shares no code with together.py, far.py or runs_needed.py.

    python3 recount.py TABLE.csv.gz     the score, its chance when whales are turned, runs of dates and pairs"""
import gzip
import math
import random
import sys
from collections import defaultdict
from datetime import date, datetime

wrap = lambda x: (x + 180) % 360 - 180                                       # noqa: E731


def slope(p):
    """drift of a track over its error, two windows overlap by half, not beyond 3"""
    n, mt, mb = len(p), sum(t for t, _ in p) / len(p), sum(b for _, b in p) / len(p)
    tt = sum((t - mt) ** 2 for t, _ in p)
    k = sum((t - mt) * (b - mb) for t, b in p) / tt
    left = sum((b - mb - k * (t - mt)) ** 2 for t, b in p) / max(n - 2, 1)
    return max(-3.0, min(3.0, k / math.sqrt(2 * max(left, 0.0025) / tt)))


def main(path):
    heard = defaultdict(lambda: defaultdict(list))
    head, *lines = gzip.open(path, "rt").read().split("\n")
    assert head == "recording,day,whale,second,bearing"
    for x in filter(None, lines):
        rec, _, w, s, b = x.split(",")
        heard[rec][int(w)].append((float(s), float(b)))
    when = {r: datetime.strptime(r.split(".")[1][:15], "%Y%m%dT%H%M%S") for r in heard}
    # one name for a whale that is heard again within 2 hours and 30 degrees, nearest first
    who, waiting = {}, defaultdict(list)
    for r in sorted(heard, key=lambda r: (r.split(".")[0], when[r])):
        place = r.split(".")[0]
        waiting[place] = [q for q in waiting[place] if (when[r] - q[0]).total_seconds() <= 7200]
        mean = {w: sum(b for _, b in p) / len(p) for w, p in heard[r].items()}
        near = sorted((abs(wrap(m - q[1])), w, k) for w, m in mean.items() for k, q in enumerate(waiting[place]))
        gone, new = set(), []
        for d, w, k in near:
            if d <= 30 and (r, w) not in who and k not in gone:
                who[r, w] = waiting[place][k][2]
                gone.add(k)
        for w, m in mean.items():
            who.setdefault((r, w), (r, w))
            new.append((when[r], m, who[r, w]))
        waiting[place] = [q for k, q in enumerate(waiting[place]) if k not in gone] + new
    two = defaultdict(list)
    for r, whales in heard.items():
        for a in whales:
            for b in whales:
                if a <= b:
                    continue
                lo, hi = max(whales[a][0][0], whales[b][0][0]), min(whales[a][-1][0], whales[b][-1][0])
                p, q = ([x for x in whales[w] if lo <= x[0] <= hi] for w in (a, b))
                if hi - lo < 120 or len(p) < 4 or len(q) < 4:
                    continue
                gap = wrap(sum(x for _, x in p) / len(p) - sum(x for _, x in q) / len(q))
                if abs(gap) >= 12:
                    two[r.split(".")[0], when[r].date()].append((math.cos(math.radians(gap)) * slope(p) * slope(q), who[r, a], who[r, b]))
    runs, last = [], None
    for place, day in sorted(two):
        if not last or last[0] != place or (day - last[1]).days > 1:
            runs.append([])
        runs[-1] += two[place, day]
        last = place, day
    all_ = [x for g in runs for x in g]
    top, base = sum(x[0] for x in all_), sum(abs(x[0]) for x in all_)
    dice, more, times = random.Random(5), 0, 4000
    for _ in range(times):
        more_ = 0.0
        for g in runs:
            sign = {}
            for y, a, b in g:
                for w in (a, b):
                    if w not in sign:
                        sign[w] = dice.choice((-1, 1))
                more_ += y * sign[a] * sign[b]
        more += more_ >= top - 1e-9
    print(f"score {top / base:+.3f}, turned whales reach it in {more / times:.2%}. {len(all_)} pairs of {len({(n, w) for n, g in enumerate(runs) for x in g for w in x[1:]})} whales in {len(runs)} runs of dates, {min(q[1] for q in two)} to {max(q[1] for q in two)}")


if __name__ == "__main__":
    assert isinstance(date.today(), date)
    main(sys.argv[1])
