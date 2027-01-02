"""Independently recheck the decisive coverage counts without scoring lunges."""
import argparse
from collections import Counter, defaultdict
from hashlib import file_digest
import json
from math import floor, isfinite
import os
from pathlib import Path

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

from scipy.io import loadmat

PREFIX = "Bm190916-TDR"
FILES = {
    "14 1Hzprh.mat": "083608e75c62bcdadd44cc3b69afde315947e743b5c36dd89687459b2a711618",
    "15 1Hzprh.mat": "b4c84e3c2693e93e973a274e004e329dfc00f36d019849cf4ffa47ea88a8cef3",
    "14 lunges.mat": "1f8cd07da6f16f99ce53b86ed7779284fbb94bf1a2bcf02f13d639f6b4682359",
    "15 lunges.mat": "719ccac468d92efa34c5a643ec87a0c1dbd2d4bde04c62da5602beb99efb2918",
}


def sample_second(value):
    return floor((float(value) - 719529) * 86400 + 0.5)


def verify(directory):
    paths = {name: directory / (PREFIX + name) for name in FILES}
    for name, path in paths.items():
        with path.open("rb") as stream:
            checksum = file_digest(stream, "sha256").hexdigest()
        if checksum != FILES[name]:
            raise ValueError(f"SHA-256 does not match: {path.name}")

    fields = loadmat(paths["14 lunges.mat"], variable_names=["AuditDN", "AuditType"])
    unique = set()
    times = fields["AuditDN"].ravel()
    kinds = fields["AuditType"].ravel()
    for time, kind in zip(times, kinds, strict=True):
        if isfinite(time):
            if kind not in (1, 2, 3):
                raise ValueError("Unexpected audit category")
            ms = floor((float(time) - 719529) * 86400000 + 0.5)
            unique.add((ms, int(kind)))
    candidates = [ms for ms, kind in sorted(unique) if kind == 2]
    offsets = (0, -5, -2, 2, 5)
    # Keep only raw depth samples relevant to a declared pre-landmark window.
    seconds = {(ms + 999) // 1000 for ms in candidates}
    needed = set()
    for t in seconds:
        needed.update(range(t - 305, t + 6))

    depth = {}
    limits = {}
    for tag in ("14", "15"):
        values = loadmat(paths[tag + " 1Hzprh.mat"], variable_names=["DN", "p", "tagon"])
        index = defaultdict(list)
        start = None
        end = None
        previous = None
        for raw_t, p, on in zip(values["DN"].ravel(), values["p"].ravel(), values["tagon"].ravel(), strict=True):
            t = sample_second(raw_t)
            if previous is not None and raw_t < previous:
                raise ValueError("Depth timestamps out of order")
            previous = raw_t
            if on == 1:
                if start is None:
                    start = t
                end = t
            if t in needed:
                index[t].append((p, on))
        if start is None:
            raise ValueError("No tag-on interval")
        depth[tag] = index
        limits[tag] = (start, end)

    def state(samples):
        if not samples:
            return "absent"
        if len(samples) != 1:
            return "duplicate"
        p, worn = samples[0]
        if worn != 1:
            return "tag_off"
        if not isfinite(p):
            return "nonfinite_depth"
        if p < 0:
            return "negative_depth"
        return "trusted"

    results = {}
    for shift in offsets:
        lo = max(limits["14"][0], limits["15"][0] + shift)
        hi = min(limits["14"][1], limits["15"][1] + shift)
        counts = Counter()
        causes = {tag: Counter() for tag in depth}
        anchor = {tag: Counter() for tag in depth}
        longest = {tag: [] for tag in depth}
        used = set()
        depth_screen = Counter()
        for ms in candidates:
            if not lo * 1000 <= ms <= hi * 1000:
                continue
            counts["candidates"] += 1
            landmark = (ms + 999) // 1000
            other = any((time, kind) != (ms, 2) and ms - 30_000 <= time <= landmark * 1000 for time, kind in unique)
            if other:
                counts["not_isolated"] += 1
                continue
            if landmark in used:
                counts["duplicate_landmark"] += 1
                continue
            used.add(landmark)
            bad_tags = []
            signed_coverage = True
            below_ten = []
            for tag, adjustment in (("14", 0), ("15", shift)):
                checks = [
                    state(depth[tag].get(second))
                    for second in range(landmark - adjustment, landmark - adjustment - 301, -1)
                ]
                bad = set(checks) - {"trusted"}
                signed_coverage &= not (bad - {"negative_depth"})
                if any(
                    len(readings) != 1 or not isfinite(readings[0][0]) or readings[0][0] < 10
                    for readings in (
                        depth[tag].get(landmark - adjustment - lag, [])
                        for lag in range(6)
                    )
                ):
                    below_ten.append(tag)
                causes[tag].update(bad)
                anchor[tag][checks[0]] += 1
                longest[tag].append(next((i for i, label in enumerate(checks) if label != "trusted"), 301))
                if bad:
                    bad_tags.append(tag)
            if signed_coverage:
                depth_screen["with_complete_finite_signed_depth"] += 1
                key = "fails_depth_" + "_and_".join(below_ten) if below_ten else "passes_depth"
                depth_screen[key] += 1
            if bad_tags:
                counts["past_coverage_loss"] += 1
                counts["fails_" + "_and_".join(bad_tags)] += 1
            else:
                counts["passes_past_coverage"] += 1
        if counts["past_coverage_loss"] != counts["candidates"] or counts["candidates"] != 43:
            raise AssertionError("Frozen coverage result not reproduced")
        results[shift] = {
            "counts": counts,
            "post_score_depth_only_diagnostic": depth_screen,
            "anchor_states": anchor,
            "preceding_window_causes": causes,
            "max_trusted_seconds_back_from_landmark_in_301_s_window": {
                tag: max(sizes) for tag, sizes in longest.items()
            },
        }
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    print(json.dumps(verify(parser.parse_args().input_dir), indent=2))
