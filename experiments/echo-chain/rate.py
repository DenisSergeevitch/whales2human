"""Fixed spacing veto with original and wider equal-mean emission intervals."""
import csv
from hashlib import sha256
from itertools import product
from pathlib import Path
from random import Random
import sys
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent/"echo-dependence"
PIN = "3ce2c3f418c7ed76c7a028ca4e846e220b88ee8b43d2db500044ce3fe1b6f7c5"
if sha256((PARENT/"simulate.py").read_bytes()).hexdigest()!=PIN:
    raise ValueError("Check generator version")
sys.path.insert(0,str(PARENT))
import simulate


class Wide(Random):
    def uniform(self,a,b):
        if (a,b)==(.36,.94):
            return super().uniform(.16,1.14)
        return super().uniform(a,b)


def retained(paths):
    # Move the first possible shift to the right boundary of each
    # open forbidden interval that contains it. Touching is allowed.
    shift = -2000000
    for d in sorted(x-y for x in paths[0] for y in paths[1] if abs(x-y)<2250000):
        if d-250000>=shift:
            return False
        shift = max(shift,d+250000)
        if shift>2000000:
            return True
    return False


def replay():
    for label,draw in (("original",Random),("wide",Wide)):
        with patch.object(simulate,"Random",draw):
            for cell in product(("exclusive","two"),(.05,.35),(0,2)):
                passed = calls = 0
                for seed in range(102128,102256):
                    if simulate.run(seed,cell)[3]:
                        passed += 1
                        paths = simulate.scene(seed,*cell)[0][0]
                        calls += retained(paths)
                worst = min(127,calls) if cell[0]=="exclusive" else max(0,calls-1)
                yield [label,*cell,128,passed,calls,f"{worst/127:.6f}"]


if __name__=="__main__":
    rows = list(replay())
    with (HERE/"rate.csv").open("w",newline="") as out:
        writer = csv.writer(out,lineterminator="\n")
        writer.writerow("intervals regime miss speed minutes parent retained worst_omission".split())
        writer.writerows(rows)
