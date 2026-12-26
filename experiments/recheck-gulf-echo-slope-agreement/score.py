"""T-3117 frozen echo-path comparison. Read pinned local CSV files only."""

import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from datetime import date, timedelta
import hashlib
import json
from math import isfinite, log, log2
from pathlib import Path

import numpy as np


HASHES = {
    "listeners.csv": "8afddbdfb2eef8f40ba88d7572dd0d8e92b2422f71ad2b539fb05df1ecd5067d",
    "looks.csv": "68866c6853e9b85477cc7efdb8eccceb203e593d2c7e9deb4146ab2e86badd10",
}
DAY = 86400
WEEK = 7 * DAY


@dataclass(frozen=True)
class Pair:
    training: str
    encounter: str
    deployment: str
    time: float
    window: str
    call: str
    matching: tuple
    predictors: tuple
    slopes: tuple
    prior: tuple
    caller_echo: bool

    @property
    def week(self):
        return int(self.time // WEEK)

    @property
    def day(self):
        return int(self.time // DAY)

    @property
    def locator(self):
        return [self.encounter, self.deployment, self.time, self.window, self.call]


def csv_rows(folder, name):
    path = folder / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASHES[name]:
        raise ValueError(f"Unexpected input digest: {name}")
    with path.open(encoding="utf-8", newline="") as stream:
        yield from csv.DictReader(stream)


def number(value):
    try:
        return float(value)
    except (ValueError, TypeError):
        return float("nan")


def load_pairs(folder):
    rejected = {row["call"] for row in csv_rows(folder, "looks.csv") if row["eye"] == "not"}
    groups = defaultdict(list)
    counts = Counter()
    for row in csv_rows(folder, "listeners.csv"):
        counts["rows"] += 1
        training, window = row["training"], row["what"]
        tag = f"{training}:{window}"
        if training not in {"0", "1"}:
            raise ValueError(f"Unexpected training flag: {training!r}")
        if tag not in {"1:quiet", "0:bout", "0:quiet", "0:120 s before"}:
            counts["outside_panel"] += 1
            continue
        time = number(row["moment"])
        if not isfinite(time):
            raise ValueError("Nonfinite moment in admitted panel")
        counts[tag + ":rows"] += 1
        if row["deployment"] == "dep04_s9" and time >= 1585785600:
            counts[tag + ":archive_exclusion"] += 1
            continue
        lines = groups[training, row["encounter"], row["deployment"], time, window, row["call"]]
        fields = tuple(number(row[k]) for k in ("delay", "before", "strength", "last", "age"))
        if row["call"] in rejected:
            counts[tag + ":eye_not"] += 1
        elif not row["delay"]:
            counts[tag + ":no_line"] += 1
        elif row["own_ms"]:
            counts[tag + ":own_line"] += 1
        elif not all(map(isfinite, fields)) or fields[-1] <= 0:
            counts[tag + ":invalid_prior"] += 1
        else:
            delay, before, strength, last, age = fields
            lines.append(((delay, before, strength, last, log(age)),
                          number(row["way"]), bool(row["caller"])))
            counts[tag + ":prevalid_lines"] += 1

    pairs = []
    for key, lines in sorted(groups.items()):
        tag = f"{key[0]}:{key[4]}"
        counts[tag + ":moments"] += 1
        if len(lines) < 2:
            counts[tag + ":fewer_than_two"] += 1
            continue
        lines.sort(key=lambda line: line[0][0])
        low, high = lines[0], lines[-1]
        lo, hi = low[0], high[0]
        if lo[0] == lines[1][0][0] or hi[0] == lines[-2][0][0]:
            counts[tag + ":extreme_tie"] += 1
            continue
        separation = hi[0] - lo[0]
        if separation < 30:
            counts[tag + ":separation"] += 1
            continue
        count = log2(1 + len(lines))
        matching = (
            abs(lo[1] - hi[1]), (lo[1] + hi[1]) / 2, (abs(lo[1]) + abs(hi[1])) / 2,
            (lo[2] + hi[2]) / 2, (lo[3] + hi[3]) / 2, (lo[4] + hi[4]) / 2,
            (lo[0] + hi[0]) / 2, separation, count,
        )
        slopes = low[1], high[1]
        pairs.append(Pair(*key, matching, lo + hi + (count,), slopes,
                          (lo[1], hi[1]), low[2] and high[2]))
        counts[tag + ":pairs"] += 1
        if not all(map(isfinite, slopes)):
            counts[tag + ":missing_followup"] += 1
    return pairs, dict(counts)


def standardized(values, train, weights):
    mean = weights @ values[train]
    scale = np.sqrt(weights @ (values[train] - mean) ** 2)
    scale[scale < 1e-12] = 1
    return (values - mean) / scale


def positive(signals):
    return (np.sign(signals) + 1) / 2


def agreement(signs):
    return signs[..., 0] * signs[..., 1] + (1 - signs[..., 0]) * (1 - signs[..., 1])


def arm(signs):
    return np.r_[np.mean(agreement(signs)), signs.mean(axis=0)]


def design(pairs):
    match_features = np.asarray([p.matching for p in pairs])
    model_features = np.asarray([p.predictors for p in pairs])
    outcomes = np.asarray([p.slopes for p in pairs])
    prior_signs = positive(np.asarray([p.prior for p in pairs]))
    observed = np.isfinite(outcomes).all(axis=1)
    times = np.array([p.time for p in pairs])
    weeks = np.array([p.week for p in pairs])
    train_all = np.array([i for i, p in enumerate(pairs) if p.training == "1" and observed[i]])
    quiet = defaultdict(list)
    by_encounter = defaultdict(list)
    bouts = defaultdict(list)
    lead = {}
    bout_ids = set()
    for i, pair in enumerate(pairs):
        if pair.training == "1":
            continue
        by_encounter[pair.encounter].append(i)
        if pair.window == "quiet":
            quiet[pair.encounter, pair.deployment].append(i)
        elif pair.window == "bout":
            if pair.call in bout_ids:
                raise ValueError("Duplicate bout call ID")
            bout_ids.add(pair.call)
            bouts[pair.week].append(i)
        elif pair.window == "120 s before":
            if pair.call in lead:
                raise ValueError("Duplicate lead call ID")
            lead[pair.call] = i

    records, folds, unavailable = [], [], []
    skips = Counter()

    for week, indices in sorted(bouts.items()):
        encounters = {pairs[i].encounter for i in indices}
        held = [j for e in encounters for j in by_encounter[e]]
        train = train_all[
            (weeks[train_all] != week)
            & np.array([pairs[i].encounter not in encounters for i in train_all])
            & (np.min(np.abs(times[train_all, None] - times[held]), axis=1) > DAY)
        ]
        week_sizes = Counter(weeks[train])
        folds.append([week, len(indices), len(train), len(week_sizes), len(train_all) - len(train)])
        if len(train) < 50 or len(week_sizes) < 8:
            skips["unsupported_folds"] += 1
            continue
        weights = np.array([1 / week_sizes[w] for w in weeks[train]])
        weights /= weights.sum()
        match_z = standardized(match_features, train, weights)
        model_z = standardized(model_features, train, weights)
        matrix = np.column_stack((np.ones(len(pairs)), model_z))
        weighted_transpose = matrix[train].T * weights
        penalty = np.diag([0] + [0.1] * model_z.shape[1])
        coef = np.linalg.solve(
            weighted_transpose @ matrix[train] + penalty,
            weighted_transpose @ outcomes[train],
        )
        residual = outcomes - matrix @ coef
        signs = positive(residual)

        def compare(i):
            pair = pairs[i]

            def rank(j):
                delta = match_z[j] - match_z[i]
                return float(delta @ delta + 3 * delta[0] ** 2), times[j], pairs[j].call

            ranked = sorted(quiet[pair.encounter, pair.deployment], key=rank)
            distinct = {}
            for j in ranked:
                distinct.setdefault(times[j], j)
            matches = list(distinct.values())[:3]
            if len(matches) != 3:
                return None, "too_few_quiets"
            missing = [j for j in [i] + matches if not observed[j]]
            if missing:
                unavailable.append({
                    "opportunity": pair.locator,
                    "selected_quiet": [pairs[j].locator for j in matches],
                    "missing": [pairs[j].locator for j in missing],
                })
                return None, "missing_followup"
            summary = {
                "pair": arm(signs[[i]]),
                "quiet": arm(signs[matches]),
                "prior": float(agreement(prior_signs[i]) - agreement(prior_signs[matches]).mean()),
                "matches": matches,
                "exact_zeros": [int((residual[[i]] == 0).sum()), int((residual[matches] == 0).sum())],
                "distance": float(np.mean([rank(j)[0] ** 0.5 for j in matches])),
                "balance": float(match_features[matches, 0].mean() - match_features[i, 0]),
            }
            return summary, None

        for i in indices:
            bout, reason = compare(i)
            if reason:
                skips["bout_" + reason] += 1
                continue
            pair = pairs[i]
            j = lead.get(pair.call)
            prior = None
            if j is None:
                skips["lead_no_pair"] += 1
            elif (
                abs(times[j] + 120 - times[i]) > 0.0011
                or (pairs[j].encounter, pairs[j].deployment) != (pair.encounter, pair.deployment)
            ):
                skips["lead_mismatch"] += 1
            else:
                prior, reason = compare(j)
                if reason:
                    skips["lead_" + reason] += 1
            records.append((i, bout, prior))
    return records, folds, dict(skips), unavailable


def panel_rows(pairs, records, include_lead):
    rows = []
    for i, bout, lead in records:
        if include_lead and lead is None:
            continue
        pair = pairs[i]
        arms = [bout["pair"], bout["quiet"]]
        if include_lead:
            arms += [lead["pair"], lead["quiet"]]
        prior = bout["prior"] - lead["prior"] if include_lead else bout["prior"]
        rows.append((pair, np.array(arms), prior))
    return rows


def weekly_group(rows):
    grouped = defaultdict(list)
    for pair, arms, prior in rows:
        grouped[pair.week].append((arms, prior))
    return {w: np.mean([a for a, _ in group], axis=0) for w, group in sorted(grouped.items())}


def contrast(arms):
    signs = [1, -1] if len(arms) == 2 else [1, -1, -1, 1]
    return np.asarray(signs) @ arms[:, 0]


def components(rows):
    connected = defaultdict(set)
    by_encounter = defaultdict(set)
    for pair, _, _ in rows:
        by_encounter[pair.encounter].add(pair.week)
    for group in by_encounter.values():
        for week in group:
            connected[week].update(group)
    result = []
    while connected:
        seen = set()
        queue = [min(connected)]
        while queue:
            week = queue.pop()
            if week not in seen:
                seen.add(week)
                queue.extend(connected.pop(week) - seen)
        result.append(sorted(seen))
    return result


def iso_day(day):
    return (date(1970, 1, 1) + timedelta(days=day)).isoformat()


def summarize(rows):
    if not rows:
        return None
    weekly = weekly_group(rows)
    mean_arms = np.mean(list(weekly.values()), axis=0)
    low, high = mean_arms[:, 1:].T
    above_margins = mean_arms.copy()
    above_margins[:, 0] -= low * high + (1 - low) * (1 - high)
    week_groups = components(rows)
    week_counts = Counter(pair.week for pair, _, _ in rows)
    largest = min(week_groups, key=lambda g: (-sum(week_counts[w] for w in g), g[0]))
    drop = [arms for w, arms in weekly.items() if w not in largest]
    draws = np.random.default_rng(8701).integers(len(week_groups), size=(4999, len(week_groups)))
    group_sums = np.array([sum(contrast(weekly[w]) for w in g) for g in week_groups])
    group_sizes = np.array([len(g) for g in week_groups])
    bootstrap = group_sums[draws].sum(1) / group_sizes[draws].sum(1)
    encounters = sorted({pair.encounter for pair, _, _ in rows})
    drops = []
    for encounter in encounters:
        held = weekly_group([r for r in rows if r[0].encounter != encounter])
        if held:
            drops.append(float(contrast(np.mean(list(held.values()), axis=0))))
    prior_week = defaultdict(list)
    for pair, _, prior in rows:
        prior_week[pair.week].append(prior)
    return {
        "calls": len(rows),
        "encounters": len(encounters),
        "dates": [iso_day(d) for d in sorted({pair.day for pair, _, _ in rows})],
        "weeks": len(weekly),
        "deployments": len({pair.deployment for pair, _, _ in rows}),
        "arms_agreement_low_high": mean_arms.tolist(),
        "contrast": float(contrast(mean_arms)),
        "marginal_adjusted_contrast": float(contrast(above_margins)),
        "bootstrap_95": np.quantile(bootstrap, [0.025, 0.975]).tolist(),
        "bootstrap_components": week_groups,
        "largest_component": largest,
        "largest_component_calls": sum(week_counts[w] for w in largest),
        "without_largest_component": float(contrast(np.mean(drop, axis=0))) if drop else None,
        "leave_one_encounter_range": [min(drops), max(drops)] if drops else None,
        "prior_sign_placebo": float(np.mean([np.mean(v) for v in prior_week.values()])),
        "by_week": [[w, iso_day(w * 7), week_counts[w], float(contrast(arms))]
                    for w, arms in weekly.items()],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("--private-cases", type=Path)
    args = parser.parse_args()
    pairs, selection = load_pairs(args.input_dir)
    records, folds, skips, unavailable = design(pairs)
    primary = summarize(panel_rows(pairs, records, False))
    paired = summarize(panel_rows(pairs, records, True))
    if primary is None:
        raise ValueError("No scored bouts")
    matches = [
        [pairs[i].call, [pairs[j].time for j in bout["matches"]],
         [pairs[j].time for j in lead["matches"]] if lead else []]
        for i, bout, lead in records
    ]
    digest = hashlib.sha256(json.dumps(sorted(matches), separators=(",", ":")).encode()).hexdigest()
    misses = [
        {"locator": pairs[i].locator, "bout": float(bout["pair"][0]), "quiet": float(bout["quiet"][0])}
        for i, bout, _ in records if bout["pair"][0] <= bout["quiet"][0]
    ]
    if args.private_cases:
        args.private_cases.write_text(
            json.dumps({"misses": misses, "unavailable": unavailable}, indent=2) + "\n", encoding="utf-8"
        )
    quiet = Counter(j for _, b, _ in records for j in b["matches"])
    lead_quiet = Counter(j for _, _, lead in records if lead for j in lead["matches"])
    gates = {
        "primary_coverage": primary["calls"] >= 40 and len(primary["dates"]) >= 15
        and primary["weeks"] >= 12 and skips.get("unsupported_folds", 0) == 0,
        "paired_coverage": bool(paired and paired["calls"] >= 30 and len(paired["dates"]) >= 10
                                and paired["weeks"] >= 8),
        "primary_minimum": primary["contrast"] >= 0.10,
        "primary_interval": primary["bootstrap_95"][0] > 0,
        "without_largest": (primary["without_largest_component"] or 0) > 0,
        "specificity_minimum": bool(paired and paired["contrast"] >= 0.05),
        "specificity_interval": bool(paired and paired["bootstrap_95"][0] > 0),
        "marginal_guard": bool(paired and primary["marginal_adjusted_contrast"] > 0
                               and paired["marginal_adjusted_contrast"] > 0),
    }
    print(json.dumps({
        "hashes": HASHES, "selection": selection, "pre_pairs": len(pairs), "folds": folds,
        "skips": skips, "primary": primary, "paired": paired, "match_sha256": digest,
        "gates": gates, "positive": all(gates.values()), "misses": len(misses),
        "unavailable": len(unavailable),
        "caller_echo_bouts": sum(pairs[i].caller_echo for i, _, _ in records),
        "quiet_unique": len(quiet), "quiet_max_reuse": max(quiet.values()),
        "lead_quiet_unique": len(lead_quiet), "quiet_overlap": len(set(quiet) & set(lead_quiet)),
        "median_match_distance": float(np.median([b["distance"] for _, b, _ in records])),
        "median_lead_match_distance": float(np.median([l["distance"] for _, _, l in records if l]))
        if paired else None,
        "mean_pre_spread_balance": float(np.mean([b["balance"] for _, b, _ in records])),
        "mean_lead_pre_spread_balance": float(np.mean([l["balance"] for _, _, l in records if l]))
        if paired else None,
        "exact_zeros_bout_quiet_lead_lead_quiet": [
            sum(b["exact_zeros"][0] for _, b, _ in records),
            sum(b["exact_zeros"][1] for _, b, _ in records),
            sum(l["exact_zeros"][0] for _, _, l in records if l),
            sum(l["exact_zeros"][1] for _, _, l in records if l),
        ],
    }, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
