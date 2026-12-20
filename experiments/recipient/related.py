"""Optional overlap checks. Run with the pinned #172 CSV and the extra S06 tag for #155."""
import argparse
from collections import Counter, defaultdict
from hashlib import file_digest
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from forecast import EARLY, LATE, RELEASE, SEC, checked, crossing, sensor, sensor_name
from movement import runs
from review import read


def pinned(path, digest):
    with path.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != digest:
            raise ValueError(f"Unexpected version of {path.name}")
    return path


def all_tags(days):
    return {d[:3] + suffix for d in days for suffix in d[3:]}


def cues(root, csv_path):
    """Compare #172 by the fields it actually publishes. REC is a segment ID."""
    pinned(csv_path, "ae7ab44c0364e30ad1638c253ef9f81486bacaed2999dc1a867b41c36a8a3b3a")
    reference = Counter((r["row"], int(r["whale"]), int(r["fast"]), int(r["departed"]),
                         float(r["speed"])) for r in read(csv_path))
    calls = read(checked(root, "S01/sperm-whale-dialogues.csv"))
    found = defaultdict(list)
    for tag in sorted(all_tags(EARLY)):
        depth, _, step = sensor(root, tag)
        for row, r in enumerate(calls, 2):
            if r["REC"][2:6] != tag or r["Whale"] == "1" or int(r["nClicks"]) < 5:
                continue
            t = float(r["TsTo"])
            span = sum(float(r[f"ICI{k}"]) for k in range(1, 5))
            k = int(10 * (t + span))
            if not (5 <= k < len(depth)-600 and depth[k] <= 10):
                continue
            passed = int(depth[k:k+600].max() > 30)
            a, b = max(0, round((t-6)*10)), round((t-1)*10)
            speed = round(float((depth[b]-depth[a])/5), 3) if b > a else 0.
            key = (r["REC"], int(r["Whale"]), int(span < .5), passed, speed)
            hit = crossing(depth, round((t+span)*SEC), step) if passed else None
            found[key].append((row, None if hit is None else hit*step/SEC))
    counts = Counter({k: len(v) for k, v in found.items()})
    if counts != reference:
        raise ValueError(f"#172 mismatch, missing {(reference-counts).total()}, extra {(counts-reference).total()}")
    print("#172 rows, distinct keys", counts.total(), len(counts))
    positives = [v for k, v in found.items() if k[3]]
    print("S01 rows and sustained crossings for positive keys", positives)


def selected_crossings(root, extra):
    """Reconstruct only the movement and number-of-references filters of #155."""
    pinned(extra, "f01720a148eed19fbffafa9a29f5d683de84a584b377b4bb96771f73d7bb6d51")
    tags = (all_tags(EARLY + LATE) - {"133b", "134a"}) | {"103a", "114a"}
    for tag in sorted(tags):
        path = extra if tag == "114a" else checked(root, "S06/" + sensor_name(tag))
        data = loadmat(path, squeeze_me=True, variable_names=["p", "Aw", "fs"])
        if float(data["fs"]) != 10:
            raise ValueError(tag)
        p = data["p"]
        end = len(p)
        deeper = np.flatnonzero(p >= 1)
        last = int(deeper[-1]+1) if deeper.size else 0
        if tag in {"078a", "090b", "119a", "119b"}:
            end = min(end, RELEASE[tag]*10)
        if len(p)-last >= 6000:
            end = min(end, last)
        valid = np.isfinite(p) & np.isfinite(data["Aw"]).all(axis=1)
        valid[max(0, end-600):] = False
        if not valid.any() or (p[valid] < -5).mean() > .01:
            continue
        stays = runs((p <= 10) & valid, 600)
        lengths = stays[:, 1] - stays[:, 0]
        for a, b in stays[lengths >= 1800]:
            deep = np.flatnonzero(p[b:b+3000] >= 30)
            if deep.size and valid[a:b+deep[0]+1].all():
                yield tag, int(b + deep[0]), np.count_nonzero(lengths >= b-a+1200) >= 2


def dives(root, extra, folder):
    records = read(folder / "primary/directions.csv")
    candidates = list(selected_crossings(root, extra))
    print("#155 eligible before matching, scored", len(candidates), sum(ok for _, _, ok in candidates))
    for tolerance in (.5, 1, 2):
        compare_times(candidates, records, tolerance)


def compare_times(candidates, records, tolerance):
    for label, subset in [("scored", True), ("abstained", False)]:
        matches = [(j, k) for j, (tag, sample, ok) in enumerate(candidates) if ok == subset
                   for k, r in enumerate(records)
                   if r["tag"] == tag and abs(sample/10 - float(r["tau"])) <= tolerance]
        left, right = Counter(j for j, _ in matches), Counter(k for _, k in matches)
        unique = [records[k] for j, k in matches if left[j] == right[k] == 1]
        print(tolerance, label, "one-to-one, paired returns, ambiguous links",
              len(unique), sum(bool(r["up"]) for r in unique), len(matches)-len(unique))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("inputs", "run", "table172", "sw114a"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    cues(args.inputs, args.table172)
    dives(args.inputs, args.sw114a, args.run)
