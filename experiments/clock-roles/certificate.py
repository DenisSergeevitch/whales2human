"""Disprove extreme scores with horizontal travel limits, then give actual witnesses."""

from fractions import Fraction as F
from pathlib import Path
import sys
import json


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from kinematic import Fit, line_witness, rat, root_interval, weights_for
from movement import assemble
from observations import require
from bands import Limits, backtrack, extrema


def upper(solver, expr, scale):
    a, b = -6000 * scale, 6000 * scale

    def can(k):
        return solver.possible(expr >= rat(F(k, scale)))

    require(can(a) and not can(b), "invalid bisection bracket")
    while b - a > 1:
        mid = (a + b) // 2
        if can(mid):
            a = mid
        else:
            b = mid
    require(can(a) and not can(b), "outward rounding")
    return F(b, scale)


def verify_clock(events, shifts, ppm=50):
    rate = F(ppm, 10**6)
    for i, e in enumerate(events):
        t = shifts[e.key]
        require(abs(t) <= 1 + rate * abs(e.b - 43200), "anchor cone")
        if i:
            f = events[i - 1]
            require(abs(shifts[f.key] - t) <= rate * (e.b - f.b), "clock increments")


def report_lower(events, w, removed, bound):
    """All better scores imply a contraction that neither horizontal path can supply."""
    fit = Fit(events)
    p, q = [e for e in events if e.key in (removed - 1, removed + 1)]
    negative = {k: (-a, -b) for k, (a, b) in w.items()}
    fit.z.add(fit.condition(negative, -bound))
    require(fit.possible(), "unneeded speed refinement")
    require(not fit.possible(fit.a[p.key]) and not fit.possible(fit.a[q.key]), "check b/b")
    r = fit.ranges
    t = fit.errors
    U = upper(fit, r[q.key], 10**4)
    K = -upper(fit, r[q.key] - r[p.key], 10**4)
    E = upper(fit, t[q.key] - t[p.key], 10**7)
    require(K > 0 and U >= q.gap >= p.gap, "decreasing difference conditions")
    # Use asynchronous observation times. Rounding favours the rival throughout.
    allowed = root_interval((3 * (q.a - p.a)) ** 2 - (q.za - p.za) ** 2, True)
    allowed += root_interval((3 * (q.b - p.b + E)) ** 2 - (q.zb - p.zb) ** 2, True)
    required = root_interval((U + K) ** 2 - p.gap**2) - root_interval(U**2 - q.gap**2, True)
    require(required > allowed, "need stronger geometry")
    return {
        "infeasible_through": bound,
        "deficit_mm_rounded_down": int((required - allowed) * 1000),
        "necessary_b_then_b": True,
    }


def exhibit(events, w, removed, value):
    fit = Fit(events)
    neg = {k: (-a, -b) for k, (a, b) in w.items()}
    fit.z.add(fit.condition(neg, -value))
    # Stay near the greatest possible later range. Check the model independently.
    u = upper(fit, fit.ranges[removed + 1], 10000)
    require(fit.possible(fit.ranges[removed + 1] >= rat(u - F(1, 10000))), "witness")
    signs, shifts = fit.point()
    verify_clock(events, shifts)
    require(line_witness(events, signs, shifts, 3) is not None, "no constructive solution")
    require(sum(pair[int(signs[k] == -1)] for k, pair in w.items()) == value, "wrong score")
    return value


def threshold(events, w, lo, hi):
    def minimum(rate):
        return extrema(events, {"value": w}, Limits(ppm=rate), False)["value"][0]

    require(minimum(lo) > 0 and minimum(hi) <= 0, "threshold does not straddle zero")
    # A tighter range increment is only a search device. Check actual 3 m/s motion.
    for bound in (3, 2):
        score, signs, shifts = backtrack(events, w, -1, Limits(v=bound, ppm=hi))
        if score > 0:
            continue
        verify_clock(events, shifts, hi)
        require(score == sum(v[int(signs[k] == -1)] for k, v in w.items()), "witness score")
        if line_witness(events, signs, shifts, 3) is not None:
            return {
                "ppm_bounds": [str(lo), str(hi)],
                "positive_lower": minimum(lo),
                "nonpositive_attained": score,
                "track_speed_limit": 3,
                "search_speed": bound,
            }
    raise ValueError("no track at upper end")


def run(root):
    data = assemble(root)
    events = data[0]
    metrics = weights_for(data)
    w = metrics["all_R-S"]
    out = {}
    for removed, cut in ((30, -8), (31, -6)):
        sub = [e for e in events if e.key != removed]
        v = {k: x for k, x in w.items() if k != removed}
        require(all(x % 2 == 0 and y % 2 == 0 for x, y in v.values()), "parity")
        cert = report_lower(sub, v, removed, cut)
        cert["sharp_3d_minimum"] = exhibit(sub, v, removed, cut + 2)
        out[str(removed)] = cert
    for remove in [(), (30,), (31,), (30, 31), tuple(range(28, 33))]:
        v = {k: x for k, x in w.items() if k not in remove}
        label = "omit_" + ("_".join(map(str, remove)) or "none")
        out[label] = {}
        for lost in (False, True):
            sub = [e for e in events if not lost or e.key not in remove]
            answer = extrema(sub, {"objective": v})["objective"]
            track = []
            for sign in (-1, 1):
                score, who, shifts = backtrack(sub, v, sign)
                require(score == answer[int(sign == 1)], "DP score")
                require(score == sum(val[int(who[k] == -1)] for k, val in v.items()), "check score")
                verify_clock(sub, shifts)
                track.append(line_witness(sub, who, shifts, 3) is not None)
            out[label]["drop_both" if lost else "keep_times"] = {
                "relaxed": answer,
                "example": track,
            }
    limits = json.loads((HERE / "expected/leverage.json").read_text())["threshold"]
    out["rate"] = {
        name: threshold(events, metrics["all_" + name], *map(F, v["bracket"]))
        for name, v in limits.items()
    }
    return out


if __name__ == "__main__":
    print(json.dumps(run(Path(sys.argv[1])), indent=2, sort_keys=True))
