"""Partial matching of grouped direct fragments, with unknown turnover count."""
from collections import Counter, defaultdict
from itertools import combinations, permutations
from math import fsum
from pathlib import Path
from hashlib import sha256
import csv
import runpy
import sys

import numpy as np


def roster():
    for k in range(6):
        for rows in combinations(range(5), k):
            for cols in permutations(range(5), k):
                assignment = [-1]*5
                for i, j in zip(rows, cols):
                    assignment[i] = j
                yield tuple(assignment)


OPTIONS = list(roster())
assert len(set(OPTIONS)) == 1546
# Each unmatched row represents two unmatched endpoints in a square matrix.
# One cutoff per such row equals two half-cutoffs in the accurately summed cost.
LOOKUP = np.array([[5*i+j if j >= 0 else 25 for i, j in enumerate(p)] for p in OPTIONS])
assert all(-1 not in p for p in OPTIONS[-120:])


def select(values, start):
    best = min(values[start:])
    winners = [i for i in range(start, len(values)) if values[i] == best]
    return np.array(OPTIONS[winners[0]] if len(winners) == 1 else [-1]*5), len(winners) > 1


def assign(cost, threshold):
    assert cost.shape == (5, 5) and np.isfinite(cost).all()
    weights = np.append(cost, threshold)[LOOKUP].tolist()
    values = list(map(fsum, weights))
    return {"partial": select(values, 0), "forced": select(values, len(values)-120)}


def measure(choice, ids, departed, tie):
    active = np.arange(5) != departed if departed is not None else np.ones(5, dtype=bool)
    issued = choice >= 0
    assert len(set(choice[issued])) == sum(issued)
    targets = np.where(issued, ids[choice], -1)
    right = targets == np.arange(5)
    false_exit = bool((~active & issued).any())
    entrant = bool((targets == 5).any())
    direct = bool((~active & (targets == 5)).any())
    return Counter(variants=1, survivors=int(active.sum()), correct=int(right.sum()),
                   switches=int((active & issued & ~right).sum()),
                   refused=int((active & ~issued).sum()), departed_false=int(false_exit),
                   entrant_accepted=int(entrant), both_errors=int(false_exit and entrant),
                   departed_to_entrant=int(direct), ties=int(tie),
                   complete=int(np.all(right == active) and not false_exit and not entrant))


def audit(folder):
    driver = folder/"id-centre-rejointurn.py"
    if sha256(driver.read_bytes()).hexdigest() != "3ba187d3b01f80d1bc2b1f9e5e03947bf69062612dbfae680cbdc61b8aa72431":
        raise ValueError("Expected #3398 id-centre-rejointurn.py")
    api = runpy.run_path(str(driver))
    generator = api["load"](folder/"id-centre-rejoin.py")
    totals = defaultdict(Counter)
    for rate in (None, 10000, 2000, 1000):
        cutoff = api["threshold"](generator, rate)
        for run, index, pre, post in api["scenes"](generator, rate):
            if run == 0:
                continue
            matrix = api["matrix"](pre, post)
            for departed, ids, cost in api["variants"](matrix):
                case = "intact" if departed is None else "replacement"
                rules = assign(cost, cutoff)
                rules["mutual_cutoff"] = (api["choose"](cost, cutoff)["both"], False)
                measures = {name: measure(v, ids, departed, tie) for name, (v, tie) in rules.items()}
                baseline = measures["mutual_cutoff"]["complete"]
                for name, metrics in measures.items():
                    metrics.update(gained=int(metrics["complete"] > baseline),
                                   lost=int(metrics["complete"] < baseline))
                    for scope in (run, "held"):
                        totals[rate or "clean", cutoff, scope, case, name].update(metrics)
    for (rate, cutoff, run, case, name), c in totals.items():
        assert c["variants"] == (93 if run == "held" else 31)*(1 if case == "intact" else 5)
        assert c["survivors"] == c["correct"] + c["switches"] + c["refused"]
        assert c["complete"] == totals[rate, cutoff, run, case, "mutual_cutoff"]["complete"] + c["gained"] - c["lost"]
        yield dict(rate=rate, cutoff_s=format(cutoff,'.9g'), run=run, case=case, rule=name, **c)


if __name__ == "__main__":
    here = Path(__file__)
    assert all(tied and (v < 0).all() for v, tied in assign(np.ones((5, 5)), 1).values())
    assert (assign(np.full((5, 5), 2), 1)["partial"][0] < 0).all()
    data = list(audit(Path(sys.argv[1]) if len(sys.argv) > 1 else here.parent))
    with here.with_suffix(".csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, list(data[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)
