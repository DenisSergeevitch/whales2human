"""Exploratory widening after seeing the two main results."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare import delta, show
from one import NARROW, WIDE, fixed, load, f, ROOT


def bounds(pad):
    return max(NARROW[0]-pad, WIDE[0]), min(NARROW[1]+pad, WIDE[1])


def report(tags, pad):
    p = fixed(tags, bounds(pad))
    z = f.summarize(f.evaluate(p), True)
    passed = all(v for k, v in z["gates"].items() if k != "stricter")
    return (len(p.y), z["pooled"]["positive"], z["equal"]["pct"], int(passed))


def run(tags):
    rows = [report(tags, k*1000) for k in range(104)]
    print("integer additions on both sides clipped to wide, seconds, count, starts, saving pct range, passes")
    # Old 259a lag 43 s can lose 13 s before reaching the 30 s
    # cutoff. Old 259b lag 70 s can lose 40 s, then another 60 s.
    for a, b in [(0, 13), (14, 40), (41, 100), (101, 103)]:
        seq = rows[a:b+1]
        assert len({r[:2] for r in seq}) == 1
        g = [r[2] for r in seq]
        print(a, b, *seq[0][:2], f"{min(g):+.8f}", f"{max(g):+.8f}", sum(r[3] for r in seq))
    print("boundary ms, count, starts, saving pct, pass")
    for sec in (13, 40, 100):
        for k in range(sec*1000-1, sec*1000+2):
            n, y, g, ok = report(tags, k)
            print(k, n, y, f"{g:+.8f}", ok)
    print("extra comparison, 40000 ms minus 40001 ms")
    show([delta(*(fixed(tags, bounds(x), rotate=False) for x in (40000, 40001)))])


if __name__ == "__main__":
    run(load(Path(sys.argv[1]), ROOT))
