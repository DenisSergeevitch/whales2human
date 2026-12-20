"""Optional exhaustive truncation check on all single-cue pressure cases, including abstentions."""

import argparse
import csv
from collections import Counter, defaultdict
from functools import partial
from pathlib import Path

import analysis
import predict
import signals
import tetra
from bounds import SETS


def recordings(inputs, name, wanted):
    split = name.split("-")[0]
    if name.endswith("-array"):
        folder = inputs / "S08"
        intervals = signals.geometries(folder)
        lines = (signals.HERE / (split + ".sha256")).read_text().splitlines()
        hashes = {Path(p).name: sha for sha, p in map(str.split, lines)}
        for row in signals.schedule(split):
            if row["file"] in wanted:
                yield partial(signals.array_recording, folder, row, intervals, hashes[row["file"]])
    else:
        for path, day, enc in tetra.slices(inputs / "S09", split, "second" in name):
            if path.name in wanted:
                yield partial(tetra.read, path, day, enc, 0.4)


def inputs_at_cutoff(c):
    return c.a, c.b, c.features(), c.issue, analysis.predictions(c), c.status == "before_cut"


def audit(inputs, folder, name):
    rows = defaultdict(dict)
    with (folder / (name + "-cases.csv")).open() as f:
        for r in csv.DictReader(f):
            key = int(r["b"].split()[-1])
            assert key not in rows[r["file"]]
            rows[r["file"]][key] = r
    checked = Counter()
    for read in recordings(inputs, name, rows):
        full = read()
        cases = next(predict.evaluate(full))[1]
        recorded = rows.pop(full.name)
        assert len(cases) == len(recorded)
        for c in cases:
            saved = recorded[c.b.end.locator]
            assert saved["status"] == c.status and int(saved["a"].split()[-1]) == c.a.end.locator
            assert float(saved["issue_s"]) == c.issue
            if c.issue > full.end + 0.038 + 1e-10:
                assert c.status == "edge"
                checked["no_issue"] += 1
                continue
            truncated = read(stop=c.issue)
            end = c.issue - 0.050 + 1e-10
            prior = [m for m in full.marks if m.time <= end]
            prefix = [m for m in truncated.marks if m.time <= end]
            assert prior == prefix, (full.name, c.issue, "detector")
            # The forecast cannot depend on even the most recent 50 ms of detected marks.
            truncated.marks = prefix
            trials = next(predict.evaluate(truncated))[1]
            (earlier,) = [t for t in trials if t.b.end.locator == c.b.end.locator]
            assert inputs_at_cutoff(earlier) == inputs_at_cutoff(c), (full.name, c.issue, "selection")
            checked[c.status] += 1
        print(name, full.name, len(cases), flush=True)
    assert not rows and checked
    print(name, "verified", checked.total() - checked["no_issue"], dict(sorted(checked.items())), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("inputs", type=Path)
    p.add_argument("results", type=Path)
    p.add_argument("groups", nargs="*", help="H B C X for transfer, h b c for development")
    args = p.parse_args()
    for key in args.groups or "hbcHBCX":
        if key not in "hbcHBCX" or len(key) != 1:
            p.error("Unrecognized group")
        name = SETS[key.upper()][0]
        audit(args.inputs, args.results, name.replace("test-", "dev-") if key.islower() else name)
