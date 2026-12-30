"""Brute-force checks on all 1,099 nonempty-vertex graphs through five nodes."""

import runpy
from itertools import combinations, product
from pathlib import Path

audit = runpy.run_path(str(Path(__file__).with_name("audit.py")))
cases = 0
for n in range(1, 6):
    nodes = list(range(n))
    pairs = list(combinations(nodes, 2))
    for mask in product((False, True), repeat=len(pairs)):
        edges = [e for e, on in zip(pairs, mask) if on]
        graph = {v: {u for u in nodes if (v, u) in edges or (u, v) in edges} for v in nodes}
        minimum = next(
            k
            for k in range(1, n + 1)
            if any(
                all(assign[u] != assign[v] for u, v in edges)
                for assign in product(range(k), repeat=n)
            )
        )
        assert minimum == audit["colors"](nodes, graph)
        drops = {
            s
            for k in range(n + 1)
            for s in combinations(nodes, k)
            if all(u not in s or v not in s for u, v in edges)
        }
        assert drops == set(audit["histories"](nodes, graph))
        cases += 1
print(cases, "graphs passed")
