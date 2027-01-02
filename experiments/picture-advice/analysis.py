"""Did the revised picture labels recover missed planted clicks at a cost in false additions?"""
import csv
import hashlib
from pathlib import Path
from collections import Counter, defaultdict

FILES = {
    "experiments/buzz-ends-in-sound/second/labels.csv":
        "6436dcff5f23e4a7e287b64bd0e1a71c647f177fcf73ff601088f535f0d730dc",
    "experiments/buzz-ends-in-sound/second/ends.csv":
        "f265322f2bf96062024ce8bb681301931e719f50b3c9fd502c54ea1a920592a3",
}


def load(path):
    f = Path(path)
    if hashlib.sha256(f.read_bytes()).hexdigest() != FILES[path]:
        raise ValueError(f"Unexpected input {path}")
    with f.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


table1, table2 = map(load, FILES)


days = {r["id"]: r["date"] for r in table2}
tests = []
for r in table1:
    if not r["planted"] or r["truth"] not in ("0", "1"):
        continue
    before, after = [sum(r[f"eyes_{j}{suffix}"] == "own" for j in (1, 2))
                     for suffix in ("_before_advice", "")]
    tests.append((days[r["id"]], r["planted"].split("/")[-1],
                  r["program"] == "1", before, after, int(r["truth"])))
print(len(tests), "printed trials, excluded", len(table1) - len(tests))
print("truth", sum(x[-1] for x in tests), "dates", len(set(x[0] for x in tests)))


def decide(program, votes, needed):
    return int(program or votes >= needed)


assert not decide(False, 1, 2) and decide(False, 1, 1)


def compare(rows, needed, detail=False):
    raw = Counter()
    revised = Counter()
    changes = Counter()
    for _, _, program, before, after, truth in rows:
        a = decide(program, before, needed)
        b = decide(program, after, needed)
        raw[a, truth] += 1
        revised[b, truth] += 1
        if a != b:
            changes[truth, b] += 1
    delta_miss = revised[0, 1] - raw[0, 1]
    delta_extra = revised[1, 0] - raw[1, 0]
    assert changes[1, 0] - changes[1, 1] == delta_miss
    assert changes[0, 1] - changes[0, 0] == delta_extra
    if detail:
        for label, counts in (("earlier", raw), ("final", revised)):
            print(needed, label, "votes TP FP FN TN",
                  counts[1, 1], counts[1, 0], counts[0, 1], counts[0, 0])
        print("switches added true, removed true, added false, removed false",
              changes[1, 1], changes[1, 0], changes[0, 1], changes[0, 0])
        print(f"loss change: {delta_miss} + ({delta_extra}) * FP cost")
    return delta_miss + delta_extra


print("program TP FP FN TN", *(sum(s == c and t == v for _, _, s, _, _, t in tests)
                              for c, v in [(1, 1), (1, 0), (0, 1), (0, 0)]))
for q in (2, 1):
    compare(tests, q, detail=True)
print("group n change(two) change(one) delete-group(two)")
for idx in (0, 1):
    groups = defaultdict(list)
    for x in tests:
        groups[x[idx]].append(x)
    for group, subset in sorted(groups.items()):
        print(group, len(subset), compare(subset, 2), compare(subset, 1),
              compare([x for x in tests if x[idx] != group], 2))
