"""Usage: python3 -I experiments/identified_floor.py DATA_DIR
       [--counts | --power | --confirm | --sensitivity | --cases | --audit]

Inputs: the frozen S19A CSV and, for confirmation or counts when present,
S04 XLS worksheets under DATA_DIR. SHA-256 digests are checked before parsing.
Requires NumPy and, only for S04, xlrd. Nothing is downloaded or written.
"""

import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
import hashlib
from itertools import accumulate
import math
from pathlib import Path
import time

import numpy as np


S19A = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
S19A_SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEVELOPMENT = {
    "sw106a": "2014-04-16", "sw114b": "2014-04-24", "sw119a": "2014-04-29",
    "sw061b": "2015-03-02", "sw078a": "2015-03-19", "sw085a": "2015-03-26",
    "sw090a": "2015-03-31",
}
CONFIRMATION = {
    "sw091b": "2015-04-01", "sw097a": "2015-04-07", "sw100b": "2015-04-10",
    "sw103a": "2016-04-12", "sw115b": "2016-04-24", "sw133a": "2016-05-12",
    "sw134a": "2016-05-13",
}
ALTERNATES = {"sw106a": "sw106b", "sw119a": "sw119b", "sw090a": "sw090b", "sw078a": "sw078c"}
S04_DATES = {"sw140b": "2018-05-20", "sw143a": "2018-05-23"}
# sw140b 19, 21, 26 (overlapping views) and 27 (W03) are not in the whitelist.
S04_RECS = {"sw140b": (7, 8, 11, 12, 13, 14, 25, 28, 30, 31, 33, 36, 38),
            "sw143a": range(1, 10)}
SEED = 20261220
ALPHA = 0.025
DIRECTIONS = ("D1", "D2")


@dataclass(frozen=True)
class Coda:
    start: float
    row: int
    role: int
    clicks: int
    duration: float
    valid: bool

    @property
    def end(self):
        return self.start + self.duration


def coda(start, row, role, clicks, gaps):
    valid = clicks >= 3 and len(gaps) == clicks - 1 and all(0 < g <= 1 for g in gaps)
    return Coda(start, row, role, clicks, sum(gaps), valid)


def verify(path, expected):
    with path.open("rb") as handle:
        got = hashlib.file_digest(handle, "sha256").hexdigest()
    if got != expected:
        raise SystemExit(f"SHA-256 mismatch for {path.name}: expected {expected}, got {got}")


def read_s19a(directory, tags, *, report_notes=False):
    path = directory / S19A
    verify(path, S19A_SHA256)
    records = {tag: defaultdict(list) for tag in tags}
    with path.open(newline="", encoding="utf-8-sig") as handle:
        for number, row in enumerate(csv.DictReader(handle), 2):
            tag = row["Tag"]
            if tag not in records:
                continue
            role, clicks = int(row["Whale"]), int(row["nClicks"])
            if row["Focal"] and (float(row["Focal"]) == 1) != (role == 1):
                raise SystemExit(f"S19A wearer-role mismatch on row {number}")
            # Keep the annotated span for the truncated 54-click row, but it cannot be a cue.
            gaps = [float(row[f"ICI{i}"]) for i in range(1, min(clicks, 41)) if row[f"ICI{i}"]]
            if report_notes and len(gaps) != clicks - 1:
                print(f"S19A note: {tag} {row['REC']} row {number} has {len(gaps)} of {clicks - 1} ICIs; "
                      "invalid cue, start retained, end from annotated gaps")
            records[tag][row["REC"]].append(coda(float(row["TsTo"]), number, role, clicks, gaps))
    return records


def read_s04(directory, skip=()):
    import xlrd

    manifest = Path(__file__).with_name("inputs.sha256").read_text().splitlines()
    hashes = {name: digest for digest, name in (line.split() for line in manifest if "  S04/" in line)}
    records = {tag: {} for tag in S04_RECS}
    for tag, numbers in S04_RECS.items():
        for number in (n for n in numbers if (tag, n) not in skip):
            name = f"S04/{tag}_Coda_{number}.xls"
            path = directory / name
            verify(path, hashes[name])
            sheet = xlrd.open_workbook(path).sheet_by_index(0)
            bad = [i for i in range(1, sheet.nrows)
                   if sheet.cell_type(i, 1) != xlrd.XL_CELL_NUMBER or sheet.cell_value(i, 1) not in (0, 1)]
            if bad:
                print(f"S04 skip {path.name}: non-binary Focal (worksheet rows {', '.join(str(i + 1) for i in bad)})")
                continue
            codas = []
            for i in range(1, sheet.nrows):
                clicks = [cell.value for cell in sheet.row_slice(i, 4) if cell.ctype == xlrd.XL_CELL_NUMBER]
                if not clicks:
                    raise SystemExit(f"No click times in {path.name} worksheet row {i + 1}")
                gaps = [b - a for a, b in zip(clicks, clicks[1:])]
                codas.append(coda(clicks[0], i + 1, int(sheet.cell_value(i, 1)), len(clicks), gaps))
            records[tag][path.stem] = codas
    return records


def click_class(clicks):
    return bisect_left((3, 4, 5, 9), clicks)


@dataclass(frozen=True)
class Cue:
    tag: str
    date: str
    rec: str
    row: int
    group: int
    baseline: tuple
    value: int
    end: float
    next_start: float | None


def collect(records, tags, direction, *, counts_only=False, full_history=False,
            pooled=False, outcome_blind=False, censor_fix=False, skip_rows=frozenset()):
    rows = []
    for tag, date in tags.items():
        recs = records[tag]
        counts = Counter()
        for rec, entries in sorted(recs.items()):
            if not entries:
                continue
            codas = sorted(entries, key=lambda event: (event.start, event.row))
            listeners, ends = [], []
            callers = defaultdict(list)
            starts = []
            for event in codas:
                starts.append(event.start)
                if (event.role == 1) == (direction == "D1"):
                    listeners.append(event.start)
                    ends.append(event.end)
                else:
                    callers[0 if pooled else event.role].append(event.start)
            latest_end = list(accumulate(ends, max))
            for event in codas:
                if (event.role == 1) == (direction == "D1"):
                    continue
                if not event.valid:
                    counts["invalid"] += 1
                    continue
                start, end = event.start, event.end
                before = bisect_left(listeners, start)
                if ((before < len(listeners) and listeners[before] <= end)
                        or (before > 0 and latest_end[before - 1] > end)):
                    counts["busy"] += 1
                    continue
                if end + 10 > starts[-1]:
                    counts["no_coverage"] += 1
                    continue
                if (tag, event.row) in skip_rows:
                    counts["disputed"] += 1
                    continue
                cutoff = start - 30
                if full_history and cutoff < starts[0]:
                    continue
                counts["eligible"] += 1
                if counts_only:
                    continue
                caller = callers[0 if pooled else event.role]
                value = bisect_left(caller, start) - bisect_left(caller, cutoff)
                listener_count = before - bisect_left(listeners, cutoff)
                elapsed = min(60, start - starts[0])
                if censor_fix:
                    # Audit after scoring: no earlier listener coda means "unknown since", not 60 s.
                    since = min(60, start - listeners[before - 1]) if before else elapsed
                    baseline = [math.log1p(since), listener_count, int(before > 0), math.log1p(elapsed)]
                else:
                    since = min(60, start - listeners[before - 1]) if before else 60
                    baseline = [math.log1p(since), listener_count]
                if direction == "D1" and not pooled:
                    baseline.append(bisect_left(starts, start) - bisect_left(starts, cutoff) - value - listener_count)
                group = click_class(event.clicks)
                baseline.extend([math.log(event.duration), *(int(group == j) for j in range(5))])
                next_start = None if outcome_blind else (listeners[before] if before < len(listeners) else math.inf)
                rows.append(Cue(tag, date, rec, event.row, group, tuple(baseline), value, end, next_start))
        if counts_only:
            busy = "wearer_busy" if direction == "D1" else "non_wearer_busy"
            print(f"{direction} {tag} {date}: RECs={len(recs)} codas={sum(map(len, recs.values()))} "
                  f"invalid={counts['invalid']} {busy}={counts['busy']} "
                  f"no_coverage={counts['no_coverage']} eligible={counts['eligible']}")
    return rows


def arrays(rows):
    return np.array([row.baseline for row in rows]), np.array([row.value for row in rows], dtype=float)


def outcomes(rows):
    return np.array([row.next_start > row.end + 10 for row in rows], dtype=float)


def standardize(train, test):
    center, sd = train.mean(axis=-2, keepdims=True), train.std(axis=-2, keepdims=True)
    sd = np.where(sd == 0, 1, sd)
    return (train - center) / sd, (test - center) / sd


def baselines(train, test):
    train, test = standardize(train, test)
    return np.column_stack((np.ones(len(train)), train)), np.column_stack((np.ones(len(test)), test))


def sigmoid(z):
    return np.exp(-np.logaddexp(0, -z))


def fit(design, y):
    """Independent Newton fits along any leading batch axis."""
    coef = np.zeros((*design.shape[:-2], design.shape[-1], 1))
    transpose = design.swapaxes(-1, -2)
    penalty = np.eye(design.shape[-1])
    penalty[0, 0] = 0
    active = np.ones(coef.shape[:-2], dtype=bool)
    for _ in range(100):
        p = sigmoid(design @ coef)
        w = p * (1 - p)
        hessian = transpose @ (w * design) + penalty
        gradient = transpose @ (y[:, None] - p) - penalty @ coef
        step = np.linalg.solve(hessian, gradient)
        coef += np.where(active[..., None, None], step, 0)
        active &= np.max(np.abs(step), axis=(-2, -1)) >= 1e-10
        if not active.any():
            break
    return coef


def augmented(design, cue):
    result = np.empty((*cue.shape, design.shape[-1] + 1))
    result[..., :-1] = design
    result[..., -1] = cue
    return result


def augmented_pair(train, test, train_cue, test_cue):
    a, b = standardize(train_cue[..., None], test_cue[..., None])
    return augmented(train, a[..., 0]), augmented(test, b[..., 0])


def brier(prob, y):
    return np.mean((prob - y) ** 2, axis=-1)


def dates_and_masks(rows, dates):
    row_dates = np.array([row.date for row in rows])
    return [(date, row_dates == date) for date in sorted(dates)]


def shuffle_groups(rows):
    groups = defaultdict(list)
    for i, row in enumerate(rows):
        groups[row.date, row.group].append(i)
    return [np.array(groups[key]) for key in sorted(groups)]


def permutations(cue, groups, rng, count):
    for start in range(0, count, 32):
        shuffled = np.empty((min(32, count - start), len(cue)))
        for values in shuffled:
            for group in groups:
                values[group] = rng.permutation(cue[group])
        yield shuffled


class Lodo:
    def __init__(self, rows, dates):
        self.x, self.cue = arrays(rows)
        self.groups = shuffle_groups(rows)
        self.folds = []
        for date, mask in dates_and_masks(rows, dates):
            if not mask.any():
                raise SystemExit(f"No eligible development cues for {date}")
            train, test = np.flatnonzero(~mask), np.flatnonzero(mask)
            xtrain, xtest = baselines(self.x[train], self.x[test])
            self.folds.append((date, train, test, xtrain, xtest))
        self.pooled, _ = baselines(self.x, self.x)

    def baseline_scores(self, y):
        return np.array([brier(sigmoid(xtest @ fit(xtrain, y[train]))[:, 0], y[test])
                         for _, train, test, xtrain, xtest in self.folds])

    def cue_scores(self, cue, y):
        scores = []
        for _, train, test, xtrain, xtest in self.folds:
            a, b = augmented_pair(xtrain, xtest, cue[..., train], cue[..., test])
            scores.append(brier(sigmoid(b @ fit(a, y[train]))[..., 0], y[test]))
        return np.stack(scores, axis=-1)

    def coefficient(self, y):
        design, _ = augmented_pair(self.pooled, self.pooled, self.cue, self.cue)
        return fit(design, y)[-1, 0]

    def shuffle_p(self, y, baseline, observed, count, rng):
        exceeded = 0
        for shuffled in permutations(self.cue, self.groups, rng, count):
            gains = (baseline - self.cue_scores(shuffled, y)).mean(axis=-1)
            exceeded += np.count_nonzero(gains >= observed)
        return (1 + exceeded) / (1 + count)


def development_verdict(gain, positive, coefficient, p):
    if gain <= 0 or coefficient <= 0:
        return "fail"
    if positive >= 5 and p <= ALPHA:
        return "candidate"
    return "inconclusive"


def print_date(date, y, baseline, cue):
    print(f"  {date}: n={len(y)} y=1:{int(y.sum())} baseline={baseline:.6f} "
          f"cue={cue:.6f} gain={baseline - cue:.6f}")


def development(rows, dates, direction, *, report):
    study = Lodo(rows, dates)
    y = outcomes(rows)
    baseline = study.baseline_scores(y)
    cue = study.cue_scores(study.cue, y)
    gains = baseline - cue
    gain, positive = gains.mean(), np.count_nonzero(gains > 0)
    coefficient = study.coefficient(y)
    p = study.shuffle_p(y, baseline, gain, 1000, np.random.default_rng(SEED))
    verdict = development_verdict(gain, positive, coefficient, p)
    if report:
        print(f"{direction} development")
        for (date, _, test, _, _), a, b in zip(study.folds, baseline, cue):
            print_date(date, y[test], a, b)
        drops = [(gains.sum() - g) / (len(gains) - 1) for g in gains]
        boot = np.random.default_rng(SEED).choice(gains, (2000, len(gains))).mean(axis=1)
        low, high = np.percentile(boot, (2.5, 97.5))
        print(f"  equal-date gain={gain:.6f} positive={positive}/{len(gains)} "
              f"drop-one=[{min(drops):.6f}, {max(drops):.6f}] bootstrap95=[{low:.6f}, {high:.6f}] "
              f"shuffle p={p:.6f} coefficient={coefficient:.6f} verdict={verdict}")
    return verdict


def power(rows, dates, direction):
    started = time.perf_counter()
    study = Lodo(rows, dates)
    rng = np.random.default_rng(SEED)
    standardized, _ = standardize(study.cue[:, None], study.cue[:, None])
    for odds in (1.0, 1.5, 2.0):
        offset = math.log(odds) * standardized[:, 0]
        low, high = -offset.max(), -offset.min()
        for _ in range(60):
            intercept = (low + high) / 2
            if sigmoid(intercept + offset).mean() > 0.5:
                high = intercept
            else:
                low = intercept
        probability = sigmoid((low + high) / 2 + offset)
        candidates = 0
        for _ in range(100):
            y = (rng.random(len(probability)) < probability).astype(float)
            baseline = study.baseline_scores(y)
            gains = baseline - study.cue_scores(study.cue, y)
            gain, positive = gains.mean(), np.count_nonzero(gains > 0)
            coefficient = study.coefficient(y)
            p = study.shuffle_p(y, baseline, gain, 200, rng)
            candidates += development_verdict(gain, positive, coefficient, p) == "candidate"
        print(f"{direction} power OR={odds:.1f}: candidates={candidates}/100 share={candidates / 100:.2f}", flush=True)
    print(f"{direction} power elapsed={time.perf_counter() - started:.2f}s")


def confirm(dev, validation, dates, direction, *, audit=False):
    if not audit:
        print(f"{direction} confirmation")
    scorable = []
    for date, mask in dates_and_masks(validation, dates):
        n = np.count_nonzero(mask)
        if n >= 10:
            scorable.append(date)
        elif not audit:
            print(f"  {date}: n={n} unscorable (<10)")
    if not scorable:
        if audit:
            return "confirmation: no scorable dates"
        print("  positive=0/0 verdict=fail (no scorable dates)")
        return False
    validation = [row for row in validation if row.date in scorable]
    dev_x, dev_cue = arrays(dev)
    val_x, val_cue = arrays(validation)
    train, test = baselines(dev_x, val_x)
    ytrain, ytest = outcomes(dev), outcomes(validation)
    center, sd = dev_cue.mean(), dev_cue.std()
    sd = sd if sd else 1
    coef = fit(augmented(train, (dev_cue - center) / sd), ytrain)
    base_prob = sigmoid(test @ fit(train, ytrain))[:, 0]
    fixed_logit = (test @ coef[:-1])[:, 0]

    def cue_probability(cue):
        return sigmoid(fixed_logit + coef[-1, 0] * ((cue - center) / sd))

    cue_prob = cue_probability(val_cue)
    masks = dates_and_masks(validation, scorable)
    baseline, gains = [], []
    for date, mask in masks:
        y = ytest[mask]
        base, enhanced = brier(base_prob[mask], y), brier(cue_prob[mask], y)
        if not audit:
            print_date(date, y, base, enhanced)
        baseline.append(base)
        gains.append(base - enhanced)
    gain, positive = np.mean(gains), np.count_nonzero(np.array(gains) > 0)
    exceeded = 0
    for shuffled in permutations(val_cue, shuffle_groups(validation), np.random.default_rng(SEED), 1000):
        prob = cue_probability(shuffled)
        shuffled_briers = [brier(prob[:, mask], ytest[mask]) for _, mask in masks]
        shuffled_gains = (np.array(baseline)[:, None] - shuffled_briers).mean(axis=0)
        exceeded += np.count_nonzero(shuffled_gains >= gain)
    p = (1 + exceeded) / 1001
    passed = gain > 0 and 2 * positive > len(scorable) and p <= ALPHA
    if audit:
        # Outcomes drawn from the frozen baseline: a null in which the cue carries nothing.
        draws = np.random.default_rng(SEED).random((1000, len(ytest))) < base_prob
        null = np.mean([brier(base_prob[mask], draws[:, mask]) - brier(cue_prob[mask], draws[:, mask])
                        for _, mask in masks], axis=0)
        bernoulli = (1 + np.count_nonzero(null >= gain)) / 1001
        return (f"confirmation gain={gain:.6f} positive={positive}/{len(scorable)} "
                f"shuffle p={p:.6f} baseline-Bernoulli p={bernoulli:.6f} cues={len(ytest)}")
    print(f"  equal-date gain={gain:.6f} positive={positive}/{len(scorable)} "
          f"shuffle p={p:.6f} verdict={'pass' if passed else 'fail'}")
    return passed


def interpretation(verdicts, confirmed):
    """Every frozen line that applies; the plan sets no precedence when several do."""
    d1, d2 = verdicts
    lines = []
    if d1 == "candidate" and confirmed[0]:
        lines.append("Floor holding survives for an identified listener. Open a current theory.")
    if d1 == "fail" and (d2 == "candidate" or confirmed[1]):
        lines.append("Coverage or masking explains T-255 at least as well. "
                     "Floor holding is not shown for an identified listener.")
    if d1 == d2 == "fail":
        lines.append("Retire floor holding on this table.")
    if not lines:
        lines.append("Inconclusive.")
    states = "; ".join(f"{direction} development={verdict}, confirmation={'pass' if passed else 'fail'}"
                       for direction, verdict, passed in zip(DIRECTIONS, verdicts, confirmed))
    return " | ".join(lines) + f" [{states}]"


def sensitivity(records, tags, direction, label, **options):
    rows = collect(records, tags, direction, **options)
    present = {row.date for row in rows}
    missing = sorted(set(tags.values()) - present)
    y = outcomes(rows)
    study = Lodo(rows, present)
    gains = study.baseline_scores(y) - study.cue_scores(study.cue, y)
    note = f" (no eligible cues: {', '.join(missing)})" if missing else ""
    print(f"{label} {direction}: equal-date gain={gains.mean():.6f} "
          f"positive={np.count_nonzero(gains > 0)}/{len(gains)} coefficient={study.coefficient(y):.6f}{note}")


def duplicated_wearer_rows(directory):
    """Development wearer codas that also carry the wearer flag on a same-date tag.

    A match has equal click count and every gap within 1 ms; the pair's clock offset is
    the modal 0.1 s offset of all matches, and matches within 0.5 s of it count.
    """
    paired = {"sw106a": ("sw106b",), "sw119a": ("sw119b",), "sw078a": ("sw078b", "sw078c"),
              "sw090a": ("sw090b",)}
    wanted = {*paired, *(t for ts in paired.values() for t in ts)}
    wearer = defaultdict(list)
    with (directory / S19A).open(newline="", encoding="utf-8-sig") as handle:
        for number, row in enumerate(csv.DictReader(handle), 2):
            if row["Tag"] in wanted and row["Whale"] == "1":
                gaps = tuple(float(row[f"ICI{i}"] or "nan") for i in range(1, min(int(row["nClicks"]), 41)))
                wearer[row["Tag"]].append((float(row["TsTo"]), number, gaps))
    rows = set()
    for tag, partners in paired.items():
        for partner in partners:
            matches = [(b[0] - a[0], a[1]) for a in wearer[tag] for b in wearer[partner]
                       if len(a[2]) >= 2 and len(a[2]) == len(b[2])
                       and all(abs(x - y) <= 0.001 for x, y in zip(a[2], b[2]))]
            if not matches:
                continue
            offset, count = Counter(round(d, 1) for d, _ in matches).most_common(1)[0]
            hits = {number for d, number in matches if abs(d - offset) <= 0.5}
            print(f"audit duplicates {tag}/{partner}: offset={offset:.1f}s matches={count} rows={len(hits)}")
            rows |= {(tag, number) for number in hits}
    return frozenset(rows)


def audit(directory):
    """Post-scoring audit; not part of the frozen plan."""
    tags = {**DEVELOPMENT, **CONFIRMATION}
    records = read_s19a(directory, tags)
    records.update(read_s04(directory))
    clean = read_s19a(directory, tags)
    clean.update(read_s04(directory, skip={("sw143a", 8)}))
    disputed = duplicated_wearer_rows(directory)
    dates = {**CONFIRMATION, **S04_DATES}
    variants = (("original", records, {}),
                ("censor fix", records, {"censor_fix": True}),
                ("30 s history both splits", records, {"full_history": True}),
                ("clean assignments", clean, {"skip_rows": disputed}),
                ("censor fix + clean", clean, {"censor_fix": True, "skip_rows": disputed}))
    for label, data, options in variants:
        for direction in DIRECTIONS:
            dev = collect(data, DEVELOPMENT, direction, **options)
            y = outcomes(dev)
            study = Lodo(dev, {row.date for row in dev})
            gains = study.baseline_scores(y) - study.cue_scores(study.cue, y)
            result = confirm(dev, collect(data, dates, direction, **options), dates.values(), direction, audit=True)
            print(f"audit {label} {direction}: development gain={gains.mean():.6f} "
                  f"positive={np.count_nonzero(gains > 0)}/{len(gains)} coefficient={study.coefficient(y):.6f} "
                  f"cues={len(dev)} | {result}")


def cases(rows):
    threshold = np.percentile([row.value for row in rows], 90)
    print(f"D1 development counterexamples: cue >= {threshold:.6f}")
    print("tag date REC row cue wearer_start_after_end_s")
    for row in rows:
        if row.value >= threshold and row.next_start <= row.end + 10:
            print(f"{row.tag} {row.date} {row.rec} {row.row} {row.value} {row.next_start - row.end:.6f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data_dir", type=Path)
    modes = parser.add_mutually_exclusive_group()
    for mode in ("counts", "power", "confirm", "sensitivity", "cases", "audit"):
        modes.add_argument(f"--{mode}", action="store_true")
    args = parser.parse_args()
    if args.audit:
        return audit(args.data_dir)
    alt = {ALTERNATES.get(tag, tag): date for tag, date in DEVELOPMENT.items()}
    tags = dict(DEVELOPMENT)
    if args.counts or args.confirm:
        tags.update(CONFIRMATION)
    if args.sensitivity or args.counts:
        tags.update(alt)
    records = read_s19a(args.data_dir, tags, report_notes=args.counts)
    if args.confirm or (args.counts and (args.data_dir / "S04").is_dir()):
        records.update(read_s04(args.data_dir))
        tags.update(S04_DATES)
    if args.counts:
        print(f"Counts: {len(set(tags.values()))} dates, {len(tags)} tags")
        for direction in DIRECTIONS:
            collect(records, tags, direction, counts_only=True)
        return
    if args.sensitivity:
        for direction in DIRECTIONS:
            sensitivity(records, DEVELOPMENT, direction, "s1 full history", full_history=True)
            sensitivity(records, alt, direction, "s2 alternate tags")
        sensitivity(records, DEVELOPMENT, "D1", "s3 pooled callers", pooled=True)
        return
    if args.cases:
        cases(collect(records, DEVELOPMENT, "D1"))
        return
    verdicts, confirmed = [], []
    for direction in DIRECTIONS:
        dev = collect(records, DEVELOPMENT, direction, outcome_blind=args.power)
        if args.power:
            power(dev, DEVELOPMENT.values(), direction)
        else:
            verdicts.append(development(dev, DEVELOPMENT.values(), direction, report=not args.confirm))
            if args.confirm:
                dates = {**CONFIRMATION, **S04_DATES}
                validation = collect(records, dates, direction)
                confirmed.append(confirm(dev, validation, dates.values(), direction))
    if args.confirm:
        print(f"Overall: {interpretation(verdicts, confirmed)}")


if __name__ == "__main__":
    try:
        main()
    except OSError as error:
        raise SystemExit(str(error)) from error
