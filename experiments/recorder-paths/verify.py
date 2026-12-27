"""Independent reconstruction from the published #2761 fit and original recorder data."""
import argparse
import hashlib
import math
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.spatial import Delaunay

sys.path.insert(0, str(Path("experiments/right-whale-replies").resolve()))
import review_check as rc

SHA = "2f2b92328cc8224da2acd6e920f9bcb4f1c1ae98fca679f584727bfa6b24ba63"


def refit(data, grouped, reverse):
    def once(z=None):
        return rc.Bay(*data, back=reverse, group=data[1] if grouped else None).fit(z, sd=2)
    first = once()
    rng = np.random.default_rng(1)
    rest = [once(first.z * rng.uniform(.3, 1.7, len(first.z))) for _ in range(8)]
    return max([first] + rest, key=lambda fit: fit.val)


def sample(model, z, distances, draws, reverse):
    """Rebuild each intensity from a knot interpolation and its own candidate list."""
    t, m, g = model.t, model.m, model.g
    k, r = len(distances), len(model.In)
    assert np.all(np.diff(t) > 0)
    knots = model.knots
    baseline = []
    for i in range(k):
        eta = model.X[i] @ z[8*i:8*i+8] + .6 * z[9*k+r:]
        baseline.append(np.exp(np.clip(eta, -40, 8)))
    own = z[8*k:9*k] * np.bincount(m) / model.Iown
    cross = z[9*k:9*k+r] * 100 / model.In
    u = np.random.default_rng(3510).random((draws, len(t)))
    output = np.empty_like(u, dtype=np.int32)
    expected = 0.
    for i, (time, site) in enumerate(zip(t, m)):
        d = distances[site, m[:i]]
        ages = time - (t[:i] + d / 90)
        active = np.flatnonzero((d < 10) & (ages > 0))
        near = m[active] != site
        rates = np.where(near, cross[g[i]], own[site]) * np.exp(-.151 * ages[active])
        bg = np.interp(time, knots, baseline[site])
        total = math.fsum(rates) + bg
        expected += rates[near].sum() / total
        # The background occupies the first stretch, followed by possible parents in order.
        index = np.searchsorted(np.cumsum(rates), u[:, i] * total - bg)
        index[u[:, i] * total < bg] = len(active)
        output[:, i] = np.append(active, -1)[index]
    links = 100 * z[9*k:9*k+r].sum()
    assert abs(links - expected) < .1
    if r == 1:
        assert abs(links - (194 if reverse else 268)) < 1
    print("links fitted", links, "conditional", expected, flush=True)
    return output


def positions(path, dist):
    data = rc.load(path)["data"]
    coords = np.radians(np.column_stack((data["Longitude"], data["Latitude"])))
    marks = np.asarray(data["marks"], int)
    unique = [np.unique(coords[marks == i], axis=0) for i in range(len(dist))]
    assert all(len(p) == 1 for p in unique)
    raw = np.vstack(unique)
    origin = raw.mean(axis=0)
    xy = (raw - origin) * [6371 * math.cos(origin[1]), 6371]
    assert np.max(abs(np.linalg.norm(xy[:, None] - xy[None, :], axis=-1) - dist)) <= .2
    return xy


def domains(xy):
    """Empty circles from Delaunay triangles. Check all ties exactly on decimal sites."""
    from fractions import Fraction
    sites = [(Fraction(str(a)), Fraction(str(b))) for a, b in xy]
    groups, reach = set(), set()

    def witness(h, v):
        radius = [(p - h)**2 + (q - v)**2 for p, q in sites]
        face = tuple(i for i, q in enumerate(radius) if q == min(radius))
        if sorted(radius)[2] < Fraction(9999, 1000)**2:
            reach.add(face)
        return face

    for x, y in sites:
        groups.add(witness(x, y))
    for i, j, k in Delaunay(xy).simplices:
        x, y = sites[i]
        a, b = sites[j][0] - x, sites[j][1] - y
        c, d = sites[k][0] - x, sites[k][1] - y
        det = a*d - b*c
        r, s = (a*a + b*b)/2, (c*c + d*d)/2
        face = witness(x + (r*d - s*b)/det, y + (s*a - r*c)/det)
        assert {i, j, k}.issubset(face)
        groups.add(face)
    for (a, b), (c, d) in combinations(sites, 2):
        witness((a+c)/2, (b+d)/2)
    assert all(any(set(f) <= set(q) for q in reach) for f in groups)
    assert all(any(set(q) <= set(f) for f in groups) for q in reach)
    print("anchor sets with third recorder in reach", len(groups))
    pairs = {(i,) for i in range(len(xy))}
    for face in groups:
        pairs.update(combinations(face, 2))
    return tuple(tuple(sum(1 << n for n, face in enumerate(sorted(faces)) if i in face)
                       for i in range(len(xy))) for faces in (groups, pairs))


def distances(xy, expansion):
    """Primal vertices and rays, rather than combinations of dual bounds."""
    theta = np.deg2rad(np.arange(360))
    u = np.column_stack((np.cos(theta), np.sin(theta)))
    bounds = []
    for i, origin in enumerate(xy):
        vec = np.delete(xy, i, 0) - origin
        size = np.linalg.norm(vec, axis=1)
        A, b = vec / size[:, None], size / 2 + expansion
        vertices = []
        for pair in combinations(range(len(b)), 2):
            mat = A[list(pair)]
            if abs(np.linalg.det(mat)) < 1e-8:
                continue
            point = np.linalg.solve(mat, b[list(pair)])
            if np.all(A @ point <= b + 1e-9):
                vertices.append(origin + point)
        support = (u @ np.array(vertices).T).max(axis=1)
        for a, c in A:
            for ray in ([c, -a], [-c, a]):
                if np.max(A @ ray) < 1e-10:
                    support[u @ ray > 1e-10] = np.inf
        bounds.append(support)
    h = np.asarray(bounds)
    gaps = -h[:, None, :] - np.roll(h, 180, axis=1)[None, :, :]
    return np.maximum(0, gaps.max(axis=2) - .001)


def conflicts(xy, t, m):
    basic = distances(xy, 0)
    for sep, speed, error, travel in ((basic, 3.7, .001, True), (basic, 3.7, .001, False),
                                      (distances(xy, .1), 14.8, 2, True),
                                      (distances(xy, -.05), 3.7, .001, True)):
        # Required difference in detection time, in minutes.
        dt = sep * (60/speed - (1/90 if travel else 0)) - 2*error/60
        def mask(i):
            active = (np.abs(t - t[i]) < dt[m[i], m])
            return int.from_bytes(np.packbits(active, bitorder="little").tobytes(), "little")
        yield [mask(i) for i in range(len(t))]


def incompatible(mask, bitset, events):
    """One conflict suffices. Can deleting one endpoint erase every conflict?"""
    shared = None
    for i in events:
        others = mask[i] & bitset
        if others:
            endpoints = 1 << i
            if others & (others - 1) == 0:
                endpoints |= others
            shared = endpoints if shared is None else shared & endpoints
            if not shared:
                return 1, 1
    return int(shared is not None), 0


def votes(allowed, children):
    """Keep the most compatible child optima. Each other edge can be cut for one."""
    if not children:
        return allowed, 0
    if len(children) == 1:
        both = allowed & children[0]
        return (both, 0) if both else (allowed, 1)
    # bit k belongs to layer j when anchor k accepts at least j child optima.
    layers = [allowed]
    for options in children:
        layers.append(0)
        for j in range(len(layers)-1, 0, -1):
            layers[j] |= layers[j-1] & options
        if not layers[-1]:
            layers.pop()
    return layers[-1], len(children) - len(layers) + 1


def families(parent, marks, domains, masks):
    """Compress runs of uncuttable edges and score only mixed-label components."""
    root, rep, members, tree = [], [], defaultdict(list), defaultdict(list)
    for i, p in enumerate(parent):
        r = root[p] if p >= 0 else i
        root.append(r)
        members[r].append(i)
        if p < 0:
            rep.append(i)
        elif marks[i] == marks[p]:
            rep.append(rep[p])
        else:
            rep.append(i)
            tree[r].append((i, rep[p]))
    for r, edges in sorted(tree.items()):
        nodes = members[r]
        cuts = []
        for domain in domains:
            cost = 0
            children = defaultdict(list)
            for i, p in reversed(edges):
                poss, extra = votes(domain[marks[i]], children.get(i, ()))
                cost += extra
                children[p].append(poss)
            cuts.append(cost + votes(domain[marks[r]], children[r])[1])
        bitset = sum(1 << i for i in nodes)
        lower = [v for mask in masks for v in incompatible(mask, bitset, nodes)]
        yield [r, len(edges), *cuts, *lower]


def compare(folder, name, parents, sites, model, howmany):
    t, m = model.t, model.m
    domain = domains(sites)
    masks = tuple(conflicts(sites, t, m))
    order = m.tolist()
    aggregate = []
    for draw in range(howmany):
        mixed = list(families(parents[draw].tolist(), order, domain, masks))
        if draw == 0 and folder:
            actual = np.loadtxt(folder / (name+"-first.csv"), delimiter=",", dtype=int, ndmin=2)
            if sorted(actual.tolist()) != mixed:
                a, b = set(map(tuple, actual.tolist())), set(map(tuple, mixed))
                raise ValueError(("Family mismatch", len(a-b), len(b-a)))
        aggregate.append(np.sum(np.asarray(mixed, dtype=int).reshape(-1, 12)[:, 1:], axis=0))
    if folder:
        actual = np.loadtxt(folder / (name+"-scores.csv"), delimiter=",", dtype=int, ndmin=2)
        delta = np.count_nonzero(actual[:howmany] != aggregate, axis=0)
        assert not np.any(delta), (name, "column differences", delta)
    print(name, howmany, "mean link, upper, pair-only, motion pairs", np.mean(aggregate, axis=0), flush=True)

    tests = [(0, name + "-refined.csv")]
    if name == "common-forward":
        tests.append((2, "relaxed-refined.csv"))
    for index, filename in tests:
        costs = [sharper(p.tolist(), order, masks[index]) for p in parents[:howmany]]
        if folder:
            expected = np.loadtxt(folder / filename, dtype=int)
            np.testing.assert_array_equal(costs, expected[:howmany])
        print(filename, "mean", np.mean(costs), flush=True)


def cover(paths):
    """Use or forbid one edge. Each path is a bitset of mixed-label edges."""
    if not paths:
        return 0
    if 0 in paths:
        return math.inf
    if len(paths) == 1:
        return 1
    first = min(paths, key=int.bit_count)
    bit = first & -first
    take = 1 + cover({q for q in paths if not q & bit})
    if first == bit or take == 1:
        return take
    return min(take, cover({q & ~bit for q in paths}))


def sharper(parent, marks, masks):
    """Form paths between conflicting calls by XOR of their two paths to the root."""
    root, prefix = [], []
    bits, count, paths = defaultdict(int), defaultdict(int), defaultdict(set)
    for i, p in enumerate(parent):
        r = root[p] if p >= 0 else i
        root.append(r)
        code = prefix[p] if p >= 0 else 0
        if p >= 0 and marks[i] != marks[p]:
            code |= 1 << count[r]
            count[r] += 1
        prefix.append(code)
        if count[r]:
            found = masks[i] & bits[r]
            while found:
                low = found & -found
                paths[r].add(code ^ prefix[low.bit_length()-1])
                found ^= low
        bits[r] |= 1 << i
    return sum(map(cover, paths.values()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--against", type=Path, help="Local run.py output directory from the same environment")
    parser.add_argument("--draws", type=int, default=2048, choices=range(1, 2049), metavar="1..2048")
    args = parser.parse_args()
    if hashlib.sha256(args.input.read_bytes()).hexdigest() != SHA:
        parser.error("Unexpected ccb.RData version")
    data = rc.read(args.input)
    assert len(data[0]) == 2750
    sites = positions(args.input, data[2])
    for grouped in (False, True):
        for reverse in (False, True):
            name = ("group" if grouped else "common") + ("-reverse" if reverse else "-forward")
            model = refit(data, grouped, reverse)
            parents = sample(model, model.z, data[2], args.draws, reverse)
            if args.against:
                with np.load(args.against / (name + ".npz"), allow_pickle=False) as f:
                    for key, value in (("t", model.t), ("m", model.m), ("D", data[2]), ("z", model.z)):
                        np.testing.assert_allclose(value, f[key], rtol=0, atol=1e-8)
                    np.testing.assert_array_equal(parents, f["parents"][:args.draws])
            compare(args.against, name, parents, sites, model, args.draws)


if __name__ == "__main__":
    main()
