"""T-4911. Reuse T-4420's broad frontier. Build and verify a fixed-time witness."""
from collections import Counter
from fractions import Fraction as Q
from itertools import chain, product
from math import lcm
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "audit-packets"))
from roster import changes, excess, roster
from packets import frontier


def deletion_check():
    """Test the strict bound after deleting any one bit of a short word."""
    count = 0
    for n in range(1, 10):
        for word in product(range(2), repeat=n):
            for i in range(n):
                smaller = word[:i] + word[i+1:]
                assert changes(smaller) <= changes(word)
                assert excess(smaller) - excess(word) < 2
                count += 1
    return count


def allocate(blocks, limit):
    """Minimize score for each affordable total. Remember one allocation."""
    rows = [frontier(b) for b in blocks]  # T-4420, cap one, both roles may advance
    d = lcm(*(v[0].denominator for row in rows for v in row.values()))
    dp = {0: (0, ())}
    for row in rows:
        nxt = {}
        for k in sorted(row):
            add = row[k][0] * d
            assert add.denominator == 1
            for j, (subtotal, path) in dp.items():
                if j + k > limit:
                    continue
                new = subtotal + add.numerator
                if j+k not in nxt or new < nxt[j+k][0]:
                    nxt[j+k] = new, path + (k,)
        dp = nxt
    return {k: (Q(value, d), path) for k, (value, path) in dp.items()}


def restricted(block, budget):
    """No advance or deletion. Every paid row flips and has exactly one miss."""
    states = {(0, 0, 0): (0, ()), (0, 0, 1): (0, ())}
    for i, bit in enumerate(block.word):
        choices = [(bit,)]
        if i+1 < len(block):
            choices.extend([(1-bit, 0), (1-bit, 1)])
        dest = {}
        for (paid, ones, last), (switches, path) in states.items():
            for token in choices:
                k = paid + len(token) - 1
                remaining = max(0, len(block)-i-2)  # exclude terminal
                if k > budget or k + remaining < budget:
                    continue
                key = (k, ones + sum(token), token[-1])
                new = switches + (token[0] != last) + (token[0] != token[-1])
                if key not in dest or new < dest[key][0]:
                    dest[key] = new, path + (token,)
        states = dest
    n = len(block) + budget
    return min((s - Q(2*b*(n-b), n), path)
               for (k, b, _), (s, path) in states.items() if k == budget)


def recount(block, path):
    """Verify actual charges and interior times. Compute the score directly."""
    assert len(path) == len(block) and len(path[-1]) == 1
    stats = Counter()
    word = []
    previous = None
    for i, token in enumerate(path):
        flip = token[0] != block.word[i]
        assert 1 <= len(token) <= 3 and flip == (len(token) > 1)
        stats.update(bad=int(flip or len(token) > 1), flips=int(flip),
                     misses=len(token)-1, exceptions=int(len(token) == 3))
        for j, bit in enumerate(token):
            assert bit in (0, 1)
            t = block.times[i]
            if j:
                t += (1 - Q(1, 2**j)) * (block.times[i+1] - t)
                assert block.times[i] < t < block.times[i+1]
            assert previous is None or previous < t
            previous = t
            word.append(bit)
    stats.update(switches=changes(word), size=len(word), ones=sum(word))
    return excess(word), stats


def witness(blocks, path, extra):
    """Try both values for one extra bit after an existing missed bit."""
    selected = []
    offers = []
    base = Q()
    for j, (block, k) in enumerate(zip(blocks, path, strict=True)):
        value, tokens = restricted(block, k)
        check, stats = recount(block, tokens)
        assert value == check and stats["bad"] == k
        selected.append(tokens)
        base += value
        if extra:
            for i, token in enumerate(tokens):
                if len(token) == 2:
                    for bit in (0, 1):
                        new = tokens[:i] + (token + (bit,),) + tokens[i+1:]
                        gain = value - excess(tuple(chain.from_iterable(new)))
                        offers.append((gain, block.times[i+1]-block.times[i], j, i, new))
    if extra:
        gain, _, j, _, new = max(offers)
        _, a = recount(blocks[j], selected[j])
        _, b = recount(blocks[j], new)
        print("  exceptional block size, ones, switches",
              *(a[key] for key in ("size", "ones", "switches")), "to",
              *(b[key] for key in ("size", "ones", "switches")), "| improvement", gain)
        selected[j] = new
    total, count = Q(), Counter()
    for block, tokens in zip(blocks, selected, strict=True):
        score, stats = recount(block, tokens)
        count.update(stats)
        total += score
    assert total == base - (gain if extra else 0)
    assert count["bad"] == count["flips"] == sum(path)
    assert count["misses"] == count["bad"] + extra and count["exceptions"] == extra
    assert total <= 0
    print("  feasible flips, misses, double gaps, switches, size",
          *(count[key] for key in ("flips", "misses", "exceptions", "switches", "size")),
          "| excess", f"{float(total):+.9f}")
    by_date = Counter()
    for block, k in zip(blocks, path, strict=True):
        by_date[block.rank] += k
    print("  bad by date rank 1 to 14", *(by_date.get(i, "-") for i in range(1, 15)))
    return base


def check(blocks, old):
    n = sum(map(len, blocks))
    dp = allocate(blocks, old)
    assert min(k for k, (x, _) in dp.items() if x <= 0) == old
    # If the original minimum is exactly two, the strict bound still excludes zero.
    lower = min(k for k, (x, _) in dp.items() if x < 2)
    print("N, blocks, switches", n, len(blocks), sum(changes(b.word) for b in blocks))
    for k in range(old-2, old+1):
        best = min(x for j, (x, _) in dp.items() if j <= k)
        print("  old minimum through", k, f"{float(best):+.9f}")
    assert lower in (old-1, old)
    best, path = dp[lower]
    base = witness(blocks, path, int(lower < old))
    assert base == best
    print("  original and revised cost", old, lower)
    assert (n, len(blocks), old, lower) in {
        (2829, 216, 78, 77), (1563, 145, 45, 45),
        (2863, 228, 78, 77), (1597, 157, 45, 45)}


def main(source, register):
    print("Short-word single deletions", deletion_check())
    for both in (True, False):
        blocks, largest = roster(source, register, both)
        assert largest == 4 and sum(len(b) for b in blocks if b.rank == largest) == 1266
        check(blocks, 78)
        check([b for b in blocks if b.rank != largest], 45)


if __name__ == "__main__":
    main(*sys.argv[1:])
