"""Independently reconstruct all admissible orders, then compare the replay."""
import csv
from fractions import Fraction
from hashlib import sha256
import json
from math import isclose, isfinite, log
from pathlib import Path
import subprocess
import sys
from xml.dom import minidom
from zipfile import ZipFile

CSV = "Multi_male_pop_analysis.csv"
BOOK = "Moore_et_al_localised_pop_data_for_Proc_B.xlsx"


def read_source(folder):
    expected = (
        "91c07b8798378ca399f3f566ab4828ffa23b46fc8322e89b5a660ebcec73369e",
        "43ef72e826876e0ba4a49ff9b94926316bf70fab9ed8dbbe02288d2c79e64ffc",
    )
    for name, digest in zip((CSV, BOOK), expected):
        if sha256((folder / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"unexpected file version: {name}")
    with (folder / CSV).open(encoding="utf-8-sig", newline="") as file:
        rows = csv.reader(file)
        header = next(rows)
        fields = [header.index(field) for field in ("Alliance", "trains", "male 1", "male 2")]
        trains = {}
        for row in rows:
            alliance, train, left, right = (row[i] for i in fields)
            trains.setdefault((alliance, int(train)), []).append((Fraction(left), Fraction(right)))
    with ZipFile(folder / BOOK) as book:
        strings = minidom.parseString(book.read("xl/sharedStrings.xml"))
        labels = ["".join(t.firstChild.data for t in item.getElementsByTagName("t") if t.firstChild)
                  for item in strings.getElementsByTagName("si")]
        worksheet = minidom.parseString(book.read("xl/worksheets/sheet3.xml"))
    pops = []
    for row in worksheet.getElementsByTagName("row"):
        cells = {}
        for cell in row.getElementsByTagName("c"):
            values = cell.getElementsByTagName("v")
            if values and values[0].firstChild:
                raw = values[0].firstChild.data
                column = cell.getAttribute("r").rstrip("0123456789")
                cells[column] = labels[int(raw)] if cell.getAttribute("t") == "s" else raw
        try:
            valid_bearing = isfinite(float(cells.get("B", "nan")))
        except ValueError:
            valid_bearing = False
        letter = cells.get("C")
        if letter in ("A", "B") and valid_bearing:
            pops.append((int(row.getAttribute("r")), cells.get("A"), letter))
    blocks = []
    previous = -1
    for row, group, letter in pops:
        if row != previous + 1 or (group and group != blocks[-1][0]):
            blocks.append((group, row, []))
        blocks[-1][2].append(letter)
        previous = row
    return trains, blocks


def enumerate_orders(times, word, role):
    """Sort the two paths at midpoints between all possible tied-pop offsets."""
    edges = sorted({a - b for a in times[0] for b in times[1]})
    intervals = []
    for lo, hi in zip(edges, edges[1:]):
        offset = (lo + hi) / 2
        arrivals = sorted((t + speaker * offset, speaker, index)
                          for speaker, series in enumerate(times) for index, t in enumerate(series))
        if [role if speaker == 0 else ("B" if role == "A" else "A")
            for _, speaker, _ in arrivals] == word:
            intervals.append((lo, hi, arrivals))
    if not intervals:
        return None
    if len(intervals) != 1:
        raise ValueError("two offset intervals have the same exact role word")
    return intervals[0]


def classify(times, reconstructed, ending, speaker):
    if not reconstructed:
        return ["unresolved", "unresolved", None, None, "unresolved", "unresolved"]
    receiver = 1 - speaker
    leads, priors, phases = [], set(), set()
    for _, _, lower, upper, marks in reconstructed:
        for edge in (lower, upper):
            deadline = times[receiver][ending] + receiver * edge
            advances = times[speaker][ending] + speaker * edge
            leads.append(deadline - advances)
        previous = []
        opening = next(time for time, voice, i in marks if (voice, i) == (receiver, ending - 1))
        for time, voice, ordinal in marks:
            if (voice, ordinal) == (receiver, ending):
                break
            if voice == speaker and ordinal > 0:
                previous.append((time, ordinal))
        if previous:
            time, index = previous[-1]
            priors.add(str(index))
            phases.add("before" if time < opening else "during")
        else:
            priors.add("none")
            phases.add("none")
    lo, hi = min(leads), max(leads)
    tests = ["earlier" if lo >= margin else "late" if hi <= -margin else "unresolved"
             for margin in (0, Fraction(1, 1000))]
    prior = next(iter(priors)) if len(priors) == 1 else "unresolved"
    phase = next(iter(phases)) if len(phases) == 1 and len(priors) == 1 else "unresolved"
    return [*tests, lo, hi, prior, phase]


def verify(folder):
    trains, blocks = read_source(folder)
    command = [sys.executable, "-I", str(Path(__file__).with_name("score.py")), str(folder), "--cases", "-"]
    scored = json.loads(subprocess.check_output(command, encoding="utf-8"))
    assert len(scored) == len(trains) == 21
    counts = {("rank", False): 0, ("rank", True): 0, ("count", False): 0, ("count", True): 0}
    valid = 0
    numerator, energy_first, energy_second = 0.0, 0.0, 0.0
    for position, ((alliance, train), intervals) in enumerate(trains.items(), 1):
        entry = scored[position - 1]
        assert (entry["position"], entry["alliance"], entry["train"]) == (position, alliance, train)
        n = len(intervals)
        assert entry["pairs"] == n
        assert len(entry["records"]) == n
        assert all(a > 0 and b > 0 for a, b in intervals)
        same_alliance = [block for block in blocks if block[0] == alliance]
        group_trains = [key for key in trains if key[0] == alliance]
        rank = group_trains.index((alliance, train))
        ranked = same_alliance[rank:rank + 1] if len(group_trains) == len(same_alliance) else []
        possible = [block for block in same_alliance if block[2].count("A") == block[2].count("B") == n + 1]
        assert entry["rank_row"] == (ranked[0][1] if ranked else None)
        assert entry["count_compatible"] == len(possible)
        times = [[sum(values[:i]) for i in range(n + 1)] for values in zip(*intervals)]
        logs = [[log(value) for value in values] for values in zip(*intervals)]
        products, energies = [], [0.0, 0.0]
        for ending, (a, b) in enumerate(zip(*logs), 1):
            aa = a - sum(logs[0]) / n
            bb = b - sum(logs[1]) / n
            products.append(aa * bb)
            energies[0] += aa ** 2
            energies[1] += bb ** 2
            assert isclose(entry["records"][ending - 1]["product"], products[-1], abs_tol=1e-14)
        assert all(isclose(a, b, abs_tol=1e-14) for a, b in zip(energies, entry["energy"]))
        numerator += sum(products)
        energy_first += energies[0]
        energy_second += energies[1]
        for mode, pool in (("rank", [block for block in ranked if block in possible]), ("count", possible)):
            reconstructed = []
            for _, worksheet_row, word in pool:
                for first in ("A", "B"):
                    order = enumerate_orders(times, word, first)
                    if order is not None:
                        reconstructed.append((worksheet_row, first, *order))
            if mode == "rank":
                valid += bool(reconstructed)
                reason = ("resolved join" if reconstructed else "alliance block total differs" if not ranked
                          else "mark count differs" if not pool else "no feasible order")
                assert entry["reason"] == reason
            assert [(r, letter, lo, hi) for r, letter, lo, hi, _ in reconstructed] == [
                (r, letter, Fraction(lo), Fraction(hi)) for r, letter, lo, hi in entry["members"][mode]
            ]
            for ending, actual in enumerate(entry["records"], 1):
                for speaker in (0, 1):
                    truth = classify(times, reconstructed, ending, speaker)
                    seen = actual[mode][speaker].copy()
                    if seen[2] is not None:
                        seen[2:4] = map(Fraction, seen[2:4])
                    assert truth == seen, (train, ending, mode, speaker, truth, seen)
                    counts[mode, False] += truth[0] == "earlier"
                    counts[mode, True] += truth[1] == "earlier"
    print(f"Verified {len(trains)} trains, {sum(map(len, trains.values()))} pairs; "
          f"{valid} feasible rank joins; centered r {numerator / (energy_first * energy_second) ** 0.5:+.6f}")
    print("Resolved paired orders (rank, rank 1 ms, count, count 1 ms):", *counts.values())
    print("Both directions, all lead bounds, latest completed cues and all covariance products agree.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -I check.py DIR")
    verify(Path(sys.argv[1]))
