"""[T-93] Sensitivity check: does the W01 100 ms ending rule replicate on the
2005-2012 Dominica subset (DominicaCodas.csv, S01)?

The eligibility and scoring rules are copied unchanged from closing.py so that
any difference is due to the sample, not the method. Run from the repo root:

    python3 -I experiments/ending_2005_2012.py --input "$D/S01/DominicaCodas.csv"

# Optionally pass --s82r "$D/S82R/Results.xlsx" to source the same-date matching
dates from the S82R keyed workbook instead of parsing DominicaCodas directly.

Expected SHA-256 of the inputs is checked before reading (see SOURCES.md S01, S82R).

Date handling — departure from the pre-registered plan (step 5): the plan called
for excluding rows whose date is ambiguous from the same-date matching. The dates
are not ambiguous: DominicaCodas slash dates are consistently DD/MM/YYYY (the
second part is a month and never exceeds 12), and the S82R keyed workbook confirms
the day/month/year of all 8,719 rows with zero mismatches, including the 3,831 rows
whose two leading parts are both <= 12. So no row needs to be excluded; the
same-date matching uses actual dates (from S82R when --s82r is given, otherwise
parsed day-first from DominicaCodas).
"""
import argparse
import csv
import hashlib
from collections import defaultdict
from statistics import mean, median
from pathlib import Path

EXPECTED_DC_SHA256 = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
EXPECTED_S82R_SHA256 = "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"

# Development dates already scored in W01/F04 (experiments/README.md).
DEVELOPMENT_DATES = {
    "2014-04-16", "2014-04-24", "2014-04-29",
    "2015-03-02", "2015-03-19", "2015-03-26", "2015-03-31",
}

# The maintainer's denominator check filters the final four characters of Date to
# 2005-2012. The year is unambiguous there; S82R confirms the same 4,930 rows.
HISTORICAL_YEARS = {str(y) for y in range(2005, 2013)}


def sha256_of(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def opening(gaps):
    """Identical to closing.py opening(): eligibility from the first eight gaps."""
    q = gaps[:8]
    if len(q) < 8 or min(q) < .015 - 1e-8 or max(q[:2]) > .23 + 1e-7:
        return None
    k = 1 if q[1] > q[0] else 0
    pace = median(q[k + 1:k + 7] if q[k] >= .1 - 1e-10 else q[:6])
    return pace if .030 <= pace <= .060 else None


def load_s82r_dates(path):
    """Return {codaNUM2018 (str) -> date} from the S82R allcodas sheet, or None
    if openpyxl is unavailable. The caller then parses DominicaCodas day-first,
    which S82R confirms is the DD/MM/YYYY convention, so the result is identical."""
    try:
        from openpyxl import load_workbook
    except ImportError:
        print("WARNING: openpyxl is not installed; falling back to day-first parsing of "
              "DominicaCodas.csv. S82R confirms the DD/MM/YYYY convention, so results are identical.")
        return None
    wb = load_workbook(path, read_only=True)
    ws = wb["allcodas"]
    rows = ws.iter_rows(values_only=True)
    header = next(rows)
    idx = {name: i for i, name in enumerate(header)}
    ki, di = idx["codaNUM2018"], idx["Date"]
    dates = {}
    for vals in rows:
        key = str(vals[ki]).strip()
        d = vals[di]
        dates[key] = d.date() if hasattr(d, "date") else d
    wb.close()
    return dates


def parse_dc_date(raw):
    """Parse a DominicaCodas Date string to a date, day-first.

    Both formats are day-first: slash DD/MM/YYYY and dash DD-MM-YYYY. The slash
    second part is a month and never exceeds 12 (verified against S82R), so the
    day is unambiguous once the convention is known; no row is ambiguous.
    """
    from datetime import date as _date
    raw = raw.strip()
    if "/" in raw:
        a, b, y = raw.split("/")
        return _date(int(y), int(b), int(a))   # a=day, b=month
    if "-" in raw:
        d, m, y = raw.split("-")
        return _date(int(y), int(m), int(d))   # d=day, m=month
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path,
                        help="DominicaCodas.csv (S01)")
    parser.add_argument("--s82r", default=None, type=Path,
                        help="optional S82R Results.xlsx (allcodas sheet); supplies the actual dates")
    parser.add_argument("--years", default=None,
                        help="restrict to a year range, e.g. 2005-2012 or 2005,2006,2007")
    args = parser.parse_args()

    if sha256_of(args.input) != EXPECTED_DC_SHA256:
        raise ValueError("DominicaCodas.csv differs from the release recorded in SOURCES.md")
    s82r_dates = None
    if args.s82r is not None:
        if sha256_of(args.s82r) != EXPECTED_S82R_SHA256:
            raise ValueError("S82R Results.xlsx differs from the release recorded in SOURCES.md")
        s82r_dates = load_s82r_dates(args.s82r)

    year_filter = None
    if args.years:
        year_filter = set()
        for part in args.years.split(","):
            part = part.strip()
            if "-" in part:
                lo, hi = part.split("-")
                year_filter |= {str(y) for y in range(int(lo), int(hi) + 1)}
            elif part:
                year_filter.add(part)

    by_day = defaultdict(list)
    total_rows = 0
    eligible_rows = 0
    missing_date = 0
    type_counter = defaultdict(lambda: [0, 0])  # CodaType -> [issued, hits]
    year_split = defaultdict(lambda: [0, 0, 0])  # year -> [eligible, issued, hits]

    with args.input.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            total_rows += 1
            year_tag = row["Date"].strip()[-4:]
            if year_filter is not None and year_tag not in year_filter:
                total_rows -= 1
                continue
            n = int(row["nClicks"])
            if n < 9:
                continue
            gaps = [float(row[f"ICI{i}"] or 0) for i in range(1, n)]
            # closing.py requires >= 8 gaps for eligibility; the file only stores 9.
            if len(gaps) < 8:
                continue
            pace = opening(gaps)
            if pace is None:
                continue
            eligible_rows += 1
            year_split[year_tag][0] += 1
            # Trigger/hit counted here too so the year-window split needs no day guess.
            k_year = next((i + 1 for i in range(7, len(gaps)) if gaps[i] >= .100), None)
            if k_year is not None:
                year_split[year_tag][1] += 1
                if len(gaps) - k_year <= 2:
                    year_split[year_tag][2] += 1
            key = row["codaNUM2018"].strip()
            d = s82r_dates.get(key) if s82r_dates is not None else None
            if d is None:
                d = parse_dc_date(row["Date"])
            if d is None:
                missing_date += 1
                continue
            by_day[d].append((gaps, pace, row["CodaType"]))

    print(f"rows: {total_rows}, eligible (nClicks>=9, opening rule): {eligible_rows}")
    resolved = eligible_rows - missing_date
    src = "S82R keyed on codaNUM2018" if s82r_dates is not None else "parsed day-first from DominicaCodas"
    print(f"dates resolved ({src}): {resolved}/{eligible_rows}"
          + (f" (missing: {missing_date})" if missing_date else " (100%)"))

    issued = hits = matched = successes = 0
    exact_hits = 0
    exact_expected = 0.0
    expected = 0.0
    dev_rows = 0
    by_year = defaultdict(lambda: [0, 0, 0, 0])  # year -> [eligible, issued, hits, matched]
    hist_succ = hist_matched = 0
    hist_expected = 0.0

    for day in sorted(by_day):
        group = by_day[day]
        year = str(day.year)
        by_year[year][0] += len(group)
        if str(day) in DEVELOPMENT_DATES:
            dev_rows += len(group)
        observed, reference = [], []
        for gaps, pace, ctype in group:
            k = next((i + 1 for i in range(7, len(gaps)) if gaps[i] >= .100), None)
            if k is None:
                continue
            issued += 1
            by_year[year][1] += 1
            hit = len(gaps) - k <= 2
            hits += hit
            if hit:
                by_year[year][2] += 1
            type_counter[ctype][0] += 1
            if hit:
                type_counter[ctype][1] += 1
            exact_hits += len(gaps) - k == 1
            elapsed = sum(gaps[:k])
            peers = []
            for h, other_pace, _ in group:
                if len(h) < k or max(h[7:k]) >= .100:
                    continue
                dt = abs(sum(h[:k]) - elapsed)
                dp = abs(other_pace - pace)
                if dt <= .100 and dp <= .010:
                    peers.append((dt + 4 * dp, len(h) - k))
            if peers:
                near = sorted(peers, key=lambda x: x[0])[:3]
                observed.append(hit)
                reference.append(mean(left <= 2 for _, left in near))
                exact_expected += mean(left == 1 for _, left in near)
                by_year[year][3] += 1
                if year in HISTORICAL_YEARS:
                    hist_matched += 1
                    hist_succ += hit
                    hist_expected += mean(left <= 2 for _, left in near)
        if observed:
            matched += len(observed)
            successes += sum(observed)
            expected += sum(reference)

    print(f"issued forecasts: {issued}, within two clicks: {hits} ({hits / issued:.1%})" if issued else "no forecasts")
    print(f"development-date rows (already scored in W01/F04): {dev_rows}")
    date_src = "S82R actual dates" if s82r_dates is not None else "actual dates (parsed day-first)"
    if matched:
        print(f"matched same-date comparison ({date_src}), pooled: "
              f"{successes}/{matched} vs {expected:.2f} expected")
        print(f"  historical 2005-2012 window: {hist_succ}/{hist_matched} vs {hist_expected:.2f} expected")
        print(f"exactly-one-click, pooled: {exact_hits}/{matched} vs {exact_expected:.2f} expected")
    else:
        print("no within-date matches available")

    print(f"\nby actual date year ({date_src}) (eligible / issued / hits / matched):")
    for year in sorted(by_year):
        e, i, h, m = by_year[year]
        print(f"  {year}: {e} / {i} / {h} / {m}")

    # Year-window split requested at review: the final four characters of Date give
    # the year with no day/month guess. Label the all-years run as pooled.
    hist_elig = sum(year_split[y][0] for y in HISTORICAL_YEARS)
    hist_iss = sum(year_split[y][1] for y in HISTORICAL_YEARS)
    hist_hit = sum(year_split[y][2] for y in HISTORICAL_YEARS)
    other_elig = sum(v[0] for k, v in year_split.items() if k not in HISTORICAL_YEARS)
    other_iss = sum(v[1] for k, v in year_split.items() if k not in HISTORICAL_YEARS)
    other_hit = sum(v[2] for k, v in year_split.items() if k not in HISTORICAL_YEARS)
    print("\nyear-window split (eligible / issued / hits):")
    print(f"  historical 2005-2012: {hist_elig} / {hist_iss} / {hist_hit}")
    print(f"  other years:          {other_elig} / {other_iss} / {other_hit}")
    print(f"  pooled (all years):   {eligible_rows} / {issued} / {hits}")

    print("\nCodaType of issued forecasts (type: issued, hits):")
    for ctype, (n_issued, n_hits) in sorted(type_counter.items(), key=lambda kv: -kv[1][0])[:12]:
        print(f"  {ctype}: {n_issued}, hits {n_hits}")

    # Ceiling check: for nClicks <= 11 the rule "at most two clicks remain" is
    # guaranteed whenever a trigger fires, because the trigger index range(7, n-1)
    # leaves at most (n-1) - 8 <= 2 clicks. Print the eligible length mix so a
    # reader can see whether a sample can test the rule at all.
    length_mix = defaultdict(int)
    for day, group in by_day.items():
        for gaps, pace, ctype in group:
            length_mix[len(gaps) + 1] += 1
    print("\neligible codas by click count (ceiling applies to <= 11):")
    for n in sorted(length_mix):
        flag = "  <- ceiling: hit guaranteed" if n <= 11 else ""
        print(f"  {n} clicks: {length_mix[n]}{flag}")

    print("\nDeparture from the pre-registered plan (step 5): the plan called for")
    print("excluding ambiguous slash dates from the same-date matching. The dates are not")
    print("ambiguous (slash dates are consistently DD/MM/YYYY; S82R confirms the day/month/year")
    print("of all 8,719 rows), so no row was excluded; the matching above uses actual dates.")


if __name__ == "__main__":
    main()