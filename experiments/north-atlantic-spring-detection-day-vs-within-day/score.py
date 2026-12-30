"""Decompose catalogue-positive bins into detection days and bins per detection day."""

from collections import defaultdict
import calendar
import csv
from decimal import Decimal
import hashlib
import math
from statistics import mean
import subprocess


BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
SOURCE = "experiments/maps-when/months-mended.csv"
DIGEST = "0ac8b43e35c73f0a0a7997c80a4551166c21cc292e3455f304a0bd93e9f5cbfb"
SITES = (
    "Heezen Canyon", "Oceanographer Canyon", "Nantucket Canyon",
    "Babylon Canyon", "Wilmington Canyon", "Norfolk Canyon",
)
SPRING = (3, 4, 5)
PRECISION = Decimal("0.0000005")


def recover(rate, exposure):
    value = round(rate * exposure)
    if abs(Decimal(value) / exposure - rate) > PRECISION:
        raise ValueError("Inconsistent reported fraction")
    return value


def months():
    data = subprocess.check_output(["git", "show", f"{BASE}:{SOURCE}"])
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Source digest differs from plan")
    rows = {}
    for row in csv.DictReader(data.decode("utf-8").splitlines()):
        site = row["place"]
        if site not in SITES:
            continue
        year, month = map(int, row["month"].split("-"))
        date = year * 12 + month - 1
        days = int(row["days"])
        if (site, date) in rows or not 15 <= days <= calendar.monthrange(year, month)[1]:
            raise ValueError(f"Invalid site-month or exposure: {site}, {row['month']}")
        positive_days = recover(Decimal(row["by_day"]), days)
        positive_bins = recover(Decimal(row["index"]), 288 * days)
        if not (0 <= positive_days <= days and positive_days <= positive_bins <= 288 * positive_days):
            raise ValueError(f"Invalid detection counts: {site}, {row['month']}")
        rows[site, date] = (int(row["year"]), days, positive_days, positive_bins)
    return rows


def windows(rows):
    primary = {}
    for site in SITES:
        for first_year in (2016, 2017, 2018):
            start = 12 * first_year + 5
            dates = tuple(range(start, start + 12))
            if all((site, date) in rows for date in dates):
                primary[site, first_year + 1] = dates
    if set(primary) != {(site, 2017) for site in SITES} | {("Wilmington Canyon", 2018)}:
        raise ValueError("Unexpected primary windows")
    alternate = defaultdict(list)
    for (site, date), (label, *_counts) in rows.items():
        if label >= 0:
            alternate[site, label].append(date)
    if len(alternate) != 11 or any(
        sorted(dates) != list(range(min(dates), min(dates) + 12)) for dates in alternate.values()
    ):
        raise ValueError("Unexpected alternate windows")
    return primary, alternate


def compare(rows, blocks):
    results = {}
    for (site, label), dates in sorted(blocks.items()):
        periods = []
        for spring in (True, False):
            selected = [rows[site, date][1:] for date in dates if (date % 12 + 1 in SPRING) == spring]
            periods.append(tuple(map(sum, zip(*selected))))
        (s_days, s_positive, s_bins), (r_days, r_positive, r_bins) = periods
        if not s_positive or not r_positive:
            raise ValueError(f"Inconclusive: no positive day in one period, {site} {label}")
        day = math.log((s_positive * r_days) / (r_positive * s_days))
        within = math.log((s_bins * r_positive) / (r_bins * s_positive))
        results[site, label] = periods, day, within
    return results


def aggregate(results, omitted=None):
    by_site = defaultdict(list)
    for (site, _label), (_counts, day, within) in results.items():
        if site != omitted:
            by_site[site].append((day, within))
    day, within = (
        mean(mean(row[i] for row in values) for values in by_site.values()) for i in (0, 1)
    )
    return day, within


def report(name, results):
    print(name)
    for (site, label), (periods, day, within) in results.items():
        exposure = " | ".join("/".join(map(str, period)) for period in periods)
        print(f"{site} {label}: {exposure} | {math.exp(day):.6f} {math.exp(within):.6f}")
    day, within = aggregate(results)
    contrast = day - within
    omitted = {}
    for site in SITES:
        remaining_day, remaining_within = aggregate(results, site)
        omitted[site] = remaining_day - remaining_within
    print(f"multipliers {math.exp(day):.6f} {math.exp(within):.6f} {math.exp(day + within):.6f}")
    for site, value in omitted.items():
        print(f"omit {site}: {value:+.6f}")
    print(f"contrast {contrast:+.6f}; omission range {min(omitted.values()):+.6f} to {max(omitted.values()):+.6f}")
    if name == "primary":
        verdict = "mixed"
        if day + within > 0:
            if contrast >= math.log(1.10) and min(omitted.values()) > 0:
                verdict = "detection-day dominant"
            elif contrast <= -math.log(1.10) and max(omitted.values()) < 0:
                verdict = "within-day dominant"
        print(f"primary verdict: {verdict}")


def main():
    rows = months()
    primary, alternate = windows(rows)
    print("spring D/A/B | other months D/A/B | day and within-day multipliers")
    report("primary", compare(rows, primary))
    report("alternate", compare(rows, alternate))


if __name__ == "__main__":
    main()
