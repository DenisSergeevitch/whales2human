"""Same raw clocks, arbitrary window-specific couplings. See the map proof."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from enclose import S, TICKS, cdf, ticks
from reproduce import generate, readers, setup


def segment(f, g, df, dg):
    """Strict upper bounds on G-F and F-G over a constant-rate segment.

    A CDF with hazard increment h over a unit interval has curvature in
    [-h**2, 0]. It lies above its chord and at most h**2/8 above it.
    Apply this after subdivision. Keep hazard increments and endpoints exact.
    """
    n = 1
    while 32*max(df, dg) > n*TICKS**2:
        n *= 2
    assert df % n == dg % n == 0
    lower_g = upper_g = upper_f = -S
    for j in range(n+1):
        a, b = cdf(f + j*(df//n))
        x, y = cdf(g + j*(dg//n))
        upper_g = max(upper_g, y-a)
        upper_f = max(upper_f, b-x)
        lower_g = max(lower_g, x-b)
    pad = (S+8191)//8192 + 1
    return upper_g+pad, upper_f+pad, lower_g


def bounds(t, rates, joined):
    t = list(map(ticks, t))
    assert t[0] == 0 and t[-1] == 15*TICKS and 3*TICKS in t
    assert len(rates) == 2 and all(len(r) == len(t)-1 for r in rates)
    cutoff = 3*TICKS if joined else 0
    f = g = early = over = under = universal = 0
    end_w = lo = hi = 0
    for start, end, rw, rc in zip(t, t[1:], *rates):
        assert end > start
        # A positive mass of simultaneous finite starts on a translated
        # rank interval would require equal, positive densities throughout
        # a time segment, hence equal rates and equal starting hazards.
        assert not (rw == rc and rw > 0 and f == g)
        df, dg = (end-start)*ticks(rw), (end-start)*ticks(rc)
        d, a, lower = segment(f, g, df, dg)
        f += df
        g += dg
        if end <= cutoff:
            early = max(early, d)
            universal = max(universal, lower)
            if end == cutoff:
                end_w = cdf(f)[1]
                lo, hi = cdf(g)
        else:
            over, under = max(over, d), max(under, a)
    w, W = cdf(f)
    c, C = cdf(g)
    assert max(w, c) > 0
    # Optional diagnostic: the earlier marginal-only lower bound using
    # endpoints and subdivisions. This does not enter the corner test.
    universal = universal*S // min(S, W+C)

    def up(x, denominator):
        return (x*S + denominator-1) // denominator

    for boost in ([0, S//20] if joined else [0]):
        q, Q = min(lo, early+boost), min(hi, early+boost)
        denom = max(c, min(S, w+q))
        early_min, early_max = min(q, S-end_w), up(Q, denom)
        # q+p=min(q+c-g,max(q,D)). Substitute outer endpoints.
        total_max_low = up(min(Q+C-lo, max(Q, over)), denom)
        k = max(0, min(c-hi, S-Q-hi-under))
        total_min_high = early_min+k
        yield early_min, early_max, total_max_low, total_min_high, universal


def report(args, temp, name):
    from score import rates
    # Rows: low early, high early, plain. Columns: two early and two
    # total bounds, then the old lower bound. Unit: 1/S expected wins.
    data = [[[0]*5 for _ in range(3)] for _ in range(2)]
    observed = [0, 0, 0]
    for case, clock, _, second in readers(args, temp, name):
        observed[0 if case.cue else 2] += case.y
        observed[1] += case.cue * case.y * int(case.next.t <= case.t+4)
        for rows, (t, hz) in zip(data, [rates(case, clock), (second[0], second[1].T)]):
            for index, row in enumerate(bounds(t, hz, case.cue), 0 if case.cue else 2):
                for j, x in enumerate(row):
                    rows[index][j] += x
    assert observed == [100, 41, 326]
    for reader, (low, high, plain) in zip("AB", data):
        # Both low-total maps must stay below, both high-total maps above.
        sides = [low[1], high[0], max(low[2], high[2]), min(low[3], high[3]),
                 plain[2], plain[3]]
        passed = all(sides[i] < S*goal < sides[i+1]
                     for i, goal in zip((0, 2, 4), (41, 100, 326)))
        print(name, reader, *sides, low[4], "enclosed" if passed else "unresolved", flush=True)


def main():
    args = setup()
    print("version reader early_low_max early_high_min joined_low_max joined_high_min"
          " plain_low_max plain_high_min marginal_floor verdict (x1e15)")
    with TemporaryDirectory() as directory:
        temp = Path(directory)
        for name in generate(args, temp):
            if name in ("both", "s01-time"):
                report(args, temp, name)


if __name__ == "__main__":
    main()
