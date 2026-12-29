"""Independently verify opportunities and scores against an optional case list."""
import argparse
import csv
import hashlib
import itertools
import json
import math
import random
import re
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal
from pathlib import Path


def avg(seq):
    seq = list(seq)
    return math.fsum(seq) / len(seq)


def profile_mean(seq):
    return tuple(avg(component) for component in zip(*seq))


def date_for(row):
    if any(not row[k].isdigit() for k in ("year", "month", "day")):
        return None
    try:
        return date(int(row["year"]), int(row["month"]), int(row["day"]))
    except ValueError:
        return None


def read(path, case_data):
    if hashlib.sha256(path.read_bytes()).hexdigest() != "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71":
        raise ValueError("Incorrect analyzed-codas release")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = dict(enumerate(csv.DictReader(stream), 2))
    marks, locations = {}, defaultdict(set)
    for i, row in rows.items():
        day = date_for(row)
        if day:
            locations[day].add(row["loc"])
        count = int(row["nclicks"])
        if not (day and 3 <= count <= 10 and all(row[k] for k in ("loc", "grpvar", "file", "codatype"))):
            continue
        gaps = tuple(Decimal(row[f"ICI{j}"] or "NaN") for j in range(1, count))
        if all(x.is_finite() and x > 0 for x in gaps):
            marks[i] = day, gaps

    inventories = []
    for four, threshold in ((False, 1), (True, 2)):
        mult = Counter((day, rows[i]["loc"], gaps) for i, (day, gaps) in marks.items()
                       if not four or len(gaps) == 3)
        labels = defaultdict(Counter)
        for i, (day, gaps) in marks.items():
            row = rows[i]
            if (not four or (len(gaps) == 3 and row["codacontam"] == "clean")) and mult[day, row["loc"], gaps] == 1:
                labels[day, row["loc"], row["grpvar"]][row["file"], row["codatype"], len(gaps)] += 1
        supported = set()
        for (day, _, _), freq in labels.items():
            by_type = defaultdict(list)
            for (file, label, count), n in freq.items():
                if n >= threshold:
                    by_type[label, count].append(file)
            pair_counts = Counter(p for fs in by_type.values() for p in itertools.combinations(sorted(fs), 2))
            if max(pair_counts.values(), default=0) >= 2:
                supported.add(day)
        inventories.append(supported)
    assert [len(days) for days in inventories] == [57, 22]
    assert [[d.isoformat() for d in sorted(days)] for days in inventories] == case_data["prior_dates"]
    allowed = set.union(*inventories)
    duplicates = Counter((day, rows[i]["loc"], gaps) for i, (day, gaps) in marks.items() if len(gaps) == 3)
    selected = {}
    for i, (day, gaps) in marks.items():
        row = rows[i]
        area, label = row["loc"], row["codatype"].strip()
        if (day not in allowed or area not in ("HEL", "BAL") or {"HEL", "BAL"} <= locations[day]
                or len(gaps) != 3 or duplicates[day, area, gaps] != 1
                or label.upper() in ("", "NA", "NAN", "#N/A") or row["codacontam"].strip().lower() != "clean"):
            continue
        g = [float(x) for x in gaps]
        a, b, c = (math.log(g[0] / g[1]), math.log(g[1] / g[2]), math.log(g[2] / g[0]))
        shape = ((a-c)/3, (b-a)/3, (c-b)/3)
        band = math.floor(math.log(float(sum(gaps))) / math.log(1.15))
        selected[i] = (day, area, row["grpvar"], row["file"], (label, band), shape)
    assert set(selected) == set(case_data["eligible_rows"])
    return rows, selected


def merge(groups):
    components = []
    for group in groups:
        group = set(group)
        overlapping = [comp for comp in components if comp & group]
        components = [comp for comp in components if not comp & group]
        if group:
            components.append(group.union(*overlapping))
    return {item: tuple(sorted(comp)) for comp in components for item in comp}


def get_blocks(rows):
    allowed = set("Antikythira Bestend Casper Chromo Falasa Ippolyti Keri Kythira Lakon Palaio Pylos Veneti Zak Zakpylos Zante".split())
    east_groups, west_groups = defaultdict(set), defaultdict(set)
    west_days = set()
    for row in rows.values():
        day = date_for(row)
        if not day:
            continue
        rep = row["grpvar"]
        if row["loc"] == "HEL":
            tokens = set(re.findall(r"[A-Z][a-z]*", row["socunit"].strip().removesuffix("UNK"))) & allowed
            east_groups[day].update(tokens)
            if rep:
                east_groups[rep].update(tokens)
        if row["loc"] == "BAL":
            west_days.add(day)
            if rep:
                west_groups[rep].add(day)
    east = merge([{"Zak", "Zante", "Zakpylos", "Pylos"}, *east_groups.values()])
    chains = []
    for day in sorted(west_days):
        if not chains or (day - chains[-1][-1]).days > 30:
            chains.append([])
        chains[-1].append(day)
    west = merge([*chains, *west_groups.values()])
    return east, west, allowed


def primary(rows, selected, case_data):
    east, west, allowed = get_blocks(rows)
    hierarchy = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    key_meta = defaultdict(set)
    for i, (day, area, rep, file, stratum, shape) in selected.items():
        if day.month not in (7, 8):
            continue
        unit = rows[i]["socunit"].strip()
        tokens = re.findall(r"[A-Z][a-z]*", unit)
        if area == "HEL" and (not tokens or "".join(tokens) != unit or set(tokens) - allowed):
            continue
        block = east[tokens[0]] if area == "HEL" else tuple(d.isoformat() for d in west[day])
        hierarchy[area, block][day.year, stratum][day, rep, file].append(i)
        key_meta[area, block].add((day, rep))
    handle = {(*min(meta), block): (area, block) for (area, block), meta in key_meta.items()}
    east_keys, west_keys = (sorted(k for k, idn in handle.items() if idn[0] == area) for area in ("HEL", "BAL"))
    shared = {}
    for e, w in itertools.product(east_keys, west_keys):
        overlap = hierarchy[handle[e]].keys() & hierarchy[handle[w]].keys()
        if overlap:
            shared[e, w] = overlap

    # Exhaustive edge subsets are small on the pinned, registered input.
    for group_size in range(min(len(east_keys), len(west_keys)), -1, -1):
        feasible = [group for group in itertools.combinations(sorted(shared), group_size)
                    if all(len(set(side)) == group_size for side in zip(*group))]
        if feasible:
            break
    matching = min(feasible, key=lambda edges: (-sum(len(shared[edge]) for edge in edges), edges))
    assert len(shared) == case_data["summary"]["primary"]["candidate_edges"]
    observed = case_data["primary_pairs"]
    assert len(matching) == len(observed)

    def aggregate(file_groups):
        by_date = defaultdict(list)
        for (day, _, _), ids in file_groups.items():
            by_date[day].append(profile_mean(selected[i][-1] for i in ids))
        return profile_mean(profile_mean(v) for v in by_date.values())

    profiles = []
    for (e, w), record in zip(matching, observed):
        assert [e[0].isoformat(), e[1], list(e[2])] == record["east"]
        assert [w[0].isoformat(), w[1], list(w[2])] == record["west"]
        contrasts = defaultdict(list)
        cells = []
        for year, key in sorted(shared[e, w]):
            lhs, rhs = (hierarchy[handle[k]][year, key] for k in (e, w))
            cells.append([year, list(key), *[sorted(itertools.chain.from_iterable(side.values())) for side in (lhs, rhs)]])
            contrasts[key].append(tuple(x-y for x, y in zip(aggregate(lhs), aggregate(rhs))))
        assert cells == record["cells"]
        profiles.append({key: profile_mean(v) for key, v in contrasts.items()})

    def evaluate(signed, omit=-1):
        signed_profiles = [{k: tuple(sign*x for x in v) for k, v in pair.items()}
                           for pair, sign in zip(profiles, signed)]
        keys = set().union(*(p.keys() for p in signed_profiles))
        output = defaultdict(lambda: defaultdict(list))
        details = [[] for _ in signed_profiles]
        for key in sorted(keys):
            data = {i: p[key] for i, p in enumerate(signed_profiles) if i != omit and key in p}
            for i, held in data.items():
                count = len(data)-1
                if count < 2:
                    details[i].append([list(key), count, None])
                    continue
                cross = avg(math.fsum(a*b for a, b in zip(held, v)) for j, v in data.items() if i != j)
                value = .5 if abs(cross) <= 1e-12 else float(cross > 0)
                output[i][key[0]].append(value)
                details[i].append([list(key), count, value])
        return [avg(avg(group) for group in output[i].values()) for i in sorted(output)], details

    values, details = evaluate([1] * len(profiles))
    summary = case_data["summary"]["primary"]
    assert len(values) == summary["scored"]
    assert details == [row["strata"] for row in case_data["primary_details"]]
    if values:
        close(avg(values), summary["score"])
        close(avg(avg(evaluate(signs)[0]) >= avg(values)-1e-12
                  for signs in itertools.product((-1, 1), repeat=len(profiles))), summary["reference_tail"])
        for i, expected in enumerate(summary["omissions"]):
            omitted, _ = evaluate([1]*len(profiles), i)
            assert expected[0] == len(omitted)
            if omitted:
                close(avg(omitted), expected[1])
    return len(matching), len(values)


def close(a, b):
    if not math.isclose(a, b, rel_tol=1e-11, abs_tol=1e-12):
        raise AssertionError((a, b))


def local(selected, case_data):
    index = defaultdict(lambda: defaultdict(list))
    groups = defaultdict(set)
    for i, (day, area, rep, file, key, _) in selected.items():
        index[area, day, key][rep, file].append(i)
        groups[area, day].add(key)
    candidates = []
    for area in ("BAL", "HEL"):
        days = sorted(day for loc, day in groups if loc == area)
        for a, b in itertools.combinations(days, 2):
            if (a.year, (a.month-1)//3) != (b.year, (b.month-1)//3):
                continue
            offers = []
            for d, e in ((a, b), (b, a)):
                cases = {}
                for key in groups[area, d] & groups[area, e]:
                    own = index[area, d, key]
                    away = index[area, e, key]
                    for (rep, file), ids in own.items():
                        l = [tuple(v) for (r, f), v in own.items() if r == rep and f != file]
                        r = [tuple(v) for (other_rep, _), v in away.items() if other_rep != rep]
                        if l and r:
                            cases[tuple(ids)] = (key, set(l), set(r))
                if cases:
                    offers.append((d, cases))
            if offers:
                candidates.append(((-sum(len(c) for _, c in offers), (b-a).days, area, a, b), offers))
    assert len(candidates) == case_data["summary"]["local"]["candidate_pairs"]
    aggregate, seen = {}, set()
    observed = {(p["area"], p["first"], p["second"]): p for p in case_data["local_pairs"]}

    def loss(target_ids, donors):
        def centered_error(ref_ids):
            return avg(abs(avg(selected[i][-1][j] for i in target_ids)
                               - avg(selected[i][-1][j] for i in ref_ids)) for j in range(3))
        return avg(centered_error(inds) for inds in donors)

    for (_, _, area, a, b), offers in sorted(candidates):
        if a in seen or b in seen:
            continue
        seen.update((a, b))
        identity = area, a.isoformat(), b.isoformat()
        record = observed[identity]
        directions = []
        for (day, cases), written in zip(offers, record["sides"], strict=True):
            assert day.isoformat() == written["target_date"]
            assert set(cases) == {tuple(c["rows"]) for c in written["cases"]}
            errors = defaultdict(list)
            for case in written["cases"]:
                ids = tuple(case["rows"])
                key, own, away = cases[ids]
                assert own == {tuple(x) for x in case["local"]}
                assert away == {tuple(x) for x in case["remote"]}
                errors[key].append((loss(ids, own), loss(ids, away)))
                for computed, actual in zip(errors[key][-1], case["losses"]):
                    close(computed, actual)
            by_type = defaultdict(list)
            for (label, _), values in errors.items():
                by_type[label].append(profile_mean(values))
            directions.append(profile_mean(profile_mean(v) for v in by_type.values()))
        aggregate[identity] = profile_mean(directions)
    assert aggregate.keys() == observed.keys()
    values = [aggregate[key] for key in sorted(aggregate)]
    local_mean, away_mean = profile_mean(values)
    gains = [away-own for own, away in values]
    summary = case_data["summary"]["local"]
    for a, b in zip((local_mean, away_mean), summary["losses"]):
        close(a, b)
    close(avg(gains), summary["gain"])
    assert len(summary["omissions"]) == len(gains)
    for i, estimate in enumerate(summary["omissions"]):
        close(avg(gains[:i] + gains[i+1:]), estimate)
    rng = random.Random(2782)
    n = len(gains)
    resampled = sorted(avg(gains[rng.randrange(n)] for _ in gains) for _ in range(10000))
    close(resampled[249], summary["interval"][0])
    close(resampled[9749], summary["interval"][1])
    rng = random.Random(1782)
    orientations = (itertools.product((-1, 1), repeat=n) if n <= 16 else
                    ([rng.choice((-1, 1)) for _ in gains] for _ in range(10000)))
    tail = sum(avg(sign*g for sign, g in zip(signs, gains)) >= avg(gains)-1e-12 for signs in orientations)
    close(tail / 2**n if n <= 16 else (tail+1)/10001, summary["reference_tail"])
    return len(aggregate), local_mean, away_mean


def verify(path, cases):
    data = json.loads(cases.read_text(encoding="utf-8"))
    rows, selected = read(path, data)
    matched, scored = primary(rows, selected, data)
    pairs, own, remote = local(selected, data)
    print(f"Verified 57 and 22 published dates; {len(selected)} eligible calls.")
    print(f"Regional: {scored}/{matched} scored matched pairs. Insufficient.")
    print(f"Within area: {pairs} date pairs, {own:.8f} versus {remote:.8f}; gain {remote-own:.8f}.")
    print("Independent coverage, donor sets, held scores, and local resampling agree.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    if args.cases:
        verify(args.input, args.cases)
    else:
        with tempfile.TemporaryDirectory() as directory:
            cases = Path(directory) / "cases.json"
            subprocess.run([sys.executable, "-I", str(Path(__file__).with_name("score.py")),
                            str(args.input), "--cases", str(cases)], check=True,
                           stdout=subprocess.DEVNULL)
            verify(args.input, cases)


if __name__ == "__main__":
    main()
