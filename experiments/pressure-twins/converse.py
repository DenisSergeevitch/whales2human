"""An integer check of the signed-image identity. The proof does not depend on this search."""

import itertools
from collections import Counter
from fractions import Fraction


def atom(length, h, z):
    # One period of the source distribution and its reflection about the instrument.
    period = 4 * length
    images = [(z, 1), (-z, -1), (2 * length - z, 1), (2 * length + z, -1)]
    weights = Counter()
    for pos, w in images:
        for tick in ((pos - h) % period, (h - pos) % period):
            weights[tick] += w
    return tuple(sorted((t, v) for t, v in weights.items() if v))


def target(length, h):
    if 3 * h != 2 * length:
        return set()
    return {(h + d, d, h - d) for d in range(1, length // 3)}


def grid():
    planes = candidates = matches = 0
    witnesses = []
    for length in range(4, 61):
        for h in range(1, length):
            planes += 1
            by_source = {z: atom(length, h, z) for z in range(1, length)}
            inverse = {v: z for z, v in by_source.items()}
            assert len(inverse) == len(by_source) and () not in inverse
            found = set()
            for u, v in itertools.combinations_with_replacement(by_source, 2):
                vec = dict(by_source[u])
                for i, w in by_source[v]:
                    vec[i] = vec.get(i, 0) + w
                sig = tuple(sorted((i, x) for i, x in vec.items() if x))
                candidates += len(inverse)
                if sig in inverse:
                    found.add((inverse[sig], u, v))
            assert found == target(length, h), (length, h, found)
            matches += len(found)
            if found:
                witnesses.append((length, h, len(found)))
    print("depth grids 4 through 60 inclusive; receiver placements", planes)
    print("ordered single versus unordered pair with repetition", candidates)
    print("exact matches", matches, "unexpected 0 missing 0")
    print("length,receiver,solutions", witnesses)


def beyond():
    # A bad plane for two versus three depths does not have to be at two thirds.
    for h in (2, 4):
        xs = [z for z in range(1, 10, 2)]
        depth = 10
        offsets = range(1, depth)
        single = {z: dict(atom(depth, h * 2, z)) for z in offsets}
        examples = []
        for signs in itertools.product((-1, 1), repeat=len(xs)):
            if sum(signs) != 1:
                continue
            val = Counter()
            for z, s in zip(xs, signs, strict=True):
                for i, k in single[z].items():
                    val[i] += s * k
            if not any(val.values()):
                aa = tuple(z for z, s in zip(xs, signs, strict=True) if s == 1)
                bb = tuple(z for z, s in zip(xs, signs, strict=True) if s == -1)
                examples.append((aa, bb))
        assert examples == [((1, 3, 9), (5, 7))]
        print("three versus two:", Fraction(h * 2, depth), examples)


if __name__ == "__main__":
    grid()
    beyond()
