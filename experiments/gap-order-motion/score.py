"""T-4091. Run from the repository root with Python -I. See plan.md."""

import argparse
import csv
import sys
from collections import Counter, defaultdict
from dataclasses import replace
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from cohort import MAIN, cohort, contrast
from model import by_day, forecast, gain, losses, summary
from motion import measure, sensors


def local_rotation(rows):
    groups = defaultdict(list)
    for r in rows:
        a, b = r.event.a, r.event.b
        groups[a.tag, b.tag, a.bout, b.bout].append(r)
    moved = []
    for group in groups.values():
        group.sort(key=lambda r: (r.event.issue, r.event.b.line))
        moved.extend(replace(r, cue=s.cue) for r, s in zip(group, group[1:] + group[:1]))
    moved.sort(key=lambda r: r.event.b.line)
    print("Local rotation changed", sum(a.cue != b.cue for a, b in zip(rows, moved)),
          "of", len(rows), "cues in", len(groups), "groups including singletons")
    return moved


def rearrangements(rows, actual):
    rng = np.random.default_rng(27032026)
    draws = []
    for _ in range(999):
        shuffled = [replace(r, cue=contrast(rng.permutation(r.event.a.gaps))) for r in rows]
        draws.append(gain(forecast(shuffled)))
    gains = np.asarray(draws)
    beaten = int(np.sum(gains < actual))
    print("Real gain strictly beat", beaten, "of 999 shuffled orders.",
          "Ties", int(np.sum(gains == actual)))
    print("Shuffled gain min/median/max",
          " ".join(f"{p:+.3%}" for p in np.percentile(gains, [0, 50, 100])))
    return beaten


def keyed(out):
    return {p.row.event.b.line: p for p in out}


def save(path, primary, sparse, controls):
    path.parent.mkdir(parents=True, exist_ok=True)
    by_line = {label: keyed(values) for label, values in controls.items()}
    with path.open("w", newline="", encoding="utf-8") as file:
        w = csv.writer(file, lineterminator="\n")
        w.writerow(["day", "line_A", "line_B", "stricter", "isolated", "cue_A", "cue_B",
                    "H", "persist", "B_only", "joint", "order", "unrestricted",
                    "joint_sqerr", "order_sqerr", "outcome", *(k + "_result" for k in by_line)])
        for p in primary + sparse:
            r = p.row
            a, b = r.event.a, r.event.b
            numbers = (r.cue, contrast(b.gaps), r.y, r.baseline[3], p.b_only, p.joint,
                       p.prediction, p.free, (p.joint - r.y) ** 2, (p.prediction - r.y) ** 2)
            w.writerow([r.day, a.line, b.line, int(r.event.strict), int(r.event.isolated),
                        *(f"{v:.10f}" for v in numbers), p.win,
                        *(v[b.line].win if b.line in v else "" for v in by_line.values())])


def evaluate(directory, output=None):
    events, streams = cohort(directory)
    data = sensors(directory)
    all_rows = measure(events, streams, data)
    rows = [r for r in all_rows if r.day in MAIN]
    if min(sum(r.day == day for r in rows) for day in MAIN) < 5:
        print("INCONCLUSIVE. Too few complete opportunities.")
        return
    primary = forecast(rows)
    sparse = forecast(all_rows, "sparse")
    print("Equal-date MSE. W/T/L count windows against the joint forecast.")
    print("comparison       n    persist     B_only      joint      order       free      gain     W/T/L")
    summary("primary", primary)
    for day in MAIN:
        summary(day, by_day(primary, day))
    if sparse:
        summary("078 extra", sparse)
    for day in MAIN + ("078",):
        part = by_day(primary + sparse, day)
        if part:
            print(day, f"unrestricted order slope {part[0].slope:+.7f}",
                  "C < -0.4:", sum(p.row.cue < -.4 for p in part), "of", len(part))
    for label, pick in (("costliest loss", min), ("best gain", max)):
        p = pick(primary, key=lambda x: x.delta)
        print(label, "A/B", p.row.event.a.line, p.row.event.b.line,
              f"H {p.row.y:.6f} joint {p.joint:.6f} order {p.prediction:.6f}")
    diff = [abs(r.cue - contrast(r.event.b.gaps)) for r in rows]
    print(f"Cross-view |C difference| median {np.median(diff):.6f} max {max(diff):.6f}")

    controls = {}
    supported = True
    for label, options in (("backward", {"backward": True}), ("early", {"shift": -.5}),
                           ("late", {"shift": .5})):
        changed = measure([r.event for r in rows], streams, data, **options)
        supported &= len(changed) == len(rows)
        controls[label] = forecast(changed)
    controls["B_reading"] = forecast([replace(r, cue=contrast(r.event.b.gaps)) for r in rows])
    controls["nearby"] = forecast(local_rotation(rows))
    for attr in ("strict", "isolated"):
        sub = [r for r in rows if getattr(r.event, attr)]
        counts = Counter(r.day for r in sub)
        print(attr, "rows", dict(counts))
        supported &= min(counts[d] for d in MAIN) >= 2
        if len(counts) >= 2:
            controls[attr] = forecast(sub)
    for day in MAIN:
        controls["omit_" + day] = forecast([r for r in rows if r.day != day])
    controls["unit_split"] = forecast(rows, "unit")

    print("comparison       n    persist     B_only      joint      order       free      gain     W/T/L")
    for label, result in controls.items():
        summary(label, result)
    for label in ("backward", "early", "late", "B_reading", "nearby"):
        alt = keyed(controls[label])
        compare = [(p, alt[k]) for k, p in keyed(primary).items() if k in alt]
        print(label, "W/T/L changed", sum(p.win != q.win for p, q in compare),
              "of", len(compare), "including",
              sum({p.win, q.win} == {"win", "loss"} for p, q in compare), "reversals")
    beaten = rearrangements(rows, gain(primary))
    if output:
        save(output, primary, sparse, controls)

    gains = [gain(by_day(primary, day)) for day in MAIN]
    persist, b_only, _, order, _ = losses(primary)
    rivals = ("backward", "nearby")
    if gain(primary) <= 0 or sum(g > 0 for g in gains) < 2:
        print("RETIRE this directional forecast.")
    elif (supported and gain(primary) >= .05 and min(gains) > 0 and order < min(persist, b_only)
          and all(gain(primary) > gain(controls[k]) for k in rivals) and beaten >= 950
          and all(gain(v) > 0 for k, v in controls.items() if k not in rivals)):
        print("CANDIDATE on reused records only.")
    else:
        print("INCONCLUSIVE. The candidate gates did not all pass.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="contains S19A/ and S06/")
    parser.add_argument("--events", type=Path, help="write the auditable forecast table")
    args = parser.parse_args()
    evaluate(args.directory, args.events)
