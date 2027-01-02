"""Replay the frozen T-3242 plan, writing private cases and printing aggregates."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
from dataclasses import asdict, dataclass
from datetime import date, timedelta
from hashlib import file_digest
import json
from pathlib import Path

import numpy as np
from scipy.io import loadmat

TAGS = {
    "Bm190916-TDR14": (
        "083608e75c62bcdadd44cc3b69afde315947e743b5c36dd89687459b2a711618",
        "1f8cd07da6f16f99ce53b86ed7779284fbb94bf1a2bcf02f13d639f6b4682359",
    ),
    "Bm190916-TDR15": (
        "b4c84e3c2693e93e973a274e004e329dfc00f36d019849cf4ffa47ea88a8cef3",
        "719ccac468d92efa34c5a643ec87a0c1dbd2d4bde04c62da5602beb99efb2918",
    ),
}
CODES = (1, 2, 3)
HORIZON = 3600
DAY = 86400


def seconds(values):
    return (values.ravel() - 719529) * DAY


def read(path, digest, fields):
    with path.open("rb") as file:
        if file_digest(file, "sha256").hexdigest() != digest:
            raise ValueError(f"Wrong input version: {path.name}")
    return loadmat(path, variable_names=fields)


def runs(mask):
    edges = np.flatnonzero(np.diff(np.r_[False, mask, False]))
    return zip(edges[::2], edges[1::2], strict=True)


@dataclass(frozen=True)
class Anchor:
    t: float
    start: int
    depth: float
    change: float
    age: float
    recency: float
    count: int

    @property
    def phase(self):
        if self.change <= -4:
            return "ascent"
        if self.change >= 4:
            return "descent"
        return "level"


class Deployment:
    def __init__(self, folder, name, *, strict_depth=False, high_confidence=False):
        pressure_hash, mark_hash = TAGS[name]
        pressure = read(folder / f"{name} 1Hzprh.mat", pressure_hash, ("DN", "p", "tagon"))
        marks = read(
            folder / f"{name} lunges.mat", mark_hash,
            ("AuditDN", "AuditType", "LungeDN", "LungeC"),
        )
        raw = seconds(pressure["DN"])
        if not np.all(np.isfinite(raw)):
            raise ValueError("Nonfinite PRH clock")
        grid = np.floor(raw + 0.5).astype(int)
        self.offset = int(grid.min())
        self.time = np.full(int(grid.max()) - self.offset + 1, np.nan)
        self.depth = self.time.copy()
        grid -= self.offset
        p = pressure["p"].ravel()
        required = 0 if strict_depth else -2
        valid = (np.bincount(grid)[grid] == 1) & (pressure["tagon"].ravel() == 1)
        valid &= np.isfinite(p) & (p >= required)
        self.time[grid[valid]] = raw[valid]
        self.depth[grid[valid]] = np.maximum(0, p[valid])
        self.segment_end = np.full(len(self.time), -1)
        for start, end in runs(np.isfinite(self.time)):
            if end - start <= 60:
                self.time[start:end] = np.nan
                continue
            self.time[start : start + 30] = np.nan
            self.time[end - 30 : end] = np.nan
            self.segment_end[start + 30 : end - 30] = end - 31
        self.depth[~np.isfinite(self.time)] = np.nan

        self.starts = np.full(len(self.time), -1)
        self.complete = []
        self.live = []
        for start, end in runs(self.depth >= 15):
            if start == 0 or not self.depth[start - 1] < 15 or end - start < 60:
                continue
            self.starts[start:end] = start
            self.live.append((start, end))
            if end < len(self.depth) and self.depth[end] < 15:
                self.complete.append(end)

        self.times = np.flatnonzero(np.isfinite(self.time))
        self.raw = self.time[self.times]
        self.lunges = sorted(
            set(
                float(time) for time, confidence in zip(
                    seconds(marks["LungeDN"]), marks["LungeC"].ravel(), strict=True,
                )
                if np.isfinite(time) and confidence in ((3,) if high_confidence else CODES)
            )
        )
        self.audits = list(zip(seconds(marks["AuditDN"]), marks["AuditType"].ravel(), strict=True))

    def anchor(self, t):
        aligned = bisect_right(self.raw, t) - 1
        history = bisect_right(self.raw, t - 20) - 1
        if aligned < 0 or history < 0:
            return None, "history"
        j, h = int(self.times[aligned]), int(self.times[history])
        if t - self.time[j] > 1.1 or t - 20 - self.time[h] > 1.1 or j > self.segment_end[h]:
            return None, "history"
        start = int(self.starts[j])
        if start < 0 or t - self.time[start] < 60:
            return None, "dive"
        first = bisect_left(self.lunges, self.time[start])
        before = bisect_left(self.lunges, t)
        if before < len(self.lunges) and self.lunges[before] == t:
            return None, "lunge_tie"
        if first >= before or t - self.lunges[before - 1] > 300:
            return None, "lunge_history"
        return Anchor(
            float(t), start, float(self.depth[j]), float(self.depth[j] - self.depth[h]),
            float(t - self.time[start]), float(t - self.lunges[before - 1]), before - first,
        ), "eligible"

    def outcome(self, anchor):
        sample = int(self.times[bisect_right(self.raw, anchor.t) - 1])
        through = int(self.segment_end[sample])
        current = bisect_right(self.complete, sample)
        if current + 2 >= len(self.complete) or self.complete[current + 2] > through:
            if self.time[through] < anchor.t + HORIZON:
                return "gap"
            return "limit"
        end = self.complete[current + 2]
        if self.time[end] > anchor.t + HORIZON:
            return "limit" if self.time[through] >= anchor.t + HORIZON else "gap"
        next_lunge = bisect_right(self.lunges, anchor.t)
        if next_lunge == len(self.lunges) or self.lunges[next_lunge] > self.time[end]:
            return "3"
        if self.lunges[next_lunge] <= self.time[self.complete[current] - 1]:
            return "1"
        return "2"

    def audit_anchors(self):
        entries = {}
        rejected = []
        for t, code in self.audits:
            if code not in CODES:
                continue
            if not np.isfinite(t):
                rejected.append([None, int(code), "clock"])
                continue
            entries.setdefault(float(t), set()).add(int(code))
        selected = {str(code): [] for code in CODES}
        used = set()
        for t, codes in sorted(entries.items()):
            if len(codes) != 1:
                rejected.extend([t, code, "code_tie"] for code in sorted(codes))
                continue
            code = codes.pop()
            anchor, reason = self.anchor(t)
            if anchor is None:
                rejected.append([t, code, reason])
            elif anchor.start in used:
                rejected.append([t, code, "later_mark"])
            else:
                used.add(anchor.start)
                selected[str(code)].append(anchor)
        return selected, rejected

    def background(self):
        selected = {"ascent": [], "level": []}
        for start, end in self.live:
            phases = set(selected)
            # Search integer grid seconds. Events requiring a future PRH row
            # remain ineligible when its original timestamp is after the grid tick.
            for j in range(start + 59, end + (end < len(self.time))):
                anchor, _ = self.anchor(self.offset + j)
                if anchor is not None and anchor.start == start and anchor.phase in phases:
                    selected[anchor.phase].append(anchor)
                    phases.remove(anchor.phase)
                    if not phases:
                        break
        return selected


def match(left, right, *, phase):
    candidates = []
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            if min(a.count, 3) != min(b.count, 3) or (phase and a.phase != b.phase):
                continue
            distances = (
                abs(a.t - b.t) / 21600, abs(a.depth - b.depth) / 15,
                abs(a.change - b.change) / 4 if phase else 0,
                abs(a.age - b.age) / 120, abs(a.recency - b.recency) / 60,
            )
            if max(distances) <= 1:
                candidates.append((sum(distances), a.t, b.t, i, j))
    used_left, used_right, out = set(), set(), []
    for _, _, _, i, j in sorted(candidates):
        if i not in used_left and j not in used_right:
            used_left.add(i)
            used_right.add(j)
            out.append([i, j])
    return out


def paired(pairs, left, right):
    outcomes = [(left[i]["outcome"], right[j]["outcome"]) for i, j in pairs]
    complete = [(a, b) for a, b in outcomes if a in "123" and b in "123"]
    n = len(complete)
    counts = {
        category: [sum(a == category for a, _ in complete), sum(b == category for _, b in complete)]
        for category in "123"
    }
    lower = sum((a == "3") - (b == "3" or b not in "123") for a, b in outcomes)
    upper = sum((a == "3" or a not in "123") - (b == "3") for a, b in outcomes)
    return {
        "pairs": len(pairs), "complete": n, "counts": counts,
        "bounds3": [lower / len(pairs), upper / len(pairs)] if pairs else None,
    }


def record(deployment, anchors):
    return [
        {**asdict(anchor), "phase": anchor.phase, "outcome": deployment.outcome(anchor)}
        for anchor in anchors
    ]


def table(groups):
    return {key: dict(Counter(row["outcome"] for row in rows)) for key, rows in groups.items()}


def audit_supply(raw, audit, rejected, matches):
    """Count remaining rows after each frozen screen without changing cases."""
    raw_counts = Counter(int(code) for _, code in raw if code in CODES)
    misses = Counter((str(code), reason) for _, code, reason in rejected)
    remaining = {code: raw_counts[int(code)] for code in audit}
    stages = {"raw_marks": remaining}
    screens = {
        "finite_clock": ("clock",),
        "distinct_time_code": (),
        "unambiguous_code_at_time": ("code_tie",),
        "usable_depth_history": ("history",),
        "eligible_dive": ("dive",),
        "unambiguous_lunge_order": ("lunge_tie",),
        "recent_prior_lunge": ("lunge_history",),
        "first_eligible_mark_per_dive": ("later_mark",),
    }
    for stage, reasons in screens.items():
        if stage == "distinct_time_code":
            remaining = {
                code: len(rows) + sum(
                    n for (c, reason), n in misses.items()
                    if c == code and reason != "clock"
                )
                for code, rows in audit.items()
            }
        else:
            remaining = {code: n - sum(misses[code, r] for r in reasons)
                         for code, n in remaining.items()}
        stages[stage] = remaining

    stages["covered_anchors"] = {
        code: sum(row["outcome"] in "123" for row in rows)
        for code, rows in audit.items()
    }
    left, right = audit["2"], audit["1"]
    left_phases = Counter(row["phase"] for row in left)
    right_phases = Counter(row["phase"] for row in right)
    shared_phases = left_phases.keys() & right_phases.keys()
    stages["matching"] = {
        "one_to_one_capacity_before_exclusions": min(raw_counts[2], raw_counts[1]),
        "candidate_pairings_before_phase_screen": len(left) * len(right),
        "candidate_pairings_after_phase_screen": sum(
            left_phases[phase] * right_phases[phase] for phase in shared_phases
        ),
        "anchors_with_same_phase_partner": {
            "2": sum(left_phases[phase] for phase in shared_phases),
            "1": sum(right_phases[phase] for phase in shared_phases),
        },
        "matched_pairs": matches["pairs"],
        "fully_covered_pairs": matches["complete"],
        "required_covered_pairs": 8,
        "meets_coverage_minimum": matches["complete"] >= 8,
    }
    return stages


def day(row):
    return date(1970, 1, 1) + timedelta(days=int(row["t"] // DAY))


def by_day(groups):
    return {d.isoformat(): table({key: [row for row in rows if day(row) == d]
                                for key, rows in groups.items()})
            for d in sorted({day(row) for rows in groups.values() for row in rows})}


def pooled_background(cases):
    left, right = [], []
    same_dive = 0
    for tag in TAGS:
        tag_cases = cases[tag]
        rows = tag_cases["background"]
        for i, j in tag_cases["background_pairs"]:
            a, b = rows["ascent"][i], rows["level"][j]
            left.append(a)
            right.append(b)
            same_dive += a["start"] == b["start"]
    pairs = [(i, i) for i in range(len(left))]
    days = sorted({day(row) for row in left + right})
    return {
        "same_dive": same_dive,
        "paired": paired(pairs, left, right),
        "leave_one_day_out": {
            d.isoformat(): paired([(i, j) for i, j in pairs
                                   if d not in (day(left[i]), day(right[j]))], left, right)
            for d in days
        },
    }


def run(folder, **options):
    cases, summary = {}, {}
    for index, name in enumerate(TAGS):
        data = Deployment(folder, name, **options)
        bg = data.background()
        bg_pairs = match(bg["ascent"], bg["level"], phase=False)
        background = {key: record(data, rows) for key, rows in bg.items()}
        cases[name] = {
            "background": background, "background_pairs": bg_pairs,
            "offset": data.offset,
        }
        summary[name] = {
            "background": table(background),
            "background_paired": paired(bg_pairs, background["ascent"], background["level"]),
            "background_days": by_day(background),
        }
        if index == 0:
            audit, rejected = data.audit_anchors()
            pairs = match(audit["2"], audit["1"], phase=True)
            audit = {code: record(data, rows) for code, rows in audit.items()}
            cases[name].update(audit=audit, audit_pairs=pairs, rejected=rejected)
            audit_paired = paired(pairs, audit["2"], audit["1"])
            summary[name].update(
                audit=table(audit), audit_paired=audit_paired,
                audit_supply=audit_supply(data.audits, audit, rejected, audit_paired),
                audit_days=by_day(audit),
                audit_phases={code: dict(Counter(row["phase"] for row in rows))
                              for code, rows in audit.items()},
                audit_non_ascent=paired(
                    [[i, j] for i, j in pairs if audit["2"][i]["phase"] != "ascent"],
                    audit["2"], audit["1"],
                ),
                rejected={str(code): dict(Counter(reason for _, c, reason in rejected if c == code))
                          for code in CODES},
            )
    summary["pooled_background"] = pooled_background(cases)
    return cases, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("private_cases", type=Path)
    args = parser.parse_args()
    cases, summary = run(args.input_dir)
    high, high_summary = run(args.input_dir, high_confidence=True)
    strict, strict_summary = run(args.input_dir, strict_depth=True)
    payload = {"primary": cases, "high_confidence": high, "strict_depth": strict}
    args.private_cases.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"primary": summary, "high_confidence": high_summary,
                      "strict_depth": strict_summary}, indent=2))


if __name__ == "__main__":
    main()
