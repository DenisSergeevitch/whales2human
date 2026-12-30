"""T-5016. Cost split on March vs other dates, with both ceilings."""
from fractions import Fraction as F
from pathlib import Path
from itertools import product
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from proof import DAY, intervals, panels, split_at, fmt


def scores(data, bans):
    import solve
    panel = solve.Panel(split_at(data, bans), "rejoin")
    k, _, joint = panel.run()
    other = [0]
    for i, row in panel.rows.items():
        if i != DAY:
            other = solve.cross(other, row, 306)
    first = panel.rows[DAY]
    out = [k]
    for cap in (303, 306):
        # At equal H take the fewest insertions, then fewest on day 4.
        val, cost, a = min((x+y, i+j, i) for i, x in enumerate(first[:cap+1])
                           if x is not None for j, y in enumerate(other[:cap+1-i])
                           if y is not None)
        x, y = first[a], other[cost-a]
        assert val == min(v for v in joint[:cap+1] if v is not None)
        out.append((a, cost-a, *(F(t, panel.unit) for t in (x, y, val))))
    return out


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    base, split, s01 = panels(*sys.argv[1:])
    W = intervals(base)
    assert intervals(split) == intervals(s01) == W
    old = {8, 11, 13, 16, 18, 20, 23}
    new = (old - {16}) | {30}
    C = {}
    for change in (False, True):
        print("ranks", *sorted(new if change else old))
        print("split March | split rest | threshold | cap | March n | rest n | March H | rest H | total")
        for a, b in product((0, 1), repeat=2):
            if change and a != b:
                continue
            def hybrid(d):
                return {**(d if b else base), DAY: (d if a else base)[DAY]}
            x = scores(hybrid(split), new if change else old)
            assert x == scores(hybrid(s01), new if change else old)
            C[change, a, b] = x
            for cap, row in zip((303, 306), x[1:]):
                print(a, b, x[0], cap, *row[:2], *map(fmt, row[2:]))
    for i, cap in enumerate((303, 306), 1):
        f = lambda a, b: C[False, a, b][i][-1]
        print("cap", cap, "March then rest", fmt(f(1,0)-f(0,0)), fmt(f(1,1)-f(1,0)))
        print("cap", cap, "rest then March", fmt(f(0,1)-f(0,0)), fmt(f(1,1)-f(0,1)))
    print("old ranks after both, reduce cap 306 to 303",
          fmt(C[False,1,1][1][-1]-C[False,1,1][2][-1]))


if __name__ == "__main__":
    main()
