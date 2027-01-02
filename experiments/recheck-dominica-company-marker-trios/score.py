"""Score the registered photo-history and genetic-marker comparisons."""
import argparse
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
import hashlib
from itertools import combinations
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from report import Case, execute

EPOCH = date(1899, 12, 30)
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
PHOTO_HASH = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
GENE_HASH = "8311bd2328b095054605a8bc30f3512b4fb5318d2ebbfd34bb4b7859f1908fd1"


def rows(path, pin):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != pin:
        raise ValueError(f"Workbook differs from pin: {path}")
    with ZipFile(path) as archive:
        settings = ET.fromstring(archive.read("xl/workbook.xml")).find(NS + "workbookPr")
        if settings is not None and settings.get("date1904") in {"1", "true"}:
            raise ValueError("Expected the 1900 Excel calendar")
        strings = []
        if "xl/sharedStrings.xml" in archive.namelist():
            root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
            strings = [joined_text(item) for item in root]
        with archive.open("xl/worksheets/sheet1.xml") as stream:
            for _, row in ET.iterparse(stream):
                if row.tag != NS + "row":
                    continue
                values = {}
                for cell in row.findall(NS + "c"):
                    column = cell.attrib["r"].rstrip("0123456789")
                    value = cell.findtext(NS + "v", "")
                    kind = cell.get("t", "n")
                    if kind == "s":
                        value = strings[int(value)]
                    elif kind == "inlineStr":
                        value = joined_text(cell)
                    elif kind == "n" and value:
                        value = Decimal(value)
                    values[column] = value.strip() if isinstance(value, str) else value
                yield values
                row.clear()


def joined_text(node):
    return "".join(text.text or "" for text in node.iter(NS + "t"))


def identity(value):
    if isinstance(value, Decimal) and value == value.to_integral_value() and value > 0:
        return int(value)
    if isinstance(value, str) and value.isascii() and value.isdecimal() and int(value) > 0:
        return int(value)
    return None


def read_genotypes(path):
    table = rows(path, GENE_HASH)
    header = next(table)
    columns = [chr(65 + c) for c in range(26)] + ["A" + chr(65 + c) for c in range(15)]
    if len(columns) != 41 or header[columns[0]] != "ID#" or header[columns[2]] != "Social Unit":
        raise ValueError("Unexpected genetic columns")
    units = defaultdict(set)
    calls = defaultdict(lambda: [set() for _ in range(18)])
    for row in table:
        whale = identity(row.get(columns[0]))
        if whale is None:
            continue
        label = row.get(columns[2], "")
        if label:
            units[whale].add(label)
        for locus, offset in enumerate(range(5, 41, 2)):
            alleles = [row.get(column, "") for column in columns[offset:offset + 2]]
            if all(allele not in {"", "0", 0} for allele in alleles):
                calls[whale][locus].add(tuple(sorted(str(a) for a in alleles)))
    return {
        whale: (next(iter(labels)), tuple(next(iter(locus)) if len(locus) == 1 else None
                                         for locus in calls[whale]))
        for whale, labels in units.items() if len(labels) == 1
    }


def round_time(value):
    if value == "":
        return None
    offset = Decimal(value)
    if 0 <= offset < 1:
        rounded = int((offset * 86400).to_integral_value(rounding=ROUND_HALF_UP))
        if rounded < 86400:
            return rounded
    return None


def read_photo_days(path, genotypes):
    table = rows(path, PHOTO_HASH)
    fields = {"Date", "TrueTime", "Cluster", "Organization", "Class", "IDN"}
    columns = {key: name for key, name in next(table).items() if name in fields}
    if set(columns.values()) != fields:
        raise ValueError("Unexpected photo columns")
    daily = defaultdict(list)
    for row in table:
        values = {name: row.get(key, "") for key, name in columns.items()}
        if values["Date"] != "":
            serial = Decimal(values["Date"])
            if serial == serial.to_integral_value():
                daily[EPOCH + timedelta(days=int(serial))].append(values)

    data = {}
    tally = defaultdict(Counter)
    for day, photos in sorted(daily.items()):
        teams = {row["Organization"] for row in photos if row["Organization"]}
        if 2005 <= day.year <= 2012 and teams == {"DAL"}:
            team = "DAL"
        elif 2014 <= day.year <= 2016 and teams == {"AU"}:
            team = "AU"
        else:
            continue
        timed = defaultdict(list)
        times = defaultdict(list)
        for photo in photos:
            whale = identity(photo["IDN"])
            if whale in genotypes:
                tally[day.year, whale][photo["Class"].upper()[:1]] += 1
            second = round_time(photo["TrueTime"])
            if second is not None and photo["Cluster"] != "":
                timed[str(photo["Cluster"])].append((second, whale))
                if whale in genotypes:
                    times[whale].append(second)
        links = set()
        for observations in timed.values():
            previous = -7201
            cluster = set()
            for second, whale in sorted(observations, key=lambda item: item[0]):
                if second - previous > 7200:
                    links.update(combinations(sorted(cluster), 2))
                    cluster.clear()
                if whale in genotypes:
                    cluster.add(whale)
                previous = second
            links.update(combinations(sorted(cluster), 2))
        eligible = defaultdict(list)
        for whale in sorted(times):
            counts = tally[day.year, whale]
            if 2 * max(counts["C"], counts["M"]) <= sum(counts.values()):
                eligible[genotypes[whale][0]].append(whale)
        data[day] = (team, times, eligible, links)
    return data


def link(links, a, b):
    return int(tuple(sorted((a, b))) in links)


def hour(times, trio):
    events = sorted((second, whale) for whale in trio for second in times[whale])
    start = 0
    counts = Counter()
    for end, whale in events:
        counts[whale] += 1
        while end - events[start][0] > 3600:
            other = events[start][1]
            counts[other] -= 1
            if not counts[other]:
                del counts[other]
            start += 1
        if len(counts) == 3:
            return True
    return False


def genetic_ranks(genotypes, a, b, c):
    loci = [(x, y, z) for x, y, z in zip(*(genotypes[i][1] for i in (a, b, c)))
            if x is not None and y is not None and z is not None]
    return len(loci), sum(sum((Counter(x) & Counter(y)).values()) for x, y, _ in loci), sum(
        sum((Counter(x) & Counter(z)).values()) for x, _, z in loci)


def enumerate_cases(photos, genotypes, coverage_only):
    past = defaultdict(list)
    presence = defaultdict(list)
    for day, (team, times, _, _) in photos.items():
        for trio in combinations(sorted(times), 3):
            if len({genotypes[i][0] for i in trio}) == 1:
                presence[team, trio].append(day)
    coverage = Counter(retained_dates=len(photos), DAL_dates=sum(p[0] == "DAL" for p in photos.values()),
                       AU_dates=sum(p[0] == "AU" for p in photos.values()))
    cases = []
    for day, (team, times, qualified, links) in photos.items():
        for unit, whales in qualified.items():
            for trio in combinations(whales, 3):
                earlier = past[team, trio]
                target = next((d for d in presence[team, trio] if 251 <= (d - day).days <= 800), None)
                for a in trio:
                    b, c = (i for i in trio if i != a)
                    coverage["index_cases"] += 1
                    if len(earlier) < 3:
                        coverage["short_history"] += 1
                        continue
                    loci, gb, gc = genetic_ranks(genotypes, a, b, c)
                    if loci < 12:
                        coverage["short_genetics"] += 1
                        continue
                    sb = sum(link(old, a, b) for old in earlier)
                    sc = sum(link(old, a, c) for old in earlier)
                    kind = "tie" if sb == sc or gb == gc else (
                        "opposed" if (sb - sc) * (gb - gc) < 0 else "agree")
                    coverage[kind] += 1
                    if target is None:
                        coverage[f"{kind}_no_return"] += 1
                        continue
                    coverage[f"{kind}_returned"] += 1
                    _, later_times, _, later_links = photos[target]
                    compact = hour(times, trio) and hour(later_times, trio)
                    cases.append(Case(day, target, unit, a, b, c, len(earlier), sb, sc, loci, gb, gc,
                                      None if coverage_only else link(later_links, a, b),
                                      None if coverage_only else link(later_links, a, c), compact))
                earlier.append(links)
    return coverage, cases


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photos")
    parser.add_argument("genetics")
    parser.add_argument("--private-cases")
    parser.add_argument("--coverage-only", action="store_true")
    args = parser.parse_args()
    genotypes = read_genotypes(args.genetics)
    photos = read_photo_days(args.photos, genotypes)
    execute(*enumerate_cases(photos, genotypes, args.coverage_only),
            args.private_cases, args.coverage_only)
