"""Outcome-free check of the phase premise on the two existing Norway views."""

import argparse
import csv
from collections import Counter
from math import acos, ceil, cos, degrees, radians
from pathlib import Path

import blind
import paired
import predict
import tetra
from bearing import C0, EPS, U, V, lower_range
from phase import phase_floor
from signals import HERE

FS = tetra.RATE
TOL = 1e-10
SHIFTS = [v for v in blind.SHIFTS if v <= 0]


def ranges(bands, tick):
    """Metres of nominal separation, using only the last whole second."""
    second, partial = divmod(tick, FS)
    tens = next(bin_ for at, bin_ in reversed(bands) if at <= second)
    move = 2 * U * partial / FS
    return 10 * tens - move, 10 * tens + 10 + move


def gate(high):
    seconds = (high + 10 + 2 * U * EPS + 50) / (C0 - U) + 2 * EPS
    return 100 * ceil(1000 * seconds)


def transport(low, gap, excess):
    """From a bound on range plus half the excess at an earlier pulse to B4."""
    delta = gap + 2 * EPS
    emission = ((C0 + U) * delta + excess) / (C0 - V)
    return low - excess / 2 - V * emission - U * delta


def opportunities(rec):
    tracks = predict.histories(rec, predict.BUOY, Counter(), TOL)
    yield from predict.eligible(rec, tracks, predict.BUOY, Counter(), 0.0, TOL)


def active(path, day, encounter):
    # Schedule a replay from histories alone. No target, status or scores file is used.
    index = tetra.read(path, day, encounter, 0.40)
    counts = Counter()
    for proposed in opportunities(index):
        counts["cue"] += 1
        if proposed.issue > index.end + 0.038 + TOL:
            counts["short"] += 1
            continue
        rec = tetra.read(path, day, encounter, 0.40, proposed.issue)
        rec.marks = [m for m in rec.marks if m.time <= proposed.issue - 0.050 + TOL]
        (c,) = [q for q in opportunities(rec) if q.b.end.locator == proposed.b.end.locator]
        assert (c.a, c.b, c.features()) == (proposed.a, proposed.b, proposed.features())
        if any(
            predict.distance(nxt.feature, c.b.end.feature) <= predict.BUOY.outer
            for nxt in rec.marks[c.b.index + 1 :]
        ):
            counts["back"] += 1
            continue
        counts["active"] += 1
        yield c
    if counts:
        print(path.name, dict(counts), flush=True)


def angle(c):
    pairs = [(getattr(c.a.end, k), getattr(c.b.end, k)) for k in ("feature", "corroboration")]
    if any(x is None or y is None for x, y in pairs):
        return None
    return min(degrees(acos(min(1, max(-1, sum(a * b for a, b in zip(x, y)))))) for x, y in pairs)


def compute(c, model, ticks, shift, intervals, theta, other):
    answer = model.paths(ticks, shift)
    out = {"broad": len(answer.routes), "strong": sum(r.strong for r in answer.routes)}
    if not answer.strong:
        return dict(out, reason=answer.reason or "no strong route")
    if theta is None:
        return dict(out, reason="one tree")
    out.update(reason="tested", angle=theta)
    a = c.a.end.time - c.b.end.time
    routes = [r.times for r in answer.routes]
    if len(ticks) == 4:
        times = [t.end.time for t in other]
        found = paired.lookup(c.b, shift / FS, other, times, model.limit / FS)
        ends = {route[-1] for route in routes}
        additional = {h.end.locator for h, _, _ in found} - ends
        out["additional"] = len(additional)
        latest = max(ends | additional)
        out["latest"] = (latest - shift - ticks[-1]) / FS
        at_anchor = lower_range(intervals[-1][0], out["latest"], 5)
    else:
        # The weakest single-pulse inference is at that mark's greatest possible delay.
        individual = [max(model.near(t, shift)[0]) for t in ticks]

    for excess, loss in [(50, 30), (0, 0)]:
        w = 1 - cos(radians(max(0, theta - loss)))
        if len(ticks) == 4:
            constraints = {"all": at_anchor}
        else:

            def previous(i, loc, hmax=excess):
                h = (int(loc) - ticks[i] - shift) / FS
                radius = lower_range(intervals[i][0], h, 5)
                return transport(radius, (c.b.end.locator - ticks[i]) / FS, hmax)

            values = [sorted(previous(i, t) for i, t in enumerate(path)) for path in routes]
            constraints = {
                "all": min(row[2] for row in values),
                "two": min(row[1] for row in values),
                "one": min(previous(i, t) for i, t in enumerate(individual)),
            }
            assert constraints["all"] >= constraints["two"] >= constraints["one"]
        for key, lower in constraints.items():
            out[f"{key}_{excess}"] = phase_floor(max(0, lower), a, c.b.period, w, excess)
    return out


def evaluate(c, left, right, bands, n):
    ticks = tuple(m.locator for m in c.b.marks[:n])
    rows = {shift: {"reason": "no companion"} for shift in SHIFTS}
    if not right:
        return rows
    intervals = [ranges(bands, t) for t in ticks]
    limit = max(gate(hi) for _, hi in intervals)
    # B4 + 3/4 of a median interval, exact floor to a full half second.
    gaps = sorted(y.locator - x.locator for x, y in zip(c.b.marks, c.b.marks[1:]))
    until = (4 * c.b.end.locator + 3 * gaps[1]) // (2 * FS) * (FS // 2)
    assert abs(c.issue - 0.05 - (c.b.end.locator + 0.75 * gaps[1]) / FS) < TOL
    allowed = []
    for shift in SHIFTS:
        if ticks[0] + shift - limit - 28 < blind.PAD:
            rows[shift] = {"reason": "start"}
        elif ticks[-1] + max(0, shift + limit + 28) >= until - blind.PAD:
            rows[shift] = {"reason": "cutoff"}
        else:
            allowed.append(shift)
    if allowed:
        model = blind.Find(blind.source(left)[:, :until], blind.source(right)[:, :until], set(ticks), limit)
        theta = angle(c)
        other = []
        if n == 4:
            rec = tetra.read(right, c.rec.day, c.rec.encounter, 0.40, until / FS)
            other = predict.histories(rec, predict.BUOY, Counter(), TOL)
        for shift in allowed:
            rows[shift] = compute(c, model, ticks, shift, intervals, theta, other)
            rows[shift].update(gate_ms=limit // 100, block_end=until)
        model.clear()
    return rows


def run(folder, view, output):
    distances = {}
    for line in (HERE / "prior-spacing.txt").read_text().splitlines():
        key, *pairs = line.split()
        distances[key] = [tuple(map(int, v.split("="))) for v in pairs]
    companion = {p.name[:-6]: p for p, _, _ in tetra.slices(folder, "test", view == "B")}
    rows = []
    for path, day, encounter in tetra.slices(folder, "test", view == "C"):
        key = path.name[:-6]
        for c in active(path, day, encounter):
            info = {"file": path.name, "day": day, "phase": c.phase}
            for label, history in (("b", c.b), ("a", c.a)):
                info[label] = " ".join(str(m.locator) for m in history.marks)
            for n in (4, 3):
                group = evaluate(c, path, companion.get(key), distances.get(key), n)
                for shift, record in group.items():
                    rows.append(dict(info, n=n, shift=shift, **record))
    assert len(rows) == (527 if view == "B" else 693) * 2 * len(SHIFTS)
    with output.open("x", newline="") as out:
        writer = csv.DictWriter(out, list(dict.fromkeys(k for r in rows for k in r)), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    for n in (4, 3):
        for real in (True, False):
            sample = [r for r in rows if r["n"] == n and (r["shift"] == 0) == real]
            good = [r for r in sample if r["reason"] == "tested"]
            early = [r for r in good if r["phase"] < 0.5]
            print(view, n, real, len(sample), Counter(r["reason"] for r in sample))
            print(
                "in band, strong, tested, early",
                sum("broad" in r for r in sample),
                sum(bool(r.get("strong")) for r in sample),
                len(good),
                len(early),
            )
            for tag in ("all", "two", "one") if n == 3 else ("all",):
                for h in (0, 50):
                    key = f"{tag}_{h}"
                    half = [r for r in early if r[key] > 0.5]
                    past = [r for r in good if r[key] > 0.75]
                    print(view, n, real, key, len(half), len(past), dict(Counter(r["day"] for r in half)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("view", choices=["B", "C"])
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    run(args.inputs / "S09", args.view, args.output)
