"""Replay the frozen S01 tempo comparison and conditional calibration."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
from itertools import product
import json
import math
from pathlib import Path
import random
from statistics import fmean, median, quantiles


DIGEST = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DATES = (
    "2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02", "2015-03-19",
    "2015-03-26", "2015-03-31", "2015-04-01", "2015-04-07", "2015-04-10",
    "2016-04-24", "2016-05-12", "2016-05-13",
)
PAIRED = dict(zip("sw106a sw114b sw119a sw061b sw078a sw085a sw090a sw091b sw097a sw100b sw115b sw133a sw134a".split(), DATES))
BROAD = {("sw133b" if tag == "sw133a" else tag): date for tag, date in PAIRED.items()}
DATE_BY_PREFIX = {tag[:5]: date for tag, date in PAIRED.items()}


@dataclass(frozen=True)
class Mark:
    row: int
    rec: str
    role: str
    t: float
    duration: float
    gaps: tuple

    @property
    def tag(self):
        return self.rec[:6]

    @property
    def end(self):
        return self.t + self.duration

    @property
    def sum_end(self):
        return self.t + sum(self.gaps)

    def valid(self, min_gaps):
        return len(self.gaps) >= min_gaps and all(0 < v <= 1 for v in self.gaps)

    @property
    def x(self):
        return math.log(median(self.gaps))


@dataclass(frozen=True)
class Window:
    date: str
    target: Mark
    own1: Mark
    own2: Mark
    cue: Mark
    control: Mark

    @property
    def rows(self):
        return [mark.row for mark in (self.target, self.own1, self.own2, self.cue, self.control)]


def read_marks(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Expected pinned S01 dialogue table")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        marks = [Mark(i, r["REC"], r["Whale"], float(r["TsTo"]), float(r["Duration"]),
                      tuple(float(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"]))))
                 for i, r in enumerate(csv.DictReader(stream), 2)]
    return sorted(marks, key=lambda m: (m.rec, m.t, m.row))


def by_recording(marks, tags, truncate=False):
    groups = defaultdict(list)
    for mark in marks:
        if mark.tag in tags:
            groups[mark.rec[:9] if truncate else mark.rec].append(mark)
    for group in groups.values():
        group.sort(key=lambda m: (m.t, m.row))
    return dict(sorted(groups.items()))


def fingerprints_match(first, second):
    return len(first.gaps) == len(second.gaps) and all(
        abs(a - b) < 0.002 for a, b in zip(first.gaps, second.gaps))


def disputes(marks):
    grouped = defaultdict(list)
    for mark in marks:
        if mark.role == "1" and mark.gaps and mark.tag[:5] in DATE_BY_PREFIX:
            grouped[DATE_BY_PREFIX[mark.tag[:5]], len(mark.gaps)].append(mark)
    flagged = set()
    for group in grouped.values():
        for i, first in enumerate(group):
            for second in group[i + 1:]:
                if first.tag != second.tag and fingerprints_match(first, second):
                    flagged.update((first.row, second.row))
    return flagged


def paired_roster(marks, flagged):
    cases, sensitivity, missed = [], [], []
    parents = Counter()
    for rec, group in by_recording((m for m in marks if m.gaps), PAIRED, True).items():
        date = PAIRED[rec[:6]]
        wearers = [m for m in group if m.role == "1"]
        others = [m for m in group if m.role != "1" and not any(
            0 < m.t - w.t <= 1 and fingerprints_match(w, m) for w in wearers)]
        for i, target in enumerate(wearers):
            past = wearers[i - 1] if i else None
            future = wearers[i + 1] if i + 1 < len(wearers) else None
            rows = [target.row]
            if past is None or target.t - past.t > 16:
                reason = "no previous wearer in window"
            elif future is None or future.end - target.end > 16:
                reason = "no next wearer in window"
            elif any(m.row in flagged for m in (past, target, future)):
                reason = "disputed wearer"
            else:
                cue = max((m for m in others if m.t > past.t and m.end < target.t),
                          key=lambda m: (m.end, m.row), default=None)
                control = min((m for m in others if m.t > target.end and m.end < future.end),
                              key=lambda m: (m.t, m.row), default=None)
                if cue is None:
                    reason = "no earlier cue"
                elif control is None:
                    reason = "no future cue"
                elif cue.role != control.role:
                    reason = "different A roles"
                else:
                    window = Window(date, target, past, future, cue, control)
                    rows = window.rows
                    participants = (target, past, future, cue, control)
                    parents[date] += 1
                    if len({m.t for m in participants}) != 5:
                        reason = "onset tie"
                    elif not all(m.valid(1) and math.isfinite(m.duration) and m.duration > 0
                                 for m in participants):
                        reason = "invalid gap or duration"
                    elif target.t - cue.end > 10 or control.t - target.end > 10:
                        reason = "ten-second gate"
                    elif past.end > cue.t or control.end > future.t:
                        reason = "neighbor overlap"
                    else:
                        if cue.end + 0.1 <= target.t and target.t + 0.1 <= control.t:
                            sensitivity.append(window)
                        if cue.end + 0.1 <= target.t and target.end + 0.1 <= control.t:
                            cases.append(window)
                            continue
                        reason = "100 ms cushion"
            missed.append((date, rows, reason))
    if sum(parents[d] for d in DATES[:7]) != 129 or sum(parents[d] for d in DATES[7:]) != 36:
        raise ValueError(f"Published corrected T-12 roster did not reproduce: {parents}")
    return cases, sensitivity, missed, parents


def broad_roster(marks, flagged):
    cases, missed, parents = [], [], Counter()
    for rec, group in by_recording(marks, BROAD).items():
        date = BROAD[rec[:6]]
        for cue in group:
            rows = [cue.row]
            others = [m for m in group if m.role != cue.role]
            if not cue.valid(2):
                reason = "invalid cue"
            elif any(m.t <= cue.sum_end and m.sum_end > cue.t for m in others):
                reason = "other role overlap"
            else:
                target = next((m for m in others if cue.sum_end < m.t <= cue.sum_end + 10), None)
                if target is None:
                    missed.append((date, rows, "no reply"))
                    continue
                history = [m for m in others if m.role == target.role and cue.t - 60 <= m.t < cue.t]
                if not target.valid(2) or not history or not history[-1].valid(2):
                    missed.append((date, rows, "invalid reply or nearest history"))
                    continue
                parents[date] += 1
                old = next((m for m in reversed(group) if m.role == cue.role
                            and cue.t - 60 <= m.t < cue.t), None)
                if len(history) < 2 or old is None:
                    reason = "missing second B history or stale A"
                else:
                    past, recent = history[-2:]
                    window = Window(date, target, past, recent, cue, old)
                    rows = window.rows
                    participants = (target, past, recent, cue, old)
                    if not past.valid(2) or not old.valid(2):
                        reason = "invalid second history or stale cue"
                    elif len({m.t for m in participants}) != 5:
                        reason = "onset tie"
                    elif any(m.sum_end >= cue.t for m in (past, recent, old)):
                        reason = "history incomplete"
                    elif any(m.row in flagged for m in participants):
                        reason = "disputed wearer"
                    else:
                        cases.append(window)
                        continue
            missed.append((date, rows, reason))
    expected = (26, 9, 8, 336, 46, 88, 46, 41, 10, 53, 15, 32, 12)
    if tuple(parents[d] for d in DATES) != expected:
        raise ValueError(f"Published T-269 roster did not reproduce: {parents}")
    return cases, missed, parents


def fit_errors(window, values, broad):
    target, own1, own2, cue, control = (window.target, window.own1, window.own2,
                                       window.cue, window.control)
    x1, x2 = values[own1.row], values[own2.row]
    slope = (x2 - x1) / (own2.t - own1.t)
    if broad:
        slope = min(0.02, max(-0.02, slope))
    center = x2 + slope * (target.t - own2.t)
    q = (values[cue.row] - values[control.row] - slope * (cue.t - control.t)) / 4
    y = values[target.row]
    return y, center, q, abs(y - center), abs(y - (center + q)), abs(y - (center - q))


def tally(cases, values, broad, details=False):
    rows = defaultdict(list)
    records = []
    for case in cases:
        y, center, q, baseline, cue, control = fit_errors(case, values, broad)
        win = 0.5 if abs(cue - control) <= 1e-12 else float(cue < control)
        rows[case.date].append((win, baseline, cue, control))
        if details:
            records.append((case.rows, case.date, win, y, center, q, baseline, cue, control))
    daily = {date: [len(outcomes), *(fmean(col) for col in zip(*outcomes))]
             for date, outcomes in sorted(rows.items())}
    return daily, records


def tail(wins):
    deltas = [w - 0.5 for w in wins]
    actual = math.fsum(deltas)
    return sum(math.fsum(s * d for s, d in zip(signs, deltas)) >= actual - 1e-12
               for signs in product((-1, 1), repeat=len(deltas))) / 2**len(deltas)


def summary(daily, force_tail=False):
    if not daily:
        return {"n": 0, "dates": 0, "coverage": False, "pass": False}
    wins, baseline, cue, control = (fmean(item) for item in zip(*(row[1:] for row in daily.values())))
    n = sum(row[0] for row in daily.values())
    coverage = n >= 50 and sum(row[0] >= 5 for row in daily.values()) >= 5
    date_wins = [v[1] for v in daily.values()]
    leave_one = [fmean(date_wins[:i] + date_wins[i + 1:]) for i in range(len(date_wins))] if len(date_wins) > 1 else []
    reaches_tail = coverage and wins >= 0.60 and min(leave_one) > 0.50 and cue < baseline
    p = tail(date_wins) if force_tail or reaches_tail else None
    return dict(n=n, dates=len(daily), coverage=coverage, wins=wins, baseline=baseline,
                candidate=cue, control=control, deletions=dict(zip(daily, leave_one)), tail=p,
                passes=reaches_tail and p <= 0.05)


def ou(random_source, old, dt, sd, scale):
    gaussian = random_source.gauss(0, 1)
    if old is None:
        return sd * gaussian
    rho = math.exp(-dt / scale)
    return rho * old + sd * math.sqrt(1 - rho * rho) * gaussian


def generate(random_source, excerpts):
    affine, curved, residual = {}, {}, {}
    for marks, roles in excerpts:
        c, m, h = (random_source.gauss(0, 1) for _ in range(3))
        offsets = {role: 0.13 * random_source.gauss(0, 1) for role in roles}
        last = {}
        common = None
        recent = origin = marks[0].t
        for mark in marks:
            s = mark.t - origin
            common = ou(random_source, common, mark.t - recent, 0.12, 6)
            recent = mark.t
            previous_t, previous_e = last.get(mark.role, (mark.t, None))
            e = ou(random_source, previous_e, mark.t - previous_t, 0.22, 4)
            last[mark.role] = mark.t, e
            base = -2 + 0.12*c + 0.002*m*s + offsets[mark.role] + 0.07*math.log((len(mark.gaps)+1)/5) + e
            residual[mark.row] = e
            affine[mark.row] = base
            curved[mark.row] = base + 0.18*math.sin(s/8 + h) + common
    return affine, curved, residual


def plant_maps(cases, broad):
    positive, reverse, reciprocal = {}, {}, {}
    for case in sorted(cases, key=lambda c: (c.cue.sum_end if broad else c.cue.end, c.cue.row)):
        positive[case.target.row] = case.cue.row
        reverse[case.target.row] = case.control.row
    for case in sorted(cases, key=lambda c: (c.target.t, c.target.row), reverse=True):
        reciprocal[case.cue.row] = case.target.row
    return positive, reverse, reciprocal


def wilson(successes, n):
    p = successes / n
    z = 1.95996398454
    denominator = 1 + z*z/n
    mid = (p + z*z/(2*n)) / denominator
    width = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / denominator
    return [max(0, mid-width), min(1, mid+width)]


def calibrate(marks, panels):
    scenario_names = {"paired": ("affine", "curved", "positive", "reverse", "reciprocal"),
                      "broad": ("affine", "curved", "positive")}
    configs = {}
    by_rec = by_recording(marks, PAIRED | BROAD)
    excerpts = [(group, sorted({m.role for m in group})) for group in by_rec.values()]
    for name, (cases, observed) in panels.items():
        date_out = min(observed, key=lambda d: (-observed[d][0], d)) if observed else None
        configs[name] = (cases, date_out, plant_maps(cases, name == "broad"),
                         {scenario: [0, 0] for scenario in scenario_names[name]})
    rng = random.Random(931226)
    for _ in range(1000):
        affine, curved, residual = generate(rng, excerpts)
        for name, (cases, date_out, maps, outcomes) in configs.items():
            values = {"affine": affine, "curved": curved}
            positive, reverse, partners = maps
            values["positive"] = curved | {target: curved[target] + 0.25*residual[cue]
                                           for target, cue in positive.items()}
            if name == "paired":
                values["reverse"] = curved | {target: curved[target] + 0.25*residual[cue]
                                              for target, cue in reverse.items()}
                values["reciprocal"] = values["positive"] | {
                    cue: values["positive"][cue] + 0.25*residual[target] for cue, target in partners.items()}
            for scenario, data in values.items():
                daily, _ = tally(cases, data, name == "broad")
                full = summary(daily)
                reduced = summary({d: row for d, row in daily.items() if d != date_out})
                outcomes[scenario][0] += bool(full.get("passes"))
                outcomes[scenario][1] += bool(reduced.get("passes"))
    return {name: dict(date_out=date_out, runs=1000,
                       calibrated=(max(totals["affine"] + totals["curved"]) <= 50
                                   and min(totals["positive"]) >= 800),
                       scenarios={scenario: [{"success": n, "fraction": n/1000, "wilson95": wilson(n, 1000)}
                                             for n in counts] for scenario, counts in totals.items()})
            for name, (_, date_out, _, totals) in configs.items()}


def describe(cases, values, broad):
    daily, records = tally(cases, values, broad, details=True)
    result = dict(full=summary(daily, True), daily=daily)
    for name, dates in (("earlier", DATES[:7]), ("later", DATES[7:])):
        result[name] = summary({d: row for d, row in daily.items() if d in dates}, True)
    result["counts"] = dict(wins=sum(row[2] == 1 for row in records),
                            ties=sum(row[2] == 0.5 for row in records),
                            losses=sum(row[2] == 0 for row in records))
    return result, records


def mirrored_win(residual, correction):
    candidate = abs(residual - correction)
    control = abs(residual + correction)
    return 0.5 if abs(candidate - control) <= 1e-12 else float(candidate < control)


def broad_audit(cases, values):
    """Post hoc diagnostics on the frozen broader roster."""
    daily = defaultdict(list)
    for case in cases:
        y, line, q, baseline, _, _ = fit_errors(case, values, broad=True)
        cue_change = values[case.cue.row] - values[case.control.row]
        # q already includes the broad rule's capped slope at this window's cue times.
        cue_trend = cue_change - 4 * q
        daily[case.date].append((y - line, cue_trend, cue_change, y - values[case.own2.row], baseline))
    days = [daily[date] for date in sorted(daily)]

    rng = random.Random(3995)
    shuffled = []
    for _ in range(10_000):
        per_date = []
        for day in days:
            changes = [row[2] for row in day]
            rng.shuffle(changes)
            per_date.append(fmean(mirrored_win(residual, (change - cue_trend) / 4)
                                  for (residual, cue_trend, _, _, _), change in zip(day, changes)))
        shuffled.append(fmean(per_date))
    cuts = quantiles(shuffled, n=40, method="inclusive")

    flat_wins = [[mirrored_win(last, change / 4) for _, _, change, last, _ in day] for day in days]
    flat_errors = [fmean(abs(row[3]) for row in day) for day in days]
    return {
        "windows": len(cases),
        "dates": len(days),
        "shuffled_cue_mean_win": fmean(shuffled),
        "shuffled_cue_middle_95": [cuts[0], cuts[-1]],
        "zero_cue_win": fmean(fmean(mirrored_win(residual, -trend / 4)
                                   for residual, trend, _, _, _ in day) for day in days),
        "last_tempo_win": fmean(fmean(wins) for wins in flat_wins),
        "last_tempo_win_tie_loss": [sum(value == outcome for wins in flat_wins for value in wins)
                                   for outcome in (1, 0.5, 0)],
        "last_tempo_error": fmean(flat_errors),
        "last_tempo_candidate_error": fmean(fmean(abs(last - change / 4)
                                                for _, _, change, last, _ in day) for day in days),
        "dates_last_tempo_beats_line": sum(flat < fmean(row[4] for row in day)
                                           for flat, day in zip(flat_errors, days)),
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path)
    output = cli.add_mutually_exclusive_group()
    output.add_argument("--cases", type=Path)
    output.add_argument("--broad-audit", action="store_true", help="run the post hoc broad-panel controls")
    args = cli.parse_args()
    marks = read_marks(args.input)
    flagged = disputes(marks)
    if args.broad_audit:
        broad, _, _ = broad_roster(marks, flagged)
        used = {row for case in broad for row in case.rows}
        print(json.dumps(broad_audit(broad, {m.row: m.x for m in marks if m.row in used}), indent=2))
        return
    paired, sensitivity, paired_misses, p_parents = paired_roster(marks, flagged)
    broad, broad_misses, b_parents = broad_roster(marks, flagged)
    used = {row for group in (paired, sensitivity, broad) for case in group for row in case.rows}
    measured = {m.row: m.x for m in marks if m.row in used}
    primary, p_rows = describe(paired, measured, False)
    broader, b_rows = describe(broad, measured, True)
    same_count = [case for case in paired if len({len(case.target.gaps), len(case.own1.gaps),
                 len(case.own2.gaps), len(case.cue.gaps), len(case.control.gaps)}) == 1]
    sensitivity_summary, s_rows = describe(sensitivity, measured, False)
    same_summary, same_rows = describe(same_count, measured, False)
    result = dict(paired=primary, broad=broader, sensitivity=sensitivity_summary, same_count=same_summary,
                  parent_counts={"paired": p_parents, "broad": b_parents},
                  exclusions={"paired": Counter(row[2] for row in paired_misses),
                              "broad": Counter(row[2] for row in broad_misses)},
                  calibration=calibrate(marks, {"paired": (paired, primary["daily"]),
                                               "broad": (broad, broader["daily"])}))
    if args.cases:
        private = dict(paired=p_rows, broad=b_rows, sensitivity=s_rows, same_count=same_rows,
                       paired_excluded=paired_misses, broad_excluded=broad_misses, aggregate=result)
        args.cases.write_text(json.dumps(private, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
