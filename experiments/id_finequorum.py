"""One catalogue decision per eligible query on the frozen T-2540 panels."""
import csv
import sys
from collections import defaultdict, Counter
from itertools import combinations
from pathlib import Path

root = Path(__file__).resolve().parent

def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))

meta = {r["clip"]: r for r in read(Path(sys.argv[1]) / "id-audioindependence-components.csv")}
policies = defaultdict(dict)
for r in read(root / "id-finepolicy-slots.csv"):
    policies[r["panel"], r["clip"], r["pair"]][r["policy"]] = r["offer"]

rows = []
for panel in ("duration", "unmixed"):
    slots = read(root / f"id-audioguardfinebound-{panel}-slots.csv")
    for mode in ("full", "absent"):
        groups = defaultdict(list)
        possible = defaultdict(lambda: defaultdict(set))
        for r in slots:
            q = r["clip"]
            refs = r["pair"].split()
            if mode == "absent" and any(meta[i]["label"] == meta[q]["label"] for i in refs):
                continue
            p = policies[panel, q, r["pair"]]
            assert len(p) == 6 and p["high_high"] == p["original"]
            choices = set(r["options"].split())
            assert {x or "0" for x in p.values()} <= choices
            forced = next(iter(choices)) if len(choices) == 1 and "0" not in choices else ""
            components = frozenset(meta[i]["component"] for i in refs)
            for i in refs:
                possible[q][meta[i]["label"]].add(components)
            groups[q].append((components, p["original"],
                              p["original"] if len(set(p.values())) == 1 else "", forced))
        for q, group in sorted(groups.items()):
            truth = meta[q]["label"]
            # Post-score check: could even arbitrary votes corroborate one name?
            feasible = sorted(name for name, edges in possible[q].items()
                              if any(len(a | b) == 4 for a, b in combinations(edges, 2)))
            for j, rule in enumerate(("original", "five", "forced"), 1):
                offered = {x[j] for x in group if x[j]}
                one = next(iter(offered)) if len(offered) == 1 else ""
                pairs = {x[0] for x in group if one and x[j] == one}
                two = one if any(len(a | b) == 4 for a, b in combinations(pairs, 2)) else ""
                rows.append(dict(panel=panel, mode=mode, day=meta[q]["day"], query=q,
                                 truth=truth, rule=rule, eligible=len(group), names=" ".join(sorted(offered)),
                                 feasible=" ".join(feasible), distinct_pairs=len(pairs), one=one, two=two))

with (root / "id-finequorum.csv").open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
for key in sorted({(r["panel"], r["mode"], r["rule"]) for r in rows}):
    batch = [r for r in rows if (r["panel"], r["mode"], r["rule"]) == key]
    print(*key, len(batch), *(Counter("hold" if not r[k] else "hit" if r[k] == r["truth"] else "error"
                                       for r in batch) for k in ("one", "two")))
