"""Recount a validated prediction from the direct paths, independent of score.py."""
from bisect import bisect_left


def audit(truth, pred, stats):
    groups = truth["calls"]
    assigned = [set() for _ in groups]
    available = pred["peaks"].copy()
    # Visit events rather than predictions. Ties follow the original group order.
    for t, j in sorted((p, i) for i, g in enumerate(groups) for p in g["clicks"]):
        k = bisect_left(available, t - 48)
        if k < len(available) and available[k] <= t + 48:
            assigned[j].add(available.pop(k))

    labelled = {}
    recovered = unknown = 0
    for i, call in enumerate(pred["calls"]):
        samples = set(call["clicks"])
        needed = max(3, len(samples) // 2 + 1)
        for j, peaks in enumerate(assigned):
            if len(samples & peaks) >= needed:
                recovered += 1
                unknown += call["source"] == -1
                if call["source"] == groups[j]["source"]:
                    labelled[i] = j

    decisions = [labelled.get(i) == 0 and j in labelled and groups[labelled[j]]["reply"]
                 for i, j in pred["links"]]
    expected = dict(direct=sum(len(g["clicks"]) for g in groups),
                    hits=sum(map(len, assigned)), recovered=recovered,
                    unknown_role=unknown, correct_role=len(labelled),
                    true_links=sum(g["reply"] for g in groups),
                    links=len(decisions), correct_links=sum(decisions),
                    alerts=int(bool(decisions)), false_alerts=int(not all(decisions)),
                    success=int(any(decisions)))
    for name, count in expected.items():
        if count != stats[name]:
            raise ArithmeticError(f"Recount of {name}: {count} vs {stats[name]}")
