"""W01. Replay the 100 ms ending forecast and its same-date comparison.

Pass original files using the options in --help. All times are in seconds.
No downloads. Only the optional May 2018 spreadsheets require xlrd.
"""
import argparse
import csv
from collections import defaultdict
from decimal import Decimal
from itertools import accumulate, pairwise
from pathlib import Path
from runpy import run_path
from statistics import mean, median

# Isolated Python (-I) omits the script directory from the import path.
verify = run_path(str(Path(__file__).resolve().with_name("check_inputs.py")))["verify"]

# A tag may hear the same exchange as another tag on the same day.
# No previously scored test date is eligible for this analysis.
DATES = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16",
    "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw119a": "2014-04-29", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02",
    "sw078a": "2015-03-19", "sw078b": "2015-03-19", "sw078c": "2015-03-19",
    "sw085a": "2015-03-26",
    "sw090a": "2015-03-31", "sw090b": "2015-03-31",
}
CSV_FILES = {
    "dominica": "S01/sperm-whale-dialogues.csv",
    "pacific": "S02/pacific_coda_data.csv",
    "galapagos": "S03/codasp.galapagos.20260423.csv",
    "birth": "S05/Haifa_annotations.csv",
}


def source_rows(source, path):
    verify(CSV_FILES[source], path)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            if source == "dominica":
                tag = row["REC"][:6]
                if tag not in DATES or int(row["nClicks"]) < 9:
                    continue
                gaps = [float(row[f"ICI{i}"]) for i in range(1, int(row["nClicks"]))]
                times = [float(row["TsTo"]) + t for t in accumulate(gaps, initial=0)]
                yield DATES[tag], tag, [b - a for a, b in pairwise(times)]
            elif source == "birth":
                # All 17 files come from one encounter. Preserve internal zeros.
                gaps = [round(Decimal(row[f"ICI{i}"]) * 10**9) / 10**9 for i in range(1, 40)]
                while gaps and gaps[-1] == 0:
                    gaps.pop()
                yield "2023-07-08", "birth", gaps
            else:
                gaps = [float(v or 0) for k, v in row.items() if k.startswith("ICI")]
                while gaps and gaps[-1] == 0:
                    gaps.pop()
                if len(gaps) >= 8 and min(gaps) <= 0:
                    raise ValueError("Nonpositive gap inside Pacific call")
                yield row["date"], source, gaps


def may_rows(folder):
    # Keep one view of the three overlapping excerpts.
    names = {"sw140a": [2, 3, 15, 16],
             "sw140b": [7, 8, 11, 12, 13, 14, 25, 27, 28, 30, 31, 33, 36, 38],
             "sw143a": range(1, 10)}
    sheets = []
    for tag, parts in names.items():
        for part in sorted(parts, key=str):
            path = folder / f"{tag}_Coda_{part}.xls"
            verify(f"S04/{path.name}", path)
            sheets.append((tag, path))

    import xlrd
    for tag, path in sheets:
        day = "2018-05-23" if tag == "sw143a" else "2018-05-20"
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i in range(1, sheet.nrows):
            times = [float(v) for v in sheet.row_values(i)[4:] if v != ""]
            yield day, tag, [b - a for a, b in pairwise(times)]


def opening(gaps):
    """Eligibility uses only the first eight gaps, through click nine."""
    q = gaps[:8]
    if len(q) < 8 or min(q) < .015 - 1e-8 or max(q[:2]) > .23 + 1e-7:
        return None
    k = 1 if q[1] > q[0] else 0
    pace = median(q[k+1:k+7] if q[k] >= .1 - 1e-10 else q[:6])
    return pace if .030 <= pace <= .060 else None


def calls(source, path):
    for _, call in numbered_calls(source, path):
        yield call


def numbered_calls(source, path):
    """Number source_rows yields from 2. For birth this is the CSV row."""
    rows = may_rows(path) if source == "may" else source_rows(source, path)
    seen = defaultdict(list)
    for row, (day, tag, gaps) in enumerate(rows, 2):
        if len(gaps) < 8:
            continue
        if source in ("dominica", "may"):
            previous = seen[day, len(gaps)]
            if any(tag != other and max(abs(a - b) for a, b in zip(gaps, old)) < .002
                   for other, old in previous):
                continue
            previous.append((tag, gaps))
        if source in ("dominica", "may", "birth"):
            # Reproduce the original extraction step before seven-place export.
            if opening(gaps) is None or max(gaps[:2]) > .23 + 1e-10:
                continue
            gaps = [round(x, 7) for x in gaps]
        pace = opening(gaps)
        if pace is not None:
            yield row, (day, gaps, pace)


def score(source, path):
    score_calls(source, calls(source, path))


def score_calls(source, selected):
    by_day = defaultdict(list)
    for day, gaps, pace in selected:
        by_day[day].append((gaps, pace))
    if not by_day:
        raise ValueError(f"No eligible calls in {source}")
    issued = hits = matched = successes = 0
    expected = 0.0
    remaining = [0, 0, 0, 0]  # 0, 1, 2, or 3+ clicks after the trigger
    exact_hits, exact_expected = 0, 0.0
    date_scores = []
    issued_days = set()
    for day, group in sorted(by_day.items()):
        observed, reference = [], []
        for g, pace in group:
            # First crossing is a stopping time. Use the suffix only for scoring.
            k = next((i + 1 for i in range(7, len(g)) if g[i] >= .100), None)
            if k is None:
                continue
            issued_days.add(day)
            issued += 1
            remaining[min(3, len(g) - k)] += 1
            hit = len(g) - k <= 2
            hits += hit
            elapsed = sum(g[:k])
            peers = []
            for h, other_pace in group:
                if len(h) < k or max(h[7:k]) >= .100:
                    continue
                dt = abs(sum(h[:k]) - elapsed)
                dp = abs(other_pace - pace)
                if dt <= .100 and dp <= .010:
                    peers.append((dt + 4 * dp, len(h) - k))
            if peers:
                # The ranking never uses the outcome, even to break ties.
                near = sorted(peers, key=lambda x: x[0])[:3]
                observed.append(hit)
                reference.append(mean(left <= 2 for _, left in near))
                exact_hits += len(g) - k == 1
                exact_expected += mean(left == 1 for _, left in near)
        if observed:
            matched += len(observed)
            successes += sum(observed)
            expected += sum(reference)
            date_scores.append((mean(observed), mean(reference)))
    eligible = sum(map(len, by_day.values()))
    print(f"{source}: {eligible} eligible, {eligible-issued} no forecast, "
          f"{hits}/{issued} within two on {len(issued_days)} recording date(s)")
    print(f"  clicks remaining [0, 1, 2, 3+]: {remaining}")
    if matched:
        real, baseline = zip(*date_scores)
        print(f"  matched {successes}/{matched} vs {expected:.2f} expected. "
              f"Equal weight per date ({len(real)} dates): {mean(real):.1%} vs {mean(baseline):.1%}")
        print(f"  exactly one in matched calls: {exact_hits}/{matched} vs {exact_expected:.2f} expected")
    else:
        print("  no within-date matches")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in CSV_FILES:
        parser.add_argument("--" + key, type=Path, metavar="CSV")
    parser.add_argument("--may", type=Path, metavar="XLS_FOLDER")
    args = vars(parser.parse_args())
    if not any(args.values()):
        parser.error("Provide at least one source. See experiments/README.md")
    for name, file in args.items():
        if file:
            try:
                score(name, file)
            except ValueError as exc:
                parser.error(str(exc))
