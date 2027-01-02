import csv
from datetime import datetime
from itertools import combinations

import hashlib
from pathlib import Path


def read(name, digest):
    data = (Path(__file__).resolve().parents[1] / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Unexpected input " + name)
    return data.decode().splitlines()


rows = read("up-together/dives.csv",
    "9a72544b91ca200d9db8b70e3905960f76bc344816eed11281f455d4b26eadc6")

def seconds(value):
    return int(datetime.fromisoformat(value).timestamp())


def march(day, clock):
    return seconds(f"2007-03-{day}T{clock}:00Z")


tags = [4400837, 4405841, 4405843, 4405963]
starts = {}
for r in csv.DictReader(rows):
    t = int(r["whale"])
    start = seconds(r["leaves"])
    if t in tags and march(27, '18:50') <= start < march(30, '03:00'):
        starts[t, seconds(r["back"])] = start

print("all dives, selected", len(rows)-1, len(starts))
links = []
n = 0
for a, b in combinations(tags, 2):
    for v in starts:
        if v[0] != a or not march(27, '21:50') <= v[1] < march(30, '00:00'):
            continue
        n += 1
        w = min((i for i in starts if i[0] == b),
                key=lambda i: (abs(i[1]-v[1]), i[1]))
        if abs(v[1] - w[1]) <= 120:
            links.append((v, w))
print("pair comparisons", n)


def component(edges):
    remaining = set(edges)
    while remaining:
        part = {remaining.pop()}
        seen = set().union(*part)
        while True:
            more = {e for e in remaining if seen.intersection(e)}
            if not more:
                break
            remaining -= more
            part.update(more)
            seen.update(*more)
        yield sorted(part), sorted(seen)


def optimum(edges):
    if not edges:
        return 0, 0
    a, b = edges[0]
    pack = max(optimum(edges[1:])[0], 1 + optimum(
        [e for e in edges if not {a,b}.intersection(e)])[0])
    cover = 1 + min(optimum([e for e in edges if v not in e])[1] for v in (a,b))
    return pack, cover


def evaluate(label, edges):
    pack = cover = 0
    sizes = []
    for part, vertices in component(edges):
        m, c = optimum(part)
        # Independent subset enumeration, no graph recursion.
        assert m == max(k for k in range(len(part)+1)
                        for group in combinations(part, k)
                        if len(set().union(*group)) == 2*k)
        assert c == min(k for k in range(len(vertices)+1)
                        for group in combinations(vertices, k)
                        if all(set(group).intersection(e) for e in part))
        pack += m
        cover += c
        sizes.append(len(part))
    print(label, len(edges), len(set().union(*edges)), pack, cover, len(sizes),
          max(sizes, default=0), round(pack/len(edges), 4) if edges else '-')


apart = [(a,b) for a,b in links if abs(starts[a] - starts[b]) > 300]
print("sample edges vertices matching cover components largest_edges share")
evaluate('all', links)
evaluate('apart', apart)
for t in tags:
    evaluate(f"omit-{t}", [e for e in apart if all(v[0] != t for v in e)])
for day in sorted({v[1]//86400 for e in apart for v in e}):
    evaluate(f"omit-{day-march(27,'00:00')//86400+27:02d}Mar",
             [e for e in apart if all(v[1]//86400 != day for v in e)])
for part, vertices in component(apart):
    if len(part) > 1:
        print("shared example (tag, UTC return second from 27 March)",
              [(v[0], v[1]-march(27, '00:00')) for v in vertices])
        break
