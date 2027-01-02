"""Replay W01 and audit cross-release forecast and peer dependencies."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction
import hashlib
from itertools import accumulate, pairwise, product
import json
from math import isfinite
from pathlib import Path
from statistics import mean, median

DATES = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16",
    "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw119a": "2014-04-29", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02",
    "sw078a": "2015-03-19", "sw078b": "2015-03-19", "sw078c": "2015-03-19",
    "sw085a": "2015-03-26", "sw090a": "2015-03-31", "sw090b": "2015-03-31",
}
HASHES = {
    "S01": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}


@dataclass(frozen=True)
class Row:
    release: str
    line: int
    rec: str
    onset: float
    gaps: tuple
    n: int

    @property
    def key(self):
        return self.release, self.line

    @property
    def tag(self):
        return self.rec[:6]

    @property
    def date(self):
        return DATES[self.tag]

    @property
    def view(self):
        return self.release, self.tag

    @property
    def prefix(self):
        prefix = []
        for gap in self.gaps[:3]:
            if gap is None or not isfinite(gap) or gap <= 0:
                break
            prefix.append(gap)
        return tuple(prefix)


def read(path, release):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[release]:
        raise ValueError(f"{release} checksum mismatch")
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as source:
        for line, rec in enumerate(csv.DictReader(source), 2):
            if rec["REC"][:6] not in DATES:
                continue
            n = int(rec["nClicks"])
            gaps = tuple(float(rec[f"ICI{i}"]) if rec.get(f"ICI{i}") else None
                         for i in range(1, n))
            onset = float(rec["TsTo"])
            if not isfinite(onset):
                raise ValueError(f"{release} has a non-finite onset")
            rows.append(Row(release, line, rec["REC"], onset, gaps, n))
    return rows


def compatible(a, b):
    return a.rec.startswith(b.rec) or b.rec.startswith(a.rec)


def same_prefix(a, b, tolerance):
    left, right = a.prefix, b.prefix
    return len(left) == len(right) == 3 and all(
        abs(x - y) <= tolerance for x, y in zip(left, right)
    )


class Link:
    def __init__(self, source, comparison):
        self.rows = sorted(comparison, key=lambda row: row.onset)
        self.times = [row.onset for row in self.rows]
        self.same_tag = source[0].tag == comparison[0].tag
        self.same_view = source[0].view == comparison[0].view
        self.anchors = self.get_anchors(source)
        self.offsets = {row.key: self.get_offset(row) for row in source}

    def around(self, onset, radius):
        lo = bisect_left(self.times, onset - radius - 1e-10)
        hi = bisect_right(self.times, onset + radius + 1e-10)
        return self.rows[lo:hi]

    def get_anchors(self, source):
        if self.same_view:
            return []
        forward = defaultdict(list)
        reverse = Counter()
        for row in source:
            if len(row.prefix) != 3:
                continue
            candidates = self.around(row.onset, .005) if self.same_tag else self.rows
            for other in candidates:
                if ((not self.same_tag or compatible(row, other))
                        and same_prefix(row, other, .0005)):
                    forward[row].append(other)
                    reverse[other.key] += 1
        return [(row.onset, candidates[0].onset - row.onset)
                for row, candidates in forward.items()
                if len(candidates) == 1 and reverse[candidates[0].key] == 1]

    def get_offset(self, source):
        if self.same_view:
            return 0.0
        local = [(time, offset) for time, offset in self.anchors
                 if 1 < abs(time - source.onset) <= 300]
        if self.same_tag:
            before = sum(time < source.onset for time, offset in local)
            offsets = [offset for _, offset in local]
            if before >= 2 and len(local) - before >= 2 and max(offsets) - min(offsets) <= .005:
                return 0.0
            return None
        local.sort(key=lambda item: item[1])
        groups = []
        for index, (_, low) in enumerate(local):
            end = index
            while end < len(local) and local[end][1] - low <= .010:
                end += 1
            group = local[index:end]
            if len(group) >= 3 and min(t for t, _ in group) < source.onset < max(t for t, _ in group):
                groups.append(group)
        largest = sorted(groups, key=len, reverse=True)
        if largest and (len(largest) == 1 or len(largest[0]) > len(largest[1])):
            return median(offset for _, offset in largest[0])
        return None

    def tight(self, row, shift=0):
        offset = self.offsets[row.key]
        if offset is None:
            return []
        return [other for other in self.around(row.onset + offset - shift, .005)
                if other.key != row.key and (not self.same_tag or compatible(row, other))
                and same_prefix(row, other, .002)]

    def relaxed(self, row, onset_radius, click_radius):
        offset = self.offsets[row.key]
        if offset is None:
            return []
        projected = row.onset + offset
        projection = list(accumulate(row.prefix, initial=projected))
        matches = []
        for other in self.rows:
            if row.key == other.key:
                continue
            if self.same_view:
                if abs(projected - other.onset) <= .005:
                    matches.append(other.key)
                continue
            if (abs(projected - other.onset) <= onset_radius
                    or any(abs(x - y) <= click_radius for x in projection
                           for y in accumulate(other.prefix, initial=other.onset))):
                matches.append(other.key)
        return matches


def opening(gaps):
    first = gaps[:8]
    if (len(first) < 8 or min(first) < .015 - 1e-8
            or max(first[:2]) > .23 + 1e-7):
        return None
    lead = 1 if first[1] > first[0] else 0
    pace = median(first[lead + 1:lead + 7] if first[lead] >= .1 - 1e-10 else first[:6])
    return pace if .030 <= pace <= .060 else None


def eligible(rows):
    seen = defaultdict(list)
    groups = defaultdict(list)
    for row in rows:
        if row.n < 9 or any(g is None or not isfinite(g) for g in row.gaps):
            continue
        if row.release == "S19A" and min(row.gaps) <= 0:
            continue
        gaps = row.gaps
        if row.release == "S01":
            gaps = tuple(b - a for a, b in pairwise(
                row.onset + gap for gap in accumulate(row.gaps, initial=0)
            ))
        past = seen[row.release, row.date, row.n]
        if any(row.tag != tag and all(abs(x - y) < .002 for x, y in zip(gaps, prior))
               for tag, prior in past):
            continue
        past.append((row.tag, gaps))
        if opening(gaps) is None or max(gaps[:2]) > .23 + 1e-10:
            continue
        rounded = tuple(round(gap, 7) for gap in gaps)
        pace = opening(rounded)
        if pace is not None:
            groups[row.release, row.date].append((row, rounded, pace))
    return groups


def correspondence(views):
    links = {}
    tight = {}
    decoys = {}
    for key, rows in views.items():
        for opposite, peers in views.items():
            if DATES[key[1]] != DATES[opposite[1]]:
                continue
            link = links[key, opposite] = Link(rows, peers)
            if key[0] != opposite[0]:
                tight[key, opposite] = {row.key: [p.key for p in link.tight(row)] for row in rows}
                total = sum(map(len, tight[key, opposite].values()))
                shifted = [sum(len(link.tight(row, shift)) for row in rows)
                           for shift in (-1.7, -.8, .8, 1.7)]
                decoys[key, opposite] = (total, shifted)
    diagnostics = Counter()
    for (key, opposite), (total, shifted) in decoys.items():
        bucket = (key[0], DATES[key[1]])
        diagnostics[bucket, "tight"] += total
        for index, count in enumerate(shifted):
            diagnostics[bucket, f"decoy{index}"] += count
        diagnostics[bucket, "failed_decoy_pairs"] += bool(total and max(shifted) >= .10 * total)
        reverse = tight[opposite, key]
        diagnostics[bucket, "mutual_tight"] += sum(
            len(peers) == 1 and reverse[peers[0]] == [row]
            for row, peers in tight[key, opposite].items()
        )
    return links, tight, decoys, diagnostics


def classify(row, views, links, tight, decoys, onset_radius, click_radius):
    shared = []
    clock = False
    within = False
    opposite_overlap = False
    same_tag_checked = False
    for key in views:
        if DATES[key[1]] != row.date:
            continue
        pair = row.view, key
        link = links[pair]
        if key == (("S19A" if row.release == "S01" else "S01"), row.tag):
            same_tag_checked = link.offsets[row.key] is not None
        if link.offsets[row.key] is None:
            clock = True
            continue
        options = link.relaxed(row, onset_radius, click_radius)
        if key[0] == row.release:
            within |= bool(options)
            continue
        opposite_overlap |= bool(options)
        direct = tight[pair][row.key]
        total, shifted = decoys[pair]
        rev_total, rev_shifted = decoys[key, row.view]
        if (len(direct) == 1 and options == direct
                and tight[key, row.view][direct[0]] == [row.key]
                and max(shifted) < .10 * total and max(rev_shifted) < .10 * rev_total):
            reverse_options = links[key, row.view].relaxed(views[key][direct[0]], onset_radius, click_radius)
            if reverse_options == [row.key]:
                shared.extend(direct)
    if within:
        return "within"
    if len(shared) == 1:
        return "shared"
    if clock or not same_tag_checked:
        return "clock"
    if opposite_overlap:
        return "ambiguous"
    return "only"


def matches(calls):
    forecasts = []
    for row, gaps, pace in calls:
        trigger = next((i + 1 for i in range(7, len(gaps)) if gaps[i] >= .100), None)
        if trigger is None:
            continue
        elapsed = sum(gaps[:trigger])
        peers = []
        for candidate, comparison, other_pace in calls:
            if len(comparison) < trigger or max(comparison[7:trigger]) >= .100:
                continue
            elapsed_difference = abs(sum(comparison[:trigger]) - elapsed)
            pace_difference = abs(other_pace - pace)
            if elapsed_difference <= .100 and pace_difference <= .010:
                peers.append((elapsed_difference + 4 * pace_difference, candidate,
                              len(comparison) - trigger <= 2))
        peers.sort(key=lambda peer: peer[0])
        forecasts.append((row, trigger, len(gaps) - trigger <= 2, peers[:3]))
    return forecasts


def summarize(forecasts):
    selected = [item for item in forecasts if item[3]]
    usages = Counter(peer.key for _, _, _, peers in selected for _, peer, _ in peers)
    return {
        "issued": len(forecasts), "raw_hits": sum(hit for _, _, hit, _ in forecasts),
        "matched": len(selected), "hits": sum(hit for _, _, hit, _ in selected),
        "expected": str(sum((Fraction(sum(valid for _, _, valid in peers), len(peers))
                             for _, _, _, peers in selected), Fraction())),
        "distinct_peers": len(usages), "max_peer_uses": max(usages.values(), default=0),
    }


def classify_and_score(groups, views, links, tight, decoys, diagnostics, onset, click, audit=None):
    output = {}
    for key, calls in sorted(groups.items()):
        labels = {row.key: classify(row, views, links, tight, decoys, onset, click)
                  for row, _, _ in calls}
        unrestricted = matches(calls)
        exclusive = matches([call for call in calls if labels[call[0].key] == "only"])
        # Retaining uncertain rows can overstate feasible disjoint coverage.
        ceiling = matches([call for call in calls if labels[call[0].key] != "shared"])
        affected = []
        for row, trigger, hit, peers in unrestricted:
            if peers and any(labels[item.key] != "only"
                             for item in [row, *(peer for _, peer, _ in peers)]):
                affected.append((row, trigger, hit, peers))
        if audit is not None:
            for arm, forecasts in (("unrestricted", unrestricted), ("exclusive", exclusive),
                                   ("ceiling", ceiling)):
                for row, trigger, hit, peers in forecasts:
                    if not hit or not peers:
                        audit.append({"arm": arm, "release": row.release, "date": row.date,
                                      "row": row.line, "trigger_gap_number": trigger, "hit": hit,
                                      "label": labels[row.key],
                                      "peer_rows": [peer.line for _, peer, _ in peers]})
        output[" ".join(key)] = {
            "eligible": len(calls), "labels": dict(Counter(labels.values())),
            "unrestricted": summarize(unrestricted), "affected": summarize(affected),
            "exclusive": summarize(exclusive), "ceiling": summarize(ceiling),
            "clock_checks": {k: diagnostics[key, k] for k in
                             ("tight", "mutual_tight", "failed_decoy_pairs",
                              "decoy0", "decoy1", "decoy2", "decoy3")},
        }
    return output


def sample_verdict(scores):
    output = {}
    for release in HASHES:
        entries = [entry["exclusive"] for key, entry in scores.items() if key.startswith(release)]
        matched = sum(e["matched"] for e in entries)
        qualifying = sum(e["matched"] >= 2 for e in entries)
        daily = [(Fraction(e["hits"]) - Fraction(e["expected"])) / e["matched"]
                 for e in entries if e["matched"]]
        coverage = matched >= 12 and qualifying >= 2
        gain = mean(daily) if daily else None
        top = max(range(len(entries)), key=lambda i: entries[i]["matched"])
        reduced = [(Fraction(e["hits"]) - Fraction(e["expected"])) / e["matched"]
                   for i, e in enumerate(entries) if e["matched"] and i != top]
        p = None
        if daily:
            observed = abs(sum(daily))
            signs = list(product((-1, 1), repeat=len(daily)))
            p = Fraction(sum(abs(sum(sign * value for sign, value in zip(row, daily))) >= observed
                             for row in signs), len(signs))
        output[release] = {
            "coverage": coverage, "equal_date_gain": str(gain), "date_sign_flip": str(p),
            "gain_without_largest": str(mean(reduced)) if reduced else None,
            "direction": bool(coverage and gain >= Fraction(1, 10)
                              and sum(x > 0 for x in daily) >= 2 and reduced and mean(reduced) > 0),
        }
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s01", type=Path)
    parser.add_argument("s19a", type=Path)
    parser.add_argument("--private-cases", type=Path,
                        help="optional private output for all misses and unmatched forecasts")
    args = parser.parse_args()
    rows = read(args.s01, "S01") + read(args.s19a, "S19A")
    groups = eligible(rows)
    views = defaultdict(dict)
    for row in rows:
        views[row.view][row.key] = row
    links, tight, decoys, diagnostic = correspondence(
        {view: list(data.values()) for view, data in views.items()}
    )
    audit = [] if args.private_cases else None
    primary = classify_and_score(groups, views, links, tight, decoys, diagnostic, .250, .020, audit)
    if args.private_cases:
        with args.private_cases.open("x", encoding="utf-8") as stream:
            json.dump(audit, stream, indent=2)
            stream.write("\n")
    wider = classify_and_score(groups, views, links, tight, decoys, diagnostic, .500, .040)
    inventory = Counter(f"{row.release} {row.date}" for row in rows)
    print(json.dumps({"primary": primary, "wider": wider, "verdict": sample_verdict(primary),
                      "source_rows": dict(inventory)},
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
