"""Synthetic sector following. No recordings, labels or field files required."""
import random
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product

# One step is 0.5 s. These integer units represent all positions exactly.
U = 600_000
STEPS = (0, 5084, 9065, 15000, 30000, 60000, 120000, 240000)
SCENES = ("straight", "turn", "cross", "copy")
RULES = ("fixed3", "fixed9", "moving3")
MODES = ("all", "screen")
SCORE = slice(60, 76)


def noise(r):
    rng = random.Random(164000+r)
    return {k: (rng.randint(-500, 500)*600, rng.randint(-500, 500)*600,
                rng.randrange(2)) for k in range(-8, 80)}


def generate(step, scene, draws, paused, crossing=68):
    seeds = [(k, step*k+draws[k][0]) for k in range(-8, 0)]
    ticks = []
    for k in range(80):
        ea, eb, reverse = draws[k]
        peaks = []
        if not (paused and SCORE.start <= k < SCORE.stop):
            x = step * (120-k if scene == "turn" and k > 60 else k)
            if scene == "copy" and k % 2:
                peaks.append((x+6*U+ea, "copy"))
            else:
                peaks.append((x+ea, "A"))
        if scene == "cross":
            peaks.append((crossing*step+(crossing-k)*(U//4)+eb, "B"))
        ticks.append(peaks[::-1] if reverse else peaks)
    return seeds, ticks


def predict(points, tick):
    """Integer numerator and positive denominator for the fitted direction."""
    n = len(points)
    x = y = xx = xy = 0
    for t, a in points:
        x += t
        y += a
        xx += t*t
        xy += t*a
    den = n*xx-x*x
    return (xx*y-x*xy)+(n*xy-x*y)*tick, den


def choose(angles, center, width):
    num, den = center
    pick = None
    best = width*U*den
    for i, a in enumerate(angles):
        delta = abs(a*den-num)
        if delta < best or (delta == best and pick is None):
            pick, best = i, delta
    return pick


def track(seeds, angles, rule):
    past = list(seeds)
    fixed = predict(past, 0)
    width = 9 if rule == "fixed9" else 3
    for k, row in enumerate(angles):
        center = predict(past[-8:], k) if rule == "moving3" else fixed
        index = choose(row, center, width)
        if index is not None:
            past.append((k, row[index]))
        yield index


def selected(seeds, ticks, rule):
    indices = track(seeds, [[x for x, _ in row] for row in ticks], rule)
    return [row[j][1] if j is not None else None for row, j in zip(ticks, indices)]


def run():
    rows = defaultdict(Counter)
    for rep in range(64):
        draws = noise(rep)
        for step, scene in product(STEPS, SCENES):
            seeds, active = generate(step, scene, draws, False)
            _, silent = generate(step, scene, draws, True)
            pre = active[59]
            ambiguous = len(pre) == 2 and 2*abs(pre[0][0]-pre[1][0]) <= 3*U
            for rule in RULES:
                present = selected(seeds, active, rule)[SCORE]
                absent = selected(seeds, silent, rule)[SCORE]
                for mode in MODES:
                    c = rows[mode, rule, step, scene]
                    if mode == "screen" and ambiguous:
                        c["abstain"] += 1
                        continue
                    c.update(n=1, false=int(not any(present)), missed=int(any(absent)),
                             cross=int(scene == "cross"), capture=int("B" in present),
                             copies=int(scene == "copy"), reflected=int("copy" in present))
    return rows


ERRORS = (("false", "n"), ("missed", "n"), ("capture", "cross"),
          ("reflected", "copies"))


def describe(c):
    return " ".join(f"{c[e]}/{c[d]}={100*c[e]/c[d]:.3f}%" if c[d] else "NA"
                    for e, d in ERRORS)


def speed(step):
    return f"{step*2/U:.8f}"


def prefix(rows, mode, rule, scene=None):
    last = "none"
    for step in STEPS:
        if scene:
            c = rows[mode, rule, step, scene]
            checks = ERRORS[:1]
        else:
            c = sum((rows[mode, rule, step, s] for s in SCENES), Counter())
            checks = ERRORS[:3]
        if any(c[d] == 0 or 20*c[e] > c[d] for e, d in checks):
            break
        last = speed(step)
    return last


def report(rows):
    print("Rows give scene, speed in degrees/s, rule, withheld pairs, then rates")
    print("Order is false pause, missed pause, neighbour capture, reflection selected")
    print("NA means no applicable opportunities")
    for mode in MODES:
        print("\nsetting", mode)
        for scene, step, rule in product(SCENES, STEPS, RULES):
            c = rows[mode, rule, step, scene]
            assert c["n"]+c["abstain"] == 64
            print(scene, speed(step), rule, c["abstain"], describe(c))
        totals = {}
        for rule in RULES:
            c = sum((rows[mode, rule, v, s] for v in STEPS for s in SCENES), Counter())
            print("pooled", rule, c["abstain"], describe(c))
            totals[rule] = [Fraction(c[e], c[d]) for e, d in ERRORS[:3]]
            print("speed limits joint straight turn", rule,
                  *(prefix(rows, mode, rule, s) for s in (None, "straight", "turn")))
        f, m, b = totals["moving3"]
        passed = all(f < p and m <= q and b < r for p, q, r in
                     (totals["fixed3"], totals["fixed9"]))
        print("passes", mode, passed)


def controls():
    draws = {k: (0, 0, 0) for k in range(-8, 80)}
    for rule, pause in product(RULES, (False, True)):
        seeds, ticks = generate(0, "straight", draws, pause)
        expected = ["A"]*80
        if pause:
            expected[SCORE] = [None]*16
        assert selected(seeds, ticks, rule) == expected
    assert choose([3*U, -3*U], (0, 1), 3) == 0
    assert choose([3*U+1], (0, 1), 3) is None


def review():
    """Vary crossings and noise after scoring. ideal3 knows the true bearing of A."""
    print("cross_s noise_x rule n false missed capture active_A_only resumed_A_only resumed_B_only")
    for sec, scale in [(20, 1), (26, 1), (34, 1), (46, 1), (52, 1), (34, 3)]:
        rows = defaultdict(Counter)
        for rep in range(64):
            draws = {k: (ea*scale, eb*scale, rev) for k, (ea, eb, rev) in noise(rep).items()}
            for step in STEPS:
                seeds, active = generate(step, "cross", draws, False, 2*sec)
                _, silent = generate(step, "cross", draws, True, 2*sec)
                for rule in (*RULES, "ideal3"):
                    def pick(ticks):
                        if rule != "ideal3":
                            return selected(seeds, ticks, rule)
                        picked = []
                        for k, tick in enumerate(ticks):
                            j = choose([x for x, _ in tick], (step*k, 1), 3)
                            picked.append(None if j is None else tick[j][1])
                        return picked
                    go, stop = pick(active), pick(silent)
                    rows[rule].update(n=1, false=int(not any(go[SCORE])),
                                      missed=int(any(stop[SCORE])), capture=int("B" in go[SCORE]),
                                      uninterrupted=int(go[76:] == ["A"]*4),
                                      resumed=int(stop[76:] == ["A"]*4),
                                      lost=int(stop[76:] == ["B"]*4))
        for rule, row in rows.items():
            print(sec, scale, rule, *(row[x] for x in
                  ("n", "false", "missed", "capture", "uninterrupted", "resumed", "lost")))


if __name__ == "__main__":
    import sys
    controls()
    if sys.argv[1:] == ["--review"]:
        review()
    else:
        report(run())
