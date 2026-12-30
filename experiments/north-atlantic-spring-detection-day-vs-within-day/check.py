"""Recount printed shares via integer intervals and geometric mean ratios."""

from collections import defaultdict
import csv
from fractions import Fraction
import hashlib
import math
from pathlib import Path
import subprocess
import sys


BASE = "17a427defdd6b1d084c02b253203027dbef7eb91"
SOURCE = "experiments/maps-when/months-mended.csv"
DIGEST = "0ac8b43e35c73f0a0a7997c80a4551166c21cc292e3455f304a0bd93e9f5cbfb"
SITES = {
    "Heezen Canyon", "Oceanographer Canyon", "Nantucket Canyon",
    "Babylon Canyon", "Wilmington Canyon", "Norfolk Canyon",
}


def count(observation, exposure):
    midpoint = Fraction(observation)
    half_step = Fraction(1, 2_000_000)
    lower = math.ceil((midpoint - half_step) * exposure)
    upper = math.floor((midpoint + half_step) * exposure)
    if lower != upper:
        raise ValueError("Printed fraction does not resolve to a single integer")
    return lower


def geometric(values):
    return math.prod(values) ** (1 / len(values))


def verify(lines, blocks):
    by_site = defaultdict(list)
    for (site, label), periods in sorted(blocks.items()):
        march, rest = periods
        sd, sa, sb = march
        rd, ra, rb = rest
        day = Fraction(sa * rd, ra * sd)
        within = Fraction(sb * ra, rb * sa)
        assert day * within == Fraction(sb * rd, rb * sd)
        counts = " | ".join("/".join(map(str, period)) for period in periods)
        assert f"{site} {label}: {counts} | {float(day):.6f} {float(within):.6f}" in lines
        by_site[site].append((day, within))
    site_day = {site: geometric([pair[0] for pair in pairs]) for site, pairs in by_site.items()}
    site_within = {site: geometric([pair[1] for pair in pairs]) for site, pairs in by_site.items()}
    day = geometric(list(site_day.values()))
    within = geometric(list(site_within.values()))
    assert f"multipliers {day:.6f} {within:.6f} {day * within:.6f}" in lines
    omissions = [
        math.log(geometric([site_day[site] / site_within[site] for site in SITES - {excluded}]))
        for excluded in sorted(SITES)
    ]
    assert f"contrast {math.log(day / within):+.6f}; omission range {min(omissions):+.6f} to {max(omissions):+.6f}" in lines
    for excluded, value in zip(sorted(SITES), omissions):
        assert f"omit {excluded}: {value:+.6f}" in lines
    return day, within, omissions


def main():
    data = subprocess.check_output(["git", "show", f"{BASE}:{SOURCE}"])
    assert hashlib.sha256(data).hexdigest() == DIGEST
    groups = defaultdict(list)
    for row in csv.DictReader(data.decode().splitlines()):
        site = row["place"]
        if site in SITES:
            year, month = map(int, row["month"].split("-"))
            days = int(row["days"])
            triple = (days, count(row["by_day"], days), count(row["index"], days * 288))
            if month >= 6 and 2016 <= year <= 2018:
                groups["primary", site, year + 1].append((month, triple))
            if month < 6 and 2017 <= year <= 2019:
                groups["primary", site, year].append((month, triple))
            if int(row["year"]) >= 0:
                groups["alternate", site, int(row["year"])].append((month, triple))
    sets = {"primary": {}, "alternate": {}}
    for (name, site, label), rows in groups.items():
        if set(month for month, _ in rows) != set(range(1, 13)):
            assert name == "primary"
            continue
        assert len(rows) == 12
        sets[name][site, label] = [
            tuple(map(sum, zip(*(value for month, value in rows if (month in (3, 4, 5)) == spring))))
            for spring in (True, False)
        ]
    assert set(sets["primary"]) == {(site, 2017) for site in SITES} | {("Wilmington Canyon", 2018)}
    assert len(sets["alternate"]) == 11
    output = subprocess.check_output(
        [sys.executable, "-I", str(Path(__file__).with_name("score.py"))], text=True,
    )
    _, analysis = output.split("\nprimary\n")
    primary, alternate = analysis.split("\nalternate\n")
    day, within, omissions = verify(primary.splitlines(), sets["primary"])
    verify(alternate.splitlines(), sets["alternate"])
    verdict = "mixed"
    if day * within > 1:
        if day / within >= 1.10 and min(omissions) > 0:
            verdict = "detection-day dominant"
        elif within / day >= 1.10 and max(omissions) < 0:
            verdict = "within-day dominant"
    assert f"primary verdict: {verdict}" in primary.splitlines()
    print(f"Independent check matched counts and contrasts for 7 primary and 11 alternate windows: {verdict}")


if __name__ == "__main__":
    main()
