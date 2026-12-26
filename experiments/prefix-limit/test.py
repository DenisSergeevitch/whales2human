"""Exhaustive small-graph checks and exact threshold examples."""
from itertools import combinations, product
from pathlib import Path
from runpy import run_path

methods = run_path(str(Path(__file__).with_name("score.py")))
certify, distance = methods["certify"], methods["distance"]

edges = list(product(range(3), repeat=2))
nodes = list(product("LR", range(3)))
covers = [set(s) for k in range(4) for s in combinations(nodes, k)]
for mask in range(1 << len(edges)):
    graph = [(i,j) for n,(i,j) in enumerate(edges) if mask >> n & 1]
    optimum = next(len(s) for s in covers
                   if all(("L", i) in s or ("R", j) in s for i,j in graph))
    match, left, right = certify(graph)
    assert optimum == len(match) == len(left) + len(right)

# Can the two increasing integer prefixes be made equal modulo a shift?
# Integer endpoints ensure an integer shift if any feasible shift exists.
def feasible(a, b, radius):
    for shift in range(-2*radius, 2*radius+1):
        lo = [max(x,y+shift)-radius for x,y in zip(a,b)]
        hi = [min(x,y+shift)+radius for x,y in zip(a,b)]
        if all(x <= y for x,y in zip(lo,hi)):
            assert all(x < y for x,y in zip(lo,lo[1:]))
            return True
    return False


prefixes = [(0, *s) for s in combinations(range(1,8), 4)]
for x,y,r in product(prefixes, prefixes, range(3)):
    assert feasible(x,y,r) == (distance(x,y) <= 4*r)

sample = dict(ICI1="0.1", ICI2="0.2", ICI3="0.3", ICI4="0.1")
rows = {2: dict(sample, nClicks=5), 3: dict(sample, nClicks=6, ICI5="0.1"),
        4: dict(sample, nClicks=6, ICI5=""), 5: dict(sample, nClicks=4)}
end, longer, gap, flow = methods["roster"](rows, set())
pairs, closest = methods["catalogue"](end, longer, gap)
assert flow == {"short":1, "bad_sixth":1}
assert pairs == [(2,3,0)] and closest == {0:(0,2,3)}
print("512 graphs, 3675 prefix pairs with radii, lag ties and exclusions passed")
