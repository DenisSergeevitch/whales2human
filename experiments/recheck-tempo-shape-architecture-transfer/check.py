"""Independently reconstruct the fixed observations and additive comparisons."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date
from hashlib import sha256
import json
import math
import os
import random
from pathlib import Path
from statistics import median

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np


INPUTS = (
    ("S02", "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf"),
    ("S01", "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"),
    ("S782M", "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"),
)


def close(actual, expected):
    if not math.isclose(actual, expected, abs_tol=1e-9):
        raise AssertionError((actual, expected))


def pair(x, y):
    xbar, ybar = math.fsum(x) / len(x), math.fsum(y) / len(y)
    return math.fsum((a - xbar) * (b - ybar) for a, b in zip(x, y))


def pearson(x, y):
    denom = math.sqrt(pair(x, x) * pair(y, y))
    return pair(x, y) / denom if denom else None


def rank(x):
    count = Counter(x)
    first = 0
    mapping = {}
    for value in sorted(count):
        size = count[value]
        mapping[value] = first + (size - 1) / 2
        first += size
    return [mapping[value] for value in x]


def dates_from(raw, source):
    # Reconstruct the old permissive parser and the actual calendar separately.
    tokens = raw.replace("/", "-").split("-")
    if len(tokens) != 3:
        return None, None
    try:
        first, second, third = [int(token) for token in tokens]
    except ValueError:
        return None, None
    if source == "S02" and ("/" in raw or not all(token.isdigit() for token in tokens)):
        return None, None
    if source == "S782M" and "/" not in raw:
        return None, None
    if source == "S02" or source == "S01" and len(tokens[0]) == 4:
        old = first, second, third
        strict = old if len(tokens[0]) == 4 else None
    else:
        year = third + (1900 if third >= 70 else 2000) if third < 100 else third
        old = (year, second, first) if source == "S01" and not (second > 12 and first <= 12) else (year, first, second)
        strict = ((year, second, first) if third >= 100 else None) if source == "S01" else old
    legacy = None
    if 1900 <= old[0] <= 2100 and 1 <= old[1] <= 12 and 1 <= old[2] <= 31:
        legacy = f"{old[0]:04d}-{old[1]:02d}-{old[2]:02d}"
    try:
        actual = date(*strict).isoformat() if strict else None
    except ValueError:
        actual = None
    return legacy, actual


def decode(path, source, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"{source}: SHA-256 mismatch")
    ledger = {}
    records = []
    dates, types, counts = {
        "S01": ("Date", "CodaType", "nClicks"), "S02": ("date", "coda_type", "nclicks"),
        "S782M": ("date", "codatype", "nclicks"),
    }[source]
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for identity, row in enumerate(csv.DictReader(stream), 1):
            day, actual = dates_from(row[dates].strip(), source)
            kind = row[types].strip()
            group = day if source == "S782M" else row["Unit" if source == "S01" else "clan_name"].strip()
            if source == "S782M" and row["codacontam"].strip().casefold() != "clean":
                ledger[identity] = "not clean"
                continue
            if day is None or kind.casefold() in ("", "na", "nan", "#n/a") or "noise" in kind.casefold():
                ledger[identity] = "legacy date or type"
                continue
            try:
                n = float(row[counts])
                gap_count = int(n) - 1
                definition = [float(row["ICI" + str(j)]) for j in range(1, gap_count + 1)]
                if gap_count < 3 or not all(x > 0 and math.isfinite(x) for x in definition):
                    raise ValueError
            except (ValueError, OverflowError, KeyError, TypeError):
                ledger[identity] = "legacy count or intervals"
                continue
            if source == "S02" and day == "1986-06-03" and row["year"].strip() == "1987":
                actual = None
            logs = np.log(definition)
            # NumPy's log, mean, and sample SD preserve the published rank ties.
            records.append((identity, (day, group or day, kind, gap_count),
                            actual if n.is_integer() else None, logs, float(logs.mean()),
                            float(logs.std(ddof=1))))
    return records, ledger


def old_scores(groups):
    by_type = defaultdict(list)
    for key, members in groups.items():
        by_type[key[2]].extend(row[5] for row in members)
    per_day = defaultdict(list)
    kept = set()
    for key, members in groups.items():
        if len(members) < 10:
            continue
        rho = pearson(rank([row[4] for row in members]), rank([row[5] for row in members]))
        if rho is not None:
            uneven = median(by_type[key[2]]) >= .25
            per_day[uneven, key[0]].append((len(members), rho))
            kept.update(row[0] for row in members)
    result = {}
    for uneven in (False, True):
        days = [entries for (flag, _), entries in per_day.items() if flag == uneven]
        result["uneven" if uneven else "even"] = (
            len(days), sum(map(len, days)), sum(n for entries in days for n, _ in entries),
            math.fsum(math.fsum(score for _, score in entries) / len(entries)
                      for entries in days) / len(days),
        )
    return result, sorted({day for _, day in per_day}), sorted(kept)


def sample_stats(members, long):
    short = tuple(j for j in range(len(members[0][3])) if j not in long)
    tempos = [row[4] for row in members]
    variances = []
    distances, internal = [], []
    for row in members:
        values = row[3]
        tempo = row[4]
        variances.append(math.fsum((value - tempo)**2 for value in values) / len(values))
        long_mean = math.fsum(values[j] for j in long) / len(long)
        short_mean = math.fsum(values[j] for j in short) / len(short)
        distances.append(long_mean - short_mean)
        v_long = math.fsum((values[j] - long_mean)**2 for j in long)
        v_short = math.fsum((values[j] - short_mean)**2 for j in short)
        internal.append((v_long + v_short) / len(values))
    main = pearson(tempos, variances)
    rho = pearson(rank(tempos), rank([row[5] for row in members]))
    if main is None or rho is None:
        return None
    scale = len(long) * len(short) / (len(long) + len(short))**2
    mean_d = math.fsum(distances) / len(distances)
    denom = math.sqrt(pair(tempos, tempos) * pair(variances, variances))
    pieces = (2 * scale * mean_d * pair(tempos, distances) / denom,
              scale * pair(tempos, [(d - mean_d)**2 for d in distances]) / denom,
              pair(tempos, internal) / denom)
    close(main, math.fsum(pieces))
    return (main, rho, *pieces)


def reconstruct(records, ledger):
    all_groups, accepted = defaultdict(list), defaultdict(list)
    for record in records:
        all_groups[record[1]].append(record)
    bridge, allowed, kept = old_scores(all_groups)
    for record in records:
        number, key, actual, *_ = record
        if actual != key[0]:
            ledger[number] = "strict calendar date or count"
        elif actual not in allowed:
            ledger[number] = "date outside reconstructed legacy scores"
        else:
            accepted[key].append(record)
    by_family = defaultdict(list)
    for key, members in accepted.items():
        if len(members) >= 10:
            day, _, kind, m = key
            by_family[kind, m].extend(members)
    cells = {}
    for key, members in sorted(accepted.items()):
        day, _, kind, m = key
        numbers = [member[0] for member in members]
        if len(members) < 10:
            ledger.update(dict.fromkeys(numbers, "fewer than ten codas"))
            continue
        ref = [row for row in by_family[kind, m] if row[1][0] != day]
        if len(ref) < 10 or len({row[1][0] for row in ref}) < 2:
            ledger.update(dict.fromkeys(numbers, "unavailable reference template"))
            continue
        template = [median(row[3][j] - row[4] for row in ref) for j in range(m)]
        order = sorted(range(m), key=template.__getitem__, reverse=True)
        if template[order[m//2 - 1]] == template[order[m//2]]:
            ledger.update(dict.fromkeys(numbers, "unavailable reference template"))
            continue
        selected = tuple(sorted(order[:m//2]))
        uneven = median(row[5] for row in ref) >= .25
        components = sample_stats(members, selected)
        if components is None:
            ledger.update(dict.fromkeys(numbers, "constant tempo or spread"))
            continue
        ledger.update(dict.fromkeys(numbers, "scored"))
        label = f"{m+1}:{','.join(str(j+1) for j in selected)}:{'uneven' if uneven else 'even'}"
        cells[key] = (numbers, label, components)
    return bridge, allowed, kept, cells


def standardize(cells, mode):
    chosen = [(key[0], members, form, stats) for key, (members, form, stats) in cells.items()
              if mode == "all" or form.endswith(":uneven")]
    dates = Counter(day for day, *_ in chosen)
    by_form = defaultdict(list)
    for day, members, form, stats in chosen:
        by_form[form].append((day, len(members), 1 / dates[day], stats))
    return {
        form: (len({row[0] for row in rows}), len(rows), sum(row[1] for row in rows),
               math.fsum(row[2] for row in rows),
               [math.fsum(row[2] * row[3][j] for row in rows) for j in range(5)])
        for form, rows in by_form.items()
    }


def differences(left, right, mode, expected):
    a, b = standardize(left, mode), standardize(right, mode)
    support = sorted(key for key in a.keys() & b.keys()
                     if min(a[key][0], b[key][0]) >= 8 and min(a[key][2], b[key][2]) >= 100)
    if expected is not None:
        assert set(support) == set(expected["support"])
        for present, inventory_key in ((a, "left_inventory"), (b, "right_inventory")):
            assert set(present) == set(expected[inventory_key])
            for k, values in present.items():
                old = expected[inventory_key][k]
                assert list(values[:3]) == old[:3]
                close(values[3], old[3])
    for i in range(5):
        def mean(records, forms):
            return (math.fsum(records[key][4][i] for key in forms)
                    / math.fsum(records[key][3] for key in forms))
        full = mean(a, a) - mean(b, b)
        if expected is not None:
            close(full, expected["full"][i])
        if not support:
            continue
        mass_a = math.fsum(a[key][3] for key in support)
        mass_b = math.fsum(b[key][3] for key in support)
        supported = mean(a, support) - mean(b, support)
        cross_a = math.fsum(b[key][3] / mass_b * a[key][4][i] / a[key][3] for key in support)
        cross_b = math.fsum(a[key][3] / mass_a * b[key][4][i] / b[key][3] for key in support)
        residual = (supported + cross_a - cross_b) / 2
        composition = supported - residual
        if expected is not None:
            close(mass_a / math.fsum(r[3] for r in a.values()), expected["supported_weight"][0])
            close(mass_b / math.fsum(r[3] for r in b.values()), expected["supported_weight"][1])
            close(supported, expected["supported"][i])
            close(residual, expected["residual"][i])
            close(composition, expected["composition"][i])
        if i < 2:
            print(f"  {'Pearson' if i == 0 else 'Spearman'} full={full:+.6f} "
                  f"supported={supported:+.6f} C={composition:+.6f} R={residual:+.6f}")
    print(f"  {len(support)} supported forms")


def check_calibration(cells, source, expected):
    counts = Counter(key[0] for key in cells)
    groups = defaultdict(list)
    for key, (rows, form, stats) in cells.items():
        weight = 1 / counts[key[0]]
        value = [stats[0], *stats[2:]]
        info = (key[0], len(rows), weight, value)
        groups["all"].append(info)
        if form.endswith(":uneven"):
            groups["uneven"].append(info)
        if source == "S01":
            label = "other types"
            if key[2] == "1+1+3":
                label = "1+1+3 opening" if form.startswith("5:1,2:") else "1+1+3 other"
            groups[label].append(info)
    assert set(groups) == set(expected)
    for key, members in groups.items():
        targets = expected[key]
        assert (len({row[0] for row in members}), len(members), sum(row[1] for row in members)) == (
            targets["dates"], targets["cells"], targets["codas"])
        mass = math.fsum(row[2] for row in members)
        for i in range(4):
            close(math.fsum(row[2] * row[3][i] for row in members) / mass, targets["observed"][i])



def check_gap_null(records, cells):
    """Recalibrate the decisive Dominica component with a second random stream."""
    calls = {row[0]: row[3] for row in records}
    counts = Counter(key[0] for key in cells)
    opening = [(1 / counts[key[0]], np.asarray([calls[i] for i in numbers]))
               for key, (numbers, form, _) in cells.items()
               if key[2] == "1+1+3" and form.startswith("5:1,2:")]
    mass = math.fsum(weight for weight, _ in opening)
    rng = random.Random(20261226)
    estimates = []
    for _ in range(499):
        contributions = []
        for weight, original in opening:
            shape = original.shape
            difference = np.stack([rng.sample(list(original[:, j]), shape[0])
                                   for j in range(shape[1])], axis=1)
            time = difference.mean(axis=1)
            variance = difference.var(axis=1)
            contrast = (difference[:, 0] + difference[:, 1] - difference[:, 2] - difference[:, 3]) / 2
            scale = math.sqrt(pair(time, time) * pair(variance, variance))
            value = contrast.mean() * pair(time, contrast) / (2 * scale) if scale else 0
            contributions.append(weight * value)
        estimates.append(math.fsum(contributions) / mass)
    interval = np.quantile(estimates, [.025, .5, .975])
    print("S01 1+1+3 independently shuffled linear term", interval.tolist())
    return interval

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for parameter in ("pacific", "dominica", "mediterranean"):
        parser.add_argument(parameter, type=Path)
    parser.add_argument("--cases", type=Path, help="optional scorer ledger for exact matching")
    args = parser.parse_args()
    expected = json.loads(args.cases.read_text(encoding="utf-8")) if args.cases else None
    data = {}
    for (source, digest), path in zip(INPUTS, (args.pacific, args.dominica, args.mediterranean)):
        records, ledger = decode(path, source, digest)
        assert len(records) + len(ledger) > 0
        bridge, dates, kept, cells = reconstruct(records, ledger)
        if expected is not None:
            journal = expected["sources"][source]
            assert journal["legacy_dates"] == dates and journal["legacy_rows"] == kept
            assert {int(i): why for i, why in journal["rows"].items()} == ledger
            old = {tuple(cell["key"]): cell for cell in journal["cells"]}
            assert set(cells) == set(old)
            for key, (numbers, form, stats) in cells.items():
                baseline = old[key]
                assert numbers == baseline["rows"] and form == baseline["form"], key
                for value, reported in zip(stats, [baseline["values"][0], baseline["rank"], *baseline["values"][1:]]):
                    close(value, reported)
            cat = expected["report"]["catalogues"][source]
            for side, (n_days, n_cells, n_calls, rho) in bridge.items():
                assert [n_days, n_cells, n_calls] == cat["legacy"][side][:3]
                close(rho, cat["legacy"][side][3])
            check_calibration(cells, source, cat["calibration"]["groups"])
        if source == "S01":
            independently_shuffled = check_gap_null(records, cells)
            if expected is not None:
                opening = cat["calibration"]["groups"]["1+1+3 opening"]
                assert opening["observed"][1] > independently_shuffled[-1]
        data[source] = cells
        print(source, len(cells), "checked cells", "legacy", bridge)
    for source in ("S02", "S782M"):
        for mode in ("uneven", "all"):
            label = f"{source} {mode}"
            print(label)
            comparison = expected["report"]["comparisons"][label] if expected is not None else None
            differences(data["S01"], data[source], mode, comparison)
    print("PASS: second reconstruction of rows, forms, scores, and both decompositions")


if __name__ == "__main__":
    main()
