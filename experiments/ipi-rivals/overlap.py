"""Audit the chosen rival after deletion, keeping the original candidate pool."""
from decimal import Decimal as D
from pathlib import Path
import runpy
import sys

parent = runpy.run_path(str(Path(__file__).with_name("retrieve.py")))


def flags(a, b):
    duration = D(a["dur_s"]) + D(b["dur_s"])
    overlap = duration > 300
    delta = abs(D(a["dt_med_ms"]) - D(b["dt_med_ms"]))
    spread = abs(D(a["dt_drift_ms"])) + abs(D(b["dt_drift_ms"]))
    return True, overlap, delta > spread, overlap and delta > spread, duration > D("300.01")


def decisions(blocks):
    for key, block in blocks.items():
        for i, a in block.items():
            rivals = {j:b for j,b in block.items() if j != i and
                      abs(a["med_ici_s"]-b["med_ici_s"]) <= D(".15")}
            if not rivals:
                continue
            for src,dst in parent["PATHS"]:
                pool = {j:abs(a[src+"_ipi_ms"]-b[dst+"_ipi_ms"])
                        for j,b in block.items() if j in rivals or j == i}
                original = parent["choose"](pool, "unique")
                del pool[i]
                sub = parent["choose"](pool, "unique")
                for j,b in rivals.items():
                    yield (a["ocean"], (key,i,src), (key,min(i,j),max(i,j)),
                           flags(a,b), sub == j, original == j)


def report(rows):
    print("ocean group flag directed_queries unordered_pairs")
    for ocean in ["all","Atlantic","Pacific"]:
        data = [r for r in rows if ocean in ("all",r[0])]
        for group, k in [("available",None), ("substitute",4), ("already_wrong",5)]:
            for pos, flag in enumerate(["any","duration","delay","both","rounding_guard"]):
                chosen = [r for r in data if (k is None or r[k]) and r[3][pos]]
                print(ocean, group, flag, len({r[1] for r in chosen}),
                      len({r[2] for r in chosen}))


if __name__ == "__main__":
    table = parent["read"](Path(sys.argv[1]))
    rows = list(decisions(table))
    assert len({r[1] for r in rows}) == 464
    assert sum(r[4] for r in rows) == 165
    assert all(not r[5] or r[4] for r in rows)
    report(rows)
