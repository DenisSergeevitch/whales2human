"""Replay the frozen S19A role-history comparison."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import hashlib
import io
import math
from pathlib import Path
import statistics
import subprocess
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import s06

BASE = "39df4cc25ff3271bc66df2bb73a8aa34e459c36d"
FAULTS = "9a17c9e08387038e559216913ad1c80fe01b9b38"
PAIRS = {
    "2014-04-29": ("sw14_119a", "sw14_119b"),
    "2015-03-19": ("sw15_078a", "sw15_078c"),
    "2015-03-31": ("sw15_090a", "sw15_090b"),
    "2015-04-01": ("sw15_091a", "sw15_091b"),
    "2016-05-12": ("sw16_133a", "sw16_133b"),
}
SKIP = {"sw15_078c": 16346, "sw15_091a": 6432}
ECHO = {v + 2 for v in (899, 900, 901, 902, 3783, 3784, 3785, 3786, 3798, 3799)}


def pinned(commit, path):
    return subprocess.check_output(
        ["git", "show", f"{commit}:{path}"], cwd=ROOT
    ).decode("utf-8-sig")


def verify(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Input digest differs for {path.name}")


def number(value):
    try:
        return float(value)
    except (ValueError, TypeError):
        return math.nan


def integer(value):
    x = number(value)
    return int(x) if x.is_integer() else None


@dataclass
class Mark:
    line: int
    tag: str
    start: float
    end: float
    gaps: tuple
    count: int | None
    duration: float
    focal: int | None
    whale: int | None
    animal: int | None
    context: tuple
    clean: bool

    @property
    def wearer(self):
        return self.focal == self.whale == 1 and (self.animal or 0) > 0

    @property
    def companion(self):
        return self.focal == self.animal == 0 and (self.whale or 0) >= 2


def load_marks(path):
    shared = csv.DictReader(io.StringIO(pinned(BASE, "tools/shared-clicks.csv")))
    bad = ECHO | {
        int(row[key]) for row in shared if row["table"] == "S19A"
        for key in ("line", "other_line")
    }
    fault_rows = csv.DictReader(io.StringIO(pinned(FAULTS, "experiments/s19a-rows/rows.csv")))
    bad.update(int(row["line"]) for row in fault_rows)
    by_tag = defaultdict(list)
    tags = {"sw" + tag[5:]: tag for pair in PAIRS.values() for tag in pair}
    with path.open(encoding="utf-8-sig", newline="") as source:
        for line, row in enumerate(csv.DictReader(source), 2):
            tag = tags.get(row["Tag"])
            if tag is None:
                continue
            start, duration = number(row["TsTo"]), number(row["Duration"])
            count = integer(row["nClicks"])
            gaps = tuple(number(row[f"ICI{i}"]) for i in range(1, min(count or 0, 41)))
            span = sum(gaps) if gaps and all(math.isfinite(x) for x in gaps) else 0
            clean = (
                line not in bad and math.isfinite(start) and start >= 0
                and count is not None and 2 <= count <= 41
                and all(x >= .015 and math.isfinite(x) for x in gaps)
                and math.isfinite(duration) and duration > 0 and abs(duration - span) <= .015
            )
            end = start + (span if clean else max(0, span, duration))
            by_tag[tag].append(Mark(
                line, tag, start, end, gaps, count, duration,
                integer(row["Focal"]), integer(row["Whale"]), integer(row["IDN"]),
                (row["REC"].strip(), row["Bout"].strip()), clean,
            ))
    for marks in by_tag.values():
        marks.sort(key=lambda mark: (mark.start, mark.line))
        duplicates = set()
        for i, left in enumerate(marks):
            for right in marks[i + 1:]:
                if right.start - left.start > .15:
                    break
                if left.count != right.count:
                    continue
                same_gaps = (
                    left.gaps and len(left.gaps) == len(right.gaps)
                    and all(abs(a - b) <= .005 for a, b in zip(left.gaps, right.gaps))
                )
                if same_gaps or (left.start, left.duration) == (right.start, right.duration):
                    duplicates.update((left.line, right.line))
        for mark in marks:
            if mark.line in duplicates:
                mark.clean = False
                mark.end = max(mark.end, mark.start + mark.duration)
    return by_tag


def load_links():
    rows = defaultdict(list)
    for row in csv.DictReader(io.StringIO(pinned(BASE, "tools/coda-pairs.csv"))):
        if row["table"] == "S19A":
            rows[row["tag"], row["other_tag"]].append(
                (int(row["line"]), int(row["other_line"]), row["part"] != "0")
            )
    return rows


@dataclass
class Clock:
    offset: float
    rate: float
    pivot: float
    first: float
    last: float
    count: int

    def map(self, time):
        return time + self.offset + self.rate * (time - self.pivot)

    def invert(self, time):
        return (time - self.offset + self.rate * self.pivot) / (1 + self.rate)


def fit_clock(pairs):
    if len({m.start for r, m in pairs}) < 4:
        return None

    def fit(anchors):
        xs = [m.start for r, m in anchors]
        shifts = [r.start - m.start for r, m in anchors]
        pivot = statistics.mean(xs)
        rate = statistics.linear_regression(xs, shifts).slope
        if abs(rate) > 20e-6:
            return statistics.median(shifts), 0, pivot
        return statistics.mean(shifts), rate, pivot

    def residual(pair, fit_values):
        ref, mir = pair
        offset, rate, pivot = fit_values
        return abs(ref.start - mir.start - offset - rate * (mir.start - pivot))

    first_fit = fit(pairs)
    kept = [pair for pair in pairs if residual(pair, first_fit) <= .10]
    if len({m.start for r, m in kept}) < 4:
        return None
    final_fit = fit(kept)
    if any(residual(pair, final_fit) > .10 for pair in kept):
        return None
    times = [r.start for r, m in kept]
    return Clock(*final_fit, min(times), max(times), len(kept))


def pair_info(refs, mirrors, links):
    ref_by = {mark.line: mark for mark in refs}
    mir_by = {mark.line: mark for mark in mirrors}
    ref_counts = Counter(r for r, m, part in links)
    mir_counts = Counter(m for r, m, part in links)
    linked_mirror = {}
    calibration = []
    conflicts = set()
    for r, m, part in links:
        ref, mir = ref_by[r], mir_by[m]
        linked_mirror.setdefault(m, None)
        if ref.wearer and mir.wearer:
            conflicts.add(r)
        if part or ref_counts[r] != 1 or mir_counts[m] != 1 or not ref.clean or not mir.clean:
            continue
        linked_mirror[m] = ref
        if (
            ref.start < SKIP.get(ref.tag, math.inf) and mir.start < SKIP.get(mir.tag, math.inf)
            and ref.count == mir.count and ref.count >= 3
            and all(abs(a - b) <= .002 for a, b in zip(ref.gaps, mir.gaps))
        ):
            calibration.append((ref, mir))
    return fit_clock(calibration), linked_mirror, conflicts


@dataclass
class Pressure:
    tag: str
    hz: float
    depth: np.ndarray

    def coverage(self, start, end):
        if start < 0 or end >= min(SKIP.get(self.tag, math.inf), s06.END.get(self.tag, math.inf)):
            return "skip_or_end"
        if any(start <= b + 1 and end >= a - 1 for a, b in s06.FAULTS.get(self.tag, ())):
            return "sensor_fault"
        lo, hi = math.floor(start * self.hz), math.ceil(end * self.hz)
        if hi >= self.depth.size:
            return "record_edge"
        band = self.depth[lo:hi + 1]
        if np.any(~np.isfinite(band)):
            return "missing_depth"
        if np.any(band < 2):
            return "shallow"
        if np.any(band > 200):
            return "deep"
        return "covered"

    def before(self, time):
        return float(self.depth[math.ceil(time * self.hz) - 1])


def load_pressure(directory, manifest):
    result = {}
    for tag in {tag for pair in PAIRS.values() for tag in pair} - {"sw16_133b"}:
        name = tag + "prh10.mat"
        path = directory / name
        verify(path, manifest[name])
        data = s06.loadmat(path, repair=("faults", "end"), variable_names=("p", "fs"))
        result[tag] = Pressure(tag, float(np.ravel(data["fs"])[0]), np.ravel(data["p"]))
    return result


def history(refs, anchor, conflicts):
    t = anchor.start + 1
    prior = [mark for mark in refs if mark.start < t]
    recent = [mark for mark in prior if mark.start >= t - 30]
    last = recent[-4:]
    if len(last) != 4 or last[-1] is not anchor:
        return None
    roles = "".join("A" if mark.wearer else "B" if mark.companion else "?" for mark in last)
    if roles not in ("ABBA", "BABA"):
        return None
    reason = "history_ok"
    if (
        any(not mark.clean for mark in recent)
        or any(mark.context != anchor.context or not all(mark.context) for mark in last)
        or len({mark.whale for mark in last if mark.companion}) != 1
        or any(mark.wearer and mark.animal != anchor.animal for mark in last)
        or any(mark.line in conflicts for mark in last)
        or any(left.end >= right.start for left, right in zip(last, last[1:]))
        or any(mark.end >= t for mark in prior)
        or any(mark.end >= last[0].start for mark in prior[:-4])
    ):
        reason = "history_ambiguous"
    return t, recent, last, prior, roles, reason


def features(t, recent, last, prior, pressure, roles):
    ages, intervals = [], []
    for role in "AB":
        one, two = [m for m, assigned in zip(last, roles) if assigned == role]
        ages.append(t - two.start)
        intervals.append(two.start - one.start)
    phases = [min(age / interval, 4) for age, interval in zip(ages, intervals)]
    first = next(mark for mark in prior if mark.context == last[-1].context and mark.clean)
    values = [*ages, *intervals, last[-1].start - last[-2].start,
              last[-1].start - last[0].start, len(recent), t - first.start,
              pressure.before(t)]
    return [*[math.log1p(x) for x in values], *phases, *[x * x for x in phases]]


def wholly_inside(lo, hi, t):
    return lo >= t and hi < t + 10


def endpoints(clock, mark, envelope):
    return clock.map(mark.start) - envelope, clock.map(mark.start) + envelope


def outcome(refs, mirrors, clock, linked, t, history_start, envelope):
    starts = [m for m in refs if t <= m.start < t + 10]
    ref_hits = [m.line for m in starts if m.clean]
    ref_y = 0 if ref_hits else None if starts else 1
    mirror_hits, ambiguous, active, altered = [], [], [], []
    for mark in mirrors:
        lo, hi = endpoints(clock, mark, envelope)
        if linked.get(mark.line) is not None:
            continue
        if mark.line not in linked and hi >= history_start and lo < t:
            altered.append(mark.line)
        if lo < t and clock.map(mark.end) + envelope >= t:
            active.append(mark.line)
        if hi < t or lo >= t + 10:
            continue
        if (
            mark.line in linked or not mark.clean or not wholly_inside(lo, hi, t)
            or any(lo <= m.start <= hi for m in refs)
        ):
            ambiguous.append(mark.line)
        else:
            mirror_hits.append(mark.line)
    if active:
        label = None
    elif ref_hits or mirror_hits:
        label = 0
    elif ambiguous or ref_y is None:
        label = None
    else:
        label = 1
    return ref_y, label, ref_hits, mirror_hits, ambiguous, active, altered


def collect(marks, pressures, links, envelope):
    records = []
    for date, (ref, mir) in PAIRS.items():
        refs, mirrors = marks[ref], marks[mir]
        if any(not math.isfinite(mark.start) for mark in refs + mirrors):
            print(f"{date} unscorable: nonfinite start")
            continue
        clock, linked, conflicts = pair_info(
            refs, mirrors, links["sw" + ref[5:], "sw" + mir[5:]]
        )
        print(f"{date} clock_anchors={clock.count if clock else 0} envelope={envelope:.2f}")
        for anchor in (mark for mark in refs if mark.clean and mark.wearer):
            candidate = history(refs, anchor, conflicts)
            if candidate is None:
                continue
            t, recent, last, prior, roles, status = candidate
            start = last[0].start
            row = dict(date=date, anchor=anchor.line, t=t, history=roles,
                       history_lines=" ".join(str(m.line) for m in last), status=status)
            records.append(row)
            if status != "history_ok":
                continue
            if mir not in pressures:
                row["status"] = "missing_mirror_pressure"
                continue
            if clock is None:
                row["status"] = "no_clock"
                continue
            if start - envelope < clock.first or t + 10 + envelope > clock.last:
                row["status"] = "outside_calibration"
                continue
            ref_cover = pressures[ref].coverage(start, t + 10)
            mir_cover = pressures[mir].coverage(clock.invert(start - envelope),
                                                clock.invert(t + 10 + envelope))
            row.update(ref_cover=ref_cover, mirror_cover=mir_cover)
            if (ref_cover, mir_cover) != ("covered", "covered"):
                row["status"] = "pressure_coverage"
                continue
            if pressures[ref].before(t) < 0 or not math.isfinite(pressures[ref].before(t)):
                raise ValueError("Coverage passed with unusable forecast depth")
            ref_y, label, hits, rescues, unclear, active, altered = outcome(
                refs, mirrors, clock, linked, t, start, envelope
            )
            row.update(
                ref_y=ref_y, y=label, status="mirror_active" if active else
                "outcome_ambiguous" if label is None else "eligible",
                ref_hits=" ".join(map(str, hits)), mirror_hits=" ".join(map(str, rescues)),
                mirror_unclear=" ".join(map(str, unclear)), mirror_active=" ".join(map(str, active)),
                mirror_history=" ".join(map(str, altered)),
            )
            if label is not None:
                row["features"] = features(t, recent, last, prior, pressures[ref], roles)
    return records


def train_predict(train, test, challenger):
    def design(rows):
        return np.array([
            row["features"] + ([float(row["history"] == "BABA")] if challenger else [])
            for row in rows
        ])

    train_x = design(train)
    totals = Counter(row["date"] for row in train)
    weights = np.array([1 / totals[row["date"]] for row in train]) / len(totals)
    center = weights @ train_x
    spread = np.sqrt(weights @ (train_x - center) ** 2)
    keep = np.ptp(train_x, axis=0) > 0
    matrix = np.column_stack((np.ones(len(train)), (train_x[:, keep] - center[keep]) / spread[keep]))
    y = np.array([row["y"] for row in train])

    def objective(beta):
        linear = matrix @ beta
        value = weights @ (np.logaddexp(0, linear) - y * linear) + .05 * (beta[1:] @ beta[1:])
        gradient = matrix.T @ (weights * (expit(linear) - y))
        gradient[1:] += .1 * beta[1:]
        return value, gradient

    fit = minimize(objective, np.zeros(matrix.shape[1]), jac=True, method="BFGS",
                   options={"gtol": 1e-8})
    if np.max(np.abs(objective(fit.x)[1])) > 1e-7:
        raise ValueError("Logistic gradient exceeded 1e-7")
    test_x = design(test)
    standardized = (test_x[:, keep] - center[keep]) / spread[keep]
    return expit(fit.x[0] + standardized @ fit.x[1:]), (
        float(fit.x[-1]) if challenger and keep[-1] else None
    )


def gain(pa, pb, y):
    return (pa - y) ** 2 - (pb - y) ** 2


def model(records, joined=False, annotate=False):
    rows = [row for row in records if row["status"] == "eligible"]
    groups = defaultdict(list)
    for row in rows:
        date = row["date"]
        group = "090/091" if joined and date in ("2015-03-31", "2015-04-01") else date
        groups[group].append(row)
    scores = []
    coefficients = {}
    for group, test in sorted(groups.items()):
        train = [row for other, opportunities in groups.items() if other != group for row in opportunities]
        if len({row["y"] for row in train}) != 2 or len({row["history"] for row in train}) != 2:
            print(f"joined={joined} {group} fold_abstains={len(test)}")
            continue
        try:
            base, _ = train_predict(train, test, False)
            challenge, coefficient = train_predict(train, test, True)
        except ValueError as error:
            print(f"joined={joined} {group} fit_failed={error}")
            continue
        coefficients[group] = coefficient
        dates = defaultdict(list)
        for row, pa, pb in zip(test, base, challenge):
            dates[row["date"]].append((row, float(pa), float(pb)))
            if annotate:
                row.update(p_base=float(pa), p_order=float(pb), order_coefficient=coefficient)
        scores.extend(dates.values())
    return scores, coefficients


def summarize(records, name, joined=False, annotate=False):
    by_status = Counter((row["status"], row["history"]) for row in records)
    print(name, "attrs=" + " ".join(f"{s}/{h}:{n}" for (s, h), n in sorted(by_status.items())))
    eligible = [row for row in records if row["status"] == "eligible"]
    for date in PAIRS:
        rows = [row for row in records if row["date"] == date]
        covered = [row for row in rows if row["status"] == "eligible"]
        print(name, date, f"candidates={len(rows)} covered_decisions={len(covered)}",
              f"BABA={sum(r['history'] == 'BABA' for r in covered)}",
              f"ABBA={sum(r['history'] == 'ABBA' for r in covered)}",
              f"pause={sum(r['y'] == 1 for r in covered)}",
              f"mirror_rescues={sum(r['ref_y'] == 1 and r['y'] == 0 for r in covered)}")
    scores, coefficients = model(records, joined, annotate)
    flat = [case for group in scores for case in group]
    history_counts = Counter(row["history"] for row, _, _ in flat)
    outcomes = Counter(row["y"] for row, _, _ in flat)
    enough = (
        sum(len({row["history"] for row, _, _ in group}) == 2 for group in scores) >= 3
        and min(history_counts.get(pattern, 0) for pattern in ("ABBA", "BABA")) >= 10
        and min(outcomes.get(label, 0) for label in (0, 1)) >= 5
    )
    print(f"{name} eligible={len(eligible)} scored={len(flat)} score_dates={len(scores)}")
    if not flat:
        print(f"{name} verdict=COVERAGE_OR_COMPARISON_GAP")
        return
    means, bounds = [], []
    for group in scores:
        date = group[0][0]["date"]
        score_a = statistics.mean((pa - row["y"]) ** 2 for row, pa, pb in group)
        score_b = statistics.mean((pb - row["y"]) ** 2 for row, pa, pb in group)
        possible = [
            [gain(pa, pb, 0)] if row["y"] == 0 else [gain(pa, pb, 0), gain(pa, pb, 1)]
            for row, pa, pb in group
        ]
        bounds.append((statistics.mean(map(min, possible)), statistics.mean(map(max, possible))))
        means.append((date, len(group), score_a, score_b))
        print(f"{name} {date} base={score_a:.8f} order={score_b:.8f} gain={score_a-score_b:+.8f}")
    average_a = statistics.mean(item[2] for item in means)
    average_b = statistics.mean(item[3] for item in means)
    overall_gain = average_a - average_b
    print(f"{name} date_balanced_base={average_a:.8f} order={average_b:.8f} gain={overall_gain:+.8f}")
    print(f"{name} changed_by_.01={sum(abs(pa - pb) >= .01 for _, pa, pb in flat)}",
          "coefficients=" + str(coefficients))
    low, high = map(statistics.mean, zip(*bounds))
    print(f"{name} fixed_score_joint_omission_bound=[{low:+.8f},{high:+.8f}]")
    largest = min(means, key=lambda entry: (-entry[1], entry[0]))[0]
    deleted = {
        removed[0]: statistics.mean(a - b for date, n, a, b in means if date != removed[0])
        for removed in means
    } if len(means) > 1 else {}
    print(f"{name} delete_date={deleted} largest={largest}")
    for subset, key in (
        ("reference_outcome", "ref_y"),
        ("unchanged_history", "y"),
    ):
        per_date = []
        for group in scores:
            fixed = [gain(pa, pb, row[key]) for row, pa, pb in group if row[key] is not None
                     and (subset != "unchanged_history" or not row["mirror_history"])]
            if fixed:
                per_date.append(statistics.mean(fixed))
        print(f"{name} {subset}_fixed_gain={statistics.mean(per_date) if per_date else 'NA'}")
    passed = (
        overall_gain >= .005 and all(c is not None and c < 0 for c in coefficients.values())
        and deleted.get(largest, 0) > 0
    )
    verdict = ("EXPLORATORY_PASS" if passed else "FIXED_PREDICTION_FAILED") if enough else "COVERAGE_OR_COMPARISON_GAP"
    print(f"{name} verdict={verdict}")


def self_test():
    def mark(i, stamp, role):
        return Mark(i, "ref", stamp, stamp + .3, (.15, .15), 3, .3,
                    int(role == "A"), 1 if role == "A" else 2,
                    9 if role == "A" else 0, ("rec", "bout"), True)

    pressure = Pressure("ref", 10, np.ones(300) * 12)
    rows = []
    rng = np.random.default_rng(5383)
    for i in range(80):
        pattern = "BABA" if i % 2 else "ABBA"
        stamps = np.cumsum([0, *rng.uniform(.6, 5, 3)]) + 2
        marks = [mark(j, stamp, role) for j, (stamp, role) in enumerate(
            zip(stamps, pattern)
        )]
        t, recent, last, prior, roles, status = history(marks, marks[-1], set())
        at_cutoff = mark(12, t, "A")
        assert history(marks + [at_cutoff], marks[-1], set()) == (t, recent, last, prior, roles, status)
        assert outcome(marks + [at_cutoff], [], None, {}, t, 2, .20)[:2] == (0, 0)
        rows.append(dict(date="sample", history=pattern, y=int(pattern == "ABBA"),
                         features=features(t, recent, last, prior, pressure, roles)))
    pa, _ = train_predict(rows, rows, False)
    pb, coefficient = train_predict(rows, rows, True)
    assert coefficient < 0 and max(abs(pa - pb)) >= .01
    constant = [dict(row, history="BABA") for row in rows]
    pa, _ = train_predict(constant, constant, False)
    pb, _ = train_predict(constant, constant, True)
    assert np.array_equal(pa, pb)
    assert not wholly_inside(8.9, 9.1, 9) and wholly_inside(9.1, 9.5, 9)
    print("SELF_TEST_PASS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path, nargs="?")
    parser.add_argument("pressure", type=Path, nargs="?")
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.retag or not args.pressure:
        parser.error("Provide retag and pressure paths")
    manifest = dict((name, digest) for digest, name in (
        line.split() for line in pinned(BASE, "experiments/listing-share/inputs.sha256").splitlines()
    ))
    verify(args.retag, manifest["dswp-2014-2016-retagged-maor-2025.csv"])
    marks, pressure, links = load_marks(args.retag), load_pressure(args.pressure, manifest), load_links()
    records = collect(marks, pressure, links, .20)
    summarize(records, "primary", annotate=True)
    summarize(records, "joined_dates", joined=True)
    wider = collect(marks, pressure, links, .40)
    summarize(wider, "wider_clock")
    if args.cases:
        fields = list(dict.fromkeys(key for row in records for key in row))
        with args.cases.open("w", newline="", encoding="utf-8") as target:
            writer = csv.DictWriter(target, fields)
            writer.writeheader()
            writer.writerows(records)


if __name__ == "__main__":
    main()
