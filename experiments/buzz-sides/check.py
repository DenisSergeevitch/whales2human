"""Independent nominal recount using decimal seconds, forward scans and exact depths."""
import hashlib
import sys
from decimal import Decimal as D
from itertools import permutations
from statistics import mean

OFF = dict(a=D(0), b=D("582.55"), c=D("2363.91"))
UNIT = D(".000001")


def load(path):
    lists = {k: {} for k in OFF}
    with open(path, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == (
            "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2")
        f.seek(0)
        for line in f:
            if b"sw03_253" not in line:
                continue
            _, t, tag, z = line.decode().split()
            k = tag.strip('"')[-1]
            s = D(t).quantize(UNIT) + OFF[k]
            lists[k][s] = min(D(z), lists[k].get(s, D(z)))
    return lists


def runs(times):
    starts = [0] + [i for i in range(1, len(times)) if times[i] - times[i-1] >= D(".1")]
    return {times[i+10]: (n, times[i]) for n, i in enumerate(
        (i for i, j in zip(starts, starts[1:] + [len(times)]) if j - i >= 11), 1)}


def main(path):
    tracks = load(path)
    marks = {k: runs(sorted(v)) for k, v in tracks.items()}

    # Tabulate each required sampling clock by merging ordered queries with clicks.
    queries = {k: set() for k in OFF}
    for donor in marks.values():
        for s, (_, onset) in donor.items():
            for q in queries.values():
                q.update((s+5, s-55, s-115, s+65, onset-UNIT, onset-UNIT-60))
    table = {}
    for k, q in queries.items():
        times = iter(sorted(tracks[k]))
        cur, nxt = D("-Infinity"), next(times)
        for t in sorted(q):
            while nxt <= t:
                cur, nxt = nxt, next(times, D("Infinity"))
            table[k, t] = tracks[k][cur] if cur >= t-10 else D(-1)

    queue = []
    for a, b, c in permutations(OFF):
        for s in marks[c]:
            r = max((x for x in marks[a] if x < s), default=D("-Infinity"))
            if not 5 < s-r <= 180:
                continue
            if any(abs(x-v) <= 5 for k, v in [(a, r), (c, s)] for j in marks
                   if j != k for x in marks[j]):
                continue
            left, right = tracks[a][r], tracks[c][s]
            t = s+5
            if min(left, right) < 200 or abs(left-right) < 30:
                continue
            if min([table[k, t] for k in OFF] + [table[b, t-60], table[b, t-120]]) < 200:
                continue
            queue.append((t, c, b, a, r, s))
    accepted, wins, missing, outside, scores = [], [], [], [], []
    for t, c, b, a, r, s in sorted(queue):
        pair = {(a, r), (c, s)}
        if any(b == other and (t - then < 60 or pair & used) for then, other, used in accepted):
            continue
        accepted.append((t, b, pair))
        n, onset = marks[a][r]
        key = f"{b}-{a}{n}-{c}{marks[c][s][0]}"
        z, past, y = [table[b, q] for q in (t, t-60, t+60)]
        A, C = tracks[a][r], tracks[c][s]
        if y < 0:
            missing.append(key)
            continue
        h = (3*z-past)/2
        own = [tracks[b][x] for x in marks[b] if t-180 <= x <= t and tracks[b][x] >= 200]
        if own:
            h += min(5, max(-5, (own[-1]-h)/2))
        one, two = (sorted([h-10, depth, h+10])[1] for depth in (A, C))
        if abs(2*y-2*one) < abs(2*y-one-two):
            wins.append(key)
        if (A-z)*(C-z) >= 0:
            outside.append(key)
            continue
        p, q = table[b, onset-UNIT-60], table[b, onset-UNIT]
        assert min(p, q) >= 200 and p != q
        use_a = (q-p)*(A-C) > 0
        # A movement must have the right sign and be shorter than twice the distance.
        hit_a, hit_c = [0 < (y-z)/(target-z) < 2 for target in (A, C)]
        ga, gc = (abs(x-z)-abs(x-y) for x in (A, C))
        print(key, "A" if use_a else "C", int(hit_a), int(hit_c),
              f"{ga:+.4f}", f"{gc:+.4f}", "passed-A" if (A-z)*(A-y) < 0 else "-")
        scores.append((hit_a, hit_c, hit_a if use_a else hit_c, ga, gc, ga if use_a else gc))
    print("issued", len(accepted), "missing", missing, "outside", len(outside), "wins", wins)
    print("n A C P, mean gains", len(scores), *[sum(c) if i < 3 else f"{mean(c):+.3f}"
                                                for i, c in enumerate(zip(*scores))])


if __name__ == "__main__":
    main(sys.argv[1])
