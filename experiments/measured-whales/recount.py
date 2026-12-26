#!/usr/bin/env python3
"""A second count of the four rules from the tables. Written from the words of plan.md, in plain Python without any library.

    python3 recount.py > recount.txt
"""
import bisect, csv, math, pathlib, random

HERE = pathlib.Path(__file__).resolve().parent
# place of each microphone in m, and its depth, as the range published them (SMONACO)
MICS = {"A": (18501.34, 9494.38, 1687.63), "B": (10447.48, 4244.37, 1677.27), "C": (14119.88, 3034.43, 1627.08), "E": (12557.48, 7471.71, 1670.99), "F": (17691.59, 1975.28, 1633.92)}
SOUND, HEIGHT = 1495., 4.5
WRONG = [round(-.33 + .025 * i, 3) for i in range(12)] + [round(.06 + .025 * i, 3) for i in range(12)]      # 24 wrong times, 50 to 330 ms beside
DRAWS = 10000


def rows(name):
    with open(HERE / (name + ".csv")) as f: return list(csv.DictReader(f))


def middle(v): s = sorted(v); n = len(s); return (s[(n - 1) // 2] + s[n // 2]) / 2


def mean(v): return sum(v) / len(v)


def limits(f, units):
    g = random.Random(5); v = sorted(f([units[g.randrange(len(units))] for _ in units]) for _ in range(DRAWS)); return v[int(.025 * DRAWS)], v[int(.975 * DRAWS)]


PLACES = {}
for r in rows("places"): PLACES.setdefault(r["whale"], []).append(tuple(float(r[k]) for k in ("s", "x", "y", "depth")))
ARRIVALS = {m: sorted(float(r["s"]) for r in rows("arrivals") if r["microphone"] == m) for m in MICS}


def where(whale, s):
    """place of a judge's whale at the time s, on a straight line between two of its places. None if none of them is within 45 s"""
    p = PLACES[whale]
    if min(abs(q[0] - s) for q in p) > 45: return None
    if s <= p[0][0]: return p[0][1:]
    if s >= p[-1][0]: return p[-1][1:]
    for a, b in zip(p, p[1:]):
        if a[0] <= s <= b[0]: w = (s - a[0]) / (b[0] - a[0]); return tuple(x + w * (y - x) for x, y in zip(a[1:], b[1:]))


def far(place, m): return math.dist(place, MICS[m])


def arrives(m, s):
    """does anything arrive at microphone m within 12 ms of s?"""
    a = ARRIVALS[m]; i = bisect.bisect_left(a, s); return any(0 <= j < len(a) and abs(a[j] - s) < .012 for j in (i - 1, i))


def microphones(whale, m, t, beside=0.):
    """at how many other microphones a click of this whale, heard at m at the time t, arrives when it has to"""
    p = where(whale, t)
    return None if p is None else sum(arrives(y, t + (far(p, y) - far(p, m)) / SOUND + beside) for y in MICS if y != m)


def support(whale, m, clicks):
    near = [t for t in clicks if where(whale, t) is not None]
    return mean([microphones(whale, m, t) for t in near]) - mean([microphones(whale, m, t, w) for w in WRONG for t in near]) if len(near) >= 20 else -9.


def truly(m, t):
    """the judge's whale for which most others hear the click, two or more, and more than for any other whale"""
    n = sorted(((microphones(w, m, t) or 0, w) for w in PLACES), reverse=True); return n[0][1] if n[0][0] >= 2 and n[0][0] > n[1][0] else None


def distance(echo, copy, u):
    """echo and copy in ms, depth u of the microphone in m: distance and depth of the whale"""
    t = 1.5 * echo; s = min(1., max(.02, copy * 1.5 / (2 * HEIGHT))); r = (4 * u * u - t * t) / (2 * t + 4 * u * s); return r, u - r * s


def by_surface(echo, u, deep): t = 1.5 * echo; return max((4 * u * deep - t * t) / (2 * t), u - deep)


def main():
    lines, clicks, pairs, sort, heard = {}, {}, {}, {}, rows("whales")
    for r in rows("minutes"): lines.setdefault((r["microphone"], r["whale"]), []).append((float(r["s"]), float(r["echo"]), float(r["copy"])))
    for r in rows("clicks"): clicks.setdefault((r["microphone"], r["whale"]), []).append(float(r["s"]))
    for h in heard:
        m, key = h["microphone"], (h["microphone"], h["whale"]); u = MICS[m][2]; S = sorted(((support(w, m, clicks[key]), w) for w in PLACES), reverse=True); (best, whale), other = S[0], max(0, S[1][0])
        known = best >= .75 and best >= 2 * other; near = [(e, c, where(whale, s)) for s, e, c in lines[key] if where(whale, s) is not None]; counts = known and len(near) >= 2 and float(h["score"]) >= 4 and len(lines[key]) >= 4
        T = [truly(m, t) for t in clicks[key]]; mine, of = sum(x == whale for x in T), sum(x is not None for x in T); old = sort.get((m, whale), (0, 0)); sort[m, whale] = (old[0] + mine, old[1] + of); print(f"{m} {h['whale']}: most like whale {whale}, {best:.2f} microphones, the next {S[1][0]:.2f}{', counts' if counts else ''}; {mine} of {of} clicks are of this whale")
        if counts: pairs.setdefault((m, whale), []).extend((distance(e, c, u), by_surface(e, u, 700.), far(p, m), p[2]) for e, c, p in near)
    U = {k: dict(both=middle([abs(a[0] / d - 1) for a, _, d, _ in v]), guess=middle([abs(b / d - 1) for _, b, d, _ in v]), deep=middle([abs(a[1] - z) for a, _, _, z in v]), deep_guess=middle([abs(700 - z) for *_, z in v])) for k, v in pairs.items()}; print(f"\n{len(U)} pairs of a whale and a microphone count, asked for 8: {'a verdict' if len(U) >= 8 else 'too few for a verdict on rules 1 to 3'}")
    for k, v in U.items(): print(f"   microphone {k[0]}, whale {k[1]}: distance wrong by {100 * v['both']:.0f} in 100, by the guess {100 * v['guess']:.0f}; depth wrong by {v['deep']:.0f} m, by the guess {v['deep_guess']:.0f} m")
    V = list(U.values()); one = [v["both"] for v in V]; two = [v["both"] - v["guess"] for v in V]; three = [v["deep"] - v["deep_guess"] for v in V]; say = lambda x, l, n: f"{n * x:.0f} ({n * l[0]:.0f} to {n * l[1]:.0f})"
    print(f"rule 1: distance wrong by {say(middle(one), limits(middle, one), 100)} in 100\nrule 2: both echoes less the guess {say(mean(two), limits(mean, two), 100)} in 100\nrule 3: depth, both echoes less the guess {say(mean(three), limits(mean, three), 1)} m")
    share = lambda v: sum(a for a, _ in v) / max(1, sum(b for _, b in v)); all4 = [v for v in sort.values() if v[1]]; l = limits(share, all4); s = share(all4); less = min(share([v for k, v in sort.items() if k[i] != x]) for i in (0, 1) for x in {k[i] for k in sort})
    print(f"rule 4: {sum(a for a, _ in all4)} of {sum(b for _, b in all4)} clicks are of the right whale, {say(s, l, 100)} in 100 with {len(all4)} pairs of a whale and a microphone, at least {100 * less:.0f} without any one whale or microphone: {'held' if s >= .8 and l[0] >= .7 and less >= .8 else 'not held' if l[1] < .8 else 'undecided'}")


if __name__ == "__main__": main()
