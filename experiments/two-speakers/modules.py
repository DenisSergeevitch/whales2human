"""Post hoc coverage only. No phase scores or trial rankings are read."""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.signal import sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import BIN, FILTER, HALF, REF, dropout, half_errors, read, verify


def microphone(signals, raw, floors, starts, channel):
    a, b, t = starts
    solo = [x[:, channel] for x in signals[:2]]
    errors = set()
    if any(dropout(x[i:i+BIN, channel:channel+1]) for x, i in zip(raw, starts)):
        errors.add("gap")
    for x, j, minimum in zip(solo, (a, b), floors):
        if np.mean(x[j:j+BIN]**2) < minimum[channel]:
            errors.add("quiet")
    for h in (0, HALF):
        target = signals[2][t+h:t+h+HALF, channel]
        errors.update(half_errors(solo, (a+h, b+h), target))
    return sorted(errors)


def supported(errors, ignore_lag=False):
    passing = [not e or (ignore_lag and e == ["drift"]) for e in errors]
    return (np.array(passing).reshape(3, 4).sum(axis=1) >= 3).astype(int).tolist()


def describe(rows, field):
    hits = np.array([r[field] for r in rows])
    all_three = [r for r in rows if sum(r[field]) == 3]
    sets = Counter(r["sample"] for r in all_three)
    kept = {r["sample"]: r["pair"] for r in all_three if sets[r["sample"]] >= 4}
    return dict(by_module=hits.sum(axis=0).tolist(),
                multiplicity=np.bincount(hits.sum(axis=1), minlength=4).tolist(),
                all_by_pair=dict(Counter(r["pair"] for r in all_three)),
                retained_sets=len(kept), retained_pairs=len(set(kept.values())))


def coverage(root):
    gate = verify(root)
    rows = []
    for entry in gate["samples"]:
        if len(entry["windows"]) < 4:
            continue
        raw, ids = read(root, entry["sample"])
        if ids != entry["sha256"]:
            raise ValueError("Audio changed after alignment")
        raw = [x[:, 4:] for x in raw]
        signals = [sosfiltfilt(FILTER, x.astype(float), axis=0) for x in raw]
        floors = [0.01 * np.mean(x[REF]**2, axis=0) for x in signals[:2]]
        for a, b, t in entry["windows"]:
            row = dict(sample=entry["sample"], pair=entry["pair"], starts=[a, b, t])
            for kind, shift in (("aligned", 0), ("wrong", 3*BIN)):
                starts = (a-shift, b-shift, t)
                problems = [microphone(signals, raw, floors, starts, k) for k in range(12)]
                row[kind] = supported(problems)
                if kind == "aligned":
                    row["reasons"] = problems
                    row["without_lag"] = supported(problems, True)
            rows.append(row)
    if len(rows) != 229 or len({r["sample"] for r in rows}) != 25:
        raise ValueError("Original playback gate did not reproduce")
    counts = {k: describe(rows, k) for k in ("aligned", "wrong", "without_lag")}
    aligned = counts["aligned"]
    broad = (aligned["multiplicity"][3] >= len(rows)/2 and aligned["retained_sets"] >= 16
             and aligned["retained_pairs"] >= 5 and counts["wrong"]["multiplicity"][3] <= len(rows)*0.05)
    failures = Counter(e for r in rows for mic in r["reasons"] for e in mic)
    return dict(counts=counts, broad=broad, failures=failures, rows=rows)


if __name__ == "__main__":
    print(json.dumps(coverage(Path(sys.argv[1])), indent=2))
