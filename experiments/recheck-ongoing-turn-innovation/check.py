"""Recount cutoffs, angular displacements and final contrasts on the pinned inputs."""

import argparse
import json
import math
from fractions import Fraction
from pathlib import Path
import runpy
from statistics import mean

method = runpy.run_path(str(Path(__file__).with_name("score.py")))
np = method["np"]


class CheckSensor:
    def __init__(self, head, pitch, depth, lower, upper):
        self.head, self.pitch, self.depth = head, pitch, depth
        self.lower, self.upper = lower, upper

    def steps(self, lo, hi):
        for i in range(lo, hi):
            angle = math.radians(self.head[i + 1] - self.head[i])
            yield math.degrees(math.atan2(math.sin(angle), math.cos(angle)))

    def delta(self, lo, hi):
        return math.fsum(self.steps(lo, hi))

    def bad_window(self, lo, hi):
        if lo < self.lower or hi >= min(len(self.depth), self.upper):
            return "bound"
        points = range(lo, hi + 1)
        if any(not math.isfinite(field[i]) for field in (self.depth, self.head, self.pitch) for i in points):
            return "nonfinite"
        if any(self.depth[i] < 2 or abs(self.pitch[i]) > 45 for i in points):
            return "posture"
        if any(abs(self.depth[i + 1] - self.depth[i]) > 1 for i in range(lo, hi)):
            return "step"
        if any(abs(step) > 15 for step in self.steps(lo, hi)):
            return "step"
        return None

    def residual(self, k, j, sign):
        w = k - 5
        rates = [2 * sign * self.delta(w - 30 + i * 5, w - 25 + i * 5) for i in range(6)]
        # Center at the mean bin midpoint, -1.5 s.
        weights = [-1.25, -0.75, -0.25, 0.25, 0.75, 1.25]
        rate = math.fsum(rates) / 6
        slope = math.fsum(x * y for x, y in zip(weights, rates)) / 4.375
        left, right = (j + 5 - w) / 10, (j + 30 - w) / 10
        predicted = 2.5 * rate + slope * ((right + 1.5) ** 2 - (left + 1.5) ** 2) / 2
        observed = sign * self.delta(j + 5, j + 30)
        return observed, observed - predicted, observed - 2.5 * rate


def ticks(first, third):
    start = Fraction(first) * 10
    end = Fraction(third) * 10
    return start.numerator // start.denominator, -(-end.numerator // end.denominator)


def close(a, b):
    if isinstance(a, dict):
        return isinstance(b, dict) and a.keys() == b.keys() and all(close(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return isinstance(b, (list, tuple)) and len(a) == len(b) and all(close(x, y) for x, y in zip(a, b))
    if isinstance(a, float) and isinstance(b, (float, int)):
        return math.isclose(a, b, rel_tol=0, abs_tol=1e-8)
    return a == b


def known_answers():
    times = (np.arange(240) - 100) / 10
    pitch = np.zeros(len(times))
    depth = np.full(len(times), 25)
    trajectories = (3 * times, 3 * times + 0.18 * times ** 2,
                    3 * times + 2 * np.maximum(times - 0.4, 0))
    expected = (0, 0, 5)
    for sensor in (method["Sensor"], CheckSensor):
        for trajectory, truth in zip(trajectories, expected):
            plain = sensor(trajectory, pitch, depth, 0, len(times))
            crossing = sensor((trajectory + 179 + 180) % 360 - 180, pitch, depth, 0, len(times))
            assert close(plain.residual(100, 104, 1), crossing.residual(100, 104, 1))
            assert close(plain.residual(100, 104, 1)[1], truth)
        original = trajectories[0]
        changed = original.copy()
        changed += 2 * np.maximum(times + 0.5, 0)
        first = sensor(original, pitch, depth, 0, len(times))
        second = sensor(changed, pitch, depth, 0, len(times))
        first_history = method["history"](first, 10, 100, 104, (1, 1))
        second_history = method["history"](second, 10, 100, 104, (1, 1))
        assert first_history == second_history and first_history[0] is not None
        assert not close(first.residual(100, 104, 1), second.residual(100, 104, 1))
    dec = method["Decimal"]
    assert ticks(dec("3.899"), dec("3.900")) == (38, 39)
    assert ticks(dec("3.900"), dec("3.901")) == (39, 40)
    mark = method["Mark"]
    for t, blocked in ((dec("3.9"), True), (dec("4.0"), False)):
        listing = method["Listing"]([mark(2, "x", t, 0, 2, 0, 1, (), (t,))])
        assert listing.collision(dec("3.7"), 39) is blocked
        assert listing.counts("x", dec("3.7")) == (0, 0)
    print("Synthetic trajectory, wrap, tick and boundary checks passed.")


def recount(cases):
    scored = {}
    for date, decisions in cases.items():
        rows = [row for row in decisions if row["reason"] == "scored"]
        if not rows:
            continue
        after = mean(r["nominal"][0][1] - r["nominal"][1][1] for r in rows)
        lead = mean(r["nominal"][0][3] - r["nominal"][1][3] for r in rows)
        scored[date] = (len(rows), after, lead)
    return scored


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("annotation", nargs="?", type=Path)
    parser.add_argument("sensors", nargs="?", type=Path)
    parser.add_argument("--compare-cases", type=Path, help="Private optional output from score.py")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    known_answers()
    if args.self_test:
        return
    if args.annotation is None or args.sensors is None:
        parser.error("Supply the two pinned inputs, or run --self-test")
    verified = method["run"](args.annotation, args.sensors, CheckSensor, ticks)
    if args.compare_cases:
        initial = json.loads(args.compare_cases.read_text(encoding="utf-8"))
    else:
        initial = method["run"](args.annotation, args.sensors)
    for date, rows in verified.items():
        if len(rows) != len(initial[date]):
            raise AssertionError(f"Decision count mismatch on {date}")
        for a, b in zip(rows, initial[date]):
            if not close(a, b):
                raise AssertionError(f"Decision mismatch on {date}, annotation row {a['line']}")
    summary = method["summarize"](verified)
    counts = recount(verified)
    for date, (count, after, lead) in counts.items():
        reported = summary["daily"][date]
        assert count == reported["n"] and close(after, reported["trend"]) and close(lead, reported["lead"])
    assert sum(value[0] for value in counts.values()) == summary["scored_pairs"]
    expected_supported = [date for date in sorted(counts) if counts[date][0] >= 5]
    assert expected_supported == summary["supported_dates"]
    if counts:
        assert close(mean(value[1] for value in counts.values()), summary["descriptive_all_dates"]["trend"])
    print(f"Verified {sum(map(len, verified.values()))} decisions, {summary['scored_pairs']} pairs, "
          f"{len(expected_supported)} supported dates, verdict {summary['verdict']}.")


if __name__ == "__main__":
    main()
