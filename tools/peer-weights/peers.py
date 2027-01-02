"""Recount W01 peer weights and assess fixed-list deletions. Bound Pacific reuse separately."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from io import StringIO
import re
from hashlib import sha256
import json
from pathlib import Path
import subprocess

REV = "3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9"
PINS = {
    "experiments/retagged-closing-cases.csv": "ee783a379d4b8877cd6f3abce9f791b6db8666daa8a461b964eb21d571e71e3e",
    "experiments/w01-single-use/audit.txt": "87ee761e60391db0fb8d34ae8f6d1752c3acd313936da7f9245e7119a2869558",
    "experiments/recheck-closing-disjoint/score.txt": "ef5f312cc4e40ca90de49de39fb33fdbf9e49173fb9f38cff3d75bccf7b37d22",
    "discoveries/closing-disjoint.md": "c013246af45d15973beb42c21d2c6ca7b45866a7b138f00b8f545c124c5d7087",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def snapshot(root=None):
    """Read a fixed set of public summaries. Do not use a moving checkout."""
    files = {}
    for name, digest in PINS.items():
        if root is None:
            data = subprocess.check_output(["git", "--no-replace-objects", "--no-lazy-fetch",
                                            "cat-file", "blob", f"{REV}:{name}"])
        else:
            data = (root / name).read_bytes()
        require(sha256(data).hexdigest() == digest, f"Expected {name} from {REV}")
        files[name] = data.decode("utf-8")
    return files


def t78(text):
    graph = {}
    for r in csv.DictReader(StringIO(text)):
        if not r["control_rows"]:
            continue
        i = int(r["source_row"])
        peers = [int(j) for j in r["control_rows"].split(";")]
        left = [int(x) for x in r["control_remaining"].split(";")]
        require(i not in graph and i not in peers and len(set(peers)) == len(peers)
                and len(peers) == len(left) and 1 <= len(peers) <= 3, "Invalid T-78 list")
        expected = F(int(r["expected_numerator"]), int(r["expected_denominator"]))
        require(min(left) >= 0 and F(sum(x <= 2 for x in left), len(left)) == expected,
                "T-78 expectation changed")
        require(int(r["hit"]) == (int(r["remaining"]) <= 2), "T-78 hit changed")
        graph[i] = int(r["remaining"]), dict(zip(peers, left))
    return graph


def cases(text, panel, arm):
    graph = {}
    for line in text.splitlines():
        if not line.startswith("case " + panel + " "):
            continue
        _, _, row, _, _, _, left, pairs, arms = line.split()
        if arm not in arms.split(",") or pairs == "-":
            continue
        peers = [tuple(map(int, x.split("/"))) for x in pairs.split(",")]
        i = int(row)
        require(i not in graph and i not in dict(peers) and len(dict(peers)) == len(peers)
                and 1 <= len(peers) <= 3 and int(left) >= 0, "Invalid case")
        graph[i] = int(left), dict(peers)
    return graph


def score(graph, omit=()):
    """Remove controls only, without adding replacements or deleting forecast roles."""
    n = hits = 0
    expected = F(0)
    for left, peers in graph.values():
        kept = [value for key, value in peers.items() if key not in omit]
        if kept:
            n += 1
            hits += left <= 2
            expected += F(sum(x <= 2 for x in kept), len(kept))
    require(n, "No forecasts with controls")
    return dict(n=n, hits=hits, expected=str(expected), excess=str(hits - expected),
                gain_points=float(100 * (hits - expected) / n))


def concentration(weights):
    return float(F(sum(weights)**2, sum(x*x for x in weights)))


def inspect(graph):
    uses, weight = Counter(), Counter()
    outcomes = defaultdict(set)
    contexts = defaultdict(Counter)
    for _, peers in graph.values():
        for j, left in peers.items():
            uses[j] += 1
            weight[j] += F(1, len(peers))
            outcomes[j].add(left <= 2)
            others = [v for k, v in peers.items() if k != j]
            label = "hit" if left <= 2 else "miss"
            contexts[j][f"{label}_others_{sum(v <= 2 for v in others)}_of_{len(others)}"] += 1
    require(sum(weight.values()) == len(graph), "Mass imbalance")
    deletions = {j:score(graph, {j}) for j in uses}
    by_gain = sorted(uses, key=lambda j: (F(deletions[j]["excess"])/deletions[j]["n"], j))
    return dict(base=score(graph), candidates=uses.total(), peers=len(uses),
                reused=sum(m > 1 for m in uses.values()), both_roles=len(uses.keys() & graph.keys()),
                mixed_outcomes=sum(len(v) == 2 for v in outcomes.values()),
                most_uses=sorted(j for j in uses if uses[j] == max(uses.values())),
                minimum_after_omission=by_gain[0], maximum_after_omission=by_gain[-1],
                equal_edges=concentration(uses.values()), equal_forecasts=concentration(weight.values()),
                omit_both=score(graph, {52,129}),
                by_control={j:dict(uses=uses[j], weight=str(weight[j]), contexts=contexts[j],
                                   omitted=deletions[j])
                            for j in uses})


def degrees(forecasts, edges, matching):
    """All (single-use, repeated, maximum reached) states on one date."""
    states = {(0, 0, False):(0, 0)}
    for peers in range(1, edges + 1):
        nxt = {}
        for (used, singles, hit), (lo, hi) in states.items():
            for degree in range(1, min(forecasts, 15, edges - used) + 1):
                key = used+degree, singles+(degree == 1), hit or degree == 15
                a, b = nxt.get(key, (edges**2, 0))
                nxt[key] = min(a, lo+degree**2), max(b, hi+degree**2)
        states = nxt
        if peers >= matching:
            for (total, s, hit), (lo, hi) in states.items():
                if total == edges:
                    yield s, peers-s, hit, lo, hi


def limits(days, singles=48, repeated=43):
    # Retain extrema for the same day-count state. Roles and edges are
    # not reconstructed. The endpoints may be infeasible for the actual graph.
    stages = sorted((list(degrees(*row)) for row in days), key=len)
    states = {(0, 0, False):(0, 0)}
    for stage in stages:
        nxt = {}
        for a, b, hit, low, high in stage:
            for (s, r, old), (lo, hi) in states.items():
                if s+a > singles or r+b > repeated:
                    continue
                key = s+a, r+b, hit or old
                x, y = nxt.get(key, (float("inf"), 0))
                nxt[key] = min(x, lo+low), max(y, hi+high)
        states = nxt
    require((singles, repeated, True) in states, "No feasible reuse counts")
    return states[singles, repeated, True]


def peer_mass(f, p, degree=15):
    # Each peer can occur at most once per forecast.
    require(f <= p <= 3*f and 1 <= degree <= f, "Invalid margins")
    options = []
    for triples in range(max(0, p-2*f), (p-f)//2 + 1):
        singles = 2*f-p+triples
        doubles = p-f-2*triples
        weights = [F(1,3)]*triples + [F(1,2)]*doubles + [F(1)]*singles
        options.extend([sum(weights[:degree]), sum(weights[-degree:])])
    return min(options), max(options)


def pacific(files):
    claim = " ".join(files["discoveries/closing-disjoint.md"].split())
    require(all(k in claim for k in ("91 distinct peers", "43 appear repeatedly",
            "19310 as often as 15 times", "29 also make a matched forecast")), "Pacific margins")
    report = files["experiments/recheck-closing-disjoint/score.txt"]
    section = report.split("== R: reproduction of #2656 ==")[1].split("Without GAL")[0]
    regex = r"^    (\d{4}-\d\d-\d\d): forecasts (\d+), pairs (\d+), max set (\d+),"
    days = {day:tuple(map(int, vals)) for day, *vals in re.findall(regex, section, re.M)}
    require(len(days) == 28 and list(map(sum, zip(*days.values()))) == [129,249,71],
            "Pacific day counts")
    lo, hi = limits(days.values())
    envelope = {d:peer_mass(f, p) for d, (f, p, _) in days.items() if f >= 15}
    return dict(distinct_rows=129+91-29, counts=days,
                date_index=dict(zip(("forecasts", "edges", "single_use"),
                                    map(concentration, zip(*days.values())))),
                edge_weight_square_bounds=[lo, hi], edge_index_bounds=[249**2/hi,249**2/lo],
                peer15_mass_by_possible_date={d:list(map(str, v)) for d,v in envelope.items()})


def run(files):
    reference = t78(files["experiments/retagged-closing-cases.csv"])
    text = files["experiments/w01-single-use/audit.txt"]
    require(cases(text, "S19A", "b0") == reference, "Two sources disagree")
    panels = {}
    for panel in ("S19A", "S01"):
        for policy in ("0","1"):
            base = cases(text, panel, "b" + policy)
            rebuilt = cases(text, panel, "l" + policy)
            require(not (rebuilt.keys() - base.keys()), "Unexpected new forecast")
            fixed = {i for i, (_, peers) in base.items() if peers.keys() - {52, 129}}
            require(fixed == rebuilt.keys(), "Different denominators after two removals")
            row = inspect(base)
            row["rematched_both"] = score(rebuilt)
            panels[panel + ("_old" if policy == "0" else "_list")] = row
    return dict(dominica=panels, pacific=pacific(files))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, help="Directory of pinned inputs instead of Git")
    args = parser.parse_args()
    try:
        result = run(snapshot(args.snapshot))
        print(json.dumps(dict(revision=REV, **result), indent=2, sort_keys=True))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
