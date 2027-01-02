"""Independently reconstruct all T-3242 case records and pair assignments."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from hashlib import file_digest
from itertools import groupby
import json
from math import floor, isfinite
from pathlib import Path

from scipy.io import loadmat


def stamp(dn):
    return float((dn - 719529) * 86400)


def input_file(path, digest):
    with path.open("rb") as stream:
        if file_digest(stream, "sha256").hexdigest() != digest:
            raise ValueError(f"Wrong input version: {path.name}")
    return loadmat(path)


def contiguous(seconds):
    for _, run in groupby(enumerate(sorted(seconds)), key=lambda row: row[1] - row[0]):
        yield [second for _, second in run]


def depth_history(raw, strict):
    by_second = defaultdict(list)
    for dn, p, on in zip(raw["DN"].flat, raw["p"].flat, raw["tagon"].flat, strict=True):
        t = stamp(dn)
        by_second[floor(t + 0.5)].append((t, float(p), on))
    usable = {}
    minimum = 0 if strict else -2
    for second, rows in by_second.items():
        if len(rows) == 1:
            t, p, on = rows[0]
            if on == 1 and isfinite(p) and p >= minimum:
                usable[second] = (t, max(p, 0))
    depth, dive_at, end_at = {}, {}, {}
    starts, sequences = [], {}
    for span in contiguous(usable):
        span = span[30:-30]
        if not span:
            continue
        for j in span:
            depth[j] = usable[j]
            end_at[j] = span[-1]
        complete = []
        for is_deep, group in groupby(span, key=lambda j: usable[j][1] >= 15):
            run = list(group)
            if not is_deep or len(run) < 60 or run[0] == span[0]:
                continue
            starts.append((run[0], run[-1] + 1))
            dive_at.update(dict.fromkeys(run, run[0]))
            if run[-1] < span[-1]:
                complete.append(run[-1] + 1)
        sequences[span[-1]] = complete
    return min(by_second), depth, dive_at, end_at, starts, sequences


def prior_row(depth, t):
    near = floor(t + 0.5)
    for j in (near, near - 1, near - 2):
        if j in depth and 0 <= t - depth[j][0] <= 1.1:
            return j
    return None


def cases_for(raw, marks, strict, high, audit):
    offset, depth, dive_at, end_at, dives, sequences = depth_history(raw, strict)
    confidence = {3} if high else {1, 2, 3}
    lunges = sorted({
        stamp(dn) for dn, c in zip(marks["LungeDN"].flat, marks["LungeC"].flat, strict=True)
        if isfinite(dn) and c in confidence
    })

    def reconstruct(t):
        j = prior_row(depth, t)
        old = prior_row(depth, t - 20)
        if j is None or old is None or j > end_at[old]:
            return None, "history"
        dive = dive_at.get(j)
        if dive is None or t - depth[dive][0] < 60:
            return None, "dive"
        previous = bisect_left(lunges, t)
        if previous < len(lunges) and lunges[previous] == t:
            return None, "lunge_tie"
        count = previous - bisect_left(lunges, depth[dive][0])
        if not count or t - lunges[previous - 1] > 300:
            return None, "lunge_history"
        change = depth[j][1] - depth[old][1]
        if change <= -4:
            phase = "ascent"
        elif change >= 4:
            phase = "descent"
        else:
            phase = "level"
        return dict(
            t=float(t), start=dive - offset, depth=depth[j][1], change=change,
            age=t - depth[dive][0], recency=t - lunges[previous - 1],
            count=count, phase=phase,
        ), "eligible"

    def follow(case):
        anchor = case["t"]
        j = prior_row(depth, anchor)
        ends = sequences[end_at[j]]
        upcoming = [end for end in ends if end > j][:3]
        deadline = anchor + 3600
        if len(upcoming) < 3 or depth[upcoming[-1]][0] > deadline:
            return "gap" if depth[end_at[j]][0] < deadline else "limit"
        later = bisect_right(lunges, anchor)
        if later == len(lunges) or lunges[later] > depth[upcoming[-1]][0]:
            return "3"
        return "1" if lunges[later] <= depth[upcoming[0] - 1][0] else "2"

    background = {"ascent": [], "level": []}
    for start, stop in dives:
        visited = set()
        for t in range(start + 59, stop + 1):
            row, _ = reconstruct(t)
            if row and row["start"] == start - offset:
                phase = row["phase"]
                if phase in background and phase not in visited:
                    background[phase].append(row)
                    visited.add(phase)
                    if len(visited) == 2:
                        break

    pairs = pair_indices(background["ascent"], background["level"], primary=False)
    for rows in background.values():
        for row in rows:
            row["outcome"] = follow(row)
    cases = dict(offset=offset, background=background, background_pairs=pairs)
    if not audit:
        return cases

    sounds = defaultdict(set)
    misses = []
    for dn, code in zip(marks["AuditDN"].flat, marks["AuditType"].flat, strict=True):
        if code in (1, 2, 3):
            if isfinite(dn):
                sounds[stamp(dn)].add(int(code))
            else:
                misses.append([None, int(code), "clock"])
    used = set()
    positives = {"1": [], "2": [], "3": []}
    for t, codes in sorted(sounds.items()):
        if len(codes) > 1:
            misses.extend([t, code, "code_tie"] for code in sorted(codes))
            continue
        code = next(iter(codes))
        row, reason = reconstruct(t)
        if row is None:
            misses.append([t, code, reason])
        elif row["start"] in used:
            misses.append([t, code, "later_mark"])
        else:
            positives[str(code)].append(row)
            used.add(row["start"])

    pairs = pair_indices(positives["2"], positives["1"], primary=True)
    for rows in positives.values():
        for row in rows:
            row["outcome"] = follow(row)
    cases.update(audit=positives, audit_pairs=pairs, rejected=misses)
    return cases


def pair_indices(first, second, *, primary):
    import heapq

    fields = ("t", "depth", "change", "age", "recency")
    limits = (21600, 15, 4, 120, 60)
    edges = []
    for i, a in enumerate(first):
        for j, b in enumerate(second):
            if min(3, a["count"]) != min(3, b["count"]):
                continue
            if primary and a["phase"] != b["phase"]:
                continue
            ratios = [
                abs(a[field] - b[field]) / cap
                for field, cap in zip(fields, limits, strict=True)
                if primary or field != "change"
            ]
            if all(value <= 1 for value in ratios):
                edges.append((sum(ratios), a["t"], b["t"], i, j))
    heapq.heapify(edges)
    pairs = []
    excluded = set()
    while edges:
        _, _, _, i, j = heapq.heappop(edges)
        if (0, i) not in excluded and (1, j) not in excluded:
            pairs.append([i, j])
            excluded.update(((0, i), (1, j)))
    return pairs


def verify(expected, actual, label="cases"):
    if isinstance(expected, dict) and isinstance(actual, dict):
        if expected.keys() != actual.keys():
            raise AssertionError(f"{label}: different fields")
        return sum(verify(expected[key], actual[key], f"{label}.{key}") for key in expected)
    if isinstance(expected, list) and isinstance(actual, list):
        if len(expected) != len(actual):
            raise AssertionError(f"{label}: list lengths {len(expected)} vs {len(actual)}")
        return sum(verify(a, b, f"{label}[{i}]") for i, (a, b) in enumerate(zip(expected, actual, strict=True)))
    if expected != actual:
        raise AssertionError(f"{label}: record differs")
    return 1


def paired_counts(rows, name, left, right):
    pairs = rows[name]
    complete = Counter(
        (a, b) for i, j in pairs
        if (a := left[i]["outcome"]) in "123" and (b := right[j]["outcome"]) in "123"
    )
    return len(pairs), sum(complete.values()), {
        category: (
            sum(n for (a, _), n in complete.items() if a == category),
            sum(n for (_, b), n in complete.items() if b == category),
        ) for category in "123"
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("private_cases", type=Path)
    args = parser.parse_args()
    expected = json.loads(args.private_cases.read_text(encoding="utf-8"))
    tags = (
        (
            "Bm190916-TDR14",
            "083608e75c62bcdadd44cc3b69afde315947e743b5c36dd89687459b2a711618",
            "1f8cd07da6f16f99ce53b86ed7779284fbb94bf1a2bcf02f13d639f6b4682359",
        ),
        (
            "Bm190916-TDR15",
            "b4c84e3c2693e93e973a274e004e329dfc00f36d019849cf4ffa47ea88a8cef3",
            "719ccac468d92efa34c5a643ec87a0c1dbd2d4bde04c62da5602beb99efb2918",
        ),
    )
    count = 0
    for tag, prh_hash, mark_hash in tags:
        pressure = input_file(args.input_dir / f"{tag} 1Hzprh.mat", prh_hash)
        marks = input_file(args.input_dir / f"{tag} lunges.mat", mark_hash)
        for variant in ("primary", "high_confidence", "strict_depth"):
            result = cases_for(
                pressure, marks, variant == "strict_depth", variant == "high_confidence",
                tag == tags[0][0],
            )
            count += verify(expected[variant][tag], result, f"{variant}.{tag}")
            bg = result["background"]
            print(variant, tag, "background", paired_counts(result, "background_pairs", bg["ascent"], bg["level"]))
            if "audit" in result:
                audit = result["audit"]
                print(variant, tag, "Call vs Interesting", paired_counts(result, "audit_pairs", audit["2"], audit["1"]))
    print(f"Independent reconstruction agreed on {count} scalar case fields")


if __name__ == "__main__":
    main()
