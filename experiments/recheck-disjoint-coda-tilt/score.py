"""T-3018: compare two timing forecasts with both late intervals hidden."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass, replace
from datetime import date, datetime
from hashlib import sha256
from itertools import product
from math import isfinite, log
from pathlib import Path
from random import Random

import numpy as np

SOURCES = {
    "S02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "S782M": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "S01": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
}
DATES = dict(zip(
    "sw106a sw114b sw119a sw061b sw078a sw085a sw090a sw091b sw097a sw100b sw115b sw133a sw134a".split(),
    "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31 2015-04-01 2015-04-07 2015-04-10 2016-04-24 2016-05-12 2016-05-13".split(),
))
FOCAL_DATES = {tag: DATES[tag] for tag in DATES if tag not in {"sw119a", "sw090a"}}
FOCAL_DATES.update({"sw119b": DATES["sw119a"], "sw090b": DATES["sw090a"]})
REPEATED_WEARERS = [
    ("sw078a", "sw090b"), ("sw119b", "sw091a", "sw097a"),
    ("sw100b", "sw114a"), ("sw100a", "sw134a"), ("sw114b", "sw133a"),
]
MISSING = {"", "na", "#n/a", "nan", "none", "null"}
SEED = 261217


@dataclass(frozen=True)
class Call:
    line: int
    day: str
    group: tuple
    form: str
    count: int
    gaps: tuple
    tag: str = ""
    wearer: str = ""
    rec: str = ""
    time: float | None = None
    overlap: bool = False

    @property
    def x(self):
        return log(self.gaps[1]) - log(self.gaps[0])

    @property
    def pace(self):
        return (log(self.gaps[0]) + log(self.gaps[1])) / 2

    @property
    def y(self):
        return log(self.gaps[4]) - log(self.gaps[3])

    @property
    def reason(self):
        if self.count < 6:
            return "fewer_than_six"
        if not all(positive(v) for v in self.gaps[2:5]):
            return "invalid_continuation"
        return "scoreable"

    @property
    def sign(self):
        return "+" if self.x > 0 else "-" if self.x < 0 else "="


def finite(raw):
    try:
        value = float(raw)
    except (TypeError, ValueError):
        return None
    return value if isfinite(value) else None


def positive(value):
    return value is not None and value > 0


def read_panel(name, path, copies=False):
    if sha256(path.read_bytes()).hexdigest() != SOURCES[name]:
        raise ValueError(f"Unexpected {name} input checksum")

    catalogue = name in {"S02", "S782M"}
    discarded, seen, records, calls = Counter(), set(), defaultdict(list), []
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for line, original in enumerate(csv.DictReader(handle), 2):
            row = {key: (value or "").strip() for key, value in original.items()}
            rec, role = row.get("REC", ""), row.get("Whale", "")
            tag = rec[:6].lower()
            start, duration = finite(row.get("TsTo")), finite(row.get("Duration"))
            if rec and start is not None and positive(duration):
                records[rec].append((line, start, start + duration))
            if name == "S782M" and row["codacontam"].casefold() != "clean":
                discarded["contamination_screen"] += 1
                continue
            if name == "S19A" and row["Focal"] not in {"1", "1.0"}:
                discarded["not_focal"] += 1
                continue
            try:
                if name == "S02":
                    parsed = date.fromisoformat(row["date"])
                    if row["date"] != parsed.isoformat() or parsed.year != int(row["year"]):
                        raise ValueError
                    day = parsed.isoformat()
                elif name == "S782M":
                    day = datetime.strptime(row["date"], "%m/%d/%Y").date().isoformat()
                else:
                    day = (DATES if name == "S01" else FOCAL_DATES)[tag]
            except (ValueError, KeyError):
                discarded["outside_dated_panel"] += 1
                continue
            try:
                count = int(row["nclicks" if catalogue else "nClicks"])
            except ValueError:
                discarded["bad_mark_count"] += 1
                continue
            if count < 3:
                discarded["fewer_than_three"] += 1
                continue
            stored = tuple(row.get(f"ICI{i}", "") for i in range(1, count))
            gaps = tuple(finite(value) for value in stored)
            if not all(positive(gap) for gap in gaps[:2]):
                discarded["invalid_prefix"] += 1
                continue
            if catalogue:
                key = (day, count, gaps) if all(positive(g) for g in gaps) else None
                group = (row["grpvar"],) if row["grpvar"].casefold() not in MISSING else ()
            else:
                key = (rec, role, row["TsTo"], count, stored)
                group = (rec, role) if role.casefold() not in MISSING else ()
            if not copies and key is not None and key in seen:
                discarded["duplicate"] += 1
                continue
            if key is not None:
                seen.add(key)
            form = row.get({"S02": "coda_type", "S782M": "codatype", "S19A": "guy_coda_type"}.get(name), "")
            if form.casefold() in MISSING:
                form = ""
            calls.append(Call(line, day, group, form, count, gaps, tag, row.get("IDN", ""), rec, start))
    if not catalogue:
        marked = []
        for call in calls:
            if call.reason == "scoreable" and call.time is not None:
                end = call.time + sum(call.gaps[:5])
                overlap = any(
                    idx != call.line and max(begin, call.time) < min(last, end)
                    for idx, begin, last in records[call.rec]
                )
                call = replace(call, overlap=overlap)
            marked.append(call)
        calls = marked
    return calls, discarded


def features(call):
    p, a = call.pace, abs(call.x)
    return (p, a, p*p, a*a, p*a, call.x)


def fit_moments(count, sums, gram, cross, weight, matrix, signed):
    if count < 30 or weight < 3 - 1e-9:
        return None
    means = sums / count
    variance = np.maximum(0, gram / count - means**2)
    keep = np.flatnonzero((variance > 1e-14) & (np.arange(7) > 0))
    base = keep[keep != 6]
    select = np.r_[0, keep if signed else base]
    transform = np.zeros((7, len(select)))
    transform[0, 0] = 1
    scale = variance[select[1:]]**0.5
    transform[0, 1:] = -means[select[1:]] / scale
    transform[select[1:], np.arange(1, len(select))] = 1 / scale
    penalty = np.eye(len(select))
    penalty[0, 0] = 0
    coef = np.linalg.solve(transform.T @ matrix @ transform + penalty, transform.T @ cross)
    direction = float(coef[-1]) if signed and select[-1] == 6 else 0.0
    return transform @ coef, direction


class Folds:
    def __init__(self, calls):
        groups = defaultdict(list)
        for call in calls:
            groups[call.day].append(call)
        self.days = sorted(groups)
        self.data = {}
        for day, rows in groups.items():
            m = np.array([(1.0, *features(call)) for call in rows])
            y = np.array([call.y for call in rows])
            n = len(rows)
            self.data[day] = (rows, m, y, np.array([n]), m.sum(0), (m*m).sum(0),
                              m.T @ y / n, np.array([1.0]), m.T @ m / n)

    def run(self, remove=(), details=False):
        dates = [day for day in self.days if day not in remove]
        stats = [self.data[day][3:] for day in dates]
        totals = [sum(t) for t in zip(*stats)]
        result, cases = {}, {}
        for day in dates:
            rows, m, y, *local = self.data[day]
            count, sums, squares, cross, weight, matrix = (
                whole - part for whole, part in zip(totals, local)
            )
            args = (int(count[0]), sums, squares, cross, float(weight[0]), matrix)
            base = fit_moments(*args, signed=False)
            if base is None:
                continue
            aug, direction = fit_moments(*args, signed=True)
            pred0 = m @ base[0]
            unrestricted = m @ aug
            pred1 = unrestricted if direction >= 0 else pred0
            err0, err1 = abs(y - pred0), abs(y - pred1)
            result[day] = (float(err0.mean()), float(err1.mean()), direction)
            if details:
                cases.update({
                    call.line: (float(p0), float(p1), float(e0), float(e1), float(raw), float(raw_abs))
                    for call, p0, p1, e0, e1, raw, raw_abs in
                    zip(rows, pred0, pred1, err0, err1, unrestricted, abs(y - unrestricted))
                })
        return result, cases


def match(calls, typed=False, clean=False):
    cells = defaultdict(lambda: [[], []])
    for call in calls:
        if not call.group or call.x == 0 or (typed and not call.form) or (clean and call.overlap):
            continue
        key = (call.day, call.group, call.form, call.count) if typed else (call.day, call.group)
        cells[key][call.x < 0].append((call, call.pace, abs(call.x)))
    pairs = defaultdict(list)
    for key, (positives, negatives) in cells.items():
        edges = []
        for (left, p1, a1), (right, p2, a2) in product(positives, negatives):
            dp, da = abs(p1-p2), abs(a1-a2)
            if dp <= .10 and da <= .10:
                edges.append((dp + da, left.line, right.line, left, right, dp, da))
        used = set()
        for _, lnum, rnum, left, right, dp, da in sorted(edges):
            if lnum in used or rnum in used:
                continue
            used.update((lnum, rnum))
            win = (1 + (left.y > right.y) - (left.y < right.y)) / 2
            pairs[key[0]].append((left, right, win, dp, da))
    return pairs


def summarize(values):
    if not len(values):
        return (float("nan"),) * 3
    array = np.array(values)
    indices = np.random.default_rng(SEED).integers(len(array), size=(9999, len(array)))
    low, high = np.quantile(array[indices].mean(1), [.025, .975])
    return float(array.mean()), float(low), float(high)


def match_summary(pairs):
    day_scores = [np.mean([case[2] for case in pairs[day]]) for day in sorted(pairs)]
    size = sum(map(len, pairs.values()))
    avg, low, high = summarize(day_scores)
    if not day_scores:
        return size, avg, low, high, float("nan"), float("nan")
    centered = [a - .5 for a in day_scores]
    observed = sum(centered)
    if len(centered) <= 14:
        flips = product((-1, 1), repeat=len(centered))
        count = sum(sum(s*v for s, v in zip(row, centered)) >= observed - 1e-12 for row in flips)
        p = count / 2**len(centered)
    else:
        rng = Random(SEED)
        count = sum(sum(rng.choice((-1, 1))*v for v in centered) >= observed - 1e-12 for _ in range(9999))
        p = (count + 1) / 10000
    omit = min((sum(day_scores) - value)/(len(day_scores)-1) for value in day_scores) if len(day_scores) > 1 else float("nan")
    return size, avg, low, high, p, omit


def average_loss(result):
    return np.mean(list(result.values()), axis=0)[:2] if result else np.full(2, np.nan)


def self_test():
    gaps = (0.1, 0.12, 0.15, 0.17, 0.19)
    call = Call(1, "d", ("g",), "", 6, gaps)
    marks = np.r_[0, np.cumsum(gaps)]
    for i in range(6):
        changed = marks.copy()
        changed[i] += .002
        updated = replace(call, gaps=tuple(np.diff(changed)))
        assert abs(call.x-updated.x) < 1e-12 or abs(call.y-updated.y) < 1e-12
        if i >= 3:
            np.testing.assert_allclose(features(call), features(updated), atol=1e-12)
    planted = []
    for day in range(6):
        for i in range(16):
            sign = (-1)**i
            interval = .08 + (i//2)*.01
            g = (interval, interval*1.2, .12, .16, .20)
            if sign < 0:
                g = (g[1], g[0], g[2], g[4], g[3])
            planted.append(Call(16*day+i, str(day), ("g",), "", 6, g))
    result, _ = Folds(planted).run()
    assert all(base > aug for base, aug, _ in result.values())
    assert match_summary(match(planted))[:2] == (48, 1.0)


def write_cases(folder, name, calls, cases, pairs):
    path = folder / f"{name}-cases.csv"
    columns = ["line", "date", "prefix_sign", "disposition", "y", "base", "signed", "base_abs", "signed_abs",
               "posthoc_unrestricted", "posthoc_unrestricted_abs", "partner", "match_win"]
    match_ids = {}
    for group in pairs.values():
        for left, right, win, _, _ in group:
            match_ids[left.line] = (right.line, win)
            match_ids[right.line] = (left.line, win)
    with path.open("w", encoding="utf-8", newline="") as handle:
        out = csv.writer(handle)
        out.writerow(columns)
        for call in calls:
            available = call.line in cases
            disposition = call.reason if call.reason != "scoreable" else ("scored" if available else "training_unsupported")
            out.writerow([call.line, call.day, call.sign, disposition,
                          call.y if call.reason == "scoreable" else "",
                          *cases.get(call.line, [""]*6), *match_ids.get(call.line, [""]*2)])


def assessment(name, calls, exclusions, out):
    eligible = [call for call in calls if call.reason == "scoreable"]
    panel = Folds(eligible)
    result, cases = panel.run(details=True)
    pairs = match(eligible)
    b, s = average_loss(result)
    gain, lo, hi = summarize([a - z for a, z, _ in result.values()])
    fewer = [average_loss(panel.run(remove=(day,))[0]) for day in panel.days]
    omit = min((a-z for a, z in fewer if isfinite(a) and isfinite(z)), default=float("nan"))
    size, accuracy, ml, mh, p, mo = match_summary(pairs)
    supported = len(cases) >= 30 and len(result) >= 5 and size >= 20 and len(pairs) >= 5
    if supported and (gain <= 0 or accuracy <= .5):
        verdict = "fails"
    elif supported and lo > 0 and omit > 0 and p <= .05 and mo > .5:
        verdict = "positive"
    else:
        verdict = "open"
    print(f"{name}: {len(cases)}/{len(calls)} scored; {len(result)} dates; "
          f"MAE {b:.8f} vs {s:.8f}; gain {gain:+.8f} [{lo:+.8f}, {hi:+.8f}]; omit minimum {omit:+.8f}; {verdict}")
    print(f"  matches {size}/{len(eligible)//2} possible by count on {len(pairs)} dates; "
          f"accuracy {accuracy:.8f} vs .5 [{ml:.8f}, {mh:.8f}]; p {p:.6f}; omit {mo:.8f}")
    print("  excluded rows", dict(sorted(exclusions.items())), "held-date wrong-way slopes", sum(v[2] < 0 for v in result.values()))
    if result:
        slopes = [v[2] for v in result.values()]
        print("  unconstrained signed coefficient range", round(min(slopes), 8), round(max(slopes), 8))
    if size:
        print("  match imbalance, mean |pace diff| and |tilt magnitude diff|",
              *(round(np.mean([row[i] for group in pairs.values() for row in group]), 8) for i in (3, 4)))
    for sign in ("+", "-", "="):
        print("  prefix", sign, dict(Counter(c.reason for c in calls if c.sign == sign)))
    for count_group, subset in (("six", [c for c in eligible if c.count == 6]), ("seven+", [c for c in eligible if c.count > 6])):
        losses = defaultdict(list)
        for c in subset:
            if c.line in cases:
                losses[c.day].append(cases[c.line][2] - cases[c.line][3])
        print("  length", count_group, len(subset), len(losses), summarize([np.mean(v) for v in losses.values()]))
    print("  score delay min/median/max s",
          [round(float(v), 6) for v in np.quantile([sum(c.gaps[2:5]) for c in eligible], [0, .5, 1])] if eligible else [])
    if any(c.form for c in eligible):
        typed = match(eligible, typed=True)
        print("  type+count", len(typed), match_summary(typed))
    if name in {"S01", "S19A"}:
        clean = match(eligible, clean=True)
        print("  overlap screen", len(clean), match_summary(clean))
    if name == "S19A":
        for number, tags in enumerate(REPEATED_WEARERS, 1):
            days = {FOCAL_DATES[tag] for tag in tags if tag in FOCAL_DATES}
            reduced, _ = panel.run(remove=days)
            rb, rs = average_loss(reduced)
            print("  repeated-wearer omission", number, len(days), len(reduced), round(rb-rs, 8))
    if out:
        write_cases(out, name, calls, cases, pairs)
        with (out / f"{name}-dates.csv").open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["date", "sign", "scored", "fewer_than_six", "invalid_continuation",
                             "base_MAE", "signed_MAE", "signed_coef", "pairs", "accuracy"])
            coverage = Counter((c.day, c.sign, c.reason) for c in calls)
            for day in sorted({c.day for c in calls}):
                for sign in ("+", "-", "="):
                    writer.writerow([day, sign, *(coverage[day, sign, case] for case in
                                    ("scoreable", "fewer_than_six", "invalid_continuation")),
                                    *result.get(day, [""]*3), len(pairs[day]),
                                    np.mean([v[2] for v in pairs[day]]) if pairs[day] else ""])
    if name == "S02" and cases:
        per_date = defaultdict(list)
        for call in eligible:
            if call.line in cases:
                per_date[call.day].append(cases[call.line][5])
        unrestricted_mae = {day: np.mean(errors) for day, errors in per_date.items()}
        raw_gain, raw_lo, raw_hi = summarize([result[day][0] - unrestricted_mae[day] for day in result])
        print(f"  post-result unrestricted slope: MAE {np.mean(list(unrestricted_mae.values())):.8f} "
              f"vs baseline {b:.8f}; gain {raw_gain:+.8f} [{raw_lo:+.8f}, {raw_hi:+.8f}]")
    print("  signed increases absolute error", sum(v[3] > v[2] + 1e-12 for v in cases.values()))
    return verdict


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path, nargs=4, metavar="CSV")
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    self_test()
    if args.cases:
        args.cases.mkdir(exist_ok=True, parents=True)
    labels = {}
    for name, path in zip(SOURCES, args.inputs):
        calls, exclusions = read_panel(name, path)
        labels[name] = assessment(name, calls, exclusions, args.cases)
        repeats, _ = read_panel(name, path, copies=True)
        again = [c for c in repeats if c.reason == "scoreable"]
        reread, _ = Folds(again).run()
        print("  without copy screen", len(repeats), len(again), average_loss(reread).tolist(), match_summary(match(again))[:2])
    recur = sum(labels[k] == "positive" for k in ("S02", "S782M", "S01")) >= 2
    print("Cross-archive recurrence:", "meets exploratory gate" if recur else "does not meet exploratory gate")


if __name__ == "__main__":
    main()
