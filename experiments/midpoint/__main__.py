"""Run with python -I experiments/midpoint INPUTS [--test] [--out DIRECTORY]."""

import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path

import analysis
import numpy as np
import predict
import reach
import signals

# Non-wrapping, non-integer offsets in seconds, in both directions.
SHIFTS = [0.0] + [i * np.sqrt(2) / 4 for i in range(-27, 28) if abs(i) >= 4]


def arrays(root, split, reverse, audit):
    folder = root / "S08"
    intervals = signals.geometries(folder)
    hashes = {
        Path(p).name: sha
        for sha, p in (line.split() for line in (signals.HERE / (split + ".sha256")).read_text().splitlines())
    }
    checked = set()
    for row in signals.schedule(split):
        sha = hashes[row["file"]]
        rec = signals.array_recording(folder, row, intervals, sha, reverse)
        if audit and rec.day not in checked:
            candidates = next(predict.evaluate(rec))[1]
            c = next((c for c in candidates if c.status not in ("before_cut", "in_buffer")), None)
            if c:
                short = signals.array_recording(folder, row, intervals, sha, reverse, c.issue)
                prior = [m for m in rec.marks if m.time <= c.issue - 0.050]
                if prior != [m for m in short.marks if m.time <= c.issue - 0.050]:
                    raise ValueError("Pressure prefix changed")
                options = next(predict.evaluate(short))[1]
                if not any((v.b, v.a, v.features()) == (c.b, c.a, c.features()) for v in options):
                    raise ValueError("Forecast prefix changed")
                checked.add(rec.day)
                print("prefix", rec.name, c.b.end.locator, "unchanged")
        yield rec


def buoys(root, split, second, side, audit):
    import tetra

    checked = set()
    for path, day, encounter in tetra.slices(root / "S09", split, second):
        rec = tetra.read(path, day, encounter, side)
        if audit and day not in checked:
            options = next(predict.evaluate(rec))[1]
            c = next((c for c in options if c.status not in ("before_cut", "in_buffer")), None)
            if c:
                prefix = tetra.read(path, day, encounter, side, c.issue)
                prior = [m for m in rec.marks if m.time <= c.issue - 0.050]
                if prior != [m for m in prefix.marks if m.time <= c.issue - 0.050]:
                    raise ValueError("Buoy prefix changed")
                if not any(
                    (v.b, v.a, v.features()) == (c.b, c.a, c.features())
                    for v in next(predict.evaluate(prefix))[1]
                ):
                    raise ValueError("Buoy forecast changed")
                checked.add(day)
                print("prefix", rec.name, c.b.end.locator, "unchanged")
        yield rec


def details(c, model):
    r = c.rec
    row = {
        "day": r.day,
        "encounter": r.encounter,
        "file": r.name,
        "status": c.status,
        "b": " ".join(str(m.locator) for m in c.b.marks),
        "a": " ".join(str(m.locator) for m in c.a.marks),
        "next": c.target.locator if c.target else "",
        "issue_s": c.issue,
        "b_s": c.b.end.time,
        "a_s": c.a.end.time,
        "phase": c.phase,
        "b_feature": c.b.end.feature,
        "a_feature": c.a.end.feature,
        "corroborated": sum(m.corroboration is not None for m in c.a.marks + c.b.marks),
        "blind_anchors": int(c.b.end.blind and c.a.end.blind),
        "blind_return": int(c.target.blind) if c.target else "",
        "density": c.density,
    }
    for k, v in analysis.predictions(c, model).items():
        row[k + "_ms"] = 1000 * v
    if c.status in ("scored", "local_only"):
        row.update(
            observed_ms=1000 * c.outcome,
            gain_ms=analysis.saving(c),
            base_error_ms=1000 * abs(c.outcome - c.b.period),
            adjusted_error_ms=1000 * abs(c.outcome - c.b.period - c.correction),
        )
    return row


def write(path, rows):
    if rows:
        with path.open("w", newline="") as f:
            fields = dict.fromkeys(key for row in rows for key in row)
            writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


def run(records, name, out, model=None, train=False, literal=False, folder=None):
    print("\n", name, flush=True)
    flow, limits = [], []
    if folder:
        intervals = signals.geometries(folder)
    days = defaultdict(Counter)
    data = defaultdict(list)
    for rec in records:
        for shift, cases, counts in predict.evaluate(rec, SHIFTS, literal):
            data[shift].extend(cases)
            if not shift:
                if folder:
                    limits.extend(reach.measure(folder, intervals, cases))
                days[rec.day].update(counts)
                flow.append(dict(day=rec.day, encounter=rec.encounter, file=rec.name, **counts))
    if not flow:
        raise ValueError("Empty recording list")
    print(f"{len(flow)} file keys, {len(days)} day groups")
    for day in sorted(days):
        g = [c for c in data[0] if c.rec.day == day and c.status == "scored"]
        print(day, days[day]["stable"], len(g), f"{analysis.average(g):+.6f}" if g else "NA")
    print("flow", dict(sorted(sum(days.values(), Counter()).items())))
    scored = [c for c in data[0] if c.status == "scored"]
    if train and len(scored) >= 30:
        model = analysis.fit(scored)
        print("Context error in sample")
    analysis.describe(data[0], model, extension=name.startswith("extension-"))
    analysis.decoy_summary(data)
    if folder:
        reach.summary(limits)
    if out:
        write(out / (name + "-reach.csv"), limits)
        write(out / (name + "-flow.csv"), flow)
        write(out / (name + "-cases.csv"), [details(c, model) for c in data[0]])
    return model


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("inputs", type=Path)
    p.add_argument("--checks", action="store_true", help="run artificial examples only")
    p.add_argument("--blind", action="store_true", help="independent replay on the exported test cases")
    p.add_argument("--angles", action="store_true", help="repeat angular check on all primary test cases")
    p.add_argument("--bearing", action="store_true", help="two-station angular bound, including prefix")
    p.add_argument("--geometry", action="store_true", help="three-station diagnostic on the selected packet")
    p.add_argument("--witness", action="store_true", help="additional stations and direction-free competitors")
    p.add_argument("--paired", action="store_true", help="post-score comparison on synchronized buoys")
    p.add_argument("--controls", action="store_true", help="check other soundscapes only")
    p.add_argument("--labels", action="store_true", help="align and check human species boxes only")
    p.add_argument("--calibration", action="store_true", help="check S09 archived emissions only")
    p.add_argument("--extension", action="store_true", help="Rec-B equal-duration sample, after development")
    p.add_argument("--test", action="store_true", help="include the fixed transfer set")
    p.add_argument("--literal", action="store_true", help="replay literal binary comparisons")
    p.add_argument("--out", type=Path, help="write detailed decisions outside the repository")
    p.add_argument("--source", choices=("both", "array", "ipi", "buoy"), default="both")
    p.add_argument("--effective", action="store_true", help="exploratory 0.40 m aperture")
    p.add_argument("--second", action="store_true", help="use the companion buoy")
    p.add_argument("--reverse", action="store_true", help="use the opposite hydrophone cluster")
    p.add_argument("--reach", action="store_true", help="audit selected lags at full resolution")
    p.add_argument("--audit", action="store_true", help="re-read prefixes through the first issue per day")
    args = p.parse_args()
    if args.extension and (args.test or args.source != "buoy" or args.second or args.paired):
        p.error("Use --extension with --source buoy and neither --test, --second nor --paired")
    if args.controls:
        import tetra

        tetra.controls(args.inputs / "S09")
        return
    if args.labels:
        import annotations

        annotations.run(args.inputs)
        return
    if args.calibration:
        import calibration

        calibration.run(args.inputs / "S09" / "calibration")
        return
    if args.checks:
        import checks

        checks.check()
        return
    if args.out:
        args.out.mkdir(parents=True, exist_ok=True)
    if args.angles:
        import survey

        if not args.out:
            p.error("--angles requires --out with paired and blind tables")
        survey.run(args.inputs / "S09", args.out)
        return
    if args.bearing:
        import bearing

        bearing.run(args.inputs / "S09")
        return
    if args.geometry:
        import triangle

        triangle.run(args.inputs / "S09")
        return
    if args.blind:
        import blind

        if not args.out:
            p.error("--blind requires --out containing the case and paired tables")
        blind.run(args.inputs / "S09", args.out)
        return
    if args.witness:
        import witness

        witness.run(args.inputs / "S09", args.out)
        return
    models = {}
    splits = ("dev", "test") if args.test else ("dev",)
    for split in ("dev", "extension") if args.extension else splits:
        if args.paired:
            import paired

            paired.run(args.inputs, split, 0.4 if args.effective else 0.5, args.out)
            continue
        if args.source == "buoy":
            tag = "second" if args.second else "buoy"
            if args.effective:
                tag += "-40"
            stream = buoys(args.inputs, split, args.second, 0.4 if args.effective else 0.5, args.audit)
            models[tag] = run(stream, split + "-" + tag, args.out, models.get(tag), split == "dev")
            continue
        if args.source != "ipi":
            tag = "reverse" if args.reverse else "array"
            stream = arrays(args.inputs, split, args.reverse, args.audit)
            folder = args.inputs / "S08" if args.reach and not args.reverse else None
            models[tag] = run(
                stream, split + "-" + tag, args.out, models.get(tag), split == "dev", args.literal, folder
            )
        if args.source != "array":
            records = list(
                signals.workbook(args.inputs / "IPI_dataset.xlsx", split, 0 if args.literal else 1e-9)
            )
            for kind in ("ipi", "first"):
                batch = (r for r in records if r.source == kind)
                models[kind] = run(
                    batch, split + "-" + kind, args.out, models.get(kind), split == "dev", args.literal
                )


if __name__ == "__main__":
    main()
