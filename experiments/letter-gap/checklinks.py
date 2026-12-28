"""Audit connected links before intersecting with the eligible training set."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from runpy import run_path
import sys

import pandas as pd

verify = run_path(str(Path(__file__).with_name("verify.py")))
train, test = verify["samples"]()
path = Path("tools/coda-pairs.csv")
assert sha256(path.read_bytes()).hexdigest() == "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
links = pd.read_csv(path).query("table == 'S19A'")
times = pd.read_csv(Path(sys.argv[1]) / "time.csv", usecols=["Tag", "codaNUM2018"])
times.index += 2
graph = defaultdict(set)
for pair in links.itertuples():
    a, b = pair.line, pair.other_line
    assert times.at[a, "Tag"] == pair.tag and times.at[b, "Tag"] == pair.other_tag
    graph[a].add(b)
    graph[b].add(a)

seen = set()
groups = []
for start in graph:
    if start in seen:
        continue
    stack = [start]
    component = set()
    while stack:
        node = stack.pop()
        if node not in component:
            component.add(node)
            stack.extend(graph[node] - component)
    seen.update(component)
    keys = times.loc[sorted(component), "codaNUM2018"].astype(int)
    groups.append([k for k in keys if k in train.index])
print("links vertices components", len(links), len(seen), len(groups))
print("eligible per linked component", sorted(Counter(map(len, groups)).items()))
multiple = [g for g in groups if len(g) > 1]
print("multiple groups rows switch disagreement groups", len(multiple), sum(map(len, multiple)),
      sum(train.loc[g, "switch"].nunique() > 1 for g in multiple))
print("paired states by line order", sorted(Counter(
    tuple(map(int, train.loc[g, "switch"])) for g in multiple).items()))
if multiple:
    for label, drop in [("first", slice(1, None)), ("last", slice(None, -1)), ("remove", slice(None))]:
        sample = train.drop([k for g in multiple for k in g[drop]])
        print(label, "train switches dates", len(sample), sample.switch.sum(), sample.date.nunique())
        verify["check"](sample, test)
