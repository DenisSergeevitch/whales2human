"""Independently replay S2797N windows on masked arrays and verify private cases."""
import argparse
from collections import defaultdict
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

import numpy as np


PIN = "1d2de3ea174d92a67ec01676f521eb52fe497444fda0b473f6b8eb6ad3580541"
NAMES = ("Asgeir", "Frederik", "Helge18", "Kyrri", "Nemo", "Siggi")
MISSING = {
    "Asgeir": [(66.8, 2031), (128.4, 2031)],
    "Frederik": [(90.6, 18279), (95.131, 20026)],
    "Kyrri": [(135.372, 273), (136.501, 7532), (151.3, 16567), (168.0, 2031)],
}
OFFSETS = range(-172800, 172801, 86400)
REF = "Helge18"


def transitions(flags):
    return np.flatnonzero(flags[1:] != flags[:-1]) + 1


class Series:
    def __init__(self, name, file_rows):
        buzz, air, distance, los = (file_rows[field] for field in ("buzz", "air", "distance", "los"))
        raw = np.arange(len(air))
        air_edges = transitions(air)
        air_segments = np.r_[0, air_edges, len(raw)]
        lengths = np.diff(air_segments) / 3600
        candidate = (air[air_segments[:-1]] == 1) & (np.abs(lengths - 13.7) < 0.1)
        raw_anchor = air_segments[:-1][candidate][0]
        mask = np.zeros(len(raw), dtype=bool)
        clock = raw.copy()
        pieces = np.zeros(len(raw), dtype=int)
        for hour, seconds in MISSING.get(name, []):
            cut = int(hour * 3600) + 1
            low = max((edge for edge in air_edges if edge <= cut), default=0)
            high = min((edge for edge in air_edges if edge >= cut), default=len(raw) - 1)
            mask[low:high + 1] = True
            clock[cut:] += seconds
            pieces[cut:] += 1
        self.zero = clock[raw_anchor]
        self.data = np.full((3, clock[-1] + 1), -1, dtype=np.int8)
        self.data[:, clock] = np.vstack((buzz, air, los))
        self.data[:, clock[mask]] = -1
        self.piece = np.full(self.data.shape[1], -1, dtype=int)
        self.piece[clock] = pieces
        air_edges = air_edges[(~mask[air_edges]) & (~mask[air_edges - 1])
                              & (pieces[air_edges] == pieces[air_edges - 1])]
        self.edges = dict(zip(clock[air_edges] - self.zero, air[air_edges]))
        self.near = clock[(los == 1) & (distance <= 12000)] - self.zero
        scans = np.flatnonzero(np.diff(np.r_[0, los == 1, 0]))
        self.onsets = list(zip(clock[scans[::2]] - self.zero,
                               clock[scans[1::2] - 1] + 1 - self.zero))

    def bounds(self, t, low, high):
        return self.zero + t + low * 60, self.zero + t + high * 60

    def block(self, t, low, high):
        start, stop = self.bounds(t, low, high)
        return self.data[:, start:stop]

    def exclude(self, t, low, high):
        start, stop = self.bounds(t, low, high)
        if start < 0 or stop > self.data.shape[1]:
            return "record-boundary"
        if start < 86400:
            return "early-record"
        return "uncertain-or-unknown" if (self.block(t, low, high) < 0).any() else None

    def clock_ok(self, t, ref):
        start, stop = self.bounds(t, -60, 30)
        segment = self.piece[start]
        return segment == self.piece[stop - 1] and any(
            ref.get(edge) == direction and self.piece[edge + self.zero] == segment
            for edge, direction in self.edges.items()
        )

    def count(self, t, low, high):
        return int(np.count_nonzero(self.block(t, low, high)[0].reshape(-1, 60).any(axis=1)))

    def change(self, t):
        return self.count(t, -30, 0) - self.count(t, -60, -30)

    def earlier(self, t):
        return int(np.searchsorted([1, 10], self.count(t, -90, -60), side="right"))


def arrays(path):
    with path.open("rb") as stream:
        if sha256(stream.read()).hexdigest() != PIN:
            raise ValueError("Wrong source hash")
    dtype = [("tag", "S12"), ("buzz", "i1"), ("air", "i1"), ("distance", "f8"), ("los", "i1")]
    rows = np.loadtxt(path, dtype=dtype, skiprows=1, encoding="bytes",
                      converters={3: lambda value: np.nan if value == b"NA" else float(value)})
    return {name: Series(name, rows[rows["tag"] == name.encode("ascii")]) for name in NAMES}


def group_limits(tags):
    near = np.unique(np.concatenate([view.near for view in tags.values()]))
    seams = np.flatnonzero(np.diff(near) > 14400)
    return np.column_stack((near[np.r_[0, seams + 1]], near[np.r_[seams, len(near) - 1]] + 1))


def focal(view, t, past):
    reason = view.exclude(t, past, 30)
    if reason:
        return reason
    _, pre_air, pre_los = view.block(t, -60, 0)
    _, post_air, post_los = view.block(t, 0, 30)
    if pre_los.any() or not post_los.all():
        return "unstable-visibility"
    state = post_air[0]
    return "changing-airgun" if np.any(pre_air != state) or np.any(post_air != state) else None


def validate_control(other, t, ref, state):
    reason = other.exclude(t, -60, 30)
    if reason:
        return reason
    if not other.clock_ok(t, ref):
        return "unverified-clock"
    _, air, los = other.block(t, -60, 30)
    if los.any():
        return "visible-comparator"
    return "different-airgun" if np.any(air != state) else None


def quiet(view, t, before):
    return (view.exclude(t, before, 150)
            or ("not-quiet" if view.block(t, before, 150)[1:].any() else None))


def shifted_pair(view, other, t):
    rows = []
    for shift in filter(None, OFFSETS):
        target = t + shift
        reason = quiet(view, target, -180) or quiet(other, target, -180)
        row = {"shift": shift, "reason": reason}
        if reason is None:
            row["delta"] = view.change(target) - other.change(target)
        rows.append(row)
    return rows


def shifted_wide(view, t, earlier):
    rows = []
    for shift in filter(None, OFFSETS):
        target = t + shift
        reason = quiet(view, target, -210)
        if reason is None and view.earlier(target) != earlier:
            reason = "different-history"
        row = {"shift": shift, "reason": reason}
        if reason is None:
            row["delta"] = view.change(target)
            row["post"] = view.count(target, 0, 30)
        rows.append(row)
    return rows


def reconstruct(tags):
    periods = group_limits(tags)
    boundaries = (periods[:-1, 1] + periods[1:, 0]) // 2
    ref = tags[REF].edges
    cases = []
    for name, view in tags.items():
        seen = set()
        for onset, ending in view.onsets:
            t = int(onset)
            idx = int(np.searchsorted(boundaries, t, side="right"))
            low, high = periods[idx]
            reason = None
            if idx in seen:
                reason = "later-onset"
            elif ending <= low or t >= high:
                reason = "no-overlap-with-period"
            elif len(periods) != 7:
                reason = "period-count"
            else:
                reason = focal(view, t, -60)
                if reason is None and not view.clock_ok(t, ref):
                    reason = "unverified-clock"
            seen.add(idx)
            paired = {"reason": reason}
            if reason is None:
                matched = {}
                state = view.block(t, 0, 1)[1, 0]
                for other_name, other in tags.items():
                    if other_name == name:
                        continue
                    refusal = validate_control(other, t, ref, state)
                    control = {"reason": refusal}
                    if refusal is None:
                        control.update(delta=other.change(t), shifts=shifted_pair(view, other, t))
                    matched[other_name] = control
                paired.update(controls=matched, delta=view.change(t))
                if not any(c["reason"] is None for c in matched.values()):
                    paired["reason"] = "no-contemporary-control"
            refusal = focal(view, t, -90)
            wide = {"reason": refusal}
            if refusal is None:
                earlier = view.earlier(t)
                wide.update({"class": earlier, "delta": view.change(t), "post": view.count(t, 0, 30),
                             "shifts": shifted_wide(view, t, earlier)})
            cases.append({"tag": name, "second": t, "period": idx + 1, "paired": paired, "wide": wide})
    return {"periods": periods.tolist(), "rows": cases}


def compare_rows(expected, replayed):
    if replayed["periods"] != expected["periods"]:
        raise ValueError("Period boundaries disagree")
    if len(replayed["rows"]) != len(expected["rows"]):
        raise ValueError("LOS-onset denominator disagrees")
    for number, (a, b) in enumerate(zip(expected["rows"], replayed["rows"]), start=1):
        if a != b:
            raise ValueError(f"Private case {number} disagrees")


def estimate(rows, panel, omitted=None, activity=None):
    tag_period = defaultdict(list)
    periods = defaultdict(list)
    count = 0
    focal_tags = set()
    for row in rows:
        if row["tag"] == omitted:
            continue
        block = row["wide" if panel == "wide" else "paired"]
        if block["reason"] is not None:
            continue
        focal = block["delta"]
        if panel == "wide":
            if activity is not None and block["class"] != activity:
                continue
            references = [(s["delta"], s["post"]) for s in block["shifts"] if s["reason"] is None]
            if not references:
                continue
            control, post_control = np.mean(references, axis=0)
            tag_period[row["tag"], row["period"]].append(
                [focal, control, focal - control, block["post"], post_control])
        else:
            controls = [c for name, c in block["controls"].items()
                        if name != omitted and c["reason"] is None]
            if not controls:
                continue
            control = np.mean([c["delta"] for c in controls])
            vector = [focal, control, focal - control]
            if panel == "specificity":
                sham = [[s["delta"] for s in c["shifts"] if s["reason"] is None] for c in controls]
                if not all(sham):
                    continue
                vector.append(np.mean([np.mean(s) for s in sham]))
            periods[row["period"]].append(vector)
        count += 1
        focal_tags.add(row["tag"])
    for (_, period), vectors in tag_period.items():
        periods[period].append(np.mean(vectors, axis=0))
    period_effect = {group: np.mean(values, axis=0) * 100 / 30
                     for group, values in sorted(periods.items())}
    return count, len(focal_tags), period_effect


def to_json(vector):
    return [round(float(x), 6) for x in vector]


def summarize(rows, panel, activity=None, omissions=True):
    count, tags, periods = estimate(rows, panel, activity=activity)
    values = list(periods.values())
    result = {"cases": count, "focal_tags": tags, "periods": len(periods),
              "points": to_json(np.mean(values, axis=0)) if values else [],
              "period_points": {g: to_json(v) for g, v in periods.items()}}
    if panel == "paired" and values:
        result["points"].append(None)
        for vector in result["period_points"].values():
            vector.append(None)
    if values and panel != "wide":
        diffs = [v[2] for v in values]
        observed = sum(diffs)
        result["sign_tail"] = sum(sum(d * s for d, s in zip(diffs, signs)) <= observed + 1e-10
                                  for signs in product((-1, 1), repeat=len(values))) / 2**len(values)
    if omissions:
        result["omit_period"] = {
            g: round(float(np.mean([v[2] for other, v in periods.items() if other != g])), 6)
            if len(periods) > 1 else None for g in periods
        }
        result["omit_tag"] = {}
        if values:
            for tag in NAMES:
                _, _, remaining = estimate(rows, panel, omitted=tag, activity=activity)
                result["omit_tag"][tag] = (
                    round(float(np.mean([v[2] for v in remaining.values()])), 6) if remaining else None)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("private_cases", nargs="?", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    case_path = args.cases or args.private_cases
    if case_path is None or (args.cases and args.private_cases):
        parser.error("specify one private case file to verify")
    tags = arrays(args.input)
    replayed = reconstruct(tags)
    compare_rows(json.loads(case_path.read_text(encoding="utf-8")), replayed)
    rows = replayed["rows"]
    summary = {panel: summarize(rows, panel) for panel in ("paired", "specificity", "wide")}
    summary["wide_by_prior"] = {i: summarize(rows, "wide", activity=i, omissions=False)
                                for i in range(3)}
    early = []
    full = []
    for row in rows:
        if row["paired"]["reason"] is None:
            tag = tags[row["tag"]]
            early.append(tag.count(row["second"], -60, -30))
            full.append(tag.count(row["second"], -60, 0))
    summary["post_score_floor"] = {
        "early_zero": early.count(0),
        "both_zero": full.count(0),
    }
    summary["agreement"] = f"{len(rows)} full case records and {len(replayed['periods'])} periods agree"
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
