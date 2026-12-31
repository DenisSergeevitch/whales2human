"""Independent rational validation of the supplied smooth witnesses."""

import csv
import itertools
import sys
from fractions import Fraction as Q
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
if len(sys.argv) != 2:
    raise SystemExit("Usage: python -IB verify.py OUTPUT_DIRECTORY")
STATS = Path(__file__).with_name("may-bend-input.tsv")
DATA = Path(sys.argv[1])
C, V, A, E = Q(1450), Q(5), Q(5), Q(1, 2000)
ORIGINS = {"R": Q(30) / C, "S": Q(60) / C}


def load():
    with STATS.open(newline="") as f:
        stats = {
            (r["site"], int(r["opening"])): {k: int(v) for k, v in r.items() if k != "site"}
            for r in csv.DictReader(f, delimiter="\t")
        }
    with (DATA / "may-smooth-arcs.tsv").open(newline="") as f:
        arcs = {}
        for r in csv.DictReader(f, delimiter="\t"):
            arcs.setdefault((r["model"], r["actor"]), {})[int(r["arc"])] = tuple(
                Q(r[k]) for k in ("start", "end", "x", "v", "a")
            )
    with (DATA / "may-smooth-events.tsv").open(newline="") as f:
        events = {
            (r["model"], int(r["opening"]), int(r["mark"])): tuple(
                Q(r[k]) for k in ("emission", "R", "S")
            )
            for r in csv.DictReader(f, delimiter="\t")
        }
    return stats, arcs, events


def nominal_centers(stats, site, opening):
    r = stats[site, opening]
    t = r["elapsed_first"]
    marked = (t, t + r["first_gap"], t + r["first_gap"] + r["second_gap"])
    edges = ("early1", "late2", "early3") if opening == 1 else ("late1", "early2", "late3")
    chosen = tuple(x + r[key] for x, key in zip(marked, edges))
    for i, (center, base) in enumerate(zip(chosen, marked), 1):
        assert base + r[f"early{i}"] <= center <= base + r[f"late{i}"]
    zero = stats[site, 1]["elapsed_first"] + stats[site, 1]["early1"]
    return tuple(Q(x - zero, 60000) for x in chosen)


def value(arc, t):
    start, end, x, v, a = arc
    assert start <= t <= end
    dt = t - start
    return x + v * dt + a * dt * dt / 2, v + a * dt


def lookup(knots, t):
    values = [value(arc, t) for arc in knots.values() if arc[0] <= t <= arc[1]]
    assert values and all(item == values[0] for item in values)
    return values[0]


def bounds(knots):
    assert set(knots) == set(range(1, 7))
    position_bound = []
    speeds = []
    accelerations = []
    for i, arc in sorted(knots.items()):
        t0, t1, x, v, a = arc
        T = t1 - t0
        assert T > 0
        x1, v1 = value(arc, t1)
        speeds.extend((abs(v), abs(v1)))
        accelerations.append(abs(a))
        # Control points of quadratic Bezier representation on [t0,t1].
        position_bound.extend((x, x + T * v / 2, x1))
        if i < 6:
            next_t, _, next_x, next_v, _ = knots[i + 1]
            assert (t1, x1, v1) == (next_t, next_x, next_v)
    assert max(speeds) <= V and max(accelerations) <= A
    # One-second final and initial velocity tapers, symmetric rest bridge.
    a2, a3, a4, a5 = (knots[i] for i in (2, 3, 4, 5))
    assert a2[1] - a2[0] == a5[1] - a5[0] == 1
    assert a3[1] - a3[0] == a4[1] - a4[0]
    assert a3[4] == -a4[4]
    assert value(a2, a2[1])[1] == a3[3] == a5[3] == 0
    assert value(a4, a4[1])[1] == 0
    return min(position_bound), max(position_bound), max(speeds), max(accelerations)


def fraction(times):
    t1, t2, t3 = times
    assert t1 < t2 < t3
    return (t2 - t1) / (t3 - t1)


def fitted_acceleration(times, positions):
    t1, t2, t3 = times
    x1, x2, x3 = positions
    return 2 * ((x3 - x2) / (t3 - t2) - (x2 - x1) / (t2 - t1)) / (t3 - t1)


def fmt(x):
    return f"{float(x):.12f}"


def main():
    stats, arcs, events = load()
    assert set(arcs) == {
        (model, actor) for model in ("equal", "different") for actor in ("A", "R", "S")
    }
    assert len(events) == 12
    receiver_u = {}
    for site, index in (("R", 1), ("S", 2)):
        for opening in (1, 2):
            nominal = nominal_centers(stats, site, opening)
            delta = (-E, E, -E) if opening == 1 else (E, -E, E)
            expected = tuple(t + ORIGINS[site] + e for t, e in zip(nominal, delta))
            for model in ("equal", "different"):
                observed = tuple(events[model, opening, i][index] for i in (1, 2, 3))
                assert observed == expected
            receiver_u[site, opening] = fraction(expected)
            print(
                "same arrivals",
                site,
                opening,
                "chosen local refs s (relative)",
                list(map(fmt, nominal)),
                "errors ms",
                [fmt(e * 1000) for e in delta],
            )
    u_equal = (
        max(receiver_u[r, 1] for r in ("R", "S")) + min(receiver_u[r, 2] for r in ("R", "S"))
    ) / 2
    for model in ("equal", "different"):
        info = {actor: bounds(arcs[model, actor]) for actor in ("A", "R", "S")}
        range_floor = {site: info[site][0] - info["A"][1] for site in ("R", "S")}
        assert min(range_floor.values()) >= 10
        assert info["S"][0] > info["R"][1]  # both remain on same side and ordered
        ratio = []
        for opening in (1, 2):
            t = tuple(events[model, opening, i][0] for i in (1, 2, 3))
            expected_u = (
                u_equal if model == "equal" else sum(receiver_u[r, opening] for r in ("R", "S")) / 2
            )
            assert fraction(t) == expected_u
            ratio.append((1 - fraction(t)) / fraction(t))
            span = []
            prelim = []
            for site, index in (("R", 1), ("S", 2)):
                arrivals = tuple(events[model, opening, i][index] for i in (1, 2, 3))
                assert all(x < y for x, y in itertools.pairwise(arrivals))
                span.append(arrivals[-1] - arrivals[0])
                prelim.append(
                    fitted_acceleration(arrivals, tuple(C * (y - x) for x, y in zip(t, arrivals)))
                )
                for x, y in zip(t, arrivals):
                    source = lookup(arcs[model, "A"], x)[0]
                    receiver = lookup(arcs[model, site], y)[0]
                    assert y > x and receiver - source == C * (y - x) >= 10
                # The corresponding opening arc has exactly the event span.
                first_arc = arcs[model, site][1 if opening == 1 else 6]
                assert (first_arc[0], first_arc[1]) == (arrivals[0], arrivals[-1])
            assert t[-1] - t[0] == sum(span) / 2
            assert lookup(arcs[model, "A"], t[0])[0] == lookup(arcs[model, "A"], t[2])[0] == 0
            assert lookup(arcs[model, "R"], events[model, opening, 1][1])[0] == 30
            source_arc = arcs[model, "A"][1 if opening == 1 else 6]
            assert (source_arc[0], source_arc[1]) == (t[0], t[2])
            expected_a = -max(prelim, key=abs) / 2 if model == "equal" else Q(0)
            assert source_arc[4] == expected_a
        assert (ratio[0] == ratio[1]) == (model == "equal")
        print(model, "emitted ratios", list(map(fmt, ratio)))
        print(
            "  control point bounds, speed, acceleration",
            {actor: list(map(fmt, values)) for actor, values in info.items()},
        )
        print(
            "  global conservative slant min m", {site: fmt(d) for site, d in range_floor.items()}
        )
        print(
            "  bridge duration s",
            {
                actor: fmt(arcs[model, actor][6][0] - arcs[model, actor][1][1])
                for actor in ("A", "R", "S")
            },
        )
    print(
        "All exact clocks, 12 arrivals per world, 36 arcs, knots, recipe and global slant checks passed."
    )


if __name__ == "__main__":
    main()
