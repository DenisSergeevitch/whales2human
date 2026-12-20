"""Apply the selected angular inequality to the original 424 scored cases.

Reconstruct the same blind B4/B5 route sets. All preselected forecasts
and errors stay in the main tables regardless of this diagnostic.
"""

import csv
from collections import Counter, defaultdict
from math import acos, cos, degrees, radians
from statistics import mean

import analysis
import bearing
import blind
import phase
import predict
import tetra
from signals import HERE


def check_angle(c, model, report, pair, history, spacing):
    first = len(history) == 4
    cue = c.a.end
    last = c.b.end if first else c.target
    assert last.locator == history[-1]
    prefix = "B" + str(len(history))
    if report["status"] == "edge":
        return {"reason": "edge"}
    opt = model.paths(history, 0)
    assert len(opt.routes) == int(report[prefix + "_broad"])
    assert sum(r.strong for r in opt.routes) == int(report[prefix + "_strong"])
    if not opt.strong:
        return {"reason": opt.reason or "no strong route"}
    if last.corroboration is None or cue.corroboration is None:
        return {"reason": "one tree"}
    theta = min(
        degrees(acos(max(-1, min(1, sum(x * y for x, y in zip(a, b))))))
        for a, b in [(cue.feature, last.feature), (cue.corroboration, last.corroboration)]
    )
    ends = {r.times[-1] for r in opt.routes}
    key = "other_b" if first else "other_target"
    if pair[key]:
        ends.add(int(pair[key]))
    dt = (max(ends) - last.locator) / tetra.RATE
    gap = c.target.time - cue.time
    row = {
        "reason": "checked",
        "max_offset_ms": 1000 * dt,
        "angle_deg": theta,
        "broad": len(opt.routes),
        "distinct_ends": len(ends),
    }
    for excess in (0, 50):
        x, y = bearing.factors(first, 5, excess, spacing, dt, cue.time - c.b.end.time)
        for error in (0, 5, 10, 20, 30):
            w = 1 - cos(radians(max(0, theta - error)))
            # The sign test needs no assumption that the lower range is positive.
            row[f"exclude_{excess}_{error}"] = int(
                x * w - y > (bearing.C1 + bearing.U) * (gap + 2 * bearing.EPS)
            )
    return row


def result(rows):
    days = defaultdict(list)
    for r in rows:
        days[r["day"]].append(r)
    return (
        len(rows),
        len(days),
        round(float(mean(mean(r["gain_ms"] for r in g) for g in days.values())), 6) if rows else None,
    )


def summary(rows):
    for branch in ("B4", "B5", "either"):
        if branch != "either":
            key = branch + "_reason"
            print(branch, Counter(r[key] for r in rows))
        sources = ("B4", "B5") if branch == "either" else (branch,)
        tested = [r for r in rows if any(r[b + "_reason"] == "checked" for b in sources)]
        print(branch, "assessed", result(tested), "days", dict(Counter(r["day"] for r in tested)))
        for excess in (0, 50):
            for error in (0, 5, 10, 20, 30):
                flags = {
                    r["case"] for r in tested if any(r.get(f"{b}_exclude_{excess}_{error}") for b in sources)
                }
                hit = [r for r in rows if r["case"] in flags]
                print(
                    branch,
                    excess,
                    error,
                    len(flags),
                    "reversed / paired / reversed in blind",
                    sum(r["reverse"] for r in hit),
                    sum(r["paired"] for r in hit),
                    sum(r["independent"] for r in hit),
                    "all remaining",
                    result([r for r in rows if r["case"] not in flags]),
                    "assessed remaining",
                    result([r for r in tested if r["case"] not in flags]),
                )
                if error in (0, 10):
                    print("  day counts", dict(Counter(r["day"] for r in hit)))


def run(folder, out):
    groups = blind.packets(out)
    with (out / "independent_matches.csv").open() as f:
        all_matches = list(csv.DictReader(f))
        ref = {int(r["case"]): r for r in all_matches if float(r["shift_s"]) == 0}
    for row in ref.values():
        for name in ("lag_min_broad_ms", "lag_max_broad_ms"):
            if row[name]:
                row[name] = float(row[name])
    with (out / "test-paired-40.csv").open() as f:
        pairs = {(r["file"], int(r["target"])): r for r in csv.DictReader(f)}
    files = {
        path.name: (path, day, enc)
        for second in (False, True)
        for path, day, enc in tetra.slices(folder, "test", second)
    }
    limits = {k: int(d) for k, d in map(str.split, (HERE / "limits.txt").read_text().splitlines())}
    spacings = {k: int(d) for k, d, _ in map(str.split, (HERE / "spacing.txt").read_text().splitlines())}
    rows = []
    for name, batch in sorted(groups.items()):
        left, day, enc = files[name]
        right = files[name[:-5] + ("A" if name.startswith("2023-12-01") else "C") + ".f32"][0]
        events = {v for _, a, b in batch for v in a + b}
        rec = tetra.read(left, day, enc, 0.4)
        cases = {c.target.locator: c for c in next(predict.evaluate(rec))[1] if c.status == "scored"}
        other = tetra.read(right, day, enc, 0.4)
        tracks = predict.histories(other, predict.BUOY, Counter(), 1e-10)
        model = blind.Find(blind.source(left), blind.source(right), events, limits[name[:-6]] * 100)
        for i, ta, tb in batch:
            c = cases[tb[-1]]
            pair = pairs[name, tb[-1]]
            assert c.a.end.locator == ta[-1] and int(ref[i]["B_target"]) == tb[-1]
            row = {
                "case": i,
                "day": day,
                "gain_ms": analysis.saving(c),
                "gap_ms": 1000 * (c.target.time - c.a.end.time),
                "paired": int(pair["status"] == "matched"),
                "reverse": int(float(pair["other_lag_ms"] or 0) < -10),
                "independent": int(blind.label(ref[i]) == "negative"),
            }
            for history in (tb[:-1], tb):
                detail = check_angle(c, model, ref[i], pair, history, spacings[name[:-6]])
                row.update({f"B{len(history)}_{k}": v for k, v in detail.items()})
            phase.extend(c, tb, (left, right), model, tracks, row, spacings[name[:-6]], limits[name[:-6]])
            rows.append(row)
        model.clear()
    assert len(rows) == len({r["case"] for r in rows}) == 424
    summary(rows)
    phase.report(rows, all_matches)
    with (out / "angles.csv").open("w", newline="") as f:
        w = csv.DictWriter(
            f, fieldnames=list(dict.fromkeys(k for row in rows for k in row)), lineterminator="\n"
        )
        w.writeheader()
        w.writerows(sorted(rows, key=lambda r: r["case"]))
