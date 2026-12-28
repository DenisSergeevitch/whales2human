"""Check archived caller pruning without importing the scorer."""
import csv
import gzip
import hashlib
import io
import json
import math
import re
import subprocess
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import combinations

REV = "7a9de66af43a81953691d8bdce150682aebfb3d5"


def get(filename, expected):
    blob = subprocess.run(
        ["git", "show", f"{REV}:experiments/near-quiet/{filename}"],
        check=True, stdout=subprocess.PIPE,
    ).stdout
    header = b"blob %d\0" % len(blob)
    if hashlib.sha1(header + blob).hexdigest() != expected:
        raise ValueError(filename)
    return list(csv.DictReader(io.StringIO(
        (gzip.decompress(blob) if filename.endswith(".gz") else blob).decode())))


def separation(a, b):
    difference = abs(a - b)
    return min(difference, 360 - difference)


def compatibility(directions, angle):
    ordered = sorted((separation(direction, angle), i) for i, direction in enumerate(directions))
    if ordered and ordered[0][0] < 6:
        if len(ordered) > 1 and ordered[0][0] == ordered[1][0]:
            return ordered[0][1], False
        return ordered[0][1], True
    return None, False


def archive(excluded=None):
    whales = get("whales.csv.gz", "c9a9ed377cf06ede90d46e01bc7f1bd99ba7bb76")
    rows = get("rows.csv", "742eaf295dbbbbfe5f9982f11932556e651d30fa")
    metadata = {(r["recorder"], r["recording"]): r for r in whales}
    if len(metadata) != len(whales) or len({key[0] for key in metadata}) != 13:
        raise ValueError("Invalid recording inventory")
    records = defaultdict(list)
    counts = Counter()
    for row in rows:
        key = (row["recorder"], row["recording"])
        if key not in metadata:
            raise ValueError("Candidate is missing metadata")
        if key[0] == excluded:
            continue
        counts["raw"] += 1
        if Decimal(row["scatter"]) < Decimal("0.06"):
            records[key].append((Decimal(row["begin"]), Decimal(row["end"]), Decimal(row["bearing"])))
    contribution = defaultdict(list)
    possible = []
    for key, row in metadata.items():
        if key[0] == excluded:
            continue
        counts["recordings"] += 1
        directions = tuple(map(Decimal, row["bearings"].split()))
        near = Counter()
        for a, b in combinations(range(len(directions)), 2):
            if separation(directions[a], directions[b]) < 30:
                near.update([a, b])
        candidates = sorted(records[key], key=lambda candidate: candidate[0])
        assignments = [compatibility(directions, item[2]) for item in candidates]
        retention = []
        conflicts = {}
        for i, candidate in enumerate(candidates):
            blockers = [j for j in retention if separation(candidate[2], candidates[j][2]) < 15]
            if blockers:
                conflicts[i] = blockers
            else:
                retention.append(i)
        counts["retained"] += len(retention)
        counts["pruned"] += len(conflicts)
        counts["directions"] += len(directions)
        counts["no_directions"] += not directions
        assignment_counts = Counter(assignments[i][0] for i in retention)
        discarded_directions = set()
        restored = set()
        overlapping = set()
        for i, blockers in conflicts.items():
            track, unique = assignments[i]
            if not unique:
                counts["pruned_without_unique_track"] += 1
            elif assignment_counts[track]:
                counts["pruned_already_credited"] += 1
            else:
                discarded_directions.add(track)
                for j in blockers:
                    other, other_unique = assignments[j]
                    if other_unique and track != other:
                        restored.add(track)
                        if max(candidates[i][0], candidates[j][0]) < min(candidates[i][1], candidates[j][1]):
                            overlapping.add(track)
        counts["track_preserving"] += len(restored)
        counts["overlap"] += len(overlapping)
        counts["permissive"] += len(discarded_directions)
        if directions:
            day = re.search(r"\.(\d{8})T", key[1]).group(1)
            stratum = (key[0], day, int(row["seconds"]) > 400)
            features = [(near[i], len(directions) - 1 - near[i]) for i in range(len(directions))]
            for i, (close, far) in enumerate(features):
                credit = (30 * assignment_counts[i] - len(retention)) / (30 - len(directions))
                contribution[stratum].append((close, far, credit))
            for track in discarded_directions:
                possible.append((stratum, features, track))
    affected = {entry[0] for entry in possible}
    informative = {key: value for key, value in contribution.items()
                   if key in affected or any(t[2] for t in value)}
    return counts, informative, possible


def statistics(strata, beta, gamma):
    values = []
    means = {}
    for block, terms in strata.items():
        weights = [math.exp(beta * close + gamma * far) for close, far, _ in terms]
        norm = math.fsum(weights)
        m_close = math.fsum(w * t[0] for w, t in zip(weights, terms)) / norm
        m_far = math.fsum(w * t[1] for w, t in zip(weights, terms)) / norm
        means[block] = m_close
        values.extend((y * (close - m_close), y * (far - m_far)) for close, far, y in terms)
    return math.fsum(x for x, _ in values), math.fsum(y for _, y in values), means


def solve(strata, farther_only=False):
    beta = gamma = 0.0
    dx = 0.00001
    for _ in range(40):
        near, far, _ = statistics(strata, beta, gamma)
        if abs(far) < 1e-10 and (farther_only or abs(near) < 1e-10):
            return beta, gamma
        near_g, far_g, _ = statistics(strata, beta, gamma + dx)
        b, d = (near_g - near) / dx, (far_g - far) / dx
        if farther_only:
            gamma -= far / d
        else:
            near_b, far_b, _ = statistics(strata, beta + dx, gamma)
            a, c = (near_b - near) / dx, (far_b - far) / dx
            det = a * d - c * b
            beta -= (near * d - far * b) / det
            gamma -= (a * far - c * near) / det
    raise RuntimeError("The independent estimating equation did not converge")


def verify(excluded=None):
    counts, strata, possible = archive(excluded)
    beta, _ = solve(strata)
    _, gamma = solve(strata, farther_only=True)
    baseline, _, means = statistics(strata, 0, gamma)
    increments = (sum((30 * (i == track) - 1) / (30 - len(features)) *
                      (close - means[stratum]) for i, (close, _) in enumerate(features))
                  for stratum, features, track in possible)
    relief = math.fsum(max(0, increment) for increment in increments)
    return {"counts": counts, "factor": math.exp(beta), "baseline": baseline,
            "maximum_relief": relief, "upper": baseline + relief}


if __name__ == "__main__":
    print(json.dumps({"all": verify(), "without_georges2024": verify("georges2024")},
                     indent=2, sort_keys=True))
