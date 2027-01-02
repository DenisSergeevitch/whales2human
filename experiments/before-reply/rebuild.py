"""Rebuild the one-recorder audit from pinned source tables and waveform samples."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np
import duckdb
from inputs import BUZZ, HEIGHT, table, link, verify, external, save
import sectors
import paths
import witness
from signals import FS, Recorder
from bounds import bound, evaluate


def compare_lists(data, panel, alternate):
    old = table(data / BUZZ)
    revised = table(data / "revised.csv")
    assert [r["buzz"] for r in old] == [r["buzz"] for r in revised]
    beam = ["late%d_us" % i for i in range(1, 5)]
    used = [
        "buzz",
        "recorder",
        "side_deg",
        "both_say_buzz",
        "lasts_s",
        "same_sound",
        "recording",
    ]
    assert all(all(a[k] == b[k] for k in used) for a, b in zip(old, revised, strict=True))
    changed = [a for a, b in zip(old, revised, strict=True) if any(a[k] != b[k] for k in beam)]
    assert all(z["both_say_buzz"] != "yes" for z in changed)

    def keys(rows):
        return Counter((r["mark"]["buzz"], tuple(r["center"]), r["control"]) for r in rows)

    a, b = keys(panel), keys(alternate)
    print(
        "Beam changes, changes on flagged rows, identical directed matches:",
        len(changed),
        sum(r["both_say_buzz"] == "yes" for r in changed),
        sum((a & b).values()),
    )
    return {r["buzz"]: r for r in revised}, a & b


def eligible(pairs):
    return len(pairs) >= 4 and (pairs[-1][0] - pairs[0][0]) >= 3 * FS


def earlier_pairs(x, t, g, H):
    pairs = paths.anchors(x, t, g, H)
    alt = x.copy()
    alt[:, 6] = 1 - alt[:, 6]
    alt[alt[:, 0] >= t, 1:] = 1.0
    # Put the reference itself on the boundary, including when no such mark existed.
    altered = np.vstack((alt, [t, *g, 0.0, 0.0, 1.0]))
    assert paths.anchors(altered, t, g, H) == pairs
    return pairs, paths.anchors(x, t, g, H, 1.21)


def measure_anchors(pairs, sensor, by_tick):
    out = []
    for i, j, _, _ in pairs:
        a, b = (sensor.views(t, by_tick[t]) for t in (i, j))
        if a.valid and b.valid:
            out.append((i, a.height, b.height))
    return out if eligible(out) else []


def floors(row, anchors, tick, depth):
    """Only past anchor angles constrain the range. Preserve even a zero floor."""
    a, b, z = (row[k] for k in ("A100", "B100", "Z100"))
    h0 = 850 if depth == 868 else 750
    out = []
    for i, first, second in anchors:
        gap = (tick - i + 15) // 16 + 1
        assert gap >= 1000
        args = a, b, z, first, second, gap
        ms, R, w = bound(*args, h0)
        out.append(
            dict(
                direct100=first,
                image100=second,
                gap_ms=gap,
                R=R,
                w=w,
                main=ms,
                v40=bound(*args, h0, V=40)[0],
                v100=bound(*args, h0, V=100)[0],
                loose=bound(*args, depth - 50, error=800)[0],
                late=bound(*args, h0, late=True)[0],
                earlier=bound(*args, h0, body=30)[0],
                joint=bound(*args, depth - 50, V=40, error=800, late=True)[0],
                advance=bound(*args, depth - 50, V=40, error=800, late=True, body=30)[0],
                cross=bound(a, b, row["cross100"], first, second, gap, h0)[0],
                second=bound(*args, h0, body=40)[0],
                two_seconds=bound(*args, h0, body=60)[0],
            )
        )
    return out


def summarize(timing, rows):
    extra = dict(loose=100, joint=100, earlier=302, advance=350, second=1052, two_seconds=2052)
    out = {}
    for name in (
        "main",
        "v40",
        "v100",
        "loose",
        "late",
        "earlier",
        "joint",
        "advance",
        "cross",
        "second",
        "two_seconds",
    ):
        values = sorted(r[name] for r in rows)
        upper = timing["ceiling"] + extra.get(name, 52)
        out[name] = values[0] - upper
        if name == "main":
            out["majority"] = values[len(values) // 2] - upper
            out["wins"] = sum(v > upper for v in values)
    return out


def at_time(row, points, by_tick, geometry):
    t = row["epoch"]
    g = row["center"]
    H = HEIGHT[row["rec"]]
    old, pad = earlier_pairs(points, t, g, H)
    result = dict(
        past=len(old),
        enough=int(eligible(old)),
        n_B=len(row["target"]),
        status="empty",
        same="empty",
    )
    if not len(row["target"]):
        return result, []
    first = row["target"][0]
    tick = round(first * FS)
    # Retain the wider first rank. Include enough context on both sides
    # for the time comparison and all its potential competing directs.
    x = points[(points[:, 0] >= t - 17) & (points[:, 0] <= t + 22)]
    (i,) = np.flatnonzero(np.rint(x[:, 0] * FS) == tick)
    assert abs(x[i, 0] - first) < 1e-7
    wide = (x[:, 0] > t) & (x[:, 0] < first) & (x[:, 1:4] @ g >= sectors.C5)
    j, status = paths.direct_test(x, i, H)
    result.update(
        status="past", same=status, wide_rank=int(np.sum(wide)) + 1, B_flag=int(x[i, 6])
    )
    if not eligible(old) and j is None:
        return result, []
    m = geometry()

    def read(k):
        return m.views(round(x[k, 0] * FS), x[k, 1:4])

    mark = row["mark"]
    beam = [int(mark[f"late{k}_us"]) for k in range(1, 5)]
    aim = m.direction(beam)
    a = m.views(round(t * FS), aim, True)
    b = read(i)
    timing = a.compare(b, first - t)
    valid = a.valid and b.valid and m.rapid_sequence(t, beam, float(mark["lasts_s"]))
    result.update(**timing, valid=int(valid))
    if j is not None:
        c = read(j)
        if valid and c.valid:
            same = evaluate(
                dict(timing, E100=c.height, delay_ceiling_ms=timing["ceiling"]),
                850 if H == 868 else 750,
            )
            result.update(same="checked", E100=c.height, central=same["margin_ms"])
        else:
            result.update(same="wave")
    if not eligible(old):
        return result, []
    prior = measure_anchors(old, m, by_tick)
    result["anchors"] = len(prior)
    if not prior or not valid:
        result["status"] = "sparse" if not prior else "target"
        return result, []
    measured = floors(timing, prior, tick, H)
    result.update(status="scored", **summarize(timing, measured))
    if result["majority"] <= 0:
        return result, measured
    # These challenges use later data, strictly outside all forecasting.
    padded = measure_anchors(pad, m, by_tick) if eligible(pad) else []
    if padded:
        result["padded"] = summarize(timing, floors(timing, padded, tick, H))["main"]
    local = points[abs(points[:, 0] - t) < 19]
    (k,) = np.flatnonzero(np.rint(local[:, 0] * FS) == tick)
    flags = paths.inverse_test(local, t, k, aim, a.estimates, m, H)
    hits, prior_ms = m.earlier(t, g, tick)
    if prior_ms is not None:
        # A diagnostic only. Keep the registered target for the decision.
        candidate = round(t * FS) + round(16 * prior_ms)
        wave = m.views(candidate, g)
        if wave.valid:
            check = a.compare(wave, prior_ms / 1000)
            flags["earlier_peak_margin"] = summarize(check, floors(check, prior, candidate, H))[
                "main"
            ]
    result.update(flags, recovered=hits, prior_ms=prior_ms)
    clear = (
        not any(result[k] for k in ("A_flag", "B_flag", "A_inverse", "B_inverse"))
        and result["wide_rank"] == 1
        and hits == 6
        and prior_ms is None
    )
    passed = clear and result["main"] > 0 and result.get("padded", 0) > 0
    result.update(
        clear=int(clear),
        passed=int(passed),
        ordered=int(passed and result["min_ms"] > 52),
        listed_order=int(passed and result["min_ms"] > 52 and result["A_listed"] > 0),
    )
    if passed:
        result.update(witness.check(m, a, b, old, by_tick, first - t, timing["ceiling"] + 52))
    return result, measured


def audit(data, out, idx):
    panel, stages = sectors.roster(data, idx)
    second, other = sectors.roster(data, idx, representatives=True)
    revised, common = compare_lists(data, panel, second)
    root = data / "raw/experiments/whale-minutes"
    meta = {r["recorder"]: r for r in table(root / "recorders.csv")}
    changes = table(root / "moved.csv")
    days = {(r["recorder"], r["day"]): r["kind"] for r in table(root / "days.csv")}
    fit = {
        (device, r["recording"]): int(r["fit"] or 0)
        for device in HEIGHT
        for r in table(root / "recordings" / (device + ".csv.gz"))
    }
    results = []
    details = []
    files = defaultdict(list)
    for row in panel:
        files[row["rec"], row["stamp"]].append(row)

    replacements = []
    for r in second:
        if (r["mark"]["buzz"], tuple(r["center"]), r["control"]) not in common:
            files[r["rec"], r["stamp"]].append(dict(r, replacement=True))

    def stages_by_date(stages):
        return Counter((z["phase"], z["date"], z["status"]) for z in stages)

    one, two = map(stages_by_date, (stages, other))
    save(
        out / "selection.csv",
        [
            dict(period=k[0], date=k[1], status=k[2], original=one[k], revised=two[k])
            for k in sorted(one.keys() | two.keys())
        ],
    )
    with duckdb.connect(":memory:", config=sectors.CFG) as db:
        for number, ((rec, stamp), rows) in enumerate(sorted(files.items()), 1):
            points = paths.peaks(db, data, stamp, rec)
            ticks = {round(v[0] * FS): v[1:4] for v in points}
            assert len(ticks) == len(points) and float(meta[rec]["depth_m"]) == HEIGHT[rec]
            k = "raw/sound/" + rec + "_" + stamp + ".flac"
            recorder = None

            def sensor():
                nonlocal recorder
                if recorder is None:
                    recorder = Recorder(data / k, meta, changes, rec, stamp)
                return recorder

            for r in rows:
                z = r["mark"]
                assert z["recording"] == link(k) and z["reader_one"] == z["reader_two"] == "B"
                hit = (z["buzz"], tuple(r["center"]), r["control"]) in common
                new = revised[z["buzz"]]
                item = dict(
                    phase=r["phase"],
                    index=r["index"],
                    device=rec,
                    day=stamp[:8],
                    file=number,
                    event=z["buzz"],
                    species=days.get((rec, stamp[:8]), ""),
                    array_fit=fit[rec, stamp],
                    recorded_gap_ms=(
                        round(float(r["target"][0] - r["epoch"]) * 1000, 3)
                        if len(r["target"])
                        else ""
                    ),
                    retained=int(hit),
                    firm=int(new["firm"] == "yes"),
                    audio_votes=int(new["astra_hears"] == "buzz")
                    + int(new["gemini_hears"] == "buzz"),
                    even=int(float(new["more_even_than"] or 0) >= 0.95),
                )
                a, observed = at_time(r, points, ticks, sensor)
                if r.get("replacement"):
                    replacements.append(dict(**item, **a))
                    continue
                results.append(dict(**item, **a))
                for h in observed:
                    details.append(dict(phase=r["phase"], index=r["index"], **h))
            if number % 20 == 0:
                print("Records", number, "of", len(files), flush=True)
    save(out / "windows.csv", results)
    save(out / "replacements.csv", replacements)
    save(out / "bounds.csv", details)
    print("Earlier", Counter(r["status"] for r in results))
    print("Target", Counter(r["same"] for r in results))
    print(
        "Exclude",
        sum(r.get("main", 0) > 0 for r in results),
        "after audit",
        sum(r.get("passed", 0) for r in results),
    )
    print(
        "Scored", sum(r.get("central", 0) > 0 for r in results), "by the target echo comparison"
    )


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("inputs", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument(
        "--forecast", action="store_true", help="also run the earlier negative prediction"
    )
    args = cli.parse_args()
    if not __debug__:
        raise RuntimeError("checks require assertions")
    data = verify(args.inputs)
    out = external(args.output)
    out.mkdir(parents=True, exist_ok=False)
    idx, _ = sectors.inventory(data)
    audit(data, out, idx)
    if args.forecast:
        import forecast

        forecast.run(data, out, idx)


if __name__ == "__main__":
    main()
