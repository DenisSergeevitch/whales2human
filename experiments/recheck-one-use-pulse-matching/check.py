"""Independently recover the cases, decisions and penalty frontiers."""
import argparse
import csv
import gzip
import json
import subprocess
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
from itertools import product
from pathlib import Path


PINS = {
    "voices": "eee7e74a960096c22a32f81af5fb56680d6ae0109124bdc7fffd4a87972603e1",
    "delays": "c2cb408aabd400d45a7f40fc2efa1b7e4077dbd31c380b0313b0c78a3f4eddf5",
    "decisive-A": "bae3150aa0610845a11e47b47eec9b35405cebe00572d64d1bd545fce74c8ba1",
    "decisive-B": "821f690716f911d8c36df524bdbd42b320a1e7e07fb32fc963d79050dac63b33",
}
SENSORS = ("A1", "A2", "A3", "C", "B1", "B2", "B3")


def table(directory, name):
    file = directory / (name + ".csv.gz")
    if sha256(file.read_bytes()).hexdigest() != PINS[name]:
        raise ValueError(f"Unexpected input: {file}")
    with gzip.open(file, "rt", encoding="ascii", newline="") as handle:
        return list(csv.DictReader(handle))


def identify(row):
    return row["site"], int(Decimal(row["time"])), Decimal(row["way"])


def separation(a, b):
    raw = abs(a[2] - b[2])
    return min(raw, 360 - raw)


def qualified(triple, directions, delays, arrivals):
    evidence = []
    for letter in "123":
        tracks = [arrivals.get((directions[row], directions[row][0] + letter)) for row in triple]
        if not all(tracks):
            continue
        left = max(min(t) for t in tracks)
        right = min(max(t) for t in tracks)
        evidence.append(all(sum(1 for x in t if left < x < right) >= 5 for t in tracks))
    if sum(evidence) < 2:
        return False
    for left, right in ((0, 1), (0, 2), (1, 2)):
        differences = sorted(
            Decimal(delays[triple[left]][s]) - Decimal(delays[triple[right]][s])
            for s in SENSORS
            if all(delays[triple[i]][s].lower() not in ("", "nan") for i in (left, right))
        )
        if len(differences) < 4:
            return False
        for j in range(len(differences) - 2):
            if differences[j + 2] - differences[j] <= Decimal("1.50"):
                return False
    return True


def collect(directory):
    voice_rows = dict(enumerate(table(directory, "voices"), 2))
    delay_rows = dict(enumerate(table(directory, "delays"), 2))
    directions = {row: identify(mark) for row, mark in voice_rows.items()}
    if directions != {row: identify(mark) for row, mark in delay_rows.items()}:
        raise ValueError("Unaligned tables")
    frequencies = Counter(directions.values())
    readings = {}
    batches = defaultdict(list)
    for row, mark in voice_rows.items():
        if Decimal(mark["share"]) >= Decimal("0.300"):
            continue
        batches[directions[row][:2]].append(row)
        spacing, quality = (Decimal(mark[k] or "NaN") for k in ("voice", "quality"))
        if spacing.is_finite() and quality.is_finite() and spacing > Decimal("5.750") and quality >= 2:
            readings[row] = int(spacing * 1000)

    arrivals = {}
    duplicates = set()
    for label in "AB":
        for mark in table(directory, "decisive-" + label):
            identity = identify(mark)
            if identity[0] != label:
                raise ValueError("Wrong click site")
            channel = identity, mark["hydrophone"]
            if frequencies[identity] == 1:
                if channel in arrivals:
                    duplicates.add(channel)
                arrivals[channel] = tuple(map(Decimal, mark["clicks"].split()))
    for channel in duplicates:
        del arrivals[channel]

    def distance(a, b):
        return separation(directions[a], directions[b])

    selected = {}
    for (site, t), old in batches.items():
        for lag in (60, 120, 180):
            if (t - 43200) // 86400 != (t + lag - 43200) // 86400:
                continue
            current = batches.get((site, t + lag), ())
            for i in old:
                if i not in readings:
                    continue
                next_rows = [r for r in current if distance(i, r) <= 2]
                if len(next_rows) != 1:
                    continue
                q = next_rows[0]
                if q not in readings or sum(distance(q, r) <= 2 for r in old) != 1:
                    continue
                for j, k in product(old, repeat=2):
                    if len({i, j, k}) != 3 or not all(r in readings for r in (j, k)):
                        continue
                    if min(distance(i, j), distance(i, k), distance(j, k)) < 5:
                        continue
                    if min(abs(readings[i] - readings[j]), abs(readings[k] - readings[j])) < 100:
                        continue
                    rank = lag, distance(i, j), distance(i, k), j, k
                    if q not in selected or rank < selected[q][0]:
                        selected[q] = rank, (i, j, k)
    result = {}
    for q, (_, refs) in sorted(selected.items()):
        siblings = [r for r in batches[directions[q][:2]] if r in readings]
        result[q] = refs, siblings, qualified(refs, directions, delay_rows, arrivals)
    return readings, result


def group_options(current, targets, reading, focal):
    """Choose a claimant or no claimant separately for each reference."""
    groups = defaultdict(list)
    for left, right in product([0] + current, repeat=2):
        if left != 0 and left == right:
            continue
        count = int(left != 0) + int(right != 0)
        distance = 0
        answer = 0
        for claimant, ref in zip((left, right), targets):
            if claimant:
                distance += abs(reading[claimant] - reading[ref])
            if claimant == focal:
                answer = ref
        groups[count].append((distance, answer))
    return [
        (count, distances[0][0] * 4, frozenset(a for d, a in distances if d == distances[0][0]))
        for count, values in groups.items() for distances in [sorted(values)]
    ]


def answer(groups, four_p):
    costs = [(d + (2 - n) * four_p, names) for n, d, names in groups]
    minimum = min(cost for cost, _ in costs)
    choices = set()
    for cost, names in costs:
        if cost == minimum:
            choices.update(names)
    if len(choices) == 1:
        return choices.pop()
    return 0


def sweep(problems):
    switches = {0}
    for _, matched, absent in problems:
        for groups in (matched, absent):
            for n, d, _ in groups:
                for m, e, _ in groups:
                    if m > n:
                        crossing = (e - d) // (m - n)
                        if crossing >= 0:
                            switches.add(crossing)
    switches = sorted(switches)
    levels = set(switches)
    levels.update((a + b) // 2 for a, b in zip(switches, switches[1:]))
    levels.add(switches[-1] + 4)
    pairs = set()
    for level in levels:
        hit = sum(answer(group, level) == i for i, group, _ in problems)
        false = sum(answer(group, level) > 0 for _, _, group in problems)
        pairs.add((hit, false))
    return sorted(map(list, pairs))


def verify(directory):
    readings, cases = collect(directory)
    observed = []
    problems = {panel: {"independent": [], "exclusive": []} for panel in ("all", "guard")}
    for q, (refs, current, guard) in cases.items():
        i, j, k = refs
        vector = [q, i, j, k]
        for method, competitors in (("independent", [q]), ("exclusive", current)):
            present = group_options(competitors, (i, j), readings, q)
            absent = group_options(competitors, (k, j), readings, q)
            vector.extend((answer(present, 400), answer(absent, 400)))
            problems["all"][method].append((i, present, absent))
            if guard:
                problems["guard"][method].append((i, present, absent))
        observed.append(vector + [guard])

    score = Path(__file__).with_name("score.py")
    report = json.loads(subprocess.check_output(
        [sys.executable, "-I", str(score), str(directory), "--json"], text=True,
    ))
    if observed != report["case_checks"]:
        raise ValueError("Case selection, fixed decisions or guard differs")
    for panel, methods in problems.items():
        for method, data in methods.items():
            pairs = sweep(data)
            if pairs != report["frontiers"][panel][method]["pairs"]:
                raise ValueError(f"Penalty frontier differs: {panel}, {method}")
            best = max((x for x in pairs if x[1] * 10 <= len(data)), key=lambda x: (x[0], -x[1]))
            if best != report["frontiers"][panel][method]["bound"]:
                raise ValueError(f"Penalty bound differs: {panel}, {method}")
            print(f"{panel} {method}: {len(data)} queries, {len(pairs)} attainable pairs, "
                  f"bound {best[0]} correct and {best[1]} false")
    print("Exact agreement on every focal case, fixed decision, overlap guard and frontier")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    verify(parser.parse_args().input)
