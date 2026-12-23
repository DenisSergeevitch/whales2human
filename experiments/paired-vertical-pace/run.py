"""Compare pressure pace changes in simultaneous and adjacent-dive windows."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import file_digest
from io import TextIOWrapper
from itertools import combinations, product
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np


SHA256 = "6189e85a2c33d2a70dde7e7e1666cbbc0c2d52c9218fcbd075e5893dce0fc36c"
TAGS = ("4400837", "4405841", "4405843", "4405963")
FLAGGED = TAGS[1], TAGS[3]
START = "2007-03-27 21:50:00"
STOP = "2007-03-30 00:00:00"
SHIFTS = range(-120, 121, 30)
WINDOW = 90
MARGIN = WINDOW + max(SHIFTS)
BLOCK = 6 * 3600


def read_depths(path):
    with path.open("rb") as source:
        if file_digest(source, "sha256").hexdigest() != SHA256:
            raise ValueError("Depth archive SHA-256 differs from the frozen plan")
    rows = {tag: [] for tag in TAGS}
    with ZipFile(path) as archive:
        member, = [
            name for name in archive.namelist()
            if name.endswith("-accessory.csv") and not name.startswith("__MACOSX/")
        ]
        with TextIOWrapper(archive.open(member), encoding="utf-8-sig", newline="") as source:
            reader = csv.reader(source)
            header = next(reader)
            tag_idx = header.index("individual-local-identifier")
            stamp_idx = header.index("timestamp")
            value_idx = header.index("bar:barometric-depth")
            for row in reader:
                stamp = row[stamp_idx]
                tag = row[tag_idx]
                if tag in rows and START <= stamp < STOP:
                    try:
                        depth = -float(row[value_idx])
                    except ValueError:
                        depth = np.nan
                    exact = datetime.fromisoformat(stamp).replace(tzinfo=timezone.utc)
                    millis = int(exact.timestamp() * 1000 + 0.5)
                    rows[tag].append((millis, depth))
    return rows


@dataclass
class Span:
    first: int
    last: int
    depth: np.ndarray

    @property
    def duration(self):
        return self.last - self.first

    def bins(self, tick):
        start = tick - self.first - WINDOW
        sample = self.depth[start:start + 2 * WINDOW]
        return np.median(sample.reshape(3, 60), axis=1)


def deep_spans(rows):
    spans, counts = {}, {}
    for tag, observations in rows.items():
        times, depth = np.array(sorted(observations)).T
        times = times.astype(np.int64)
        duplicate = np.r_[False, times[1:] == times[:-1]]
        duplicate |= np.r_[duplicate[1:], False]
        usable = ~(duplicate | ~np.isfinite(depth))
        time, readings = times[usable], depth[usable]
        starts = np.r_[0, np.flatnonzero(np.diff(time) != 1000) + 1]
        stops = np.r_[starts[1:], len(time)]
        tag_spans = []
        count = counts[tag] = dict(rows=len(times), duplicates=int(duplicate.sum()),
                                   nonfinite=int((~np.isfinite(depth)).sum()),
                                   runs=len(starts), deep_dives=0, spans=0)
        for start, stop in zip(starts, stops):
            z = readings[start:stop]
            edges = np.flatnonzero(np.diff(np.r_[False, z > 10, False]))
            for left, right in edges.reshape(-1, 2):
                if left == 0 or right == len(z):
                    continue
                dive = z[left:right]
                if (maximum := dive.max()) < 200:
                    continue
                count["deep_dives"] += 1
                deep = np.flatnonzero(dive >= 0.8 * maximum) + left
                a, b = deep[0], deep[-1]
                if b - a >= 480:
                    tag_spans.append(Span(time[start + a] // 1000,
                                          time[start + b] // 1000, z[a:b+1]))
        count["spans"] = len(tag_spans)
        spans[tag] = tag_spans
    return spans, counts


def controls(a, b, tick, b_spans):
    before, after = [], []
    elapsed = tick - b.first
    for c in b_spans:
        delta = c.first - b.first
        if not (0 < abs(delta) <= 7200 and b.duration <= 2 * c.duration <= 4 * b.duration):
            continue
        if c.first <= a.last and a.first <= c.last:
            continue
        centre = c.first + round(elapsed * c.duration / b.duration)
        if c.first + MARGIN <= centre <= c.last - MARGIN:
            (before if delta < 0 else after).append((abs(delta), c, centre))
    if before and after:
        return tuple(min(group, key=lambda item: item[0])[1:] for group in (before, after))
    return (bool(before), bool(after))


def pace(bins):
    step = bins[2] - 2 * bins[1] + bins[0]
    return int(step >= 3) - int(step <= -3)


@dataclass
class Overlap:
    dyad: tuple
    block: int
    comparison: np.ndarray   # anchor × offset × (actual, earlier, later)
    depth_matched: np.ndarray

    def means(self, match=False):
        if match:
            return self.comparison[self.depth_matched, 4:5].mean(axis=0)
        return self.comparison.mean(axis=0)


def collect(spans, reverse=False, case_writer=None):
    coverage = Counter()
    rows = []
    for dyad in combinations(TAGS, 2):
        a_tag, b_tag = dyad[::-1] if reverse else dyad
        for a, b in product(spans[a_tag], spans[b_tag]):
            left, right = max(a.first, b.first), min(a.last, b.last)
            if right - left < 480:
                continue
            coverage["nominal_overlaps"] += 1
            first_tick = ((left + MARGIN + 59) // 60) * 60
            scores, balance = [], []
            for tick in range(first_tick, right - MARGIN + 1, 60):
                coverage["geometric_ticks"] += 1
                earlier, later = controls(a, b, tick, spans[b_tag])
                if isinstance(earlier, bool):
                    missing = "both" if not (earlier or later) else ("earlier" if not earlier else "later")
                    coverage["missing_" + missing] += 1
                    continue
                focal = pace(a.bins(tick))
                other = ((b, tick), earlier, later)
                score = [[focal * pace(span.bins(centre + offset)) for span, centre in other]
                         for offset in SHIFTS]
                scores.append(score)
                bins = [span.bins(centre) for span, centre in other]
                m0, prior, _ = bins[0]
                balance.append(all(abs(m0 - v[0]) <= 75 and abs(prior - m0 - (v[1] - v[0])) <= 15
                                   for v in bins[1:]))
                if case_writer:
                    case_writer.writerow([a_tag, b_tag, a.first, b.first, tick, earlier[1], later[1],
                                          json.dumps(score, separators=(",", ":"))])
            if scores:
                rows.append(Overlap(dyad, (left + right) // (2 * BLOCK),
                                    np.array(scores), np.array(balance)))
    return rows, dict(coverage)


def blend(rows, match=False):
    blocks = defaultdict(list)
    for row in rows:
        blocks[row.block].append(row.means(match))
    return np.array([np.mean(blocks[block], axis=0) for block in sorted(blocks)])


def effect(metric):
    return metric[..., 0] - 0.5 * (metric[..., 1] + metric[..., 2])


def summarize(rows, match=False):
    if not rows:
        return {"anchors": 0, "overlaps": 0, "dyads": 0, "blocks": 0, "effect": None}
    block_means = blend(rows, match)
    return dict(anchors=sum(int(row.depth_matched.sum()) if match else len(row.comparison)
                            for row in rows),
                overlaps=len(rows), dyads=len({row.dyad for row in rows}),
                blocks=len(block_means), effect=float(effect(block_means).mean()))


def analyze(spans, case_writer=None):
    rows, coverage = collect(spans, case_writer=case_writer)
    reverse, reverse_coverage = collect(spans, reverse=True)
    balanced = [row for row in rows if row.depth_matched.any()]
    result = dict(primary=summarize(rows), reverse=summarize(reverse),
                  balance=summarize(balanced, match=True),
                  without_flagged=summarize([r for r in rows if r.dyad != FLAGGED]),
                  coverage=coverage, reverse_coverage=reverse_coverage)
    groupings = {"dyad": sorted({r.dyad for r in rows}),
                 "tag": TAGS, "block": sorted({r.block for r in rows})}
    result["influence"] = {
        dim: [summarize([r for r in rows if
                         (level not in r.dyad if dim == "tag" else getattr(r, dim) != level)])
              for level in levels]
        for dim, levels in groupings.items()
    }
    if not rows:
        result["verdict"] = "inconclusive"
        return result
    blocks = blend(rows)
    offset_means = blocks.mean(axis=0)
    true, early, late = offset_means.mean(axis=0)
    per_block = effect(blocks).mean(axis=1)
    rng = np.random.Generator(np.random.PCG64(1566))
    bootstrap = rng.choice(per_block, size=(10000, len(per_block))).mean(axis=1)
    low, high = np.percentile(bootstrap, [2.5, 97.5], method="linear")
    comparison = np.concatenate([r.comparison for r in rows], axis=0)
    contrast = effect(comparison)
    result.update(actual=float(true), earlier=float(early), later=float(late),
                  bracket_effects=[float(true - early), float(true - late)],
                  offset_effects=effect(offset_means).tolist(),
                  offset_means=offset_means.tolist(),
                  interval=[float(low), float(high)],
                  wins_ties_losses=[int((contrast > 0).sum()), int((contrast == 0).sum()),
                                    int((contrast < 0).sum())])
    overall, dropped = result["primary"], result["without_flagged"]
    adequate = (overall["overlaps"] >= 30 and overall["dyads"] >= 3 and overall["blocks"] >= 4
                and dropped["overlaps"] >= 20 and dropped["dyads"] >= 3 and dropped["blocks"] >= 4)
    influences = [r for group in result["influence"].values() for r in group]
    stable = all(r["effect"] > 0 for r in influences if r["overlaps"] >= 10 and r["blocks"] >= 2)
    comparable = all(r["overlaps"] >= 15 and r["blocks"] >= 3 and r["effect"] > 0
                     for r in (result["reverse"], result["balance"]))
    if adequate and overall["effect"] >= 0.10 and low > 0 and true > max(early, late) and stable and comparable:
        result["verdict"] = "supports prediction"
    elif adequate and high < 0.10:
        result["verdict"] = "falls short of target"
    else:
        result["verdict"] = "inconclusive"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--private-cases", type=Path, help="optional local case audit CSV")
    args = parser.parse_args()
    spans, inventory = deep_spans(read_depths(args.archive))
    if args.private_cases:
        with args.private_cases.open("x", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream)
            writer.writerow(["tag_a", "tag_b", "bottom_a", "bottom_b", "tick",
                             "earlier_tick", "later_tick", "offset_scores_actual_earlier_later"])
            result = analyze(spans, writer)
    else:
        result = analyze(spans)
    result["inventory"] = inventory
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
