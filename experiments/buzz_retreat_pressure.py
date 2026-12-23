"""T-1010. Check pre-decision motion against FFI Appendix B pressure panels."""

import argparse
import csv
import hashlib
import re
import runpy
from collections import defaultdict
from pathlib import Path

import numpy as np
import pymupdf


SHA256 = "2cfbbfaf3ab2542139d7bcd93977c110463ae1442be606290e8c674a20178c19"
# One-based PDF page numbers. The date offset refers to the first
# labelled tick, relative to the tag's first UTC day in S160W.
WHOLE = {"241a": 182, "241b": 195, "244a": 218, "245a": 230,
         "255b": 298, "255c": 311, "259b": 331}
DETAIL = {"241a": [184, 187, 190, 193], "241b": [197, 200, 203, 206],
          "244a": [220, 222, 225, 228], "245a": [232, 235, 238],
          "255b": [300, 303], "255c": [313, 316], "259b": [333, 335]}
DAY_OFFSET = {193: 1, 206: 1, 220: 1, 222: 1, 225: 1, 228: 2, 238: 1}


def axis(coords, ticks, values, tolerance):
    a, b = ticks[0], ticks[-1]
    scale = (values[-1] - values[0]) / (b - a)
    if len(ticks) != len(values) or max(abs((ticks - a) * scale + values[0] - values)) > tolerance:
        raise ValueError("Nonlinear or incomplete axis")
    return (coords - a) * scale + values[0]


def extract(doc, number, midnight):
    page = doc[number - 1]
    drawings = page.get_cdrawings()
    words = page.get_text("words")
    # One long black polyline in the pressure panel. Ignore all overlaid
    # acoustic markings. PDF coordinates increase toward deeper depths.
    trace, = [d["items"] for d in drawings if d.get("color") == (0, 0, 0)
              and len(d["items"]) > 120 and 380 < d["rect"][1] < 410]
    if any(item[0] != "l" for item in trace) or any(
            a[2] != b[1] for a, b in zip(trace, trace[1:])):
        raise ValueError(f"Broken trace on page {number}")
    x, y = np.array([trace[0][1]] + [line[2] for line in trace]).T
    grid = [d["rect"] for d in drawings if d.get("color")
            and .86 < min(d["color"]) <= max(d["color"]) < .88]
    hours = np.array(sorted(x0 for x0, y0, x1, y1 in grid
                            if 380 < y0 < 410 and y1 - y0 > 120))
    levels = np.array(sorted(y0 for x0, y0, x1, y1 in grid
                             if 391 <= y0 < 552 and x1 - x0 > 240))
    labels = [word[4] for word in sorted(words) if word[1] > 665
              and re.fullmatch(r"\d\d:\d\d", word[4])]
    # Pages 311 and 331 also print half-hour labels between hourly grid lines.
    times = [3600 * int(t[:2]) + 60 * int(t[3:]) for t in labels
             if number not in (311, 331) or t.endswith(":00")]
    seconds = times[0] + np.cumsum([0, *(np.diff(times) % 86400)])
    depths = np.array(sorted(int(t[4]) for t in words
                             if t[2] < 59 and 385 < t[1] < 550 and t[4].isdigit()))
    if np.any(np.diff(x) < 0):
        raise ValueError(f"Non-monotone clock on page {number}")
    return midnight + axis(x, hours, seconds, 2), axis(y, levels, depths, 1)


def validate(plot, track):
    times, depths = plot
    errors = []
    for r in track:
        t = r.tick / 10
        if not times[0] <= t <= times[-1] or not np.isfinite(r.depth):
            continue
        j = np.argmin(abs(times - t))
        if abs(times[j] - t) <= 3:
            errors.append(abs(depths[j] - r.depth))
    med, high = np.quantile(errors, [.5, .9]) if errors else (np.nan, np.nan)
    return (len(errors) >= 30 and med <= 5 and high <= 15,
            f"{len(errors)}/{med:.2f}/{high:.2f}")


def panels(doc, tags, pairs, pages):
    out = {}
    for name, numbers in pages.items():
        other, = [b for pair in pairs.values() if name in pair for b in pair if b != name]
        for number in numbers:
            day = tags[name][0].tick // 864000 + DAY_OFFSET.get(number, 0)
            plot = extract(doc, number, day * 86400)
            ok, actual = validate(plot, tags[name])
            ambiguous, decoy = validate(plot, tags[other])
            print(f"{number} {name} n/median/p90 {actual}, {other} decoy {decoy}, "
                  f"usable {ok and not ambiguous}")
            if ok and not ambiguous:
                out.setdefault(name, []).append(plot)
    return out


def movement(plots, row, shift=0, dense=True):
    t = int(row["tick"]) / 10 + shift
    for times, depths in plots.get(row["recipient"], []):
        if not times[0] <= t - 15 < t <= times[-1]:
            continue
        i, j = np.searchsorted(times, [t - 15, t], side="right") - 1
        if max(t - 15 - times[i], t - times[j]) > 6.1:
            continue
        if not dense or np.max(np.diff(times[i:j+1])) <= 6.1:
            return int(row["side"]) * (depths[j] - depths[i])
    return np.nan


def summarize(rows, changes, threshold):
    y = np.array([int(r["retreat"]) for r in rows])
    m = np.array([int(r["mark"]) for r in rows])
    group = np.array([r["group"] for r in rows])
    p = np.array([[float(r[k]) for k in ("p", "updated_p")] for r in rows])
    loss = -np.log(np.where(y[:, None], p, 1 - p))
    if not any(np.isfinite(changes)):
        return
    for label, region in [("missing", np.isnan(changes)), ("early", changes >= threshold),
                          ("remaining", changes < threshold)]:
        counts = []
        scores = []
        for g in sorted(set(group)) + ["all"]:
            keep = region if g == "all" else (group == g) & region
            sides = [keep & (m == v) for v in (1, 0)]
            counts.append(g + " " + " ".join(f"{sum(y[s])}/{sum(s)}" for s in sides))
            if keep.any() and g != "all":
                scores.append(loss[keep].mean(axis=0))
        print(label, " | ".join(counts))
        if label == "remaining" and scores:
            print(f"remaining {len(scores)} groups equally weighted", np.mean(scores, axis=0))


def coverage(rows, zoom):
    strata = defaultdict(list)
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        strata[r["group"], r["caller"], r["recipient"], int(r["tick"]) // 36000,
               r["side"]].append(i)
        groups[r["group"]].append(i)
    for ids in strata.values():
        if all(len({rows[i][k] for i in ids}) == 2 for k in ("mark", "retreat")):
            print("mixed marks and outcomes (A row, prior B change)",
                  [(rows[i]["cue_row"], round(float(zoom[i]), 2)) for i in ids])

    # For a fixed number of retained unknowns, the extrema are achieved
    # by retaining the smallest or largest individual savings in that group.
    bounds = []
    for group, ids in groups.items():
        keep = [float(rows[i]["saved"]) for i in ids if zoom[i] < 3]
        unknown = sorted(float(rows[i]["saved"]) for i in ids if np.isnan(zoom[i]))
        if not keep:
            raise ValueError(f"No known remaining cases in {group}")
        means = [np.mean(keep + order[:k]) for order in (unknown, unknown[::-1])
                 for k in range(len(unknown) + 1)]
        bounds.append((min(means), max(means)))
        print(f"{group} known remaining gain {np.mean(keep):+.9f}, unknown {len(unknown)}")
    print("gain bounds over missing classifications", np.mean(bounds, axis=0))


def sensitivities(rows, label, plots, dense):
    checks = []
    primary = np.array([movement(plots, r, dense=dense) for r in rows])
    for shift, threshold in [(0, 3), (-3, 3), (3, 3), (0, 5)]:
        values = primary if shift == 0 else np.array([movement(plots, r, shift, dense) for r in rows])
        print(f"{label} shift {shift}, threshold {threshold}, covered "
              f"{np.isfinite(values).sum()}, retreats/cases (start, zero)")
        summarize(rows, values, threshold)
        checks.append(np.where(np.isnan(values), -1, values >= threshold))
    common = np.all(np.array(checks) >= 0, axis=0)
    print(f"stable classification {sum(common & (np.ptp(checks, axis=0) == 0))}/{sum(common)}")
    return primary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("cases", type=Path, help="caller-first checked CSV")
    args = parser.parse_args()
    source = args.inputs / "Appendix-B.pdf"
    if hashlib.sha256(source.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Unexpected Appendix B SHA-256")
    model = runpy.run_path(str(Path(__file__).with_name("buzz_vertical_retreat.py")))
    tags = model["load_tags"](args.inputs, True)
    with args.cases.open() as csvfile:
        rows = list(csv.DictReader(csvfile))
    clock = {(name, r.row): r.tick for name, track in tags.items() for r in track}
    for r in rows:
        if int(r["tick"]) != clock[r["recipient"], int(r["decision_row"])]:
            raise ValueError("CSV decision clock does not match S160W")
        y = int(r["retreat"])
        p, updated = (float(r[k]) for k in ("p", "updated_p"))
        saving = np.log(updated / p if y else (1 - updated) / (1 - p))
        if abs(saving - float(r["saved"])) > 1e-10:
            raise ValueError("CSV saving does not match forecasts")
    with pymupdf.open(source) as doc:
        whole = panels(doc, tags, model["LATE"], {k: [v] for k, v in WHOLE.items()})
        detail = panels(doc, tags, model["LATE"], DETAIL)
    sensitivities(rows, "whole", whole, True)
    zoom = sensitivities(rows, "detail", detail, True)
    net = sensitivities(rows, "whole endpoints", whole, False)
    coverage(rows, zoom)
    both = np.isfinite(net) & np.isfinite(zoom)
    agree = (net >= 3) == (zoom >= 3)
    print(f"detail vs whole endpoints, same flag {sum(agree & both)}/{sum(both)}")
    for row, enlarged, move, mismatch in zip(rows, zoom, net, both & ~agree):
        if row["retreat"] == "1" or enlarged >= 3 or mismatch:
            print(f"{row['caller']} {row['cue_row']} mark {row['mark']} -> "
                  f"{row['recipient']} {row['decision_row']} retreat {row['retreat']} "
                  f"detail {enlarged:+.2f}, whole endpoints {move:+.2f}")


if __name__ == "__main__":
    main()
