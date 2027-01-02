"""Score the registered tempo and rhythm comparison on three pinned catalogues."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import date
import hashlib
import json
import math
import os
from pathlib import Path

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np


SEED = 20261226
SOURCES = {
    "S02": ("96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
            "date", "clan_name", "coda_type", "nclicks"),
    "S01": ("53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
            "Date", "Unit", "CodaType", "nClicks"),
    "S782M": ("67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
              "date", "date", "codatype", "nclicks"),
}
LEGACY_UNEVEN = {
    "S02": (90, 206, 4538, -.3213),
    "S01": (55, 71, 3931, .1630),
    "S782M": (52, 95, 2261, -.1946),
}


@dataclass
class Row:
    number: int
    day: str
    group: str
    type: str
    gaps: np.ndarray
    strict_day: str | None
    strict_count: bool


@dataclass
class Cell:
    key: tuple
    row_numbers: list
    form: tuple
    gaps: np.ndarray
    rank: float
    values: np.ndarray


def parse_day(raw, source, strict):
    pieces = raw.split("-" if source == "S02" or source == "S01" and "-" in raw else "/")
    try:
        if len(pieces) != 3 or (source == "S02" and not all(p.isdigit() for p in pieces)):
            return None
        a, b, c = map(int, pieces)
    except ValueError:
        return None
    if source == "S02" or source == "S01" and len(pieces[0]) == 4:
        year, month, day = a, b, c
        if strict and len(pieces[0]) != 4:
            return None
    else:
        year, month, day = c, a, b
        if source == "S01" and (strict or not (b > 12 and a <= 12)):
            month, day = b, a
        if year < 100:
            if strict and source == "S01":
                return None
            year += 1900 if year >= 70 else 2000
    if strict:
        try:
            return date(year, month, day).isoformat()
        except ValueError:
            return None
    if 1900 <= year <= 2100 and 1 <= month <= 12 and 1 <= day <= 31:
        return f"{year:04d}-{month:02d}-{day:02d}"
    return None


def read_rows(path, source):
    digest, date_col, group_col, type_col, count_col = SOURCES[source]
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"{source}: bad SHA-256 for {path}")
    rows, ledger = [], {}
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for number, record in enumerate(csv.DictReader(handle), 1):
            raw_date = record[date_col].strip()
            day = parse_day(raw_date, source, False)
            kind = record[type_col].strip()
            if source == "S782M" and record["codacontam"].strip().lower() != "clean":
                ledger[number] = "not clean"
                continue
            if not day or kind.upper() in {"", "NA", "NAN", "#N/A"} or "NOISE" in kind.upper():
                ledger[number] = "legacy date or type"
                continue
            try:
                declared = float(record[count_col])
                count = int(declared)
                if count < 4:
                    raise ValueError
                gaps = [float(record[f"ICI{i}"]) for i in range(1, count)]
                if not all(math.isfinite(g) and g > 0 for g in gaps):
                    raise ValueError
            except (ValueError, OverflowError, KeyError, TypeError):
                ledger[number] = "legacy count or intervals"
                continue
            strict_day = parse_day(raw_date, source, True)
            if source == "S02" and record["year"].strip() != day[:4] and number == 19263:
                strict_day = None
            group = day if source == "S782M" else record[group_col].strip() or day
            rows.append(Row(number, day, group, kind,
                            np.log(gaps), strict_day, declared == count))
    return rows, ledger


def ranks(values):
    order = np.argsort(values, kind="stable")
    ordered = values[order]
    cuts = np.r_[0, np.flatnonzero(np.diff(ordered)) + 1, len(values)]
    rank = np.empty(len(values))
    rank[order] = np.repeat((cuts[:-1] + cuts[1:] - 1) / 2, np.diff(cuts))
    return rank


def correlation(x, y):
    if np.ptp(x) == 0 or np.ptp(y) == 0:
        return None
    x = x - x.mean()
    y = y - y.mean()
    return float((x @ y) / math.sqrt((x @ x) * (y @ y)))


def spread(gaps):
    # Match the parent operation order, including how ties in sample SD arise.
    tempo = np.array([row.mean() for row in gaps])
    shape = np.array([row.std(ddof=1) for row in gaps])
    return tempo, shape


def key_of(row, strict=False):
    day = row.strict_day if strict else row.day
    group = day if row.group == row.day else row.group
    return day, group, row.type, len(row.gaps)


def group_rows(rows, strict=False):
    groups = defaultdict(list)
    for row in rows:
        groups[key_of(row, strict)].append(row)
    return groups


def legacy(rows):
    type_sd = defaultdict(list)
    for row in rows:
        type_sd[row.type].append(row.gaps.std(ddof=1))
    is_uneven = {kind: np.median(values) >= .25 for kind, values in type_sd.items()}
    stats = {False: defaultdict(list), True: defaultdict(list)}
    membership = set()
    for key, group in group_rows(rows).items():
        if len(group) < 10:
            continue
        tempo, shape = spread([row.gaps for row in group])
        r = correlation(ranks(tempo), ranks(shape))
        if r is not None:
            stats[is_uneven[key[2]]][key[0]].append((len(group), r))
            membership.update(row.number for row in group)
    summaries = {}
    for cls, days in stats.items():
        summaries["uneven" if cls else "even"] = [
            len(days), sum(map(len, days.values())),
            sum(size for values in days.values() for size, _ in values),
            float(np.mean([np.mean([r for _, r in values]) for values in days.values()])),
        ]
    return summaries, set(stats[False]) | set(stats[True]), membership


def components(gaps, long):
    short = sorted(set(range(gaps.shape[1])) - set(long))
    a = len(long) / gaps.shape[1]
    tempo = gaps.mean(axis=1)
    variance = gaps.var(axis=1)
    if np.ptp(tempo) == 0 or np.ptp(variance) == 0:
        return None
    contrast = gaps[:, long].mean(axis=1) - gaps[:, short].mean(axis=1)
    deviation = contrast - contrast.mean()
    within = a * gaps[:, long].var(axis=1) + (1 - a) * gaps[:, short].var(axis=1)
    terms = np.array([a * (1 - a) * 2 * contrast.mean() * deviation,
                      a * (1 - a) * deviation ** 2, within])
    centered = tempo - tempo.mean()
    denominator = np.linalg.norm(centered) * np.linalg.norm(variance - variance.mean())
    score = np.r_[correlation(tempo, variance), terms @ centered / denominator]
    if not math.isclose(score[0], math.fsum(score[1:]), abs_tol=1e-9):
        raise ArithmeticError("Timing contribution identity failed")
    return score


def build_cells(rows, allowed, legacy_rows, ledger):
    eligible = []
    for row in rows:
        if row.strict_day != row.day or not row.strict_count:
            ledger[row.number] = "strict calendar date or count"
        elif row.strict_day not in allowed:
            ledger[row.number] = "date outside reconstructed legacy scores"
        else:
            eligible.append(row)
    groups = group_rows(eligible, strict=True)
    references = defaultdict(dict)
    for (day, _, kind, m), group in groups.items():
        if len(group) >= 10:
            references[kind, m].setdefault(day, []).extend(row.gaps for row in group)
    templates = {}
    cells = []
    for key, group in sorted(groups.items()):
        day, _, kind, m = key
        reason = "fewer than ten codas"
        if len(group) >= 10:
            if (day, kind, m) not in templates:
                other = [gaps for ref_day, gaps in references[kind, m].items() if ref_day != day]
                template = None
                if len(other) >= 2 and sum(map(len, other)) >= 10:
                    ref = np.array([row for day_rows in other for row in day_rows])
                    t, sd = spread(ref)
                    median = np.median(ref - t[:, None], axis=0)
                    order = np.argsort(median)
                    cut = m - m // 2
                    if median[order[cut]] != median[order[cut - 1]]:
                        template = tuple(sorted(int(i) for i in order[cut:])), bool(np.median(sd) >= .25)
                templates[day, kind, m] = template
            template = templates[day, kind, m]
            reason = "unavailable reference template"
            if template is not None:
                long, uneven = template
                gaps = np.array([row.gaps for row in group])
                tempo, shape = spread(gaps)
                rank = correlation(ranks(tempo), ranks(shape))
                values = components(gaps, long)
                reason = "constant tempo or spread"
                if rank is not None and values is not None:
                    cells.append(Cell(key, [row.number for row in group],
                                      (m + 1, long, uneven), gaps, rank, values))
                    reason = "scored"
        for row in group:
            ledger[row.number] = reason
    return cells, Counter(ledger.values()), sorted(allowed), sorted(legacy_rows)


def form_name(form):
    clicks, long, uneven = form
    label = "uneven" if uneven else "even"
    return f"{clicks}:{','.join(str(i + 1) for i in long)}:{label}"


def weighted(cells):
    counts = Counter(c.key[0] for c in cells)
    return [(cell, 1 / counts[cell.key[0]]) for cell in cells]


def form_inventory(cells):
    forms = defaultdict(list)
    for cell, weight in weighted(cells):
        forms[cell.form].append((cell, weight))
    return {form: (len({c.key[0] for c, _ in members}),
                   len(members), sum(len(c.row_numbers) for c, _ in members),
                   math.fsum(w for _, w in members))
            for form, members in forms.items()}


def matrices(cells, support):
    days = sorted({c.key[0] for c in cells})
    index = {day: i for i, day in enumerate(days)}
    columns = {form: i for i, form in enumerate(support)}
    # Weight, Pearson and Spearman numerators, then three contribution numerators.
    data = np.zeros((len(days), len(support), 6))
    full = np.zeros((len(days), 6))
    for cell, weight in weighted(cells):
        row = np.r_[weight, cell.values[0] * weight, cell.rank * weight, cell.values[1:] * weight]
        full[index[cell.key[0]]] += row
        if cell.form in columns:
            data[index[cell.key[0]], columns[cell.form]] += row
    return days, data, full


def decompose(left, right):
    if len(left) == 0 or np.any(left[:, 0] == 0) or np.any(right[:, 0] == 0):
        return None
    p = left[:, 0] / left[:, 0].sum()
    q = right[:, 0] / right[:, 0].sum()
    a = left[:, 1:] / left[:, :1]
    b = right[:, 1:] / right[:, :1]
    difference = p @ a - q @ b
    composition = (p - q) @ ((a + b) / 2)
    residual = ((p + q) / 2) @ (a - b)
    if not np.allclose(difference, composition + residual, atol=1e-12):
        raise ArithmeticError("Composition identity failed")
    return {
        "supported": difference.tolist(), "composition": composition.tolist(),
        "residual": residual.tolist(), "left_share": p.tolist(), "right_share": q.tolist(),
        "left_mean": (p @ a).tolist(), "right_mean": (q @ b).tolist(),
        "common_left": (((p + q) / 2) @ a).tolist(),
        "common_right": (((p + q) / 2) @ b).tolist(),
    }


def bootstrap(left, right):
    rng = np.random.default_rng(SEED)
    scores = []
    misses = 0
    for _ in range(5000):
        a = left[rng.integers(len(left), size=len(left))].sum(axis=0)
        b = right[rng.integers(len(right), size=len(right))].sum(axis=0)
        result = decompose(a, b)
        if result is None:
            misses += 1
        else:
            scores.append(result["residual"][:2])
        if len(scores) == 4000:
            break
    interval = None
    if len(scores) == 4000 and misses / (4000 + misses) <= .05:
        interval = np.quantile(scores, [.025, .975], axis=0).T.tolist()
    return interval, misses


def compare(left, right, primary=False, bridge_ok=True):
    left_forms, right_forms = form_inventory(left), form_inventory(right)
    support = sorted(form for form in left_forms.keys() & right_forms.keys()
                     if all(inv[form][0] >= 8 and inv[form][2] >= 100
                            for inv in (left_forms, right_forms)))
    ld, lm, lf = matrices(left, support)
    rd, rm, rf = matrices(right, support)
    a, b = lm.sum(axis=0), rm.sum(axis=0)
    left_full = lf[:, 1:].mean(axis=0)
    right_full = rf[:, 1:].mean(axis=0)
    full = left_full - right_full
    output = {
        "left_inventory": {form_name(k): v for k, v in sorted(left_forms.items())},
        "right_inventory": {form_name(k): v for k, v in sorted(right_forms.items())},
        "full": full.tolist(), "full_left": left_full.tolist(), "full_right": right_full.tolist(),
        "support": [form_name(form) for form in support],
        "supported_weight": [float(a[:, 0].sum() / len(ld)), float(b[:, 0].sum() / len(rd))],
        "verdict": "inconclusive" if primary else "calibration",
    }
    fit = decompose(a, b)
    if fit is None:
        return output
    output.update(fit)
    output["restriction"] = (np.asarray(fit["supported"]) - full).tolist()
    output["residual_ci"], output["bootstrap_redraws"] = bootstrap(lm, rm)
    drops = []
    for side, dates, matrix, inventory, subset in (
        ("left", ld, lm, left_forms, left), ("right", rd, rm, right_forms, right)
    ):
        counts_by_day = Counter()
        for cell in subset:
            counts_by_day[cell.key[0], cell.form] += len(cell.row_numbers)
        date_counts = np.count_nonzero(matrix[:, :, 0], axis=0)
        for index, day in enumerate(dates):
            an = lm[np.arange(len(ld)) != index].sum(axis=0) if side == "left" else a
            bn = rm[np.arange(len(rd)) != index].sum(axis=0) if side == "right" else b
            result = decompose(an, bn)
            retained_dates = date_counts - (matrix[index, :, 0] != 0)
            lost = [form_name(f) for f, n in zip(support, retained_dates)
                    if n < 8 or inventory[f][2] - counts_by_day[day, f] < 100]
            drops.append([side, day, None if result is None else result["residual"][0], lost])
    with_result = [drop for drop in drops if drop[2] is not None]
    output["largest_omission"] = max(with_result, key=lambda row: abs(row[2] - fit["residual"][0])) if with_result else None
    output["omissions_with_support_loss"] = sum(bool(drop[3]) for drop in drops)
    ci = output["residual_ci"]
    if primary and bridge_ok and min(full[:2]) > 0 and fit["supported"][0] >= .10 and fit["supported"][1] > 0 and ci:
        lo, hi = ci[0]
        rank = fit["residual"][1]
        if lo >= -.10 and hi <= .10 and -.10 <= rank <= .10 and fit["composition"][0] >= .75 * fit["supported"][0]:
            output["verdict"] = "composition sufficient on common forms"
        elif lo > .10 and rank > .10 or hi < -.10 and rank < -.10:
            output["verdict"] = "composition alone contradicted on common forms"
    return output


def calibration_groups(source, cells):
    predicates = {"all": lambda c: True, "uneven": lambda c: c.form[2]}
    if source == "S01":
        predicates.update({
            "1+1+3 opening": lambda c: c.key[2] == "1+1+3" and c.form[:2] == (5, (0, 1)),
            "1+1+3 other": lambda c: c.key[2] == "1+1+3" and c.form[:2] != (5, (0, 1)),
            "other types": lambda c: c.key[2] != "1+1+3",
        })
    indices = {name: np.array([i for i, c in enumerate(cells) if pred(c)], dtype=int)
               for name, pred in predicates.items()}
    weights = np.array([w for _, w in weighted(cells)])
    return {name: (idx, weights[idx] / weights[idx].sum()) for name, idx in indices.items() if len(idx)}


def calibrate(source, cells):
    rng = np.random.default_rng(SEED)
    groups = calibration_groups(source, cells)
    observed = np.array([c.values for c in cells])
    simulated = {name: [] for name in groups}
    zero = 0
    for _ in range(499):
        scores = np.empty_like(observed)
        for i, cell in enumerate(cells):
            gaps = np.column_stack([rng.permutation(column) for column in cell.gaps.T])
            stats = components(gaps, cell.form[1])
            if stats is None:
                scores[i] = 0
                zero += 1
            else:
                scores[i] = stats
        for name, (idx, weights) in groups.items():
            simulated[name].append(weights @ scores[idx])
    result = {}
    for name, (idx, weights) in groups.items():
        observed_mean = weights @ observed[idx]
        null = np.quantile(simulated[name], [.025, .5, .975], axis=0).T
        days = np.array([cells[i].key[0] for i in idx])
        linear_omissions = []
        for day in sorted(set(days)):
            keep = days != day
            if np.any(keep):
                linear_omissions.append(float(weights[keep] @ observed[idx[keep], 1] / weights[keep].sum()))
        result[name] = {
            "linear_omit_one_range": [min(linear_omissions), max(linear_omissions)] if linear_omissions else None,
            "dates": len(set(days)), "cells": len(idx),
            "codas": sum(len(cells[i].row_numbers) for i in idx),
            "observed": observed_mean.tolist(), "null": null.tolist(),
        }
    return {"groups": result, "zero_shuffled_cells": zero}


def summaries(cells, index):
    groups = defaultdict(list)
    for cell, weight in weighted(cells):
        key = cell.key[0][:4] if index == "year" else cell.key[1]
        groups[key].append((cell, weight))
    return {key: [len({c.key[0] for c, _ in rows}), len(rows),
                  sum(len(c.row_numbers) for c, _ in rows),
                  (np.array([w for _, w in rows]) @ np.array([c.values for c, _ in rows])
                   / math.fsum(w for _, w in rows)).tolist()]
            for key, rows in sorted(groups.items())}


def self_test():
    # Columns are weight and weighted outcomes. Rates are 0 and 1 in both catalogues.
    a = np.array([[3., 0.], [1., 1.]])
    b = np.array([[1., 0.], [3., 3.]])
    fit = decompose(a, b)
    assert np.allclose(fit["composition"], [-.5]) and np.allclose(fit["residual"], [0])
    a[:, 1] += .1 * a[:, 0]
    fit = decompose(a, b)
    assert np.allclose(fit["residual"], [.1])
    gaps = np.array([[.1, .2, -.2, -.4], [.1, .5, -.2, -.3], [.8, .9, -.1, -.3]])
    assert components(gaps, (0, 1))[1] > 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pacific", type=Path)
    parser.add_argument("dominica", type=Path)
    parser.add_argument("mediterranean", type=Path)
    parser.add_argument("--cases", type=Path, help="optional private JSON row ledger")
    args = parser.parse_args()
    self_test()
    cases, cohorts, report = {}, {}, {"catalogues": {}}
    for source, path in zip(SOURCES, (args.pacific, args.dominica, args.mediterranean)):
        rows, ledger = read_rows(path, source)
        bridge, dates, legacy_rows = legacy(rows)
        expected = LEGACY_UNEVEN[source]
        if tuple(bridge["uneven"][:3]) != expected[:3] or abs(bridge["uneven"][3] - expected[3]) >= .000051:
            raise ValueError(f"{source}: legacy mismatch {bridge['uneven']} vs {expected}")
        cells, reasons, day_list, legacy_ids = build_cells(rows, dates, legacy_rows, ledger)
        cohorts[source] = cells
        report["catalogues"][source] = {"legacy": bridge, "exclusions": reasons}
        cases[source] = {
            "rows": ledger, "legacy_dates": day_list, "legacy_rows": legacy_ids,
            "cells": [{"key": c.key, "rows": c.row_numbers, "form": form_name(c.form),
                       "rank": c.rank, "values": c.values.tolist()} for c in cells],
        }
    report["comparisons"] = {}
    for rival in ("S02", "S782M"):
        for mode in ("uneven", "all"):
            left = [c for c in cohorts["S01"] if mode == "all" or c.form[2]]
            right = [c for c in cohorts[rival] if mode == "all" or c.form[2]]
            report["comparisons"][f"{rival} {mode}"] = compare(
                left, right, primary=rival == "S02" and mode == "uneven"
            )
    for source, cells in cohorts.items():
        report["catalogues"][source]["calibration"] = calibrate(source, cells)
        report["catalogues"][source]["years"] = summaries(cells, "year")
        if source == "S02":
            report["catalogues"][source]["clans"] = summaries(cells, "clan")
    if args.cases:
        args.cases.write_text(json.dumps({"sources": cases, "report": report}, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
