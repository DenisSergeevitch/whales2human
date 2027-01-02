"""Independent enumeration on small synthetic circles."""
from itertools import permutations, product
from math import isclose
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import credit
import shifts


def placements(fixed, other, width, end, gap):
    for d in range(width):
        y = [(u+d) % width for u in other]
        pts = sorted(set(fixed) | set(y))
        if (len(pts) == len(fixed)+len(other) and pts[0] == 0 and pts[-1] == end
                and all(b-a <= gap for a, b in zip(pts, pts[1:]))):
            yield d, y


def circles():
    count = 0
    for last in range(7):
        for config in product(range(3), repeat=last+1):
            if not (config[0] and config[-1]):
                continue
            fixed = tuple(i for i, v in enumerate(config) if v == 1)
            other = tuple(i for i, v in enumerate(config) if v == 2)
            for gap, tail in ((1, 3), (2, 1), (2, 5), (4, 2), (7, 4)):
                width = last+tail
                accepted = dict(placements(fixed, other, width, last, gap))
                if 0 not in accepted:
                    continue
                spans = shifts.allowed(fixed, other, width, last, gap)
                assert [z for a, b in spans for z in range(a, b)] == list(accepted)
                law = shifts.Expected(fixed, other, width, last, gap)
                for t in range(-1, width+1):
                    direct = sum(x <= t for yy in accepted.values() for x in yy)
                    assert law.through(t) == direct
                count += 1
    print("All shift sets and prefix counts", count)


def credit_check():
    rng = Random(4501)
    runs = 0
    for _ in range(120):
        n = rng.randint(1, 5)
        t = sorted(rng.randint(0, 18) for _ in range(n))
        w = [rng.choice([-20, -8, 5, 16]) for _ in t]
        u = [a for a in range(19) if a not in t]
        moving = sorted(rng.sample(u, rng.randint(1, 6)))
        start = min(t+moving)
        end = max(t+moving)
        raw = sorted(set(t+moving))
        _, data, den = credit.cells(raw, moving, t, 1)
        size = end-start+4
        all_placements = [[start+(y-start+j+.5) % size for y in moving]
                          for j in range(size)]
        permitted = [[y+start for y in moved] for _, moved in placements(
            {a-start for a in t}, [a-start for a in moving], size, end-start, 60)]

        def raw_score(seq, k, order, repeated=False):
            value = 0.
            for x in seq:
                for i in order:
                    lag = x-t[i]
                    if (k == 0 and 0 < lag <= 4) or (k == 1 and -10 < lag <= 10):
                        value += w[i]*(1 if lag > 0 else -1)
                        if not repeated:
                            break
            return value

        for mode, reference in enumerate((all_placements, permitted)):
            rows = credit.prepare(data, w, mode)
            results = credit.scores(data, w, mode)
            trials = list(permutations(range(n)))
            exhaustive = [credit.replay(rows, trial) for trial in trials]
            for k in (0, 1):
                def direct(priority, repeated=False):
                    return raw_score(moving, k, priority, repeated) - sum(
                        raw_score(seq, k, priority, repeated) for seq in reference)/len(reference)
                assert isclose(direct(range(n), True), results[0][k]/den[mode], abs_tol=1e-12)
                for trial, pair in zip(trials, exhaustive):
                    assert isclose(direct(trial), pair[k]/den[mode], abs_tol=1e-12)
                    runs += 1
                values = [pair[k] for pair in exhaustive]
                tests = (values[0], values[-1], sum(values)/len(values), min(values), max(values))
                for i, v in zip((1, 2, 3, 4+2*k, 5+2*k), tests):
                    assert isclose(results[i][k], v, abs_tol=1e-12)
    print("Joint-order components scored directly", runs)


if __name__ == "__main__":
    circles()
    credit_check()
