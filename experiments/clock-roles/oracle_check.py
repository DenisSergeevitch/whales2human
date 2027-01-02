"""Independent order and movement checks, with raw vectors, QR and linear constraints."""

from fractions import Fraction as F
from math import floor
import json
import sys
from pathlib import Path
import z3

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from independent import UNIT, ORIGIN, read_raw, find, independent_rows, refit, rat, check

SCALE = 10**6


def model(times, depths, runs, which, rho, physical):
    solver = z3.Solver()
    solver.set(timeout=45000)
    previous = None
    earlier = {}
    nominal = z3.Real("reference")
    if physical:
        solver.add(nominal >= -1, nominal <= 1)
    for k, run in enumerate(runs):
        if not physical and k not in which:
            continue
        i, j = run[0]
        x, b = F(times[0][i], UNIT), F(times[1][j], UNIT)
        e = z3.Real(f"e{k}")
        a = z3.Bool(f"early{k}")
        earlier[k] = a
        lag = rat(b - x) + e
        signed = z3.If(a, lag, -lag)
        solver.add(signed >= rat(F(-1, 50)))
        r = z3.Real(f"range{k}")
        if physical:
            solver.add(r >= rat(abs(F(depths[0][i]) - F(depths[1][j]))))
            solver.add(z3.Abs(r - 1500 * signed) <= 30)
            solver.add(z3.Abs(e - nominal) <= rat(rho * abs(b - 43200)))
        if previous:
            t, u, v, w = previous
            check(t < x and u < b, "time order")
            solver.add(z3.Abs(e - v) <= rat(rho * (b - u)))
            if physical:
                solver.add(z3.Abs(r - w) <= rat(3 * ((x - t) + (1 + rho) * (b - u))))
        previous = x, b, e, r
    return solver, earlier


def solve(times, depths, runs, costs, rho, physical):
    s, a = model(times, depths, runs, costs, rho, physical)
    base = 0
    stack = []
    for k, (c, d) in costs.items():
        base += min(c, d)
        if c != d:
            stack.append((a[k] if c > d else z3.Not(a[k]), abs(c - d)))

    def enough(n):
        pred = z3.PbGe(stack, max(0, n - base))
        v = s.check(pred)
        check(v != z3.unknown, "timeout")
        return v == z3.sat

    lo = base
    hi = 1 + sum(max(c, d) for c, d in costs.values())
    check(enough(lo), "empty")
    while lo + 1 < hi:
        m = (lo + hi) // 2
        if enough(m):
            lo = m
        else:
            hi = m
    check(not enough(hi) and enough(lo), "optimum")
    v = s.model()
    check(
        lo == sum(c if z3.is_true(v.eval(a[k])) else d for k, (c, d) in costs.items()), "arithmetic"
    )
    return lo


def run(root):
    times, depths, series = read_raw(root)
    runs = find(times)
    rows = independent_rows(times, series)
    predictions = refit(rows)
    gain = {}
    for k, r in enumerate(runs):
        i, j = r[11]
        due = max(F(times[0][i], UNIT), F(times[1][j], UNIT)) + ORIGIN + 10
        ids = [n for n, x in enumerate(rows) if due <= x.clock < due + 60]
        if not ids:
            continue
        check(len(ids) == 2 and [rows[i].tag for i in ids] == [0, 1], "two distinct views")
        gain[k] = tuple(floor(SCALE * (F(predictions[i]) - rows[i].y) ** 2) for i in reversed(ids))
    check(len(gain) == 44, "paired opportunities")
    n = len(rows)
    out = {}
    for is_physical in (False, True):
        for ppm in (50, 100):
            num = solve(times, depths, runs, gain, F(ppm, 10**6), is_physical)
            # One tick per chosen loss for quantization, plus the QR discrepancy bound.
            q = F(num, n * SCALE)
            allowance = F(len(gain), n) * (F(1, SCALE) + F(2, 10**7))
            tag = ("motion" if is_physical else "order") + str(ppm)
            out[tag] = {
                "floor_sum": num,
                "lower": float(q - allowance),
                "upper": float(q + allowance),
            }
            print(tag, num, file=sys.stderr, flush=True)
    first = json.loads((HERE / "expected/budget.json").read_text())
    simple = json.loads((HERE / "expected/order.json").read_text())
    for ppm in ("50", "100"):
        for kind, point in [
            ("order", simple["cases"]["order"][ppm]["activity"][2]),
            ("motion", first["activity"]["first"][ppm]["perfect"]["max_gain_upper"]),
        ]:
            v = out[kind + ppm]
            check(v["lower"] <= point <= v["upper"], "independent oracle disagrees")
    return out


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1])), sort_keys=True, indent=2))
