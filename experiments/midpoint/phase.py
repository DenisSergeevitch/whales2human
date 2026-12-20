"""Extra phase constraints on the same opportunities. Positive arrival lower bounds only."""

from collections import Counter
from math import cos, radians

import bearing
import blind
import paired
import predict
import tetra
from bearing import C0, C1, EPS, U, V


def heard(distance, dt, a, p, weight, excess):
    lower = max(0, bearing.lower_range(distance, dt, 5))
    return phase_floor(lower, a, p, weight, excess)


def phase_floor(lower, a, p, weight, excess):
    """A lower bound on range plus half the primary excess suffices."""
    extra = lower * weight - excess
    arrival = (C0 - U) / (C0 + V) * (a - 2 * EPS) + extra / ((C1 if extra >= 0 else C0) + V)
    period = ((C0 + U) * (p + 2 * EPS) + excess) / (C0 - V)
    return max(0, arrival) / period


def repetition(c, files, before, limit):
    history = tuple(m.locator for m in c.b.marks)
    until = int(2 * c.issue) * 50000
    if history[-1] + limit * 100 + 28 + blind.PAD >= until:
        return {}
    # Check the entire detector on a truncated primary waveform. Include no B5 information.
    rec = tetra.read(files[0], c.rec.day, c.rec.encounter, 0.4, c.issue)
    trials = next(predict.evaluate(rec))[1]
    assert any(x.a == c.a and x.b == c.b and x.features() == c.features() for x in trials)
    left, right = [blind.source(f)[:, :until] for f in files]
    model = blind.Find(left, right, set(history), limit * 100)
    brief = model.paths(history, 0)
    assert {r.times: r.strong for r in brief.routes} == {r.times: r.strong for r in before.routes}
    model.clear()
    return {"prefix": 1}


def extend(c, tb, files, model, tracks, row, distance, limit):
    if row["B4_reason"] != "checked":
        return
    shorter, longer = [model.paths(history, 0) for history in (tb[:-1], tb)]
    row.update(repetition(c, files, shorter, limit))
    times = [x.end.time for x in tracks]
    candidates = paired.lookup(c.b, 0, tracks, times, limit / 1000)
    # Distinct later matches could change the earlier assignment. Include weak options too.
    end = max([0] + [r.times[-2] for r in longer.routes] + [h.end.locator for h, _, _ in candidates])
    step = max(row["B4_max_offset_ms"] / 1000, (end - tb[-2]) / tetra.RATE)
    row["expanded_offset_ms"] = 1000 * step
    row["primary_phase"] = c.phase
    a = c.a.end.time - c.b.end.time
    gap = c.outcome - a
    for excess in (0, 50):
        x, y = bearing.factors(True, 5, excess, distance, step, a)
        for err in (0, 5, 10, 20, 30):
            w = 1 - cos(radians(max(0, row["B4_angle_deg"] - err)))
            tag = f"{excess}_{err}"
            frac = heard(distance, row["B4_max_offset_ms"] / 1000, a, c.b.period, w, excess)
            cautious = heard(distance, step, a, c.b.period, w, excess)
            row[f"heard_{tag}"] = frac
            row[f"expanded_{tag}"] = cautious
            row[f"recheck_{tag}"] = int(x * w - y > (C1 + U) * (gap + 2 * EPS))


def report(rows, shifts):
    for real in (True, False):
        g = [r for r in shifts if (float(r["shift_s"]) == 0) == real and r["status"] != "edge"]
        print(
            "strong routes, real" if real else "strong routes, shifted",
            len(g),
            [sum(int(r[k + "_strong"]) > 0 for r in g) for k in ("A", "B4", "B5")],
            "both B",
            sum(min(int(r["B4_strong"]), int(r["B5_strong"])) > 0 for r in g),
        )
    all4 = [r for r in rows if r["B4_reason"] == "checked"]
    print("Expanded latest B4", sum(r["expanded_offset_ms"] > r["B4_max_offset_ms"] + 1e-7 for r in all4))
    for label, group in (
        ("B4", all4),
        ("B4 prefix", [r for r in all4 if r.get("prefix")]),
        ("Both", [r for r in all4 if r["B5_reason"] == "checked"]),
    ):
        early = [r for r in group if r["primary_phase"] < 0.5]
        print(label, len(group), len(early), "early", dict(Counter(r["day"] for r in group)))
        for excess in (0, 50):
            for err in (0, 5, 10, 20, 30):
                tag = f"{excess}_{err}"
                nums = []
                for key in ("heard_", "expanded_"):
                    nums.extend(
                        (sum(r[key + tag] > 0.5 for r in early), sum(r[key + tag] > 0.75 for r in group))
                    )
                print(
                    label,
                    tag,
                    "half and three-quarter, then expanded",
                    *nums,
                    "B4 reply excluded before/after",
                    sum(r["B4_exclude_" + tag] for r in group),
                    sum(r["recheck_" + tag] for r in group),
                )
