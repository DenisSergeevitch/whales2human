"""Independently recount W01 support using clock pair tables and exact peer totals."""
import csv
from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
import json
from math import isfinite
from pathlib import Path
from statistics import median
import sys

ROSTER = {
    day: tags.split() for day, tags in [
        ("2014-04-16", "sw106a sw106b"),
        ("2014-04-24", "sw114a sw114b"),
        ("2014-04-29", "sw119a sw119b"),
        ("2015-03-02", "sw061b"),
        ("2015-03-19", "sw078a sw078b sw078c"),
        ("2015-03-26", "sw085a"),
        ("2015-03-31", "sw090a sw090b"),
    ]
}
DIGESTS = (
    "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
)


def load(paths):
    data = {}
    for release, path in enumerate(map(Path, paths)):
        assert hashlib.sha256(path.read_bytes()).hexdigest() == DIGESTS[release]
        with path.open(encoding="utf-8-sig", newline="") as file:
            for line, record in enumerate(csv.DictReader(file), start=2):
                rec = record["REC"]
                tag = rec[:6]
                if not any(tag in tags for tags in ROSTER.values()):
                    continue
                n = int(record["nClicks"])
                intervals = [float(record.get(f"ICI{i}"))
                             if record.get(f"ICI{i}") else None for i in range(1, n)]
                start = float(record["TsTo"])
                assert isfinite(start)
                early = []
                clicks = [start]
                for gap in intervals[:3]:
                    if gap is None or not isfinite(gap) or gap <= 0:
                        break
                    early.append(gap)
                    clicks.append(clicks[-1] + gap)
                data[release, line] = (tag, rec, start, intervals, tuple(early), tuple(clicks))
    return data


def records_compatible(a, b):
    return a[:min(len(a), len(b))] == b[:min(len(a), len(b))]


def clock(offsets, start, same_tag):
    nearby = [(t, d) for t, d in offsets if 1 < abs(t - start) <= 300]
    if same_tag:
        if (sum(t < start for t, _ in nearby) < 2 or
                sum(t > start for t, _ in nearby) < 2):
            return None
        shifts = [d for _, d in nearby]
        return 0 if max(shifts) - min(shifts) <= .005 else None
    candidates = set()
    for _, minimum in nearby:
        members = tuple(i for i, (_, d) in enumerate(nearby) if minimum <= d <= minimum + .010)
        if len(members) >= 3:
            side = {nearby[i][0] < start for i in members}
            if len(side) == 2:
                candidates.add(members)
    if not candidates:
        return None
    size = max(map(len, candidates))
    best = [members for members in candidates if len(members) == size]
    return median(nearby[i][1] for i in best[0]) if len(best) == 1 else None


def pair_table(data, left, right, same_view, same_tag, eligible):
    anchor_pairs = []
    prefix_pairs = defaultdict(list)
    for a in left:
        _, rec_a, ts_a, _, pre_a, _ = data[a]
        if len(pre_a) != 3:
            continue
        for b in right:
            if a == b:
                continue
            _, rec_b, ts_b, _, pre_b, _ = data[b]
            if len(pre_b) != 3 or (same_tag and not records_compatible(rec_a, rec_b)):
                continue
            error = max(abs(x - y) for x, y in zip(pre_a, pre_b))
            dt = ts_b - ts_a
            if error <= .0020000000:
                prefix_pairs[a].append((b, dt))
            if error <= .0005 and (not same_tag or abs(dt) <= .0050000001):
                anchor_pairs.append((a, b, ts_a, dt))
    used_left = Counter(a for a, _, _, _ in anchor_pairs)
    used_right = Counter(b for _, b, _, _ in anchor_pairs)
    offsets = [(ts, dt) for a, b, ts, dt in anchor_pairs
               if used_left[a] == used_right[b] == 1]
    calibrated = {a: 0 if same_view else clock(offsets, data[a][2], same_tag)
                  for a in left}
    direct = defaultdict(list)
    decoys = [0, 0, 0, 0]
    possible = ({}, {})
    for a, correction in calibrated.items():
        if correction is None:
            continue
        for b, dt in prefix_pairs[a]:
            if abs(dt - correction) <= .0050000001:
                direct[a].append(b)
            for i, delta in enumerate((-1.7, -.8, .8, 1.7)):
                decoys[i] += abs(dt - correction + delta) <= .0050000001
        if a not in eligible and a not in direct:
            continue
        _, _, start, _, _, clicks = data[a]
        options = [[], []]
        for b in right:
            if a == b:
                continue
            _, _, other, _, _, arrivals = data[b]
            separation = abs(start + correction - other)
            if same_view:
                if separation <= .005:
                    for choices in options:
                        choices.append(b)
                continue
            minimum = min(abs(t + correction - s) for t in clicks for s in arrivals)
            for i, (radius, tolerance) in enumerate(((.250, .020), (.500, .040))):
                if separation <= radius or minimum <= tolerance:
                    options[i].append(b)
        for table, links in zip(possible, options):
            table[a] = links
    count = sum(map(len, direct.values()))
    return calibrated, direct, count, decoys, possible


def links_for_date(data, views, eligible):
    pairs = {}
    for first, left in views.items():
        for second, right in views.items():
            pairs[first, second] = pair_table(data, left, right, first == second,
                                             first[1] == second[1], eligible)
    return pairs


def provenance(row, tag, pairs, views, width):
    source = row[0], tag
    counterpart = 1 - row[0], tag
    supported = False
    uncertain = False
    overlap = False
    same = 0
    for target in views:
        transforms, tight, measure, decoys, relaxed = pairs[source, target]
        is_calibrated = transforms[row] is not None
        uncertain |= not is_calibrated
        supported |= target == counterpart and is_calibrated
        if not is_calibrated:
            continue
        alternatives = relaxed[width][row]
        if target[0] == source[0]:
            if alternatives:
                return "within"
            continue
        overlap |= bool(alternatives)
        direct = tight[row]
        if len(direct) != 1 or alternatives != direct or 10 * max(decoys) >= measure:
            continue
        inverse = direct[0]
        _, back, n, shifted, reverse = pairs[target, source]
        if back[inverse] == [row] and reverse[width].get(inverse) == [row] and 10 * max(shifted) < n:
            same += 1
    if same == 1:
        return "shared"
    if uncertain or not supported:
        return "clock"
    return "ambiguous" if overlap else "only"


def starting_speed(gaps):
    if min(gaps[:8]) < .01499999 or max(gaps[:2]) > .2300001:
        return None
    if max(gaps[:2]) >= .0999999999:
        side = int(gaps[0] < gaps[1]) + 1
        value = median(gaps[side:side + 6])
    else:
        value = median(gaps[:6])
    return value if .03 <= value <= .06 else None


def screen(data, keys):
    samples = {}
    prior = defaultdict(list)
    for key in keys:
        tag, _, onset, intervals, _, _ = data[key]
        if len(intervals) < 8 or any(g is None or not isfinite(g) for g in intervals):
            continue
        if key[0] == 0:
            cumulative = 0.0
            times = [onset]
            for gap in intervals:
                cumulative += gap
                times.append(onset + cumulative)
            intervals = [times[i + 1] - times[i] for i in range(len(intervals))]
        elif min(intervals) <= 0:
            continue
        peers = prior[len(intervals)]
        if any(tag != prior_tag and max(abs(i - j) for i, j in zip(intervals, gaps)) < .002
               for prior_tag, gaps in peers):
            continue
        peers.append((tag, intervals))
        if starting_speed(intervals) is None or max(intervals[:2]) > .2300000001:
            continue
        gaps = [round(gap, 7) for gap in intervals]
        speed = starting_speed(gaps)
        if speed is not None:
            samples[key] = (gaps, speed)
    return samples


def cases(sample):
    opportunities = []
    for row, (gaps, pace) in sample.items():
        long_gaps = [i for i, t in enumerate(gaps, start=1) if i >= 8 and t >= .1]
        if not long_gaps:
            continue
        k = long_gaps[0]
        candidates = []
        for peer, (pp, pp_speed) in sample.items():
            if len(pp) >= k and all(g < .1 for g in pp[7:k]):
                dt = abs(sum(pp[:k]) - sum(gaps[:k]))
                dp = abs(pace - pp_speed)
                if dt <= .1 and dp <= .01:
                    candidates.append((dt + 4 * dp, peer, len(pp) <= k + 2))
        candidates.sort()
        opportunities.append((row, k, len(gaps) <= k + 2, candidates[:3]))
    return opportunities


def totals(records):
    matched = [(hit, peers) for _, _, hit, peers in records if peers]
    references = Counter(row for _, peers in matched for _, row, _ in peers)
    return {
        "issued": len(records), "raw_hits": sum(hit for _, _, hit, _ in records),
        "matched": len(matched), "hits": sum(hit for hit, _ in matched),
        "expected": str(sum((Fraction(sum(value for _, _, value in peers), len(peers))
                             for _, peers in matched), Fraction())),
        "distinct_peers": len(references), "max_peer_uses": max(references.values(), default=0),
    }


def mutation_check(pool, records):
    for row, k, hit, peers in records:
        changed = {key: (gaps[:k] + ([.044] * 3 if key == row and hit else []), pace)
                   if len(gaps) >= k else (gaps, pace) for key, (gaps, pace) in pool.items()}
        found = next(case for case in cases(changed) if case[0] == row)
        assert found[1] == k and found[2] != hit
        assert [(distance, key) for distance, key, _ in found[3]] == [
            (distance, key) for distance, key, _ in peers
        ]
        for key, (gaps, _) in pool.items():
            assert gaps[:3] == changed[key][0][:3]


def main(paths):
    data = load(paths)
    output = {"primary": {}, "wider": {}}
    checked = 0
    known = {}
    for day, tags in ROSTER.items():
        views = defaultdict(list)
        for key in data:
            tag = data[key][0]
            if tag in tags:
                views[key[0], tag].append(key)
        samples = [screen(data, [key for key in data
                                 if key[0] == release and data[key][0] in tags])
                   for release in (0, 1)]
        pairs = links_for_date(data, views, set(samples[0]) | set(samples[1]))
        if day == "2015-03-31":
            for release, a, b in [(0, 2206, 2494), (0, 2208, 2496), (1, 2174, 2461)]:
                left, right = (release, a), (release, b)
                forward = pairs[(release, data[left][0]), (release, data[right][0])]
                known[f"{release + 1}:{a}/{b}"] = {
                    "clock": forward[0][left] is not None,
                    "relaxed": right in forward[-1][0].get(left, []),
                }
        for release, name in enumerate(("S01", "S19A")):
            sample = samples[release]
            if not sample:
                continue
            unrestricted = cases(sample)
            mutation_check(sample, unrestricted)
            checked += len(unrestricted)
            for width, level in enumerate(output):
                labels = {row: provenance(row, data[row][0], pairs, views, width) for row in sample}
                affected = [case for case in unrestricted if case[3] and
                            any(labels[key] != "only" for key in
                                [case[0], *(key for _, key, _ in case[3])])]
                output[level][f"{name} {day}"] = {
                    "eligible": len(sample), "labels": dict(Counter(labels.values())),
                    "unrestricted": totals(unrestricted), "affected": totals(affected),
                    "exclusive": totals(cases({k: v for k, v in sample.items() if labels[k] == "only"})),
                    "ceiling": totals(cases({k: v for k, v in sample.items() if labels[k] != "shared"})),
                }
    output["cutoff_mutations_checked"] = checked
    output["known_pairs"] = known
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python -I check.py S01.csv S19A.csv")
    main(sys.argv[1:])
