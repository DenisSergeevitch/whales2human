"""Run from the root of a patched checkout. Paths are given explicitly."""
import ast
import csv
import io
import subprocess
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path


def main():
    src = Path(sys.argv[1]).resolve()
    directory = Path(__file__).parent
    cmd = [sys.executable, "-I"]
    first = subprocess.check_output(cmd + [str(directory / "returning_partner.py"),
                                            str(src), "--cases"], text=True)
    second = subprocess.check_output(cmd + [str(directory / "returning_partner_audit.py"),
                                             str(src)], text=True, stderr=subprocess.PIPE)
    other = {int(r["a"]): tuple(map(int, r.values())) for r in
             csv.DictReader(io.StringIO(second), delimiter="\t")}
    role = {}
    groups = defaultdict(list)
    with src.open(encoding="utf-8-sig", newline="") as file:
        for i, row in enumerate(csv.DictReader(file), 2):
            key = row["Tag"], row["REC"], row["Bout"]
            t = round(Decimal(row["TsTo"]) * 1000000)
            role[i] = (key, int(row["Whale"]), t)
            groups[key].append((t, int(row["Whale"])))
    cases = {}
    for line in first.splitlines():
        if not line.startswith("decision\t"):
            continue
        _, tag, a, x, f, recent, older, change, p, outcome = line.split("\t")
        if not outcome.startswith("("):
            continue
        y, actual, level = ast.literal_eval(outcome)
        a, x, f, recent, older, p = map(int, (a, x, f, recent, older, p))
        rec = (a, x, f, recent, older, y, p, actual)
        if rec != other.pop(a):
            raise ValueError(f"Different choice at {a}")
        key, sender, time = role[a]
        near, far, past = role[recent][1], role[older][1], role[f][1]
        counts = Counter(k for t, k in groups[key] if time-30000000 <= t < time)
        diff = counts[near] - counts[far]
        majority = near if diff >= 0 else far
        match = key, sender, near, far, (diff > 0) - (diff < 0)
        cases[a] = (tag, match, past, near, majority, p, actual, level, diff)
    if other or len(cases) != 147:
        raise ValueError("Unmatched cases")
    print("Both implementations agree on all 147 choices.")
    for dev in (True, False):
        group = [v for v in cases.values() if (v[0] in
                 "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()) == dev]
        totals = tuple(sum(v[k] == v[6] for v in group) for k in (2, 3, 4, 5))
        expected = (111, 83, 91, 103) if dev else (2, 2, 2, 1)
        if totals != expected:
            raise ValueError(totals)
        print("Past, recent, most frequent, cue", totals)
        for k in (3, 4):
            apart = [v for v in group if v[k] != v[2]]
            print("F disagrees with", k, len(apart), "F wins", sum(v[2] == v[6] for v in apart))
        strict = [v for v in group if v[-1] and v[4] != v[2]]
        print("Strictly less frequent", len(strict), "wins", sum(v[2] == v[6] for v in strict))
        mixed = [v for v in group if any(w[1] == v[1] and w[2] != v[2] for w in group)]
        decoy = Fraction(0)
        for v in mixed:
            donors = [w[2] for w in group if w is not v and w[1] == v[1]]
            decoy += Fraction(donors.count(v[6]), len(donors))
        print("Matched", len(mixed), "F wins", sum(v[2] == v[6] for v in mixed),
              "decoy expectation", decoy)
    return cases


if __name__ == "__main__":
    main()
