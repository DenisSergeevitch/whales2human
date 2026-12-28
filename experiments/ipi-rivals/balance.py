"""Reweight joint retrieval by eligible block and omit deployments."""
from collections import Counter, namedtuple
import csv
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
import runpy
import sys

Row = namedtuple("Row", "dep block rivals correct issued substitute")


def score(blocks):
    for key, block in blocks.items():
        assert len({(r["ocean"], r["deployment"]) for r in block.values()}) == 1
        for i, a in block.items():
            rivals = 0
            hits = set()
            for j, b in block.items():
                if abs(a["med_ici_s"] - b["med_ici_s"]) > Decimal(".15"):
                    continue
                rivals += j != i
                if max(abs(a["d1_ipi_ms"] - b["e2_ipi_ms"]),
                       abs(a["e1_ipi_ms"] - b["d2_ipi_ms"])) <= Decimal(".15"):
                    hits.add(j)
            if rivals:
                yield Row((a["ocean"], a["deployment"]), key, rivals,
                          hits == {i}, len(hits) == 1, len(hits - {i}) == 1)


def rates(rows, counts, equal):
    weights = [Fraction(1, counts[r.block] if equal else 1) for r in rows]
    n = sum(weights)
    c, issued, sub = [sum(w * r[k] for w, r in zip(weights, rows)) for k in (3, 4, 5)]
    return [f"{float(x/y):.6f}" if y else "" for x, y in ((c, issued), (issued, n), (sub, n))]


def main(path):
    read = runpy.run_path(str(Path(__file__).with_name("retrieve.py")))["read"]
    records = list(score(read(path)))
    assert len(records) == 232 and len({r.block for r in records}) == 104
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("ocean rivals omitted deployments blocks tracks correct wrong substitutions "
                  "track_precision track_coverage track_removed block_precision block_coverage block_removed").split())
    for ocean in ["all"] + sorted({r.dep[0] for r in records}):
        rows = [r for r in records if ocean in ("all", r.dep[0])]
        panels = [("all", "none", rows),
                  ("one", "none", [r for r in rows if r.rivals == 1]),
                  ("multiple", "none", [r for r in rows if r.rivals > 1])]
        for k, dep in enumerate(sorted({r.dep for r in rows}), 1):
            panels.append(("all", k, [r for r in rows if r.dep != dep]))
        for label, omit, sample in panels:
            counts = Counter(r.block for r in sample)
            good = sum(r.correct for r in sample)
            out.writerow([ocean, label, omit, len({r.dep for r in sample}), len(counts),
                          len(sample), good, sum(r.issued for r in sample)-good,
                          sum(r.substitute for r in sample), *rates(sample, counts, False),
                          *rates(sample, counts, True)])


if __name__ == "__main__":
    main(sys.argv[1])
