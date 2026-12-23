"""Independent recount of the identified-floor analysis, written from the plan alone."""

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from pathlib import Path
from typing import NamedTuple

import numpy as np


S19A = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
S19A_HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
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
S04_SELECTION = {
    "2018-05-20": ("sw140b", (7, 8, 11, 12, 13, 14, 25, 28, 30, 31, 33, 36, 38)),
    "2018-05-23": ("sw143a", range(1, 10)),
}
CLICK_DUMMIES = np.eye(5)
DUPLICATE_PAIRS = (
    ("sw119a", "sw119b"), ("sw090a", "sw090b"), ("sw106a", "sw106b"),
    ("sw078a", "sw078b"), ("sw078a", "sw078c"),
)


class Coda(NamedTuple):
    start: float
    role: str
    clicks: int
    duration: float
    valid: bool


def make_coda(start, role, clicks, gaps):
    valid = clicks >= 3 and len(gaps) == clicks - 1 and all(0 < g <= 1 for g in gaps)
    return Coda(start, role, clicks, sum(gaps), valid)


def verify(path, expected):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        while block := source.read(1024 * 1024):
            digest.update(block)
    if digest.hexdigest() != expected:
        raise ValueError(f"SHA-256 mismatch: {path.name}")


def read_s19a(path, assignments=None):
    tag_date = DEVELOPMENT | CONFIRMATION
    recordings = {date: {} for date in tag_date.values()}
    match_tags = {tag for pair in DUPLICATE_PAIRS for tag in pair} if assignments is not None else set()
    with path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            tag = row["Tag"]
            if tag not in tag_date and not (tag in match_tags and row["Whale"] == "1"):
                continue
            clicks = int(float(row["nClicks"]))
            # A truncated coda is not a cue, but its available gaps give its annotated end.
            cells = (row[f"ICI{k}"].strip() for k in range(1, min(clicks, 41)))
            gaps = [np.nan if value in ("", "NA") else float(value) for value in cells]
            coda = make_coda(float(row["TsTo"]), row["Whale"], clicks, gaps)
            if tag in match_tags and coda.role == "1":
                assignments[tag][clicks].append((coda, np.asarray(gaps)))
            if tag in tag_date:
                recordings[tag_date[tag]].setdefault(row["REC"], []).append(coda)
    return recordings


def disputed_assignments(assignments):
    disputed = set()
    for primary, partner in DUPLICATE_PAIRS:
        matches = []
        for clicks, rows in assignments[primary].items():
            other = assignments[partner].get(clicks)
            if not other:
                continue
            other_gaps = np.asarray([gaps for _, gaps in other])
            for coda, gaps in rows:
                for j in np.flatnonzero(np.all(np.abs(other_gaps - gaps) <= 0.001, axis=1)):
                    matches.append((coda, other[j][0].start - coda.start))
        offsets = Counter(round(offset, 1) for _, offset in matches)
        modal = offsets.most_common(1)[0][0] if offsets else None
        retained = {id(coda) for coda, offset in matches if abs(offset - modal) <= 0.5}
        disputed.update(retained)
        print(f"S19A {primary}/{partner}: candidate_matches={len(matches)} "
              f"modal_offset_s={modal if modal is not None else 'NA'} matched_rows={len(retained)}")
    return disputed


def read_s04(data_dir):
    import xlrd

    checksums = {}
    with Path(__file__).with_name("inputs.sha256").open(encoding="utf-8") as source:
        for line in source:
            digest, separator, name = line.rstrip().partition("  S04/")
            if separator:
                checksums[f"S04/{name}"] = digest
    for name, digest in checksums.items():
        verify(data_dir / name, digest)

    recordings = {date: {} for date in S04_SELECTION}
    for date, (tag, numbers) in S04_SELECTION.items():
        for number in numbers:
            name = f"S04/{tag}_Coda_{number}.xls"
            if name not in checksums:
                raise ValueError(f"Missing S04 checksum: {name}")
            with xlrd.open_workbook(str(data_dir / name), on_demand=True) as book:
                sheet = book.sheet_by_index(0)
                focals = sheet.col(1, start_rowx=1)
                if any(c.ctype != xlrd.XL_CELL_NUMBER or c.value not in (0, 1) for c in focals):
                    print(f"Skipped {name}: Focal column contains a value other than numeric 0 or 1")
                    continue
                codas = []
                for index, focal in enumerate(focals, start=1):
                    times = [c.value for c in sheet.row_slice(index, start_colx=4)
                             if c.ctype == xlrd.XL_CELL_NUMBER]
                    if not times:
                        raise ValueError(f"{name} row {index + 1}: no click arrival times")
                    gaps = [b - a for a, b in zip(times, times[1:])]
                    codas.append(make_coda(times[0], "1" if focal.value == 1 else "0", len(times), gaps))
                recordings[date][name] = codas
    return recordings


def extract(starts, roles, clicks, durations, valid, d1, *, censor=False, full_history=False,
            disputed=None):
    wearer = roles == "1"
    listener = wearer if d1 else ~wearer
    listener_starts = starts[listener]
    listener_ends = listener_starts + durations[listener]
    prior_start = np.r_[-np.inf, listener_starts]
    # A coda with an unknown end still counts as a start, but cannot establish overlap.
    prior_max_end = np.maximum.accumulate(np.r_[-np.inf, np.where(np.isnan(listener_ends), -np.inf, listener_ends)])
    callers = np.unique(roles[~wearer]) if d1 else ("1",)
    excluded = np.zeros(3 + (disputed is not None) + full_history, dtype=int)
    batches = []
    for role in callers:
        caller = roles == role
        excluded[0] += np.count_nonzero(caller & ~valid)
        cues = np.flatnonzero(caller & valid)
        if not len(cues):
            continue
        start = starts[cues]
        end = start + durations[cues]
        before = listener_starts.searchsorted(start)
        through_end = listener_starts.searchsorted(end, side="right")
        # Starts at or after cue start are already checked by the inclusive busy window.
        busy = (through_end > before) | (prior_max_end[before] > end)
        without_coverage = end + 10 > starts[-1]
        excluded[1] += np.count_nonzero(busy)
        excluded[2] += np.count_nonzero(~busy & without_coverage)
        keep = ~(busy | without_coverage)
        if disputed is not None:
            excluded[3] += np.count_nonzero(keep & disputed[cues])
            keep &= ~disputed[cues]
        if full_history:
            short_history = start - 30 < starts[0]
            excluded[-1] += np.count_nonzero(keep & short_history)
            keep &= ~short_history
        cues, start, end = cues[keep], start[keep], end[keep]
        if not len(cues):
            continue
        before, through_end = before[keep], through_end[keep]
        oldest = start - 30
        listener_count = before - listener_starts.searchsorted(oldest)
        caller_starts = starts[caller]
        cue_count = caller_starts.searchsorted(start) - caller_starts.searchsorted(oldest)
        elapsed = start - prior_start[before]
        if censor:
            since_first = np.minimum(60, start - starts[0])
            elapsed = np.where(before > 0, elapsed, since_first)
        history = [np.log1p(np.minimum(60, elapsed)), listener_count]
        if censor:
            history.extend((before > 0, np.log1p(since_first)))
        if d1:
            all_count = starts.searchsorted(start) - starts.searchsorted(oldest)
            history.append(all_count - listener_count - cue_count)
        click_class = np.searchsorted((3, 4, 5, 9), clicks[cues])
        y = listener_starts.searchsorted(end + 10, side="right") == through_end
        batches.append(np.column_stack((*history, np.log(durations[cues]),
                                        CLICK_DUMMIES[click_class], cue_count, y)))
    assert excluded.sum() + sum(len(batch) for batch in batches) == np.count_nonzero(~listener)
    return batches, excluded


def recount_date(recordings, *, censor=False, full_history=False, disputed=None):
    batches = ([], [])
    excluded = np.zeros((2, 3 + (disputed is not None) + full_history), dtype=int)
    for codas in recordings.values():
        if not codas:
            continue
        # Stable sorts retain input row order for tied timestamps.
        ordered = sorted(codas, key=lambda c: c.start)
        events = tuple(np.asarray(column) for column in zip(*ordered))
        flagged = None if disputed is None else np.array([id(coda) in disputed for coda in ordered])
        for index in range(2):
            rows, counts = extract(*events, d1=index == 0, censor=censor, full_history=full_history,
                                   disputed=(flagged if index else np.zeros_like(flagged))
                                   if flagged is not None else None)
            batches[index].extend(rows)
            excluded[index] += counts
    return tuple((np.concatenate(rows) if rows else np.empty((0, 11 - index + 2 * censor)), excluded[index])
                 for index, rows in enumerate(batches))


def design(features, mean, scale):
    x = np.empty((len(features), len(mean) + 1))
    x[:, 0] = 1
    np.subtract(features, mean, out=x[:, 1:])
    x[:, 1:] /= scale
    return x


def sigmoid(logits):
    return np.exp(-np.logaddexp(0, -logits))


def fit(features, y):
    mean, scale = features.mean(axis=0), features.std(axis=0)
    scale[scale == 0] = 1
    x = design(features, mean, scale)
    coef = np.zeros(x.shape[1])
    penalty = np.ones_like(coef)
    penalty[0] = 0
    for _ in range(100):
        p = sigmoid(x @ coef)
        hessian = x.T @ ((p * (1 - p))[:, None] * x)
        hessian.flat[::len(coef) + 1] += penalty
        step = np.linalg.solve(hessian, x.T @ (y - p) - penalty * coef)
        coef += step
        if np.max(np.abs(step)) < 1e-10:
            break
    return mean, scale, coef


def fit_pair(rows):
    return tuple(fit(rows[:, :stop], rows[:, -1]) for stop in (-2, -1))


def probabilities(models, rows):
    return tuple(sigmoid(design(rows[:, :len(mean)], mean, scale) @ coef)
                 for mean, scale, coef in models)


def briers(models, rows):
    return tuple(np.mean((p - rows[:, -1]) ** 2) for p in probabilities(models, rows))


def date_score(models, rows):
    baseline, cue = briers(models, rows)
    gain = baseline - cue
    return f"baseline={baseline:.6f} cue={cue:.6f} gain={gain:.6f}", gain


def summary(gains):
    average = f"{np.mean(gains):.6f}" if gains else "NA"
    return f"equal_date_gain={average} positives={sum(gain > 0 for gain in gains)}/{len(gains)}"


def bernoulli_p(models, rows_by_date, observed):
    baseline, cue = probabilities(models, np.concatenate(rows_by_date))
    draws = np.random.default_rng(20261220).random((1000, len(baseline))) < baseline
    boundaries = np.cumsum([len(rows) for rows in rows_by_date])[:-1]
    base_briers = np.split((baseline - draws) ** 2, boundaries, axis=1)
    cue_briers = np.split((cue - draws) ** 2, boundaries, axis=1)
    equal_date = np.mean([b.mean(axis=1) - c.mean(axis=1) for b, c in zip(base_briers, cue_briers)], axis=0)
    return (1 + np.count_nonzero(equal_date >= observed)) / 1001


def report(direction, dates, *, audit=False, clean=False):
    dev_dates = tuple(DEVELOPMENT.values())
    dev_rows = [dates[date][0] for date in dev_dates]
    if not audit:
        print(f"D{direction} development")
    gains = []
    for i, (date, rows) in enumerate(zip(dev_dates, dev_rows)):
        if not len(rows):
            if audit:
                continue
            raise ValueError(f"D{direction} has no eligible development cues on {date}")
        train = np.concatenate(dev_rows[:i] + dev_rows[i + 1:])
        score, gain = date_score(fit_pair(train), rows)
        gains.append(gain)
        if not audit:
            invalid, busy, no_coverage = dates[date][1]
            print(f"{date} n={len(rows)} invalid={invalid} busy={busy} no_coverage={no_coverage} "
                  f"y1={int(rows[:, -1].sum())} {score}")
    pooled = fit_pair(np.concatenate(dev_rows))
    development = f"Development {summary(gains)} pooled_cue_coef={pooled[1][2][-1]:.6f}"
    if audit:
        development = f"D{direction} {development} n={sum(map(len, dev_rows))}"
        if clean:
            development += f" disputed={sum(dates[date][1][3] for date in dev_dates)}"
    print(development)

    if not audit:
        print(f"D{direction} confirmation")
    gains = []
    scorable = []
    for date in (*CONFIRMATION.values(), *S04_SELECTION):
        rows = dates[date][0]
        counts = f"{date} n={len(rows)} y1={int(rows[:, -1].sum())}"
        if len(rows) < 10:
            if not audit:
                print(f"{counts} unscored (n < 10)")
            continue
        score, gain = date_score(pooled, rows)
        gains.append(gain)
        if audit:
            scorable.append(rows)
        else:
            print(f"{counts} {score}")
    confirmation = f"Confirmation {summary(gains)}"
    if audit:
        p = f"{bernoulli_p(pooled, scorable, np.mean(gains)):.6f}" if scorable else "NA"
        confirmation = f"D{direction} {confirmation} n={sum(map(len, scorable))} baseline_bernoulli_p={p}"
    print(confirmation)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_dir", type=Path, metavar="DATA_DIR")
    parser.add_argument("--audit", action="store_true", help="run robustness variants")
    args = parser.parse_args()
    data_dir = args.data_dir
    verify(data_dir / S19A, S19A_HASH)
    if args.audit:
        assignments = defaultdict(lambda: defaultdict(list))
        s19a = read_s19a(data_dir / S19A, assignments)
        disputed = disputed_assignments(assignments)
        original_s04 = read_s04(data_dir)
        clean_s04 = {
            date: {rec: codas for rec, codas in recs.items() if rec != "S04/sw143a_Coda_8.xls"}
            for date, recs in original_s04.items()
        }
        for name, censor, full_history, clean in (
            ("original", False, False, False),
            ("censor fix", True, False, False),
            ("30 s history both splits", False, True, False),
            ("clean assignments", False, False, True),
            ("censor fix + clean", True, False, True),
        ):
            print(f"\n{name}")
            recordings = s19a | (clean_s04 if clean else original_s04)
            dates = {date: recount_date(recs, censor=censor, full_history=full_history,
                                        disputed=disputed if clean else None)
                     for date, recs in recordings.items()}
            for index in range(2):
                report(index + 1, {date: counts[index] for date, counts in dates.items()},
                       audit=True, clean=clean)
        return
    recordings = read_s19a(data_dir / S19A)
    recordings.update(read_s04(data_dir))
    dates = {date: recount_date(recs) for date, recs in recordings.items()}
    for index in range(2):
        report(index + 1, {date: counts[index] for date, counts in dates.items()})


if __name__ == "__main__":
    main()
