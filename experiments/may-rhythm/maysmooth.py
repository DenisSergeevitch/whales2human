"""Continuous-velocity direct timing examples. No recording or external library."""

import argparse
import sys
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import itertools

import maybend as b

C = b.C


@dataclass(frozen=True)
class Arc:
    start: F
    end: F
    x: F
    v: F
    a: F

    def position(self, t):
        assert self.start <= t <= self.end
        dt = t - self.start
        return self.x + dt * (self.v + self.a * dt / 2)

    @property
    def final(self):
        return self.position(self.end)

    @property
    def speed_end(self):
        return self.v + self.a * (self.end - self.start)

    def controls(self):
        return self.x, self.x + self.v * (self.end - self.start) / 2, self.final


def fraction(t):
    x, y, z = t
    return (y - x) / (z - x)


def selected(data):
    obs = {}
    for k, d in zip(b.ORDER, (30, 60)):
        start = data[k, 1][0][0]
        for l in (1, 2):
            seq = [a[(j + l - 1) % 2] for j, a in enumerate(data[k, l])]
            obs[k, l] = [t - start + F(d, C) for t in seq]
    return obs


def measured(obs, e):
    return {key: [v + e * (-1) ** (j + key[1]) for j, v in enumerate(t)] for key, t in obs.items()}


def fit(ts, x):
    r, s, t = ts
    y, z, w = x
    before = (z - y) / (s - r)
    after = (w - z) / (t - s)
    a = 2 * (after - before) / (t - r)
    p = Arc(r, t, y, before - a * (s - r) / 2, a)
    assert all(p.position(j) == k for j, k in zip(ts, x))
    return p


def local(arrivals, l, u, equal):
    first = arrivals["R", l][0] - F(30, C)
    span = sum(arrivals[k, l][2] - arrivals[k, l][0] for k in b.ORDER) / 2
    source = [first, first + span * u, first + span]

    def fields(a):
        curves = {"A": Arc(first, first + span, F(0), -a * span / 2, a)}
        for k in b.ORDER:
            times = arrivals[k, l]
            xs = [curves["A"].position(t) + C * (r - t) for r, t in zip(times, source)]
            curves[k] = fit(times, xs)
        return curves

    curves = fields(F(0))
    if equal:
        acc = max([curves[k].a for k in b.ORDER], key=abs)
        curves = fields(-acc / 2)
    return curves, source


def bridge(x, y):
    # Brake for one second on either side. Connect the resulting rest positions.
    s = x.end
    t = y.start
    half = (t - s - 2) / 2
    assert half > 0
    p = Arc(s, s + 1, x.final, x.speed_end, -x.speed_end)
    q = Arc(t - 1, t, y.x - y.v / 2, F(0), y.v)
    a = (q.x - p.final) / half**2
    r = Arc(p.end, p.end + half, p.final, F(0), a)
    z = Arc(r.end, q.start, r.final, r.speed_end, -a)
    return [x, p, r, z, q, y]


def construct(arrivals, equal):
    fr = {l: [fraction(arrivals[k, l]) for k in b.ORDER] for l in b.EPOCHS}
    u = {l: (max(fr[1]) + min(fr[2])) / 2 if equal else sum(fr[l]) / 2 for l in b.EPOCHS}
    parts = {}
    emissions = {}
    for l in b.EPOCHS:
        parts[l], emissions[l] = local(arrivals, l, u[l], equal)
    curves = {k: bridge(parts[1][k], parts[2][k]) for k in b.YS}
    return curves, emissions


def audit(obs, arrivals, curves, emissions, equal, e):
    for arc_list in curves.values():
        for x, y in itertools.pairwise(arc_list):
            assert x.end == y.start and x.final == y.x and x.speed_end == y.v
    speeds = {k: max(max(abs(a.v), abs(a.speed_end)) for a in arcs) for k, arcs in curves.items()}
    acceleration = {k: max(abs(a.a) for a in arcs) for k, arcs in curves.items()}
    bounds = {k: [p for a in arcs for p in a.controls()] for k, arcs in curves.items()}
    slant = min(bounds["R"]) - max(bounds["A"])
    assert min(bounds["S"]) > max(bounds["R"])
    fractions = [fraction(emissions[l]) for l in b.EPOCHS]
    assert (fractions[0] == fractions[1]) == equal
    tested = 0
    for l, index in zip(b.EPOCHS, (0, -1)):
        for k in b.ORDER:
            for t, r, m in zip(emissions[l], arrivals[k, l], obs[k, l], strict=True):
                x = curves["A"][index].position(t)
                y = curves[k][index].position(r)
                assert abs(r - m) == e and y - x == C * (r - t) > 0
                tested += 1
    assert tested == 12
    passed = slant >= 10 and max(speeds.values()) <= 5 and max(acceleration.values()) <= 5
    return {
        "error_ms": float(1000 * e),
        "model": "equal" if equal else "different",
        "u1": round(float(fractions[0]), 10),
        "u2": round(float(fractions[1]), 10),
        "speed_max": round(float(max(speeds.values())), 9),
        "acceleration_max": round(float(max(acceleration.values())), 9),
        "min_path_bound": round(float(slant), 9),
        "identities": tested,
        "passed": int(passed),
    }


def main(out):
    obs = selected(b.read()["extended"])
    grid, paths, events = [], [], []
    for ms in map(F, (".5", ".45", ".4", ".35", ".25", "0")):
        e = ms / 1000
        arrivals = measured(obs, e)
        both = []
        for equal in (True, False):
            curves, emissions = construct(arrivals, equal)
            row = audit(obs, arrivals, curves, emissions, equal, e)
            grid.append(row)
            print(*row.values())
            if ms != F(1, 2):
                continue
            both.append(emissions)
            label = row["model"]
            for k, arcs in curves.items():
                for j, p in enumerate(arcs, 1):
                    paths.append(
                        {
                            "model": label,
                            "actor": k,
                            "arc": j,
                            "start": str(p.start),
                            "end": str(p.end),
                            "x": str(p.x),
                            "v": str(p.v),
                            "a": str(p.a),
                        }
                    )
            for l in b.EPOCHS:
                for i, t in enumerate(emissions[l]):
                    events.append(
                        {
                            "model": label,
                            "opening": l,
                            "mark": i + 1,
                            "emission": str(t),
                            "R": str(arrivals["R", l][i]),
                            "S": str(arrivals["S", l][i]),
                        }
                    )
        if both:
            for l in b.EPOCHS:
                change = [1000 * (j - k) for j, k in zip(both[0][l], both[1][l])]
                assert change[0] == change[2] == 0
                print(
                    "change in middle emission, equal minus different, ms",
                    l,
                    round(float(change[1]), 9),
                )
    if out:
        out.mkdir(exist_ok=True, parents=True)
        for key, rows in [("models", grid), ("arcs", paths), ("events", events)]:
            b.table(out, "may-smooth-" + key + ".tsv", rows)
    print("Synthetic paths for the extended centers. Only timing is modeled.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, nargs="?")
    main(parser.parse_args().out)
