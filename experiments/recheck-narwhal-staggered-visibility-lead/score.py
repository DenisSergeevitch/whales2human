"""Score the registered S2797N timing comparison from the pinned source table."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from statistics import mean


DIGEST = "1d2de3ea174d92a67ec01676f521eb52fe497444fda0b473f6b8eb6ad3580541"
TAGS = ("Asgeir", "Frederik", "Helge18", "Kyrri", "Nemo", "Siggi")
HOLES = {
    "Asgeir": ((66.8, 2031), (128.4, 2031)),
    "Frederik": ((90.6, 18279), (95.131, 20026)),
    "Kyrri": ((135.372, 273), (136.501, 7532), (151.3, 16567), (168.0, 2031)),
}
REF = "Helge18"
SHIFTS = (-172800, -86400, 86400, 172800)
UNKNOWN = 2


def runs(flags):
    start = None
    for second, flag in enumerate(flags):
        if flag == 1 and start is None:
            start = second
        if flag != 1 and start is not None:
            yield start, second
            start = None
    if start is not None:
        yield start, len(flags)


class Track:
    def __init__(self, name, columns):
        buzz, air, los, near = columns
        self.cuts = [(int(hour * 3600) + 1, count) for hour, count in HOLES.get(name, ())]
        self.air_edges = [i for i in range(1, len(air)) if air[i - 1] != air[i]]
        self.mask = bytearray(len(air))
        for cut, _ in self.cuts:
            before = bisect_right(self.air_edges, cut)
            after = bisect_left(self.air_edges, cut)
            low = self.air_edges[before - 1] if before else 0
            high = self.air_edges[after] + 1 if after < len(self.air_edges) else len(air)
            self.mask[low:high] = b"\x01" * (high - low)
        self.origin = self.correct(next(a for a, b in runs(air)
                                        if abs((b - a) / 3600 - 13.7) < 0.1))
        self.onsets = [(self.correct(a) - self.origin, self.correct(b - 1) + 1 - self.origin)
                       for a, b in runs(los)]
        self.edges = {
            (self.correct(raw) - self.origin, air[raw])
            for raw in self.air_edges
            if not self.mask[raw] and not self.mask[raw - 1]
            and raw not in {cut for cut, _ in self.cuts}
        }
        self.gaps = []
        added = 0
        for cut, count in self.cuts:
            self.gaps.append((cut + added, cut + added + count))
            added += count
        for cut, count in reversed(self.cuts):
            for flags in (buzz, air, los):
                flags[cut:cut] = bytes([UNKNOWN]) * count
            near[cut:cut] = bytes(count)
            self.mask[cut:cut] = b"\x01" * count
        self.buzz, self.air, self.los, self.near = buzz, air, los, near

    def correct(self, raw):
        return raw + sum(count for cut, count in self.cuts if cut <= raw)

    def coverage(self, anchor, low, high):
        lo, hi = anchor + self.origin + low * 60, anchor + self.origin + high * 60
        if lo < 0 or hi > len(self.air):
            return "record-boundary"
        if lo < 86400:
            return "early-record"
        if (1 in self.mask[lo:hi] or
                any(UNKNOWN in flags[lo:hi] for flags in (self.buzz, self.air, self.los))):
            return "uncertain-or-unknown"
        return None

    def synchronized(self, anchor, reference_edges):
        lo, hi = anchor + self.origin - 3600, anchor + self.origin + 1800
        windows = list(zip([0] + [b for _, b in self.gaps],
                           [a for a, _ in self.gaps] + [len(self.air)]))
        return any(a <= lo and hi <= b and
                   any(a <= t + self.origin < b for t, _ in self.edges & reference_edges)
                   for a, b in windows)

    def uniform(self, flags, anchor, low, high, expected):
        pos = anchor + self.origin
        return flags[pos + 60 * low:pos + 60 * high].count(expected) == 60 * (high - low)

    def minutes(self, anchor, low, high):
        pos = anchor + self.origin
        return sum(1 in self.buzz[start:start + 60]
                   for start in range(pos + low * 60, pos + high * 60, 60))

    def delta(self, anchor):
        return self.minutes(anchor, -30, 0) - self.minutes(anchor, -60, -30)


def load(path):
    data = Path(path).read_bytes()
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("Unexpected source SHA-256")
    records = defaultdict(lambda: tuple(bytearray() for _ in range(4)))
    lines = iter(data.splitlines())
    if next(lines).split() != b"Ind Buzz Seismik Dist_Ship LOS".split():
        raise ValueError("Unexpected source header")
    for line in lines:
        tag, buzz, air, distance, los = line.split()
        cols = records[tag.decode("ascii")]
        for col, flag in zip(cols[:3], (buzz, air, los)):
            col.append({b"0": 0, b"1": 1, b"NA": UNKNOWN}[flag])
        cols[3].append(los == b"1" and distance != b"NA" and float(distance) <= 12000)
    if set(records) != set(TAGS):
        raise ValueError("Unexpected tag inventory")
    return {tag: Track(tag, records[tag]) for tag in TAGS}


def periods(tracks):
    all_runs = sorted((a - track.origin, b - track.origin)
                      for track in tracks.values() for a, b in runs(track.near))
    merged = []
    for a, b in all_runs:
        if merged and a - merged[-1][1] < 14400:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    return merged


def focal_reason(track, anchor, wide=False):
    reason = track.coverage(anchor, -90 if wide else -60, 30)
    if reason:
        return reason
    if not (track.uniform(track.los, anchor, -60, 0, 0) and
            track.uniform(track.los, anchor, 0, 30, 1)):
        return "unstable-visibility"
    air = track.air[anchor + track.origin]
    if not track.uniform(track.air, anchor, -60, 30, air):
        return "changing-airgun"
    return None


def pair_reason(other, anchor, air, reference_edges):
    reason = other.coverage(anchor, -60, 30)
    if reason:
        return reason
    if not other.synchronized(anchor, reference_edges):
        return "unverified-clock"
    if not other.uniform(other.los, anchor, -60, 30, 0):
        return "visible-comparator"
    if not other.uniform(other.air, anchor, -60, 30, air):
        return "different-airgun"
    return None


def quiet_reason(track, anchor, before):
    reason = track.coverage(anchor, before, 150)
    if reason:
        return reason
    if not (track.uniform(track.los, anchor, before, 150, 0) and
            track.uniform(track.air, anchor, before, 150, 0)):
        return "not-quiet"
    return None


def activity_class(minutes):
    if minutes == 0:
        return 0
    return 1 if minutes < 10 else 2


def paired_controls(tracks, tag, anchor, reference_edges):
    track = tracks[tag]
    air = track.air[anchor + track.origin]
    rows = {}
    for name, other in tracks.items():
        if name == tag:
            continue
        reason = pair_reason(other, anchor, air, reference_edges)
        row = {"reason": reason}
        if reason is None:
            row["delta"] = other.delta(anchor)
            row["shifts"] = []
            for shift in SHIFTS:
                target = anchor + shift
                reason = quiet_reason(track, target, -180) or quiet_reason(other, target, -180)
                shifted = {"shift": shift, "reason": reason}
                if reason is None:
                    shifted["delta"] = track.delta(target) - other.delta(target)
                row["shifts"].append(shifted)
        rows[name] = row
    return rows


def eligible_wide(track, anchor):
    earlier = track.minutes(anchor, -90, -60)
    stratum = activity_class(earlier)
    result = {"class": stratum, "delta": track.delta(anchor),
              "post": track.minutes(anchor, 0, 30), "shifts": []}
    for shift in SHIFTS:
        target = anchor + shift
        reason = quiet_reason(track, target, -210)
        if reason is None and activity_class(track.minutes(target, -90, -60)) != stratum:
            reason = "different-history"
        shifted = {"shift": shift, "reason": reason}
        if reason is None:
            shifted.update(delta=track.delta(target), post=track.minutes(target, 0, 30))
        result["shifts"].append(shifted)
    return result


def enumerate_cases(tracks, groups):
    edges = tracks[REF].edges
    midpoints = [(a[1] + b[0]) // 2 for a, b in zip(groups, groups[1:])]
    rows = []
    for tag, track in tracks.items():
        seen = set()
        for anchor, end in track.onsets:
            group = bisect_right(midpoints, anchor)
            lo, hi = groups[group]
            earliest = group not in seen
            seen.add(group)
            reason = None
            if not earliest:
                reason = "later-onset"
            elif not (anchor < hi and lo < end):
                reason = "no-overlap-with-period"
            elif len(groups) != 7:
                reason = "period-count"
            else:
                reason = focal_reason(track, anchor)
                if reason is None and not track.synchronized(anchor, edges):
                    reason = "unverified-clock"
            paired = {"reason": reason}
            if reason is None:
                controls = paired_controls(tracks, tag, anchor, edges)
                paired.update(delta=track.delta(anchor), controls=controls)
                if all(row["reason"] for row in controls.values()):
                    paired["reason"] = "no-contemporary-control"
            wide_reason = focal_reason(track, anchor, wide=True)
            wide = {"reason": wide_reason}
            if wide_reason is None:
                wide.update(eligible_wide(track, anchor))
            rows.append({"tag": tag, "second": anchor, "period": group + 1,
                         "paired": paired, "wide": wide})
    return {"periods": groups, "rows": rows}


def valid_shifts(row):
    return [shift for shift in row["shifts"] if shift["reason"] is None]


def paired_values(rows, omit_tag=None, specificity=False):
    for row in rows:
        block = row["paired"]
        if row["tag"] == omit_tag or block["reason"] is not None:
            continue
        controls = [control for tag, control in block["controls"].items()
                    if control["reason"] is None and tag != omit_tag]
        if not controls or (specificity and not all(map(valid_shifts, controls))):
            continue
        focal = Fraction(block["delta"], 30)
        rival = mean(Fraction(control["delta"], 30) for control in controls)
        shifted = (mean(mean(Fraction(s["delta"], 30) for s in valid_shifts(control))
                        for control in controls) if specificity else None)
        yield row, (focal, rival, focal - rival, shifted)


def wide_values(rows, omit_tag=None, stratum=None):
    for row in rows:
        block = row["wide"]
        if (row["tag"] == omit_tag or block["reason"] is not None
                or (stratum is not None and stratum != block["class"])):
            continue
        shifts = valid_shifts(block)
        if not shifts:
            continue
        focal = Fraction(block["delta"], 30)
        rival = mean(Fraction(shift["delta"], 30) for shift in shifts)
        yield row, (focal, rival, focal - rival, Fraction(block["post"], 30),
                    mean(Fraction(shift["post"], 30) for shift in shifts))


def column_means(values):
    return tuple(mean(present) if (present := [v for v in column if v is not None]) else None
                 for column in zip(*values))


def cluster(values, by_tag=False):
    periods = defaultdict(list)
    for row, vector in values:
        periods[(row["period"], row["tag"] if by_tag else None)].append(vector)
    result = defaultdict(list)
    for (group, _), vectors in periods.items():
        result[group].append(column_means(vectors))
    return {group: column_means(vectors) for group, vectors in sorted(result.items())}


def percentage(value):
    return round(float(value) * 100, 6) if value is not None else None


def summarize(factory, by_tag=False, omissions=True):
    values = list(factory())
    groups = cluster(values, by_tag)
    pooled = column_means(groups.values())
    info = {
        "cases": len(values),
        "focal_tags": len({row["tag"] for row, _ in values}),
        "periods": len(groups),
        "points": list(map(percentage, pooled)),
        "period_points": {group: list(map(percentage, vector))
                          for group, vector in groups.items()},
    }
    if omissions:
        info["omit_period"] = {group: percentage(mean(v[2] for g, v in groups.items()
                                                      if g != group)) if len(groups) > 1 else None
                               for group in groups}
        info["omit_tag"] = {
            tag: percentage(mean(v[2] for v in reduced.values())) if reduced else None
            for tag in TAGS if (reduced := cluster(factory(tag), by_tag)) or values
        }
    if groups and not by_tag:
        effects = [vector[2] for vector in groups.values()]
        observed = sum(effects)
        info["sign_tail"] = sum(sum(s * e for s, e in zip(signs, effects)) <= observed
                                for signs in product((-1, 1), repeat=len(effects))) / 2**len(effects)
    return info


def report(cases):
    rows = cases["rows"]
    main = summarize(lambda tag=None: paired_values(rows, tag))
    specificity = summarize(lambda tag=None: paired_values(rows, tag, specificity=True))
    wide = summarize(lambda tag=None: wide_values(rows, tag), by_tag=True)
    main_supported = main["periods"] >= 4 and main["focal_tags"] >= 3
    specificity_supported = specificity["periods"] >= 4 and specificity["focal_tags"] >= 3
    guard_values = [*main["omit_period"].values(), *main["omit_tag"].values()]
    return {
        "ship_periods": len(cases["periods"]),
        "onsets": len(rows),
        "paired_dispositions": Counter(row["paired"]["reason"] or "scored" for row in rows),
        "control_dispositions": Counter(control["reason"] or "scored" for row in rows
                                        for control in row["paired"].get("controls", {}).values()),
        "wide_dispositions": Counter(row["wide"]["reason"] or "eligible" for row in rows),
        "paired": main,
        "specificity": specificity,
        "wide": wide,
        "wide_by_prior": {
            stratum: summarize(lambda: wide_values(rows, stratum=stratum), by_tag=True, omissions=False)
            for stratum in range(3)
        },
        "paired_coverage_supported": main_supported,
        "specificity_coverage_supported": specificity_supported,
        "paired_practical_lead": (main["points"][2] <= -10 and
                                  all(v is not None and v < 0 for v in guard_values))
        if main_supported else None,
        "shifted_specificity": (specificity["points"][2] < specificity["points"][3])
        if specificity_supported else None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("private_cases", nargs="?", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    case_path = args.cases or args.private_cases
    if case_path is None or (args.cases and args.private_cases):
        parser.error("specify one private case output path")
    tracks = load(args.input)
    cases = enumerate_cases(tracks, periods(tracks))
    summary = report(cases)
    # Post-score description of how often the registered decline had room to occur.
    paired = [(tracks[row["tag"]], row["second"]) for row in cases["rows"]
              if row["paired"]["reason"] is None]
    summary["post_score_floor"] = {
        "early_zero": sum(track.minutes(second, -60, -30) == 0 for track, second in paired),
        "both_zero": sum(track.minutes(second, -60, 0) == 0 for track, second in paired),
    }
    case_path.write_text(json.dumps(cases, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
