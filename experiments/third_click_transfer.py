"""T-88. Apply the original predictor to four later dates, without refitting."""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from dataclasses import replace
from decimal import Decimal
from hashlib import sha256
from itertools import groupby, pairwise
from pathlib import Path
from statistics import median

import xlrd

sys.path.insert(0, str(Path(__file__).resolve().parent))  # Sibling module in isolated mode.
import birth_labels
from third_click import Call, bound, macro, micros, opportunities, predict, read, summary

HERE = Path(__file__).resolve().parent
MAY = {"sw140a": "2018-05-20", "sw140b": "2018-05-20", "sw143a": "2018-05-23"}
APRIL = "S88A/dswp-2014-2016-retagged-maor-2025.csv"
BIRTH = "S05/Haifa_annotations.csv"
S01_WEIGHT = 4263 / 145105


def manifest(name):
    return {file: h for h, file in (line.split() for line in (HERE / name).read_text().splitlines())}


def checked(path, expected):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Input differs from pinned version: {path.name}")
    return path


def prefix(gaps):
    # Never let a broken interval move a later click into the prediction.
    for value in gaps:
        if not value or not Decimal(value).is_finite() or Decimal(value) <= 0:
            break
        yield micros(value)


def inputs(root):
    hashes = manifest("inputs.sha256")
    hashes[APRIL] = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    main, alternate = defaultdict(list), defaultdict(list)
    skipped = Counter()
    for name in (APRIL, BIRTH):
        with checked(root / name, hashes[name]).open(newline="", encoding="utf-8-sig") as f:
            for i, row in enumerate(csv.DictReader(f), 2):
                if name == APRIL:
                    if row["Tag"] != "sw103a":
                        skipped["other Assayag tags"] += 1
                        continue
                    rec, role, start = row["REC"], row["Whale"], row["TsTo"]
                    date, n = "2016-04-12", int(Decimal(row["nClicks"])) - 1
                else:
                    rec, role, start = row["Recording"], row["SegmentWhale"], row["TfS"]
                    date, n = "2023-07-08", 39
                if not (rec and role and start):
                    raise ValueError(f"Unresolved record, role or onset, row {i}")
                gaps = tuple(prefix(row[f"ICI{k}"] for k in range(1, n+1)))
                main[rec].append(Call(i, rec, role, micros(start), gaps, date))

    for name in sorted(k for k in hashes if k.startswith("S04/")):
        path = checked(root / name, hashes[name])
        rec, tag = path.stem, path.name[:6]
        sh = xlrd.open_workbook(str(path)).sheet_by_index(0)
        if rec in ("sw140b_Coda_27", "sw143a_Coda_8"):
            skipped["disputed May rows"] += sh.nrows - 1
            continue
        if not set(sh.col_values(1, 1)) <= {0, 1}:
            skipped["unlabelled May rows"] += sh.nrows - 1
            continue
        target = alternate if tag == "sw140a" else main
        for i in range(1, sh.nrows):
            times = [Decimal(str(t)) for t in sh.row_values(i)[4:] if t != ""]
            gaps = tuple(prefix(b-a for a, b in pairwise(times)))
            role = str(int(sh.cell_value(i, 1)))
            target[rec].append(Call(i+1, rec, role, micros(times[0]), gaps, MAY[tag]))
    print("Excluded before pairing:", dict(skipped))
    return main, alternate


def screen(rows, root):
    """Waveform sensitivity on the first two clicks only. No B3 or outcome input."""
    import numpy as np
    import soundfile as sf

    def window(mark):
        t = round(mark * 60_000 / 1_000_000)
        if t < 60 or t+480 > len(signal):
            return None
        x = signal[t-60:t+480]
        x = x - x.mean()
        size = np.linalg.norm(x)
        return x / size if size else None

    def corr(x, y):
        # Zero outside each 540-sample window. Center lag in full correlation.
        return float(max(abs(np.correlate(x, y, "full")[509:570])))

    def across(first, second):
        return median(corr(x, y) for x in first for y in second)

    hashes = manifest("third-click-audio.sha256")
    checks = {}
    waves = [f for f in rows if f.case.b.rec[:6] in MAY]
    for rec, group in groupby(waves, lambda f: f.case.b.rec):
        name = f"S04/{rec}.flac"
        signal, rate = sf.read(checked(root / name, hashes[name]))
        if rate != 60000 or signal.ndim != 1:
            raise ValueError("Expected mono 60 kHz")
        for f in group:
            q = f.case
            clips = [[window(c.start), window(c.start+c.gaps[0])] for c in (q.p, q.a, q.b)]
            if any(x is None for pair in clips for x in pair):
                checks[f] = ("missing", "", "")
                continue
            p, a, b = clips
            within = min(corr(*pair) for pair in clips)
            margin = across(p, b) - max(across(p, a), across(a, b))
            outcome = "weak" if within < .5 else "pass" if margin >= .10 else "ambiguous"
            checks[f] = outcome, round(within, 6), round(margin, 6)
    return checks


def evaluate(rows):
    by_day = {day: list(block) for day, block in groupby(rows, lambda f: f.case.day)}
    print("               cases  base_ms   cue_ms   saving   repeat  wins/ties/losses")
    for day, block in by_day.items():
        summary(day, block)
    summary("All dates", rows)
    unique = {(c.rec, c.row) for f in rows for c in (f.case.p, f.case.a, f.case.b)}
    print("Distinct scored recordings and calls:", len({rec for rec, _ in unique}), len(unique))
    for day in by_day:
        summary("No " + day, [f for f in rows if f.case.day != day])
    clear = [f for f in rows if f.case.clear()]
    summary("Clear", clear)
    may = [f for f in rows if f.case.b.rec[:6] in MAY]
    summary("May", may)
    summary("May B focal", [f for f in may if f.case.b.role == "1"])

    groups = defaultdict(list)
    for f in rows:
        q = f.case
        groups[q.b.rec, q.a.role, q.b.role].append(f)
    shift = {f: g[i-1].surprise for g in groups.values() if len(g) > 1 for i, f in enumerate(g)}
    paired = [f for f in rows if f in shift]
    summary("Rotatable", paired)
    if paired:
        print("Shifted MAE (ms):", round(macro(paired, lambda f: f.error(.25, shift[f])), 6))
    print("Frozen S01 optimum MAE (ms):", round(macro(rows, lambda f: f.error(S01_WEIGHT)), 6))
    bound("Transfer hindsight", rows)
    bound("Clipped hindsight", rows, clip=True)
    return shift


def check_birth_labels(selected, train, forecasts, csv_path):
    """Post-score challenge from PR #104. Keep the original rows and reset flags."""
    ranked = defaultdict(list)
    runs = {}
    higher = near = tied = adjacent = equal = 0
    expected = 0.0
    for rec, calls in selected.items():
        if calls[0].date != "2023-07-08":
            continue
        counts = Counter(int(c.role) for c in calls)
        # Under a uniform permutation of this file's labels, any occurrence
        # of k > 1 has probability count[k-1] / n of immediately following k-1.
        expected += sum(counts[k] * counts[k-1] for k in counts if k > 1) / len(calls)
        seen = {}
        rank = 0
        last = reset = None
        for c in sorted(calls, key=lambda x: (x.start, x.row)):
            k = int(c.role)
            if k == 1:
                rank, reset = 0, c.row
            else:
                higher += 1
                adjacent += last == k-1
                if k-1 in seen and c.start - seen[k-1] <= 7_000_000:
                    near += 1
                    tied += c.start == seen[k-1]
            if reset is None:
                raise ValueError("No starting label 1 in " + rec)
            rank += 1
            equal += k == rank
            runs[c.row] = reset
            ranked[rec].append(replace(c, role=str(rank)))
            seen[k], last = c.start, k

    birth = [f for f in forecasts if f.case.b.rec in ranked]
    print("S05 labels >1, predecessor within 7 s (inclusive), tied:", higher, near, tied)
    print("Adjacent k-1, permutation expectation:", adjacent, round(expected, 2))
    print("Equal to rank, total rows, runs:", equal, len(runs), len(set(runs.values())))
    crossed = sum(runs[f.case.p.row] != runs[f.case.b.row] for f in birth)
    print("P and B cross a reset:", crossed, "of", len(birth))
    recoded = predict(opportunities(ranked), train)
    summary("Since reset", recoded)

    def keyed(rows):
        return {(f.case.p.row, f.case.a.row, f.case.b.row):
                (f.base, f.surprise, f.case.b.gaps[1]) for f in rows}

    old, new = keyed(birth), keyed(recoded)
    print("Identical triples and forecasts, lost, new:",
          len(old.items() & new.items()), len(old.keys()-new.keys()), len(new.keys()-old.keys()))
    clocks = birth_labels.timings(csv_path)
    generated = birth_labels.labels(clocks)
    timing_only = {rec: [replace(c, role=str(generated[c.row])) for c in selected[rec]]
                   for rec in clocks}
    replay = predict(opportunities(timing_only), train)
    summary("Timing + order", replay)
    print("Identical triples and forecasts from overlaps:",
          len(old.items() & keyed(replay).items()), "of", len(old))

    # Keep the scored set fixed. Only vary the marks supplied to reconstruction.
    by_row = {row: times for events in clocks.values() for _, row, times in events}
    differences = []
    example = None
    for f in birth:
        b = f.case.b
        prefix = dict(birth_labels.reconstruct(clocks[b.rec], cutoff=by_row[b.row][1]))
        if prefix[b.row] != generated[b.row]:
            differences.append(b.row)
            if example is None:
                example = (f.case.a.row, prefix[f.case.a.row], b.row, prefix[b.row])
    print("Different number at B2:", len(differences), "of", len(birth),
          "first examples", differences[:5])

    print("First changed example (A row, prefix number, B row, prefix number):", example)
    other = [f for f in forecasts if f.case.b.rec not in ranked]
    summary("Other dates", other)
    summary("Other B=1", [f for f in other if f.case.b.role == "1"])
    print("Other dates: fewer than four. Recipient transfer inconclusive.")


def details(rows, shift, checks):
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow("day rec p a b base_us surprise_us actual_us base_error_us cue_error_us "
                    "clear shifted_surprise_us audio within margin".split())
    for f in rows:
        q = f.case
        writer.writerow([q.day, q.b.rec, q.p.row, q.a.row, q.b.row, f.base, f.surprise,
                         q.b.gaps[1], f.error(), f.error(.25), int(q.clear()), shift.get(f, ""),
                         *checks.get(f, ("", "", ""))])


def main(args):
    root = args.directory
    train = opportunities(read(root / "S01/sperm-whale-dialogues.csv"))
    if len(train) != 509:
        raise ValueError("Training set changed")
    selected, alternate = inputs(root)
    cases = []
    for date, calls in groupby(sorted(selected.values(), key=lambda v: v[0].date), lambda v: v[0].date):
        recs = {group[0].rec: group for group in calls}
        print(date, len(recs), "recordings,", sum(map(len, recs.values())), "starts,",
              sum(len(c.gaps)+1 for g in recs.values() for c in g), "prefix clicks")
        cases.extend(opportunities(recs))
    forecasts = predict(cases, train)
    print("Original score including the S05 annotation stress test")
    shift = evaluate(forecasts)
    check_birth_labels(selected, train, forecasts, root / BIRTH)
    print("Separate alternate tag, 20 May")
    alt = predict(opportunities(alternate), train)
    summary("sw140a", alt)
    swapped = sorted([f for f in forecasts if f.case.day != MAY["sw140b"]] + alt,
                     key=lambda f: (f.case.day, f.case.b.rec, f.case.b.start))
    summary("Swap May tag", swapped)
    checks = {}
    if args.audio:
        checks = screen(forecasts + alt, root)
        for label, data in (("Primary", forecasts), ("Alternate", alt)):
            print(label, "audio:", dict(Counter(checks[f][0] for f in data if f in checks)))
            keep = [f for f in data if f in checks and checks[f][0] == "pass"]
            summary("Audio pass", keep)
            for day, block in groupby(keep, lambda f: f.case.day):
                summary(day, list(block))
    if args.cases:
        details(forecasts + alt, shift, checks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--audio", action="store_true")
    parser.add_argument("--cases", action="store_true")
    main(parser.parse_args())
