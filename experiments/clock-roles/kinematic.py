"""A joint range and clock check. All SAT calls use exact linear arithmetic."""

import json
from fractions import Fraction as F
from math import isqrt
from pathlib import Path
import sys
import z3

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from observations import require
from clocks import A, B
from movement import assemble, objectives

RATE = F(1, 20000)
REF = 43200
C = 1500
H = 30


def rat(x):
    x = F(x)
    return z3.Q(x.numerator, x.denominator)


def predicate(z, lower, upper):
    return z3.And(z >= lower, z <= upper)


def distance_interval(lag, c, h):
    speeds = c if isinstance(c, tuple) else (c, c)
    low, high = sorted(k * lag for k in speeds)
    return low - h, high + h


def inside(distance, lag, c, h):
    low, high = distance_interval(lag, c, h)
    return low <= distance <= high


class Fit:
    def __init__(self, events, speed=3, linear=False, c=C, h=H, rate=RATE):
        self.c = c if isinstance(c, tuple) else (c, c)
        self.h = h
        self.rate = rate
        self.events = events
        self.speed = speed
        self.linear = linear
        self.z = z3.Solver()
        self.z.set(timeout=20000)
        self.a = {e.key: z3.Bool(f"a{e.key}") for e in events}
        self.errors = {e.key: z3.Real(f"d{e.key}") for e in events}
        self.ranges = {e.key: z3.Real(f"r{e.key}") for e in events}
        bias = z3.Real("bias")
        self.z.add(predicate(bias, -1, 1))
        if linear:
            slope = z3.Real("slope")
            self.z.add(predicate(slope, rat(-rate), rat(rate)))
            for e in events:
                self.z.add(self.errors[e.key] == bias + slope * rat(e.b - REF))
        else:
            ticks = sorted(
                [(e.b, self.errors[e.key]) for e in events] + [(F(REF), bias)], key=lambda p: p[0]
            )
            for (x, t), (y, u) in zip(ticks, ticks[1:]):
                dx = rat(rate * (y - x))
                self.z.add(predicate(t - u, -dx, dx))
        for e in events:
            r = self.ranges[e.key]
            lag = rat(e.delay) + self.errors[e.key]
            lo, hi = self.c

            def compatible(q):
                if lo == hi:
                    return predicate(r - lo * q, -h, h)
                return z3.Or(
                    predicate(r, lo * q - h, hi * q + h), predicate(r, hi * q - h, lo * q + h)
                )

            self.z.add(
                r >= rat(e.gap),
                z3.Implies(self.a[e.key], compatible(lag)),
                z3.Implies(z3.Not(self.a[e.key]), compatible(-lag)),
            )
        if speed is not None:
            require(
                all(f.a > e.a and f.b > e.b for e, f in zip(events, events[1:])),
                "range reduction needs common ordering",
            )
            for e, f in zip(events, events[1:]):
                lim = rat(speed * ((f.a - e.a) + (1 + rate) * (f.b - e.b)))
                self.z.add(predicate(self.ranges[f.key] - self.ranges[e.key], -lim, lim))

    def possible(self, *assume):
        v = self.z.check(*assume)
        if v == z3.unknown:
            raise RuntimeError("incomplete SAT check: " + self.z.reason_unknown())
        return v == z3.sat

    def point(self):
        model = self.z.model()
        signs = {k: A if z3.is_true(model.eval(b)) else B for k, b in self.a.items()}
        shifts = {k: model.eval(z).as_fraction() for k, z in self.errors.items()}
        radii = {k: model.eval(z).as_fraction() for k, z in self.ranges.items()}
        # Recheck every pair, including the redundant nonconsecutive inequalities.
        slope = None
        for j, e in enumerate(self.events):
            k = e.key
            require(abs(shifts[k]) <= 1 + self.rate * abs(e.b - REF), "bias")
            require(
                radii[k] >= e.gap
                and inside(radii[k], signs[k] * (e.delay + shifts[k]), self.c, self.h),
                "direct pulse slack",
            )
            for f in self.events[:j]:
                i = f.key
                require(abs(shifts[k] - shifts[i]) <= self.rate * abs(e.b - f.b), "clock speed")
                if self.linear:
                    s = (shifts[k] - shifts[i]) / (e.b - f.b)
                    if slope is None:
                        slope = s
                    require(s == slope and abs(shifts[k] - s * (e.b - REF)) <= 1, "common slope")
                if self.speed is not None:
                    require(
                        abs(radii[k] - radii[i])
                        <= self.speed * (abs(e.a - f.a) + (1 + self.rate) * abs(e.b - f.b)),
                        "range speed",
                    )
        return signs, shifts

    def forcing(self):
        return {
            k: (0 if pos and neg else A if pos else B)
            for k, v in self.a.items()
            for pos, neg in [(self.possible(v), self.possible(z3.Not(v)))]
        }

    def condition(self, weights, score):
        base = sum(min(a, b) for a, b in weights.values())
        terms = [
            (self.a[k] if a > b else z3.Not(self.a[k]), abs(a - b))
            for k, (a, b) in weights.items()
            if a != b
        ]
        if score <= base:
            return z3.BoolVal(True)
        if not terms:
            return z3.BoolVal(False)
        return z3.PbGe(terms, int(score - base))

    def best(self, weights):
        lo = sum(min(a, b) for a, b in weights.values())
        hi = sum(max(a, b) for a, b in weights.values())
        while lo < hi:
            m = (lo + hi + 1) // 2
            if self.possible(self.condition(weights, m)):
                lo = m
            else:
                hi = m - 1
        require(not self.possible(self.condition(weights, lo + 1)), "outer bound")
        require(self.possible(self.condition(weights, lo)), "no witness")
        signs, shifts = self.point()
        require(lo == sum(w[int(signs[k] == B)] for k, w in weights.items()), "optimum value")
        return lo, signs, shifts

    def span(self, weights):
        wins = []
        for d in (-1, 1):
            val, s, e = self.best({k: (d * a, d * b) for k, (a, b) in weights.items()})
            wins.append((d * val, s, e))
        return wins


def root_interval(q, ceil=False, unit=10**8):
    """Inner bound by directed integer rounding in metres."""
    if q < 0:
        return None
    z = q * unit**2
    k = isqrt(z.numerator // z.denominator)
    return F(k + int(ceil and k * k < z), unit)


def line_witness(events, signs, shifts, v, sound=C, slack=H):
    """Try a line in the horizontal plane, using true elapsed times on each tag."""
    intervals = []
    budget = []
    prior = None
    for e in events:
        k = e.key
        lo, hi = distance_interval(signs[k] * (e.delay + shifts[k]), sound, slack)
        lo = max(lo, e.gap)
        require(hi >= lo, "clock witness")
        lower = root_interval(lo * lo - e.gap**2, True)
        upper = root_interval(hi * hi - e.gap**2)
        if prior is not None:
            length = v * (e.a - prior.a)
            other = v * (e.b - prior.b + shifts[k] - shifts[prior.key])
            a = root_interval(length**2 - (e.za - prior.za) ** 2)
            b = root_interval(other**2 - (e.zb - prior.zb) ** 2)
            if a is None or b is None:
                return None
            budget.append((a, b))
            lower = max(lower, intervals[-1][0] - a - b)
            upper = min(upper, intervals[-1][1] + a + b)
        if upper < lower:
            return None
        intervals.append((lower, upper))
        prior = e
    h = [intervals[-1][0]]
    for x, y in reversed(intervals[:-1]):
        h.append(min(max(h[-1], x), y))
    h.reverse()
    pos = [(F(0), h[0])]
    for i, (a, b) in enumerate(budget):
        delta = h[i + 1] - h[i]
        dx = -min(a, max(-a, delta))
        dy = dx + delta
        require(abs(dx) <= a and abs(dy) <= b, "horizontal budget")
        x, y = pos[-1]
        pos.append((x + dx, y + dy))
    verify_line(events, signs, shifts, v, pos, sound, slack)
    return pos


def verify_line(events, signs, shifts, v, pos, sound=C, slack=H):
    """Direct squared inequalities, independent of the interval construction."""
    for i, e in enumerate(events):
        t = shifts[e.key]
        low, high = distance_interval(signs[e.key] * (e.delay + t), sound, slack)
        x, y = pos[i]
        require(
            high >= 0 and max(low, 0) ** 2 <= (x - y) ** 2 + (e.za - e.zb) ** 2 <= high**2,
            "three-dimensional direct distance",
        )
        if i:
            p = events[i - 1]
            a, b = pos[i - 1]
            require((e.za - p.za) ** 2 + (x - a) ** 2 <= (v * (e.a - p.a)) ** 2, "a movement")
            require(
                (e.zb - p.zb) ** 2 + (y - b) ** 2 <= (v * (e.b - p.b + t - shifts[p.key])) ** 2,
                "b movement",
            )


def weights_for(data):
    _, pairs, panels, _, _, both, first, initial = data
    metrics = {}
    for name, votes in [("named", both), ("first", first), ("retained", initial)]:
        metrics[name] = {k: (int(s == A), int(s == B)) for k, s in votes.items() if s}
    for group in ("initial", "all"):
        cols = objectives(pairs, panels[group])
        for key in ["R", "R-S", "difference_in_differences"]:
            metrics[group + "_" + key] = cols[key]
    return metrics


def realize(events, weights, speed, linear, point, sense):
    # A solver is free to return a different clock on an optimal face. If this
    # one misses the horizontal test, try an independent path to the *same*
    # bound. Free drift is not an admissible witness for an affine fit.
    score, signs, shifts = point
    if line_witness(events, signs, shifts, speed) is not None:
        return True
    if linear:
        return False
    from bands import Limits, backtrack

    alt, labels, corrections = backtrack(events, weights, sense, Limits(v=speed))
    require(alt == score, "second method changed optimum")
    require(
        sum(w[int(labels[k] == B)] for k, w in weights.items()) == score, "second witness value"
    )
    for i, e in enumerate(events):
        require(abs(corrections[e.key]) <= 1 + RATE * abs(e.b - REF), "second clock anchor")
        if i:
            p = events[i - 1]
            require(
                abs(corrections[e.key] - corrections[p.key]) <= RATE * (e.b - p.b),
                "second clock rate",
            )
    return line_witness(events, labels, corrections, speed) is not None


def solve(data, speed, linear):
    events = data[0]
    f = Fit(events, speed, linear)
    if not f.possible():
        core = events.copy()
        for e in events:
            reduced = [z for z in core if z.key != e.key]
            if not Fit(reduced, speed, linear).possible():
                core = reduced
        return {"infeasible_subset": [e.key for e in core]}
    force = f.forcing()
    obj = weights_for(data)
    result = {
        "roles": [list(force.values()).count(i) for i in (A, B, 0)],
        "forced": {str(k): s for k, s in force.items() if s},
    }
    for name, weights in obj.items():
        wins = f.span(weights)
        result[name] = {
            "bounds": [v for v, _, _ in wins],
            "line_witness": [
                realize(events, weights, speed, linear, point, sense)
                for point, sense in zip(wins, (-1, 1), strict=True)
            ],
        }
        print(
            speed, "linear" if linear else "free", name, result[name], file=sys.stderr, flush=True
        )
    return result


if __name__ == "__main__":
    data = assemble(Path(sys.argv[1]))
    output = {}
    for v in (3, 2, 5):
        for a in (False, True):
            output[f"speed_{v}_" + ("affine" if a else "free")] = solve(data, v, a)
    print(json.dumps(output, indent=2, sort_keys=True))
