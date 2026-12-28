"""Score matched pressure trajectories using the frozen nominal-clock comparison."""
import argparse
import json
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inputs import D, GROUP, np, recordings

MIN_GAP = D(".015")
CALIPERS = (15, 20, .15, .10, 2, 2)


class Timeline:
    def __init__(self, recording, shift):
        self.recording = recording
        self.shift = shift
        self.bad = np.r_[0, np.cumsum(~recording.good, dtype=np.int32)]
        self.shallows = np.flatnonzero(recording.good & (recording.pressure <= 2))
        self.rows = sorted(recording.codas, key=lambda row: (row.start, row.line))
        self.marks = sorted((t, row.line) for row in self.rows for t in row.marks)
        self.mark_times = [mark[0] for mark in self.marks]
        self.wearer = sorted(t for row in self.rows if row.wearer for t in row.marks)
        self.first_start = {}
        self.rec_at_start = defaultdict(list)
        self.starts = defaultdict(list)
        for row in self.rows:
            self.first_start.setdefault(row.rec, row.start)
            self.rec_at_start[row.start].append(row.rec)
            if row.wearer or row.outside:
                self.starts[row.rec, row.wearer].append(row.start)
        self.start_times = sorted(self.rec_at_start)

    def index(self, time):
        return (time * self.recording.rate).__floor__() + self.shift

    def covered(self, a, b):
        return 0 <= a <= b < len(self.bad) - 1 and self.bad[a] == self.bad[b + 1]

    def slope(self, a, b):
        p = self.recording.pressure[self.index(a):self.index(b) + 1]
        centered = np.arange(len(p)) - (len(p) - 1) / 2
        return float(np.dot(centered, p - p[0]) / np.dot(centered, centered) * float(self.recording.rate))

    def history(self, a, rec):
        q = a + 1
        at, end = self.index(a), self.index(q)
        p = self.recording.pressure
        if not self.covered(self.index(a - 6), end):
            return None, "pressure"
        if min(p[at], p[end]) < 3:
            return None, "depth"
        pos = self.shallows.searchsorted(end, side="right")
        if not pos:
            return None, "shallow_missing"
        shallow = int(self.shallows[pos - 1])
        age = (end - shallow) / float(self.recording.rate)
        if age > 120 or not self.covered(shallow, end):
            return None, "shallow_old_or_discontinuous"
        v1 = self.slope(a - D("4.1"), a - D("2.1"))
        v2 = self.slope(a - D("2.1"), a - D(".1"))
        v = self.slope(a, q)
        if min(v1, v2, v) < .20:
            return None, "not_sustained_descent"
        if v2 < v1 - .05 or v < v2 - .05:
            return None, "already_slowing"
        counts = tuple(bisect_left(times, a) - bisect_left(times, a - 10)
                       for times in (self.starts[rec, True], self.starts[rec, False]))
        return (shallow, (float(p[end]), age, v, v2 - v1, *counts)), None

    def outcome(self, a, features):
        q = a + 1
        if not self.covered(self.index(q), self.index(q + 5)):
            return None
        v = features[2]
        m1 = self.slope(q + 1, q + 2)
        m2 = self.slope(q + 2, q + 3)
        r = self.slope(q + 3, q + 5)
        return (min(.5 * v - max(m1, m2), r - .8 * v), m1, m2, r)

    def own_near(self, a):
        return bisect_right(self.wearer, a + 1) > bisect_left(self.wearer, a - 1)

    def marked_near(self, a):
        first = bisect_left(self.mark_times, a - D(".1"))
        stop = bisect_right(self.mark_times, a + 1)
        return self.marks[first:stop]

    def initial_reason(self, row):
        if not row.outside:
            return "not_outside"
        if (len(row.marks) < 3 or row.marks[1] - row.start < MIN_GAP or
                row.marks[2] - row.marks[1] < MIN_GAP or row.marks[2] > row.start + 1):
            return "prefix"
        if self.own_near(row.start) or any(line != row.line for _, line in self.marked_near(row.start)):
            return "competing_mark"
        return None

    def pseudo_reason(self, u, rec):
        if self.first_start[rec] > u - 6:
            return "rec_too_recent"
        starts = self.start_times[bisect_left(self.start_times, u - 6):bisect_right(self.start_times, u + 1)]
        if any(other != rec for start in starts for other in self.rec_at_start[start]):
            return "other_rec"
        if self.marked_near(u) or self.own_near(u):
            return "pseudo_mark"
        return None


def select(timeline, shift, private):
    reservations = []
    counts, controls = Counter(), Counter()
    locks = []
    for row in timeline.rows:
        a = row.start
        reason = timeline.initial_reason(row)
        if not reason:
            hist, reason = timeline.history(a, row.rec)
        if not reason and any(abs(a - used) <= 4 for used in reservations):
            reason = "real_collision"
        if reason:
            counts[reason] += 1
            private.append([shift, timeline.recording.tag, row.line, str(a), reason])
            continue
        counts["real_eligible"] += 1
        candidates = []
        for delay in range(8, 33):
            u = a - delay
            cause = timeline.pseudo_reason(u, row.rec)
            if not cause:
                alternative, cause = timeline.history(u, row.rec)
            if not cause and alternative[0] != hist[0]:
                cause = "different_excursion"
            if not cause and any(abs(u - used) <= 4 for used in reservations):
                cause = "pseudo_collision"
            if not cause:
                differences = [abs(x - y) for x, y in zip(hist[1], alternative[1])]
                if any(x > bound for x, bound in zip(differences, CALIPERS)):
                    cause = "caliper"
                else:
                    distance = sum(x / bound for x, bound in zip(differences, CALIPERS))
                    candidates.append((distance, delay, alternative))
            controls[cause or "eligible"] += 1
        if not candidates:
            counts["no_comparator"] += 1
            private.append([shift, timeline.recording.tag, row.line, str(a), "no_comparator"])
            continue
        _, delay, alternative = min(candidates)
        u = a - delay
        reservations.extend([a, u])
        locks.append((row, u, hist, alternative))
    return locks, counts, controls


def measure(timeline, locked, shift, private):
    pairs, counts, placebo_coverage = [], Counter(), Counter()
    for row, u, hist, alternative in locked:
        a = row.start
        observed = timeline.outcome(a, hist[1])
        pseudo = timeline.outcome(u, alternative[1])
        if observed is None or pseudo is None:
            counts["missing_" + ("both" if observed is pseudo else "real" if observed is None else "pseudo")] += 1
        placebo = []
        for anchor in (a - 7, u - 7):
            pre, _ = timeline.history(anchor, row.rec)
            placebo.append(timeline.outcome(anchor, pre[1]) if pre else None)
        for side, value in zip(("forward_real", "forward_pseudo", "before_real", "before_pseudo"),
                               (observed, pseudo, *placebo)):
            placebo_coverage[side] += value is not None
        late = any(line != row.line for _, line in timeline.marks[
            bisect_right(timeline.mark_times, a + 1):bisect_right(timeline.mark_times, a + 6)])
        counts["other_mark_after_issue"] += late
        counts["last_mark_within_outcome"] += timeline.mark_times[-1] < a + 6
        hits = [int(value[0] >= 0) if value is not None else None for value in (observed, pseudo, *placebo)]
        key = (timeline.recording.tag, row.line, str(u), hist[0], *hits)
        private.append([shift, *key, str(a), observed, pseudo, *placebo])
        pairs.append((key, observed[0] - pseudo[0] if observed is not None and pseudo is not None else None))
    return pairs, counts, placebo_coverage


def group_votes(rows):
    excursions, dates, groups = defaultdict(list), defaultdict(list), defaultdict(list)
    for tag, excursion, value in rows:
        excursions[tag, excursion].append(value)
    for (tag, _), values in excursions.items():
        dates[tag].append(mean(values))
    for tag, values in dates.items():
        groups[GROUP.get(tag, tag)].append(mean(values))
    return {group: mean(values) for group, values in sorted(groups.items())}


def summarize(keys):
    scored = [k for k, _ in keys if k[4] is not None and k[5] is not None]
    common = [k for k in scored if k[6] is not None and k[7] is not None]
    groups = group_votes((k[0], k[3], k[4] - k[5]) for k in scored)
    margins = group_votes((k[0], k[3], margin) for k, margin in keys if margin is not None)
    forward = group_votes((k[0], k[3], k[4] - k[5]) for k in common)
    before = group_votes((k[0], k[3], k[6] - k[7]) for k in common)
    return {
        "locks": len(keys), "scored": len(scored),
        "excursions": len({(k[0], k[3]) for k in scored}),
        "dates": len({k[0] for k in scored}),
        "real_hits": sum(k[4] for k in scored), "pseudo_hits": sum(k[5] for k in scored),
        "wins": sum(k[4] > k[5] for k in scored), "losses": sum(k[4] < k[5] for k in scored),
        "ties": sum(k[4] == k[5] for k in scored),
        "groups": groups, "delta": mean(groups.values()) if groups else None,
        "paired_margin_mps": mean(margins.values()) if margins else None,
        "omit": {g: mean(v for other, v in groups.items() if other != g) for g in groups} if len(groups) > 1 else {},
        "placebo_pairs": len(common), "placebo_groups": len(before),
        "placebo_real": sum(k[6] for k in common), "placebo_pseudo": sum(k[7] for k in common),
        "common_forward_delta": mean(forward.values()) if forward else None,
        "common_before_delta": mean(before.values()) if before else None,
    }


def run(retag, directory):
    panels = {shift: [] for shift in (-1, 0, 1)}
    records = {shift: {} for shift in panels}
    private = []
    for recording in recordings(retag, directory):
        for shift in panels:
            timeline = Timeline(recording, shift)
            locks, funnel, candidate_funnel = select(timeline, shift, private)
            pairs, coverage, placebo = measure(timeline, locks, shift, private)
            panels[shift].extend(pairs)
            records[shift][recording.tag] = {
                "rows": len(timeline.rows), "funnel": dict(funnel), "candidate_funnel": dict(candidate_funnel),
                "coverage": dict(coverage), "outcome_denominators": dict(placebo), **summarize(pairs)}
    summaries = {shift: summarize(pairs) for shift, pairs in panels.items()}
    nominal = summaries[0]
    support = (nominal["scored"] >= 20 and len(nominal["groups"]) >= 4
               and nominal["placebo_pairs"] >= 10 and nominal["placebo_groups"] >= 3)
    candidate = (support and nominal["delta"] >= .05 and min(nominal["omit"].values()) > 0
                 and all((summaries[shift]["delta"] or 0) > 0 for shift in (-1, 1))
                 and nominal["common_forward_delta"] > max(0, nominal["common_before_delta"]))
    nominal_keys = {key[:3] for key, _ in panels[0]}
    changed = {shift: len(nominal_keys ^ {key[:3] for key, _ in panels[shift]}) for shift in (-1, 1)}
    return {"panels": summaries, "records": records, "changed_pair_keys": changed,
            "verdict": "candidate" if candidate else "failed_rule" if support else "coverage_unresolved"}, panels, private


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("s06", type=Path)
    parser.add_argument("--details", type=Path, help="Private JSON lines of every exclusion and pair")
    args = parser.parse_args()
    summary, _, private = run(args.retag, args.s06)
    for shift, panel in summary["panels"].items():
        print("panel", shift, json.dumps(panel, sort_keys=True))
        for tag, record in summary["records"][shift].items():
            print("tag", shift, tag, json.dumps(record, sort_keys=True))
    print("changed pair keys", summary["changed_pair_keys"])
    print("verdict", summary["verdict"])
    if args.details:
        with args.details.open("w", encoding="utf-8") as stream:
            for event in private:
                print(json.dumps(event), file=stream)


if __name__ == "__main__":
    main()
