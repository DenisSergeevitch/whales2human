"""Frozen conditional co-documentation comparison, using only workbook Pix."""

import argparse
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from random import Random
from statistics import mean
from xml.etree import ElementTree
from zipfile import ZipFile


DIGEST = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
EPOCH = date(1899, 12, 30)


def read_rows(path):
    with ZipFile(path) as book:
        strings = ["".join(item.itertext()) for item in
                   ElementTree.fromstring(book.read("xl/sharedStrings.xml"))]
        sheet = ElementTree.fromstring(book.read("xl/worksheets/sheet1.xml"))
    headers = {}
    for row in sheet.findall(".//m:row", NS):
        cells = {}
        for cell in row:
            col = cell.get("r").rstrip("0123456789")
            kind = cell.get("t", "n")
            value = cell.findtext("m:v", "", NS)
            if kind == "s":
                value = strings[int(value)]
            elif kind == "inlineStr":
                value = "".join(cell.find("m:is", NS).itertext())
            cells[col] = (kind, value.strip())
        if not headers:
            headers = {col: value for col, (_, value) in cells.items()}
            required = {"Date", "TrueTime", "Encounter", "Cluster", "Organization", "Class", "IDN", "Part"}
            if not required.issubset(headers.values()):
                raise ValueError(f"missing Pix fields: {required - headers.values()}")
        else:
            yield int(row.get("r")), {headers[col]: value for col, value in cells.items() if col in headers}


def numeric(field):
    if field[0] != "n":
        return None
    try:
        value = Decimal(field[1])
        return value if value.is_finite() else None
    except InvalidOperation:
        return None


def positive_int(field, allow_text=True):
    if allow_text and field[0] != "n":
        value = field[1]
        return int(value) or None if value.isascii() and value.isdecimal() else None
    value = numeric(field)
    if value is not None and value > 0 and value == value.to_integral_value():
        return int(value)
    return None


def allowed_campaign(day, organizations):
    if (day == date(2009, 3, 18) or day == date(2010, 3, 5)
            or date(2010, 2, 3) <= day <= date(2010, 2, 11)
            or date(2015, 2, 1) <= day <= date(2015, 3, 31)
            or day == date(2016, 4, 10)):
        return False
    return (2005 <= day.year <= 2012 and organizations == {"DAL"}
            or 2014 <= day.year <= 2016 and organizations == {"AU"})


def encounter_rows(path, flow):
    empty = ("", "")
    organizations = defaultdict(set)
    grouped = defaultdict(list)
    for row_id, fields in read_rows(path):
        flow["workbook_rows"] += 1
        serial = positive_int(fields.get("Date", empty), allow_text=False)
        if serial is None:
            flow["invalid_date_rows"] += 1
            continue
        day = EPOCH + timedelta(days=serial)
        organization = fields.get("Organization", empty)[1]
        if organization:
            organizations[day].add(organization)
        encounter = positive_int(fields.get("Encounter", empty))
        cluster = positive_int(fields.get("Cluster", empty))
        clock = numeric(fields.get("TrueTime", empty))
        if not encounter or not cluster or clock is None or not 0 <= clock < 1:
            flow["invalid_frame_rows"] += 1
            continue
        second = int((clock * 86400).to_integral_value(rounding=ROUND_HALF_UP))
        if second == 86400:
            flow["invalid_frame_rows"] += 1
            continue
        identity = positive_int(fields.get("IDN", empty))
        part = fields.get("Part", empty)[1].upper()
        if (identity == 9999 or not fields.get("Class", empty)[1].upper().startswith("A")
                or part in {"", "BLANK", "NOPIC"}):
            identity = None
        grouped[day, encounter].append((second, row_id, cluster, identity))
    for key, rows in sorted(grouped.items()):
        if not allowed_campaign(key[0], organizations[key[0]]):
            flow["campaign_or_fault_encounters"] += 1
            continue
        yield key, rows


def shared(left, right):
    return bool({mark[2] for mark in left}.intersection(mark[2] for mark in right))


def split_marks(rows):
    previous = {}
    seen = set()
    for second, row_id, label, identity in sorted(rows):
        last, first = previous.get(label, (second, second))
        if second - last > 7200:
            first = second
        previous[label] = (second, first)
        cluster = (label, first)
        mark_key = (cluster, second, identity)
        if identity and mark_key not in seen:
            seen.add(mark_key)
            yield identity, (second, row_id, cluster)


def panels(rows):
    origin = min(row[0] for row in rows)
    all_marks = defaultdict(list)
    early = defaultdict(list)
    later = defaultdict(list)
    for identity, mark in split_marks(rows):
        all_marks[identity].append(mark)
        second, _, (_, cluster_start) = mark
        if second < origin + 3600:
            early[identity].append(mark)
        if origin + 3900 <= cluster_start <= second < origin + 14400:
            later[identity].append(mark)
    return all_marks, early, later


def eligible_return(later, a, b):
    return any(abs(am[0] - bm[0]) <= 1800
               for am in later.get(a, []) for bm in later.get(b, []))


def mark_band(count):
    return 1 if count == 1 else 2 if count < 4 else 3


def coverage(early, a, b, alternative):
    return (len(early), shared(early[a], early[b]),
            tuple(mark_band(len(early[identity])) for identity in (a, b, alternative)),
            max(3, sum(map(len, early.values())).bit_length()))


def older_pairs(prior, encounters):
    for key, marks in encounters:
        for a, b in combinations(sorted(marks), 2):
            hit = shared(marks[a], marks[b])
            for focal, partner in ((a, b), (b, a)):
                prior[focal][partner].append((key, hit))


def prior_choices(history, b):
    ranking = {identity: Fraction(sum(hit for _, hit in encounters), len(encounters))
               for identity, encounters in history.items()
               if identity != b and len(encounters) >= 3}
    leaders = [identity for identity, affinity in ranking.items() if affinity >= Fraction(1, 2)]
    if not leaders:
        return None, {}
    c = min(leaders, key=lambda identity: (-ranking[identity], -len(history[identity]), identity))
    c_count = len(history[c])
    weaker = {identity: affinity for identity, affinity in ranking.items()
              if ranking[c] - affinity >= Fraction(1, 5)
              and c_count <= 2 * len(history[identity]) <= 4 * c_count}
    return c, weaker


def match_dyad(a, b, c, weaker, history, opportunities, flow):
    c_cases = []
    d_cases = defaultdict(list)
    for key, (_, early, later) in opportunities:
        if c in early:
            exposure = coverage(early, a, b, c)
            role = "c"
        else:
            photographed = weaker.keys() & early.keys()
            if not photographed:
                flow["no_alternative"] += 1
                continue
            role = "d"
        flow[f"{role}_early"] += 1
        if not eligible_return(later, a, b):
            flow[f"{role}_unsupported"] += 1
            continue
        if role == "c":
            c_cases.append((key, early, exposure))
        else:
            for d in photographed:
                d_cases[coverage(early, a, b, d)].append((key, d))
    edges = []
    for ckey, early, signature in c_cases:
        for dkey, d in d_cases[signature]:
            day_gap = abs((ckey[0] - dkey[0]).days)
            if d not in early and 0 < day_gap <= 60:
                edges.append((day_gap, abs(len(history[c]) - len(history[d])),
                              -weaker[d], d, ckey, dkey))
    used = set()
    for _, _, _, d, ckey, dkey in sorted(edges):
        if ckey in used or dkey in used:
            continue
        used.update((ckey, dkey))
        yield a, b, c, d, ckey, dkey
    flow["unmatched_c"] += len(c_cases) - len(used) // 2
    flow["unmatched_d"] += len({key for records in d_cases.values() for key, _ in records}) - len(used) // 2


def match_all(encounters, flow):
    seasons = defaultdict(dict)
    for key, panel in encounters.items():
        seasons[key[0].year][key] = panel
    history = defaultdict(lambda: defaultdict(list))
    campaign = None
    for season, records in sorted(seasons.items()):
        current_campaign = season < 2013
        if current_campaign != campaign:
            history.clear()
            campaign = current_campaign
        opportunities = defaultdict(list)
        for key, panel in records.items():
            _, early, _ = panel
            for a, b in combinations(sorted(early), 2):
                opportunities[a, b].append((key, panel))
                opportunities[b, a].append((key, panel))
        for (a, b), cases in sorted(opportunities.items()):
            prior = history[a]
            if len(prior[b]) < 3:
                flow["insufficient_ab_history"] += len(cases)
                continue
            c, weaker = prior_choices(prior, b)
            if not weaker:
                flow["no_historical_alternatives"] += len(cases)
                continue
            for match in match_dyad(a, b, c, weaker, prior, cases, flow):
                provenance = {str(x): prior[x][:] for x in (b, c, match[3])}
                yield match, provenance
        older_pairs(history, [(key, panel[0]) for key, panel in records.items()])


def weights_for(cases):
    counts = Counter((row[4][0], row[5][0]) for row in cases)
    date_pairs = Counter(c.year for c, _ in counts)
    return [Fraction(1, len(date_pairs) * date_pairs[row[4][0].year] * counts[row[4][0], row[5][0]])
            for row in cases]


def estimate(cases):
    if not cases:
        return None
    weights = weights_for(cases)
    arm_c = sum(weight * row[6] for weight, row in zip(weights, cases))
    arm_d = sum(weight * row[7] for weight, row in zip(weights, cases))
    return tuple(float(value) for value in (arm_c, arm_d, arm_d - arm_c))


def interval(season_rates):
    if not season_rates:
        return None
    rng = Random(9757)
    draws = [[] for _ in range(3)]
    for _ in range(10000):
        draw = rng.choices(season_rates, k=len(season_rates))
        for sample, values in zip(draws, zip(*draw)):
            sample.append(mean(values))

    def percentile(sample, fraction):
        index = (len(sample) - 1) * fraction
        low = int(index)
        return sample[low] + (index - low) * (sample[low + 1] - sample[low])

    return [(percentile(sorted(sample), .025), percentile(sorted(sample), .975)) for sample in draws]


def summarise(cases):
    dates = {key[0] for row in cases for key in row[4:6]}
    encounters = {key for row in cases for key in row[4:6]}
    dyads = {tuple(sorted(row[:2])) for row in cases}
    ids = {identity for row in cases for identity in row[:4]}
    years = sorted({day.year for day in dates})
    by_year = {year: [row for row in cases if row[4][0].year == year] for year in years}
    rates = estimate(cases)
    ranges = interval([estimate(rows) for rows in by_year.values()])
    date_weights = Counter()
    dyad_weights = Counter()
    for weight, row in zip(weights_for(cases), cases):
        for key in row[4:6]:
            date_weights[key[0]] += weight
        dyad_weights[tuple(sorted(row[:2]))] += weight
    deletions = []
    for year in years:
        deletions.append(estimate([row for row in cases if row[4][0].year != year]))
    if dates:
        dominant_date = min(dates, key=lambda key: (-date_weights[key], key))
        dominant_dyad = min(dyads, key=lambda key: (-dyad_weights[key], key))
        deletions += [
            estimate([row for row in cases if dominant_date not in (row[4][0], row[5][0])]),
            estimate([row for row in cases if tuple(sorted(row[:2])) != dominant_dyad]),
        ]
    verdict = "unresolved"
    if len(dates) < 12 or len(years) < 4 or len(dyads) < 8:
        verdict = "coverage_only"
    elif rates[2] >= .10 and ranges[2][0] > 0 and all(item and item[2] > 0 for item in deletions):
        verdict = "supports"
    elif ranges[2][1] <= 0:
        verdict = "rejects_direction"
    return {
        "matches": len(cases), "dates": len(dates), "encounters": len(encounters), "dyads": len(dyads),
        "whales": len(ids), "seasons": len(years), "rates_c_d_difference": rates,
        "intervals": ranges, "raw_hits_c_d": [sum(row[index] for row in cases) for index in (6, 7)],
        "by_season": {year: [len(rows), estimate(rows)] for year, rows in by_year.items()},
        "leave_one_season": deletions[:len(years)], "remove_dominant_date_dyad": deletions[len(years):],
        "identical_other_roster": [sum(row[8] for row in cases), estimate([row for row in cases if row[8]])],
        "verdict": verdict,
    }


def self_test():
    # Synthetic equal early efforts and identical A-B early association with different substitutions.
    early = {1: [(1, 1, (1, 1))], 2: [(2, 2, (1, 1))], 3: [(3, 3, (2, 3))]}
    other = {identity if identity != 3 else 4: marks for identity, marks in early.items()}
    assert coverage(early, 1, 2, 3) == coverage(other, 1, 2, 4)
    assert set(early) != set(other)
    prefix = [(0, 1, 3, 1), (1, 2, 3, 2), (2, 3, 4, 3)]
    continued = [(3900, 5, 3, 1), (3901, 6, 3, 2)]
    separate = [(4010, 7, 7, 1), (4025, 8, 8, 2)]
    together = [(4010, 7, 7, 1), (4025, 8, 7, 2)]
    assert panels(prefix + [prefix[0]]) == panels(prefix)
    assert not eligible_return(panels(prefix + continued)[2], 1, 2)
    assert not eligible_return(panels(prefix + separate[:1])[2], 1, 2)
    later_c = panels(prefix + separate)[2]
    later_d = panels(prefix + together)[2]
    assert eligible_return(later_c, 1, 2) and eligible_return(later_d, 1, 2)
    assert not shared(later_c[1], later_c[2]) and shared(later_d[1], later_d[2])
    assert tuple(shared(panel[1], panel[2]) for panel in (later_d, later_d)) == (True, True)
    print("SYNTHETIC PASS: substituted and equal endpoints, duplicate and return guards")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("workbook", type=Path, nargs="?")
    parser.add_argument("--cases", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.workbook or sha256(args.workbook.read_bytes()).hexdigest() != DIGEST:
        parser.error("expected hash-pinned Pix workbook")
    flow = Counter()
    encounters = {key: panels(rows) for key, rows in encounter_rows(args.workbook, flow)}
    flow["retained_encounters"] = len(encounters)
    matches = list(match_all(encounters, flow))
    print("ASCERTAINMENT", json.dumps(flow, sort_keys=True), flush=True)
    cases = []
    for (a, b, c, d, ckey, dkey), _ in matches:
        _, ec, lc = encounters[ckey]
        _, ed, ld = encounters[dkey]
        cases.append((a, b, c, d, ckey, dkey, shared(lc[a], lc[b]), shared(ld[a], ld[b]),
                      ec.keys() - {c} == ed.keys() - {d}))
    if args.cases:
        private = []
        for row, weight, (_, prior) in zip(cases, weights_for(cases), matches):
            marks = {}
            for tag, key in zip(("c", "d"), row[4:6]):
                _, early, later = encounters[key]
                marks[tag] = {"early": early, "late": {a: later[a] for a in row[:2]}}
            history = {
                partner: [(key, hit, {identity: encounters[key][0][identity]
                                      for identity in (row[0], int(partner))}) for key, hit in entries]
                for partner, entries in prior.items()
            }
            private.append({"case": row, "weight": str(weight), "prior": history, "marks": marks})
        args.cases.write_text(json.dumps(private, default=str, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("RESULT", json.dumps(summarise(cases), sort_keys=True))


if __name__ == "__main__":
    main()
