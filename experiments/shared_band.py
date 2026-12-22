"""Exact clock feasibility for T-507, see shared-band-plan.md."""
import argparse
import itertools
import runpy
from pathlib import Path

prior = runpy.run_path(str(Path(__file__).with_name("shared_span.py")))
S = prior["S"]
UNIT = S*10**6  # units per metre, including the ppm denominator


def geometry(events, ppm):
    x = [lag*1500*10**6 for _, lag, *_ in events]
    t = [stamp*1500*ppm for stamp, *_ in events]
    excess = max(abs(x[i]-x[j])-(t[i]-t[j])
                 for i in range(len(x)) for j in range(i+1))
    return x, t, excess


def clock(geom, width):
    """Propagate reachable intervals for twice the clock correction in distance units."""
    x, t, excess = geom
    twice_radius = max(width, excess-width)
    history = []
    for i, v in enumerate(x):
        step = 2*(t[i]-t[i-1]) if i else 0
        allowed = [(2*v+r-width, 2*v+r+width) for r in (-twice_radius, twice_radius)]
        if not i:
            history.append(allowed)
            continue
        new = []
        for lo, hi in allowed:
            for a, b in history[-1]:
                left, right = max(lo, a-step), min(hi, b+step)
                if left <= right:
                    if new and new[-1][1] >= left:
                        new[-1] = new[-1][0], max(new[-1][1], right)
                    else:
                        new.append((left, right))
        if not new:
            return None
        history.append(new)
    witness = [history[-1][0][0]]
    for i in range(len(x)-2, -1, -1):
        step = 2*(t[i+1]-t[i])
        z = witness[-1]
        witness.append(next(max(a, z-step) for a, b in history[i]
                            if max(a, z-step) <= min(b, z+step)))
    witness.reverse()
    assert all(abs(b-a) <= 2*(v-u) for a, b, u, v in zip(witness, witness[1:], t, t[1:]))
    folded = [abs(2*v-z) for v, z in zip(x, witness)]
    assert min(folded) >= twice_radius-width and max(folded) <= twice_radius+width
    return witness


def solve(geom):
    low, high = -1, geom[2]  # lower endpoint is infeasible
    while high-low > 1:
        mid = (low+high)//2
        if clock(geom, mid) is None:
            low = mid
        else:
            high = mid
    witness = clock(geom, high)
    assert witness is not None and (not high or clock(geom, low) is None)
    return high, witness


def selftest():
    """Enumerate signs on small samples, optimizing the common radius by pairs."""
    # One fixed separation of 1875 m, alternating emitters, signed span 3750 m.
    assert solve(([1875, -1875, 1875], [0, 0, 0], 3750))[0] == 0
    count = 0
    for x in itertools.product((-7, -1, 2, 8), repeat=4):
        for t in ([0]*4, [0, 1, 3, 5]):
            pairs = [(i, j) for i in range(4) for j in range(i)]
            excess = max(0, max(abs(x[i]-x[j])-t[i]+t[j] for i, j in pairs))
            widths = []
            for s in itertools.product((-1, 1), repeat=4):
                same, upper, lower = [0], [], []
                for i, j in pairs:
                    v, dt = x[i]-x[j], t[i]-t[j]
                    if s[i] == s[j]:
                        same.append(abs(v)-dt)
                    else:
                        upper.append(s[i]*v+dt)
                        lower.append(s[i]*v-dt)
                w = max(same)
                if upper and min(upper) < 0:
                    continue  # impossible order even at zero minimum range
                if upper:
                    w = max(w, (max(lower)-min(upper)+1)//2)
                widths.append(w)
            assert solve((x, t, excess))[0] == min(widths)
            count += 1
    print("fixed switch and exhaustive sign checks passed", count)


def contamination(target, control, longer):
    """Sensitivity to individual mismatches, holding the rate cap at 50 ppm."""
    for ppm in (10, 50):
        x, t, _ = geometry(control, ppm)
        pair = max((abs(x[i]-x[j])-t[i]+t[j], j+1, i+1)
                   for i in range(len(x)) for j in range(i))
        print("248 limiting pair, ppm, tolerance (m)", pair[1:], ppm, pair[0]/(2*UNIT))
    x, t, excess = geometry(target, 50)
    _, proof = solve((x, t, excess))
    y = [abs(2*v-c) for v, c in zip(x, proof)]
    print("witness max adjacent step (m/s), run numbers", max(
        (max(0, abs(y[i]-y[i-1])-120*UNIT)/(2*UNIT)*S/(target[i][0]-target[i-1][0]),
         i, i+1) for i in range(1, len(target))))
    for i, j in [(42, 45), (74, 42), (74, 58), (74, 85), (58, 42)]:
        print("ordered pair, signed difference minus drift (m)", i, j,
              (x[i-1]-x[j-1]-abs(t[i-1]-t[j-1]))/UNIT)
    for ids in [(42, 45), (42, 45, 58, 74, 85)]:
        subset = [target[i-1] for i in ids]
        width = solve(geometry(subset, 50))[0]
        print("review subset, folded width (m)", ids, width/UNIT)
        assert width == (0 if len(ids) == 2 else solve((x, t, excess))[0])
    print("74 to 75 elapsed seconds", (target[74][0]-target[73][0])/S)
    rolling = []
    for i, row in enumerate(target):
        end = next((j for j, r in enumerate(target) if r[0] >= row[0]+3600*S), len(target))
        w = solve(geometry(target[:i]+target[end:], 50))[0]
        rolling.append((max(0, w-60*UNIT)/UNIT, i+1, end))
    print("sliding hour, at most 1 km, total, weakest (m, first, last)",
          sum(w <= 1000 for w, _, _ in rolling), len(rolling), min(rolling))
    ids = range(len(target))
    pairs = sorted(((abs(x[i]-x[j])-t[i]+t[j], j, i) for i in ids for j in range(i)),
                   reverse=True)
    for k in (2, 3):
        count = total = 0
        for skip in itertools.combinations(ids, k):
            total += 1
            peak = next(v for v, i, j in pairs if i not in skip and j not in skip)
            subset = ([x[i] for i in ids if i not in skip],
                      [t[i] for i in ids if i not in skip], peak)
            if clock(subset, 1060*UNIT) is not None:
                if count == 0:
                    print("first successful deletion, width (m)", [r+1 for r in skip],
                          max(0, solve(subset)[0]/UNIT-60))
                count += 1
        print("remove, at most 1000 m, total", k, count, total)
        if count:
            break
    h = [(r[0]//S+prior["START"][241])//3600 for r in longer]
    print("12 gaps full width (m)", max(0, solve(geometry(longer, 50))[0]/UNIT-60))
    print("12 gaps weakest width (m), hour", min(
        (max(0, solve(geometry([r for r, a in zip(longer, h) if a != v], 50))[0]/UNIT-60), v)
        for v in set(h)))


def main(path, details):
    selftest()
    series = prior["read"](path)
    target, control = [prior["match"](*series[d], offset*S)[0]
                       for d, offset in [(241, 4230), (248, 6586)]]
    hours = [(r[0]//S+prior["START"][241])//3600 for r in target]
    for ppm in (0, 10, 50):
        tolerance = geometry(control, ppm)[2]/(2*UNIT)
        geom = geometry(target, ppm)
        w, proof = solve(geom)
        required = max(0, w-60*UNIT)
        print(ppm, "ppm. 248 zero-range tolerance (m)", tolerance)
        print("241 folded width, range lower and upper (m)",
              w/UNIT, max(0, required-1)/UNIT, required/UNIT)
        if details:
            for i, (x, c) in enumerate(zip(geom[0], proof), 1):
                print("run, feasible correction (s), folded (m)", i,
                      c/(2*UNIT*1500), abs(2*x-c)/(2*UNIT))
        if ppm:
            drop = {}
            for h in sorted(set(hours)):
                keep = [r for r, a in zip(target, hours) if a != h]
                drop[h] = max(0, solve(geometry(keep, ppm))[0]-60*UNIT)/UNIT
            print("hour omission widths (m)", drop)
            print("weakest hour, width", min(drop, key=drop.get), min(drop.values()))
        print("2000 m required", required >= 2000*UNIT)
    print("inconclusive" if tolerance > 30 else "passes" if required >= 1000*UNIT else "fails")
    contamination(target, control, prior["match"](*series[241], 4230*S, 12)[0])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    main(args.input, args.details)
