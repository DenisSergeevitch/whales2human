"""Replay the Gulf of California comparison on the pinned published dive table."""

import argparse
from bisect import bisect_right
from collections import defaultdict
import csv
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from itertools import combinations, pairwise
import json
from math import ceil, fsum, inf, sqrt
from pathlib import Path
from random import Random
from statistics import mean, stdev
import subprocess


INPUT = "7a9de66af43a81953691d8bdce150682aebfb3d5:experiments/company-below/dives.csv"
DIGEST = "96cf13738d9c4f12a9cca1f8a99567c7c50b9f6eb29dee6333d27f4cc51f4291"
WHALES = ("4400837", "4405841", "4405843", "4405963")
MINUTE = 60_000_000
WORLDS = 10_000


def micros(value):
    instant = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if instant.utcoffset() != timedelta(0):
        raise ValueError("Expected UTC time")
    delta = instant - datetime(1970, 1, 1, tzinfo=timezone.utc)
    return (delta.days * 86_400 + delta.seconds) * 1_000_000 + delta.microseconds


def load():
    content = subprocess.check_output(["git", "show", INPUT])
    if sha256(content).hexdigest() != DIGEST:
        raise ValueError("Pinned dive table SHA-256 does not match")
    by_whale = defaultdict(list)
    for row in csv.DictReader(content.decode("utf-8").splitlines()):
        by_whale[row["whale"]].append((micros(row["start_utc"]), micros(row["end_utc"])))
    if tuple(sorted(by_whale)) != WHALES or sum(map(len, by_whale.values())) != 252:
        raise ValueError("Unexpected whales or dive count")
    starts, lengths, capacities = {}, {}, {}
    for whale in WHALES:
        start, end = zip(*sorted(by_whale[whale]))
        room = [b - a for a, b in pairwise(start)] + [inf]
        length = [b - a for a, b in zip(start, end)]
        if any(not 0 < span < cap for span, cap in zip(length, room)):
            raise ValueError(f"Nonpositive length or infeasible observed assignment for {whale}")
        starts[whale], lengths[whale], capacities[whale] = start, length, room
    return starts, lengths, capacities


def pairs(starts, lengths, capacities):
    alternate = {
        (whale, i)
        for whale, start in starts.items()
        for i, time in enumerate(start)
        if any(
            j != i and abs(time - other) <= 180 * MINUTE
            and lengths[whale][j] < capacities[whale][i]
            for j, other in enumerate(start)
        )
    }
    result = []
    for a, b in combinations(WHALES, 2):
        for i, start in enumerate(starts[a]):
            j = min(range(len(starts[b])), key=lambda j: abs(start - starts[b][j]))
            if abs(start - starts[b][j]) > 25 * MINUTE:
                continue
            if i != min(range(len(starts[a])), key=lambda k: abs(starts[a][k] - starts[b][j])):
                continue
            selected = (a, i) in alternate and (b, j) in alternate
            terminal = capacities[a][i] == inf or capacities[b][j] == inf
            end_gap = abs(start + lengths[a][i] - starts[b][j] - lengths[b][j])
            result.append((a, i, b, j, selected, terminal, end_gap <= 5 * MINUTE))
    return result


def phase_blocks(starts, horizon, left, right):
    blocks = defaultdict(list)
    for i, start in enumerate(starts):
        blocks[(2 * start + left + right) // (2 * horizon)].append(i)
    return list(blocks.values())


def slot_order(block, capacities):
    return sorted(block, key=lambda i: (capacities[i], i))


def block_marginals(block, lengths, capacities):
    survived = dict.fromkeys(block, 1.0)
    probabilities = {}
    for rank, slot in enumerate(slot_order(block, capacities)):
        labels = [label for label in block if lengths[label] < capacities[slot]]
        available = len(labels) - rank
        probabilities[slot] = {label: survived[label] / available for label in labels}
        for label, probability in probabilities[slot].items():
            survived[label] -= probability
    return probabilities


def phase_table(starts, lengths, capacities, horizon):
    cuts = sorted({0, horizon, *(-start % horizon for start in starts)})
    marginals = [defaultdict(float) for _ in starts]
    phases = []
    for left, right in pairwise(cuts):
        blocks = phase_blocks(starts, horizon, left, right)
        phases.append([(block, slot_order(block, capacities)) for block in blocks])
        weight = (right - left) / horizon
        for block in blocks:
            for slot, probabilities in block_marginals(block, lengths, capacities).items():
                for label, probability in probabilities.items():
                    marginals[slot][label] += weight * probability
    if any(abs(fsum(row.values()) - 1) > 1e-12 for row in marginals):
        raise ValueError("A phase-integrated marginal is not normalized")
    return cuts, phases, marginals


def pair_probability(case, starts, lengths, marginals):
    a, i, b, j, *_ = case
    gap = starts[a][i] - starts[b][j]
    return fsum(
        u * v
        for label_a, u in marginals[a][i].items()
        for label_b, v in marginals[b][j].items()
        if abs(gap + lengths[a][label_a] - lengths[b][label_b]) <= 5 * MINUTE
    )


def draws(rng, phase, lengths, capacities):
    uniform = list(range(len(lengths)))
    swaps = uniform.copy()
    for block, ordered in phase:
        if len(block) == 1:
            continue
        remaining = block.copy()
        for slot in ordered:
            allowed = [label for label in remaining if lengths[label] < capacities[slot]]
            label = rng.choice(allowed)
            uniform[slot] = label
            remaining.remove(label)
        for _ in range(8 * len(block)):
            a, b = rng.choice(block), rng.choice(block)
            if lengths[swaps[a]] < capacities[b] and lengths[swaps[b]] < capacities[a]:
                swaps[a], swaps[b] = swaps[b], swaps[a]
    return uniform, swaps


def evaluate(cases, chances, indices):
    observed = sum(cases[i][-1] for i in indices)
    expected = fsum(chances[i] for i in indices)
    size = len(indices)
    return {
        "pairs": size, "hits": observed, "expected_hits": expected,
        "observed_rate": 100 * observed / size,
        "exact_rate": 100 * expected / size,
        "residual": 100 * (observed - expected) / size,
    }


def simulated(cases, kept, starts, lengths, capacities, tables, minutes, exact_rate):
    rng = Random(2899 + minutes)
    specs = [(a, i, b, j, starts[a][i] - starts[b][j]) for a, i, b, j, *_ in (cases[k] for k in kept)]
    uniform_counts, swap_counts, deltas = [], [], []
    own_uniform = own_swap = 0
    for _ in range(WORLDS):
        uniform, swaps = {}, {}
        for whale in WHALES:
            cuts, phases, _ = tables[whale]
            # Breakpoints are integer microseconds. Uniform integer phase offsets
            # induce exactly the same distribution over partitions as continuous phases.
            phase = phases[bisect_right(cuts, rng.randrange(cuts[-1])) - 1]
            uniform[whale], swaps[whale] = draws(rng, phase, lengths[whale], capacities[whale])
        hits_uniform = hits_swap = 0
        for a, i, b, j, gap in specs:
            u, v = uniform[a][i], uniform[b][j]
            x, y = swaps[a][i], swaps[b][j]
            hits_uniform += abs(gap + lengths[a][u] - lengths[b][v]) <= 5 * MINUTE
            hits_swap += abs(gap + lengths[a][x] - lengths[b][y]) <= 5 * MINUTE
            own_uniform += u == i and v == j
            own_swap += x == i and y == j
        uniform_counts.append(hits_uniform)
        swap_counts.append(hits_swap)
        deltas.append(100 * (hits_swap - hits_uniform) / len(specs))
    observed = sum(cases[k][-1] for k in kept)
    tail = (1 + sum(hits >= observed for hits in uniform_counts)) / (WORLDS + 1)
    ordered = sorted(uniform_counts)
    mean_delta = mean(deltas)
    delta_margin = 1.96 * stdev(deltas) / sqrt(WORLDS)
    uniform_rate = 100 * mean(uniform_counts) / len(specs)
    return {
        "worlds": WORLDS,
        "uniform_rate": uniform_rate,
        "uniform_minus_exact": uniform_rate - exact_rate,
        "uniform_mean_mcse": 100 * stdev(uniform_counts) / (len(specs) * sqrt(WORLDS)),
        "swap_rate": 100 * mean(swap_counts) / len(specs),
        "swap_minus_uniform": mean_delta,
        "swap_minus_uniform_mc95": [mean_delta - delta_margin, mean_delta + delta_margin],
        "uniform_count_span": [ordered[ceil(p * WORLDS) - 1] for p in (0.025, 0.975)],
        "uniform_tail": tail,
        "tail_mcse": sqrt(tail * (1 - tail) / WORLDS),
        "pair_keeps_both_uniform": own_uniform / (WORLDS * len(specs)),
        "pair_keeps_both_swap": own_swap / (WORLDS * len(specs)),
    }


def score(exact_only, cases_path):
    starts, lengths, capacities = load()
    cases = pairs(starts, lengths, capacities)
    main = [i for i, case in enumerate(cases) if case[4]]
    categories = {
        "main": main,
        "all_start_pairs": list(range(len(cases))),
        "exclude_terminal": [i for i in main if not cases[i][5]],
    }
    for whale in WHALES:
        categories[f"omit_{whale}"] = [i for i in main if whale not in cases[i][:4:2]]
    for a, b in combinations(WHALES, 2):
        categories[f"dyad_{a}_{b}"] = [i for i in main if cases[i][:4:2] == (a, b)]
    result = {"dives_per_whale": {w: len(starts[w]) for w in WHALES}, "hours": {}}
    case_chances = []
    for minutes in (180, 360):
        tables = {
            w: phase_table(starts[w], lengths[w], capacities[w], minutes * MINUTE)
            for w in WHALES
        }
        marginals = {w: table[2] for w, table in tables.items()}
        chances = [pair_probability(case, starts, lengths, marginals) for case in cases]
        case_chances.append(chances)
        report = {name: evaluate(cases, chances, indices) for name, indices in categories.items()}
        report["both_labels_fixed"] = sum(
            all(
                all(label == slot or probability == 0 for label, probability in marginals[w][slot].items())
                for w, slot in (cases[k][:2], cases[k][2:4])
            )
            for k in main
        )
        if not exact_only:
            report["simulation"] = simulated(
                cases, main, starts, lengths, capacities, tables, minutes, report["main"]["exact_rate"]
            )
        result["hours"][str(minutes // 60)] = report
    if cases_path:
        with cases_path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["whale_a", "dive_a_0based", "whale_b", "dive_b_0based", "eligible",
                             "terminal", "together", "chance_3h", "chance_6h"])
            writer.writerows(zip_rows(cases, case_chances))
    return result


def zip_rows(cases, chances):
    for case, at_three, at_six in zip(cases, *chances):
        yield *case, at_three, at_six


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exact-only", action="store_true", help="skip the Monte Carlo comparisons")
    parser.add_argument("--cases", type=Path, help="optional private opportunity list")
    args = parser.parse_args()
    print(json.dumps(score(args.exact_only, args.cases), indent=2))
