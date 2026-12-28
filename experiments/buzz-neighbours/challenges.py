"""Post hoc checks from challenge-plan.md, separate from the primary test."""
import sys
from collections import Counter, defaultdict
from itertools import permutations
from math import prod
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from neighbours import convolve, histogram, read, stats


def block_orders(block):
    for labels in set(permutations(block.replace("?", ""))):
        available = iter(labels)
        yield "".join("?" if x == "?" else next(available) for x in block)


def local(seq, offset):
    """Keep each initial/final fragment, all gaps and every boundary edge."""
    blocks = [seq[:offset]] if offset else []
    blocks.extend(seq[i:i+4] for i in range(offset, len(seq), 4))
    states = {("?", 0): 1}
    for block in blocks:
        updated = Counter()
        for s in block_orders(block):
            n = stats(s)[2]
            for (last, k), w in states.items():
                updated[s[-1], k+n+(last == s[0] != "?")] += w
        states = updated
    counts = Counter()
    for (_, k), w in states.items():
        counts[k] += w
    return counts


def independent(histograms):
    p = {0: 1}
    for h in histograms:
        p = convolve(p, h)
    return p


def same_rank(histograms):
    """One shared quantile. Use the product denominator to represent all breakpoints."""
    denominator = prod(sum(h.values()) for h in histograms)
    jumps, k = Counter(), 0
    for h in histograms:
        unit = denominator // sum(h.values())
        prior, last = 0, 0
        for score in sorted(h):
            jumps[prior] += score - last
            prior += unit*h[score]
            last = score
    p, x = Counter(), 0
    for boundary in sorted(jumps):
        if boundary > x:
            p[k] += boundary-x
        k += jumps[boundary]
        x = boundary
    p[k] += denominator-x
    return p


def report(label, p, observed):
    total = sum(p.values())
    mean = sum(k*v for k, v in p.items())/total
    tail = min(sum(v for k, v in p.items() if k <= observed),
               sum(v for k, v in p.items() if k >= observed))
    print(f"{label:16} K={observed} expected={mean:.6f} two-sided={min(1,2*tail/total):.8g}")


def trials(dives):
    observed = sum(stats(s)[2] for _, s, _ in dives)
    for offset in range(4):
        p = independent(local(s, offset) for _, s, _ in dives)
        report(f"offset {offset}", p, observed)

    triples, near, far = Counter(), Counter(), Counter()
    whales = defaultdict(list)
    for w, s, _ in dives:
        whales[w].append(histogram(s))
        for a, b, c in zip(s, s[1:], s[2:]):
            if "?" not in (a, b, c):
                triples[w] += 1
                near[w] += (a == b) + (b == c)
                far[w] += a == c
    n, x, y = sum(triples.values()), sum(near.values()), sum(far.values())
    leave = [((x-near[w])/2 - y + far[w])/(n-triples[w]) for w in whales]
    print(f"{n} triples  near {x}/{2*n}  far {y}/{n}  difference {(x/2-y)/n:+.6f}")
    print(f"omit one individual {min(leave):+.6f} to {max(leave):+.6f}")

    groups = [(independent(h), same_rank(h)) for h in whales.values()]
    for a, b in groups:
        assert sum(a.values()) == sum(b.values())
        assert sum(k*v for k, v in a.items()) == sum(k*v for k, v in b.items())
    for e in (0, 5, 10, 100):
        mixture = [{k: (100-e)*a[k]+e*b[k] for k in set(a) | set(b)} for a, b in groups]
        report(f"common {e}%", independent(mixture), observed)


if __name__ == "__main__":
    trials(read(*sys.argv[1:]))
