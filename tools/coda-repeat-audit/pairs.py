"""Check T-3074 row omission and connected components using only its published links."""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import io
import json
from pathlib import Path

DIGEST = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
# tools/coda-pairs.md lines 46–50. Only dates with links occur in the CSV.
DATES = {"sw078": "2015-03-19", "sw090": "2015-03-31", "sw091": "2015-04-01",
         "sw119": "2014-04-29", "sw133": "2016-05-12"}


def load(raw):
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError("expected tools/coda-pairs.csv at 3fcfdcb75210e1d5fd1cd55ac50d1471906e92b9")
    tables = defaultdict(list)
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8"))):
        tables[row["table"]].append(row)
    return tables


def components(graph):
    seen = set()
    for start in sorted(graph):
        if start in seen:
            continue
        stack = [start]
        group = {start}
        while stack:
            for peer in graph[stack.pop()] - group:
                group.add(peer)
                stack.append(peer)
        seen.update(group)
        yield group


def audit(rows):
    """Take one annotation table. Return aggregate counts and the exact omission set for tests."""
    graph = defaultdict(set)
    tags, choices, protected = {}, Counter(), set()
    day_pairs = Counter()
    for row in rows:
        i, j = int(row["line"]), int(row["other_line"])
        for node, tag in [(i, row["tag"]), (j, row["other_tag"])]:
            if tags.setdefault(node, tag) != tag:
                raise ValueError("inconsistent tag for one row")
        if i == j or j in graph[i] or tags[i][:5] != tags[j][:5] or tags[i] == tags[j]:
            raise ValueError("invalid, duplicated or cross-date pair")
        day_pairs[DATES[tags[i][:5]]] += 1
        graph[i].add(j)
        graph[j].add(i)

        # T-3074 tools/coda_pairs.py behind() and second(). A row can be selected repeatedly.
        out = int(row["click_twice"] or max(i, j))
        if out not in (i, j):
            raise ValueError("click_twice must name a row of this pair")
        choices[out] += 1
        if row["click_twice"] or row["part"] == "1":
            protected.update((i, j))

    omit = set(choices)
    reverse = omit.copy()
    shapes, exceptions = Counter(), []
    swaps = 0
    for group in components(graph):
        edges = sum(len(graph[node]) for node in group) // 2
        survivors = group - omit
        shapes[len(group), edges, len(survivors)] += 1
        if len(survivors) != 1:
            exceptions.append(dict(group=sorted(group), kept=sorted(survivors)))
        if len(group) == 2 and group.isdisjoint(protected):
            reverse.remove(max(group))
            reverse.add(min(group))
            swaps += 1

    def by_day(nodes):
        return Counter(DATES[tags[node][:5]] for node in nodes)

    num_groups = sum(shapes.values())
    summary = dict(
        pairs=len(rows), linked_rows=len(tags), omit=len(omit), kept=len(tags) - len(omit),
        components=num_groups, one_per_component_would_omit=len(tags) - num_groups,
        shapes=[dict(rows=v, links=e, kept=k, count=count)
                for (v, e, k), count in sorted(shapes.items())],
        exceptions=exceptions,
        picked_more_than_once={n: v for n, v in choices.items() if v > 1},
        pairs_by_date=day_pairs, omit_by_date=by_day(omit), reversed_omit_by_date=by_day(reverse),
        linked_by_tag=Counter(tags.values()), omit_by_tag=Counter(tags[n] for n in omit),
        swapped_pairs=swaps, reversed_omit_by_tag=Counter(tags[n] for n in reverse))
    return summary, omit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pairs", nargs="?", type=Path, default=Path("tools/coda-pairs.csv"))
    try:
        tables = load(parser.parse_args().pairs.read_bytes())
        result = {table: audit(rows)[0] for table, rows in tables.items()}
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
