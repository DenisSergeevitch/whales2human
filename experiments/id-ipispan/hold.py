"""Rebuild fixed-edge components after deleting both sides of week exposure."""
import csv
from decimal import Decimal
from pathlib import Path
import runpy
import sys

A = runpy.run_path(str(Path(__file__).resolve().parents[1]/"recheck-company-identity-conflicts"/"analyze.py"))


def fixed():
    groups = sorted(set(A["GROUPS"]) - {"2022"})
    A["load"](["2022"])
    raw, disputes, _ = A["load"](groups)
    manifest = A["git"]("show", A["BASE"]+":experiments/faster-side.sha256").decode()
    expected = {p:h for h,p in (line.split() for line in manifest.splitlines())}
    assert A["hashes"] == expected and len(expected) == 22
    banned = {e for pair in disputes for e in pair}
    edges = raw - banned
    assert (len(raw),len(banned),len(edges)) == (407,42,365)
    nodes = set().union(*edges)
    peaks = {}
    for g in groups:
        for r in A["rows"](f"who/{g}-peaks.csv"):
            k = g,r["recording"],r["whale"]
            if k in nodes:
                values = [s.split("/")[0] for s in r["peaks"].split()]
                peaks[k] = next(Decimal(v) for v in values if 4.3 < float(v) < 9)
                assert float(peaks[k]) == A["peaks"][k]
    assert peaks.keys() == nodes
    return groups, edges, peaks


def summary(edges, peaks):
    parts = []
    for component in A["components"](edges):
        values = [peaks[node] for edge in component for node in edge]
        parts.append((max(values)-min(values),len(component)))
    assert sum(n for _, n in parts) == len(edges)
    counts = [len(edges), len(parts)]
    for limit in (Decimal(".100"), Decimal(".200")):
        bad = [n for span,n in parts if span >= limit]
        counts.extend([len(bad),sum(bad)])
    return counts


def main():
    groups, edges, peaks = fixed()
    weeks = A["weeks"]
    distinct = sorted({weeks[node] for node in peaks})
    within = {e for e in edges if weeks[e[0]] == weeks[e[1]]}
    out = csv.writer(sys.stdout,lineterminator="\n")
    out.writerow("panel omission ordinal edges components bad100 edges100 bad200 edges200".split())
    for name,panel in [("fixed", edges), ("within", within)]:
        out.writerow([name,"none",0,*summary(panel,peaks)])
        for kind,levels,labels in [("group",groups,{n:n[0] for n in peaks}),
                                   ("week",distinct,weeks)]:
            for i,level in enumerate(levels,1):
                kept = {e for e in panel if all(labels[n]!=level for n in e)}
                out.writerow([name,kind,i,*summary(kept,peaks)])


if __name__ == "__main__":
    main()
