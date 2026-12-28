"""Independently enumerate focal response assignments for the playback audit."""
from collections import Counter
from fractions import Fraction
import hashlib
from itertools import product
import json
from pathlib import Path
import re
import subprocess
import sys
from xml.dom import minidom
from zipfile import ZipFile

DIGEST = "f5f1451094315f0519454965832c8535d3676bf40f776fcb998fbc7641a0fb85"
STATUSES = ("second", "third")


def read_rows(path):
    with path.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != DIGEST:
            raise ValueError("Workbook SHA-256 mismatch")
    with ZipFile(path) as workbook:
        index = minidom.parseString(workbook.read("xl/sharedStrings.xml"))
        strings = [
            "".join(child.firstChild.data if child.firstChild else ""
                    for child in item.getElementsByTagName("t"))
            for item in index.getElementsByTagName("si")
        ]
        sheet = minidom.parseString(workbook.read("xl/worksheets/sheet1.xml"))
    rows = {}
    for node in sheet.getElementsByTagName("row"):
        if node.getAttribute("r") == "1":
            continue
        data = {}
        for cell in node.getElementsByTagName("c"):
            cached = cell.getElementsByTagName("v")
            if cached:
                value = cached[0].firstChild.data
                data[re.match("[A-Z]+", cell.getAttribute("r")).group()] = (
                    strings[int(value)] if cell.getAttribute("t") == "s" else value
                )
        trial = data["A"].strip()
        if trial in rows:
            raise ValueError(f"Duplicate trial {trial}")
        rows[trial] = {
            "caller": data["B"].strip().upper(), "roster": data["D"].upper().split(),
            "female": bool(re.search(r"\bfemale\b", data["E"], re.I)),
            "alliance": data["F"].strip(), "first": data["G"].strip() == "1",
            "visible": {"0": 0, "1": 1, "": None, "NA": None}[data.get("I", "").strip()],
            "status": data["P"].strip(),
        }
    if set(rows) != {f"PB{i}" for i in range(1, 41)}:
        raise ValueError("Expected PB1 to PB40")
    return rows


def feasible(trial, score, roster_size, scenario):
    vectors = list(product(range(2), repeat=roster_size))
    if score is None or trial in {"PB17", "PB37"}:
        return "free", vectors
    if roster_size == 1:
        return ("all one" if score else "all zero"), [(score,)]
    if score == 1:
        if scenario == "loose_positive":
            return "free", vectors
        return "some one", [vector for vector in vectors if sum(vector) > 0]
    if scenario == "full_negative":
        return "all zero", [(0,) * roster_size]
    return "some zero", [vector for vector in vectors if sum(vector) < roster_size]


def interval(values):
    return [str(min(values)), str(max(values))]


def recount(rows, scenario="main", omit=None):
    males = set.union(set(), *(set(row["roster"]) for row in rows.values()))
    by_male = {
        male: {status: [key for key, row in rows.items() if
                        male in row["roster"] and row["status"] == status]
               for status in STATUSES}
        for male in males
    }
    included = {male: groups for male, groups in by_male.items()
                if all(groups.values()) and male != omit}
    coverage = {
        "trials": {status: sum(r["status"] == status for r in rows.values()) for status in STATUSES},
        "callers": len({r["caller"] for r in rows.values()}),
        "alliances": len({r["alliance"] for r in rows.values()}),
        "listed_males": len(males),
        "eligible_males": len(included),
        "opportunities": {status: sum(len(g[status]) for g in included.values()) for status in STATUSES},
        "rosters": dict(Counter(f"{r['status']}/{len(r['roster'])}" for r in rows.values())),
    }
    if not included:
        return {"coverage": coverage, "bounds": None}
    endpoints = {"singleton": [Fraction(), Fraction()], "multi": [Fraction(), Fraction()]}
    proxy = [Fraction(), Fraction()]
    constraints = Counter()
    fixed = Counter()
    for key, row in rows.items():
        status = row["status"]
        sign = [-1, 1][status == "second"]
        roster = row["roster"]
        active = [(i, Fraction(sign, len(included[male][status]) * len(included)))
                  for i, male in enumerate(roster) if male in included]
        rule, vectors = feasible(key, row["visible"], len(roster), scenario)
        values = [sum(weight * v[i] for i, weight in active) for v in vectors]
        segment = endpoints["singleton" if len(roster) == 1 else "multi"]
        segment[0] += min(values)
        segment[1] += max(values)
        selected = [row["visible"]] if row["visible"] is not None else [0, 1]
        choices = [s * sum(weight for _, weight in active) for s in selected]
        proxy[0] += min(choices)
        proxy[1] += max(choices)
        constraints[f"{status}/{rule}"] += 1
        fixed[f"{status}/{'fixed' if len(vectors) == 1 else 'unresolved'}"] += len(active)
    return {
        "coverage": coverage, "bounds": list(map(str, map(sum, zip(*endpoints.values())))),
        "proxy": list(map(str, proxy)), "constraints": dict(constraints), "fixed": dict(fixed),
        "contributions": {kind: list(map(str, values)) for kind, values in endpoints.items()},
    }


def check(rows):
    counts = Counter(r["status"] for r in rows.values())
    yes = Counter(r["status"] for r in rows.values() if r["visible"] == 1)
    missing = Counter(r["status"] for r in rows.values() if r["visible"] is None)
    trial_score = interval([
        Fraction(yes["second"] + add_second, counts["second"])
        - Fraction(yes["third"] + add_third, counts["third"])
        for add_second, add_third in product((0, missing["second"]), (0, missing["third"]))
    ])
    return {
        "trial_score": {"bounds": trial_score, "visible": {s: yes[s] for s in STATUSES},
                        "missing": {s: missing[s] for s in STATUSES}},
        "main": recount(rows),
        "full_negative": recount(rows, "full_negative"),
        "loose_positive": recount(rows, "loose_positive"),
        "singletons": recount({k: r for k, r in rows.items()
                               if len(r["roster"]) == 1 and k not in {"PB17", "PB37"}}),
        "first": recount({k: r for k, r in rows.items() if r["first"]}),
        "female_screen": recount({k: r for k, r in rows.items() if not r["female"] and k != "PB33"}),
        "omit_alliance": {a: recount({k: r for k, r in rows.items() if r["alliance"] != a})
                          for a in {r["alliance"] for r in rows.values()}},
        "omit_male": sorted(
            (recount(rows, omit=male)["bounds"] for male in {m for r in rows.values() for m in r["roster"]}),
            key=lambda pair: (pair is None, list(map(Fraction, pair or []))),
        ),
    }


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: check.py FILE.xlsx")
    workbook = Path(sys.argv[1])
    reference = check(read_rows(workbook))
    score = Path(__file__).with_name("score.py")
    observed = json.loads(subprocess.check_output([sys.executable, "-I", score, workbook]))
    for field, expected in reference.items():
        if observed.get(field) != expected:
            raise ValueError(f"Independent recount differs for {field}: {expected!r}")
    if set(observed) != set(reference):
        raise ValueError("Unexpected result keys")
    print("All aggregate counts, weighted proxy and sharp intervals agree.")
    print("Main bounds:", *reference["main"]["bounds"])
    print("Same-opportunity proxy:", *reference["main"]["proxy"])


if __name__ == "__main__":
    main()
