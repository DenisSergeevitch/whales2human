"""T-2061 by its own functions, without the buzzes of the click lists that recordings.csv calls short. Its programs stop
when such a list is missing.

whole.py FOLDER     FOLDER holds clall.txt, Manuscript_mtab_etab.Rd and Supplementary_data.Rdata, as for T-2061 itself
Prints its three scores as published and without the 13 short lists. Needs NumPy and rdata, half a minute."""
import csv
import sys
from pathlib import Path

if len(sys.argv) != 2 or "--help" in sys.argv:
    sys.exit(__doc__)
import numpy as np

HERE, D = Path(__file__).resolve().parent, Path(sys.argv[1])
sys.path.insert(0, str(HERE.parent / "towards-buzz"))
import heard  # noqa: E402

tb, od = heard.tb, heard.od
SHORT = {r["recording"] for r in csv.DictReader(open(HERE / "recordings.csv")) if r["whole"] == "no"}
caller = lambda p: "sw" + p.name[:7]                         # a pair is named "19_241b buzzes, 19_241a moves"


def both(name, pairs, seed):
    kept = [p for p in pairs if caller(p) not in SHORT]
    print(name + ", buzzes left out: " + ", ".join(sorted({caller(p) for p in pairs} - {caller(p) for p in kept})))
    for label, x in (("as published", pairs), ("without the 13 short lists", kept)):
        tb.say(label, x, np.random.default_rng(seed))


clicks, base = tb.read(D)
both("four near groups", tb.group(clicks, base, tb.NEAR), 20031)
clicks, base, dates, _ = od.load(D)
both("three other dates", tb.group(clicks, base, dates), 20050718)
both("within earshot", heard.split(heard.load(D))[0], 241140)
