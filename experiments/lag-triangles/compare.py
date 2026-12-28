"""Compare both optional traces. Keep trace files local.
Run with python3 -I compare.py audit.trace check.trace
"""
from ast import literal_eval
from collections import Counter
from pathlib import Path
import sys


def primary(trace):
    for line in trace:
        if line.startswith(("S19A ", "dialogues ")):
            table = line.split()[0]
        if "  optimal " not in line:
            continue
        header, entry = line.split("  optimal ")
        if header:
            mode, raw_edges = header.split(" ", 1)
            edges = literal_eval(raw_edges)
        losses, groups = literal_eval(entry.replace(") [", "), [", 1))
        yield table, mode, tuple(sorted(zip(edges, losses))), tuple(sorted(groups))


def checker(trace):
    gates = {"0.0055": "printed", "0.4005": "relaxed", "clock": "clock"}
    for line in trace:
        if line.startswith(("S19A ", "dialogues ")):
            table = line.split()[0]
        if line.startswith("edges "):
            edges = literal_eval(line.split(" requested ")[0][6:])
        if line.startswith("gate "):
            mode = gates[line.split()[1]]
        if not line.startswith("worst_ms "):
            continue
        losses = literal_eval(line.split(" deficits ")[1].split(" classes ")[0])
        groups = literal_eval(line.split(" classes ")[1].split(" ordered-edge ")[0])
        yield table, mode, tuple(sorted(zip(edges, losses))), tuple(sorted(groups))


if __name__ == "__main__":
    a = Counter(primary(Path(sys.argv[1]).read_text().splitlines()))
    b = Counter(checker(Path(sys.argv[2]).read_text().splitlines()))
    if not a or a != b:
        sys.exit(f"trace mismatch, only primary {sum((a-b).values())}, only checker {sum((b-a).values())}")
    jobs = {(table, mode, tuple(e for e, d in sides)) for table, mode, sides, groups in a}
    print(len(jobs), "cases", sum(a.values()), "optimal assignments including multiplicity",
          len(a), "distinct signatures")
