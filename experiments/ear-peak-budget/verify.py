"""Independently recount the frozen replay stop from aggregate fit counts."""
from decimal import Decimal
import re
from pathlib import Path
import subprocess
from statistics import mean

PIN = "17a427defdd6b1d084c02b253203027dbef7eb91"
record = Path(__file__).with_name("reconstruction.txt")
observed = {}
for line in record.read_text(encoding="utf-8").splitlines():
    fit, _, n = re.fullmatch(r"fit ([ABCEF]{3}) tracks=(\d+) eligible=(\d+)", line).groups()
    assert fit not in observed
    observed[fit] = int(n)

reference = subprocess.check_output(
    ["git", "show", f"{PIN}:experiments/ear-vote/results.txt"], text=True
)
published = {}
for fit, roles, n in re.findall(r"^([ABCEF]{3})/([ABCEF]{2}) (\d+) ", reference, re.M):
    published[fit, roles] = int(n)
assert len(published) == 20
assert {fit for fit, _ in published} == set(observed)
disagreements = sorted((f"{fit}/{roles}", n, observed[fit])
                       for (fit, roles), n in published.items() if n != observed[fit])
assert disagreements == [("ABE/CF", 40, 39), ("ABE/FC", 40, 39)]
assert sum(published.values()) == 594
assert sum(observed[fit] for fit, _ in published) == 592
for key, expected, actual in disagreements:
    print(f"{key} eligible published={expected} replay={actual}")
print("Frozen stop confirmed: 592/594 eligible assignments; no selection contrast.")

supplement = Path(__file__).with_name("supplement-output.txt").read_text(encoding="utf-8")
lines = supplement.splitlines()
rotations = [line.split() for line in lines if re.match(r"^[ABCEF]{3}/[ABCEF]{2} ", line)]
assert {key for key, _ in published} == {row[0].split("/")[0] for row in rotations}
assert len(rotations) == 20 and len({row[0] for row in rotations}) == 20
assert all(published[tuple(row[0].split("/"))] == int(row[1]) for row in rotations)
assert sum(int(row[2]) for row in rotations) == 294
assert sum(int(row[3]) for row in rotations) == 293
assert sum(int(row[4]) for row in rotations) == 290
overall = {line.split()[1]: [Decimal(x) for x in line.split()[2:]]
           for line in lines if line.startswith("all ")}
for column, method in zip((5, 6, 7), ("original", "judge-only", "unique")):
    assert abs(mean(Decimal(row[column]) for row in rotations) -
               overall[method][3]) <= Decimal(".00001")
assert abs(mean(Decimal(row[8]) for row in rotations) -
           overall["unique"][4]) <= Decimal(".00001")
by_judge = {m: mean(Decimal(row[7]) for row in rotations if row[0][-1] == m)
            for m in "ABCEF"}
assert sum(value > 0 for value in by_judge.values()) == 4
assert overall["unique"][3:] == [Decimal("5.64767"), Decimal("-1.12295")]
print("Published-stack recount confirmed: +5.64767 pp vs count, -1.12295 pp vs fitting triple.")
