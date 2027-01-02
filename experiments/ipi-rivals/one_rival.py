"""Post-review contingency for joint queries with exactly one pace rival."""
from decimal import Decimal as D
from pathlib import Path
import runpy
import sys

audit = runpy.run_path(str(Path(__file__).with_name("overlap.py")))
parent = audit["parent"]


def fits(a, b):
    return all(abs(a[x+"_ipi_ms"]-b[y+"_ipi_ms"]) <= D(".15") for x,y in parent["PATHS"])


def cases(table):
    for key, block in parent["read"](table).items():
        for i, a in block.items():
            rivals = [j for j,b in block.items() if j != i and
                      abs(a["med_ici_s"]-b["med_ici_s"]) <= D(".15")]
            if len(rivals) == 1:
                j = rivals[0]
                b = block[j]
                yield (a["ocean"], fits(a,a), fits(a,b), (key,min(i,j),max(i,j)),
                       audit["flags"](a,b))


rows = list(cases(Path(sys.argv[1])))
assert len(rows) == 165
print("ocean own rival queries pairs duration_queries delay_queries delay_pairs")
for ocean in ("all","Atlantic","Pacific"):
    for own in (1,0):
        for rival in (1,0):
            group = [r for r in rows if ocean in ("all",r[0]) and r[1:3] == (own,rival)]
            print(ocean,own,rival,len(group),len({r[3] for r in group}),
                  sum(r[4][1] for r in group),sum(r[4][2] for r in group),
                  len({r[3] for r in group if r[4][2]}))
