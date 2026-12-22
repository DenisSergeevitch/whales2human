"""Refit the original and clock-corrected T-687 comparisons without Mendeley."""
import argparse
import csv
import gzip
import hashlib
import io
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score

PAIRS = [*score.PAIRS, score.APRIL]
HEADER = ["tag", "stop", "tick", "depth", "pitch", "log_sd_10s", "log_sd_5s"]


def derive(root, marks):
    """Select sensor endpoints only. No click times, cues, labels or fits."""
    tags = {k: score.read_tag(root, k, v) for k, v in marks.items()}
    issues = defaultdict(set)

    def capture(tag, i):
        issues[tag.name].add(i)

    for a, b, delay in PAIRS:
        for step in (0, 11230):
            score.build(tags[a], tags[b], delay, step=step, capture=capture)

    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(HEADER)
    for name in sorted(issues):
        tag = tags[name]
        # At issue, at cutoff and 10 and 20 s earlier, and at target end.
        ticks = {i+d for i in issues[name] for d in (0, -50, -150, -250, 100)}
        for j in sorted(ticks):
            values = [tag.depth[j], tag.pitch[j], score.activity(tag, j)]
            if j in issues[name]:
                values.append(score.activity(tag, j, 50))
            if not np.isfinite(values).all():
                raise ValueError(f"Incomplete block on {name} at {j}")
            row = [f"{v:.10f}" for v in values]
            if len(row) == 3:
                row.append("")
            writer.writerow([name, len(tag.depth), j, *row])
    return stream.getvalue().encode()


def load(marks):
    raw = gzip.decompress((HERE/"motion.csv.gz").read_bytes())
    if hashlib.sha256(raw).hexdigest() != (HERE/"motion.sha256").read_text().split()[0]:
        raise ValueError("Wrong movement summary")
    rows = csv.reader(io.StringIO(raw.decode()))
    if next(rows) != HEADER:
        raise ValueError("Unexpected columns")
    tags = {}
    for name, stop, tick, depth, pitch, ten, five in rows:
        if name not in tags:
            times, lines, _ = map(np.array, zip(*marks[name]))
            times, keep = np.unique(times, return_index=True)
            tags[name] = score.Tag(name, times, lines[keep], np.full(int(stop), np.nan),
                                   np.full(int(stop), np.nan), None, {})
        tag, j = tags[name], int(tick)
        if len(tag.depth) != int(stop) or (j, 100) in tag.summaries:
            raise ValueError(f"Inconsistent summary for {name} at {j}")
        tag.depth[j], tag.pitch[j] = float(depth), float(pitch)
        tag.summaries[j, 100] = float(ten)
        if five:
            tag.summaries[j, 50] = float(five)
    return tags


def replay(root, tags, label, step):
    print(label, "MSE order: repeat own no_self context plus")
    days = [score.build(tags[a], tags[b], dt, step=step, verbose=True) for a, b, dt in PAIRS]
    dev = [r for day in days[:-1] for r in day]
    gain = score.forecast(dev, label, out=root/f"{label}-dev.csv")
    score.rotations(dev, gain)
    for omit in sorted({r.date for r in dev}):
        score.forecast([r for r in dev if r.date != omit], "omit "+omit)
    score.forecast(dev, "plant", plant=True)
    score.forecast(dev+days[-1], label+" April", april=True, out=root/f"{label}-april.csv")
    return {(r.b, r.t): r.target for day in days for r in day}


def compare(original, corrected):
    for day in ("078", "091"):
        old, new = [{k for k in rows if k[0][5:8] == day} for rows in (original, corrected)]
        changed = sum(original[k] != corrected[k] for k in old & new)
        print(day, "left", len(old-new), "entered", len(new-old),
              "retained", len(old & new), "of which target changed", changed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--derive", action="store_true", help="rebuild motion.csv from the ten S06 files")
    args = parser.parse_args()
    if args.data.resolve().is_relative_to(HERE.parents[1]):
        parser.error("Use a directory outside the repository")
    marks = score.read_clicks(args.data, PAIRS)
    if args.derive:
        data = derive(args.data, marks)
        (args.data/"motion.csv").write_bytes(data)
        print(hashlib.sha256(data).hexdigest(), " motion.csv")
    else:
        tags = load(marks)
        original = replay(args.data, tags, "original", 0)
        corrected = replay(args.data, tags, "corrected", 11230)
        compare(original, corrected)
