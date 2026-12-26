"""Independently reconstruct T-3202 edge pairs and count the reversal reference."""
import argparse
from collections import Counter
import csv
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from itertools import groupby
import json
from pathlib import Path
from random import Random

EXPECTED_SHA = "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"
TYPE_OWNER = {
    "611": "FP", "614": "FP",
    "102": "PALI", "411": "PALI", "412": "PALI", "711": "PALI", "73": "PALI", "94": "PALI", "95": "PALI",
    "515": "PO", "613": "PO", "68": "PO", "712": "PO", "89": "PO",
    "51": "REG", "512": "REG", "62": "REG", "71": "REG", "74": "REG", "81": "REG", "92": "REG",
    "45": "RI", "715": "RI", "39": "SI", "413": "SI", "69": "SI",
}
WIDE = TYPE_OWNER | {"48": "PALI", "82": "PALI", "79": "PO", "96": "REG", "108": "REG", "313": "SH"}
CLANS = set(WIDE.values())


def number_suffix(raw):
    digits = ""
    for char in reversed(raw):
        if "0" <= char <= "9":
            digits = char + digits
        elif digits:
            break
    return int(digits) if digits else None


def read(path):
    if sha256(path.read_bytes()).hexdigest() != EXPECTED_SHA:
        raise ValueError("Incorrect source digest")
    entries, linked = [], {}
    exclusions = Counter()
    with path.open(encoding="utf-8-sig", newline="") as source:
        table = csv.reader(source)
        header = next(table)
        get = [header.index(name) for name in
               ("date", "year", "grpvar", "loc", "clan_name", "coda_number", "nclicks", "coda_type")]
        for line, raw in enumerate(table, 2):
            day, year, rep, loc, clan, serial, clicks, label = (raw[i].strip() for i in get)
            try:
                stamp = datetime.strptime(day, "%Y-%m-%d").date()
                valid = stamp.isoformat() == day and stamp.year == int(year)
            except ValueError:
                valid = False
            if not valid:
                exclusions["date_or_year"] += 1
            elif rep in ("", "#N/A"):
                exclusions["missing_repertoire"] += 1
            else:
                linked.setdefault(rep, set()).add(stamp.year)
                entries.append((day, rep, line, loc, clan, number_suffix(serial), clicks, label))
    return sorted(entries), linked, exclusions


def reconstruct(entries, omissions):
    pairs = []
    for (day, rep), group in groupby(entries, key=lambda row: row[:2]):
        panel = list(group)
        area, clan = panel[0][3:5]
        if area in ("", "#N/A") or clan not in CLANS or any(row[3:5] != (area, clan) for row in panel):
            omissions["clan_or_area"] += len(panel)
            continue
        serials = {row[5] for row in panel}
        if None in serials or len(serials) != len(panel):
            omissions["missing_or_tied_order"] += len(panel)
            continue
        k = len(panel) // 4
        if k < 4:
            omissions["fewer_than_16"] += len(panel)
            continue
        order = sorted(panel, key=lambda row: row[5])
        front = order[:k]
        back = list(reversed(order[-k:]))
        same = (set(front) == set(panel[:k]) and set(back) == set(panel[-k:]))
        omissions["middle"] += len(panel) - 2 * k
        counters = [{}, {}]
        for edge, tail in enumerate((front, back)):
            for row in tail:
                try:
                    clicks = int(row[6])
                except ValueError:
                    clicks = -1
                if clicks not in range(3, 11):
                    omissions["click_count"] += 1
                elif row[7] in ("", "#N/A"):
                    omissions["missing_type"] += 1
                else:
                    counters[edge].setdefault(clicks, []).append(row)
        for count in range(3, 11):
            left, right = (counter.get(count, []) for counter in counters)
            num = min(len(left), len(right))
            omissions["unpaired_open"] += len(left) - num
            omissions["unpaired_close"] += len(right) - num
            for n in range(num):
                a, b = left[n], right[n]
                x, y = a[7], b[7]
                pairs.append((day, rep, clan, count, a[2], b[2], TYPE_OWNER.get(x) == clan,
                              TYPE_OWNER.get(y) == clan, WIDE.get(x) == clan, WIDE.get(y) == clan, same))
    return pairs


def year_means(pairs, start):
    totals = {}
    for row in pairs:
        date, rep = row[:2]
        a, b, n = totals.get((date, rep), (0, 0, 0))
        totals[date, rep] = a + row[start], b + row[start + 1], n + 1
    year_means = {}
    for year, groups in groupby(sorted(totals), key=lambda key: int(key[0][:4])):
        days = []
        for _, neighbors in groupby(groups, key=lambda key: key[0]):
            day = [totals[key] for key in neighbors]
            days.append(tuple(sum(Fraction(row[side], row[2]) for row in day) / len(day)
                              for side in (0, 1)))
        year_means[year] = tuple(sum(value[side] for value in days) / len(days) for side in (0, 1))
    return year_means


def difference(pairs, start=6):
    annual = year_means(pairs, start)
    return float(sum(a - b for a, b in annual.values()) / len(annual)) if annual else None


def reference(annual, linked):
    if not annual:
        return None
    graph = {y: {y} for y in annual}
    for years in linked.values():
        for year in years:
            graph.setdefault(year, set()).update(years)
    remaining = set(graph)
    sums = []
    touched = 0
    while remaining:
        root = min(remaining)
        members = {root}
        while True:
            more = set.union(*(graph[year] for year in members))
            if more == members:
                break
            members = more
        remaining -= members
        used = members.intersection(annual)
        if used:
            touched += 1
            value = sum(annual[y][0] - annual[y][1] for y in used)
            if value:
                sums.append(float(value))
    n = len(sums)
    denom = len(annual)
    diff = float(sum(a - b for a, b in annual.values()) / denom)
    if n <= 16:
        results = [0.0]
        for value in sums:
            results = [prior - value for prior in results] + [prior + value for prior in results]
        results = [v / denom for v in results]
    else:
        rng = Random(260111)
        results = [diff]
        for _ in range(65535):
            signed = [v if rng.randrange(2) else -v for v in sums]
            results.append(sum(signed) / denom)
    return {"opening": float(sum(a for a, b in annual.values()) / denom),
            "closing": float(sum(b for a, b in annual.values()) / denom),
            "contrast": diff, "blocks": touched, "informative": n, "reference_size": len(results),
            "upper": sum(v >= diff - 1e-12 for v in results) / len(results),
            "lower": sum(v <= diff + 1e-12 for v in results) / len(results)}


def tally(rows):
    types = Counter((row[6], row[7]) for row in rows)
    return {"pairs": len(rows), "dates": len(set(row[0] for row in rows)),
            "rep_days": len(set((row[0], row[1]) for row in rows)),
            "repertoires": len(set(row[1] for row in rows)), "years": len(set(row[0][:4] for row in rows)),
            "clans": len(set(row[2] for row in rows)), "opening_only": types[True, False],
            "closing_only": types[False, True], "both": types[True, True], "neither": types[False, False]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    entries, linked, omissions = read(args.input)
    pairs = reconstruct(entries, omissions)
    output = tally(pairs)
    output["input_rows"] = len(entries) + omissions["date_or_year"] + omissions["missing_repertoire"]
    output["exclusions"] = {reason: count for reason, count in omissions.items() if count}
    output["primary"] = ref = reference(year_means(pairs, 6), linked)
    represented = {row[2] for row in pairs}
    output["by_clan"] = {}
    output["omit_clan"] = {}
    for clan in represented:
        this_clan = [row for row in pairs if row[2] == clan]
        output["by_clan"][clan] = tally(this_clan) | {"contrast": difference(this_clan)}
        output["omit_clan"][clan] = difference([row for row in pairs if row[2] != clan])
    output["omit_year"] = {year: difference([row for row in pairs if not row[0].startswith(year)])
                           for year in {row[0][:4] for row in pairs}}
    agreed = [row for row in pairs if row[-1]]
    output["corroborated"] = tally(agreed) | {"contrast": difference(agreed)}
    output["wide_contrast"] = difference(pairs, 8)
    counts = Counter(row[0] for row in pairs)
    largest = sorted(counts, key=lambda day: (counts[day] * -1, day))[0] if counts else None
    output["omit_largest_date"] = {"pairs_removed": counts[largest],
                                  "contrast": difference([row for row in pairs if row[0] != largest])}
    output["pair_digest"] = sha256(json.dumps(pairs, separators=(",", ":")).encode()).hexdigest()
    output["verdict"] = "UNRESOLVED"
    sensitivities = [difference(agreed), output["omit_largest_date"]["contrast"]]
    sensitivities.extend(output["omit_clan"].values())
    sensitivities.extend(output["omit_year"].values())
    if ref and ref["informative"] >= 10:
        for side, threshold, label in [(1, "upper", "OPENING_EXCESS"), (-1, "lower", "CLOSING_EXCESS")]:
            if (side * ref["contrast"] > 0 and ref[threshold] <= .05
                    and all(v is not None and side * v > 0 for v in sensitivities)):
                output["verdict"] = label
    print(json.dumps(output, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
