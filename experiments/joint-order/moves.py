"""Individually advanced rows after the full threshold calculation."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from combine import Panel, SCALE
from repair import turns, kept, orders, place
from roster import Roster

D = Q(1, 5)


def verify_moves(block, word, picks, added):
    """Advance the later member of each selected pair. No other changes."""
    t = list(block.times)
    for i in picks:
        assert word[i:i+2] == block.word[i:i+2]
        t[i+1] = (max(t[i-1], t[i+1]-D)+t[i])/2
    assert sum(a != b for a, b in zip(t, block.times)) == len(picks)
    assert all(0 <= b-a <= D for a, b in zip(t, block.times))
    rank = sorted(range(len(t)), key=t.__getitem__)
    expected = list(range(len(t)))
    for i in picks:
        expected[i:i+2] = [i+1, i]
    assert rank == expected
    final, schedule = [word[rank[0]]], [t[rank[0]]]
    for i, sub in enumerate(added):
        assert len(sub) <= 1
        if sub:
            final.append(sub[0])
            schedule.append((t[rank[i]]+t[rank[i+1]])/2)
        final.append(word[rank[i+1]])
        schedule.append(t[rank[i+1]])
    assert all(a < b for a, b in zip(schedule, schedule[1:]))
    b, n = sum(final), len(final)
    return turns(final), Q(2*b*(n-b), n)


def swaps(block, word):
    """Flipping the middle pair of an alternating quartet saves two turns."""
    choices = []
    for i in range(1, len(word)-2):
        if choices and i-choices[-1] < 3:
            continue
        if (word[i:i+2] == block.word[i:i+2] and turns(word[i-1:i+3]) == 3
                and block.times[i+1]-block.times[i] < D):
            choices.append(i)
    return choices


def options(block, e, m, num):
    n = len(block)
    total = n+m
    out = {}
    for fee, _, _, s, path in kept(orders(block, Q(0)), e):
        if e != fee:
            continue
        bits = tuple(map(int, format(path, f'0{2*n}b')))
        word = bits[1::2]
        assert bits[::2] == block.word and turns(word) == s
        assert sum(a != b for a, b in zip(word, block.word)) == e
        choices = swaps(block, word)
        for ones in range(m+1):
            b = sum(word)+ones
            if 2*b*(total-b)-s*total != num:
                continue
            order = list(word)
            for k in range(len(choices)+1):
                if k:
                    i = choices[k-1]
                    order[i:i+2] = order[i+1], order[i]
                added = place(order, m, ones, 1)
                a, u = verify_moves(block, word, choices[:k], added)
                if (u-a-2*k)*total == num:
                    out[k] = a, u
    assert 0 in out
    return out


def solve(blocks):
    panel = Panel(blocks, Q(0))
    e, m = panel.e, panel.m
    # Lower bound uses a strict enclosure on the zero-delay minimum.
    K = 1+(-panel.upper(e, m))//(2*SCALE)
    assert -panel.upper(e, m) >= 2*(K-1)*SCALE
    original = panel.attain(e, m)
    assert original.excess > 2*(K-1) and original.excess <= 2*K
    remaining = K
    total_s, total_u = 0, Q(0)
    for k in reversed(range(len(blocks))):
        i, j, _, num = next(
            z for z in panel.options[k] if z[0] <= e and z[1] <= m
            and panel.steps[k][e-z[0], m-z[1]]+z[2] == panel.steps[k+1][e, m])
        possibilities = options(blocks[k], i, j, num)
        take = max(v for v in possibilities if v <= remaining)
        s, u = possibilities[take]
        total_s += s
        total_u += u
        remaining -= take
        e -= i
        m -= j
    print('N E M lower attained excess before after', sum(map(len, blocks)),
          panel.e-e, panel.m-m, K, K-remaining, f'{float(original.excess):.7f}',
          f'{float(total_s-total_u):.7f}')
    assert total_s-total_u == original.excess-2*(K-remaining)
    assert not remaining and total_s <= total_u


@lru_cache(maxsize=None)
def direct(word, added, ones):
    # All choices of slots and bits for a fixed composition.
    best = None
    for slots in combinations(range(len(word)-1), added):
        for chosen in combinations(slots, ones):
            bits = []
            for i, x in enumerate(word):
                bits.append(x)
                if i in slots:
                    bits.append(int(i in chosen))
            count = turns(bits)
            best = count if best is None else min(best, count)
    return best


def tiny():
    cases = 0
    for n in range(1, 8):
        for w in product((0, 1), repeat=n):
            for i in range(n):
                cut = w[:i]+w[i+1:]
                for j in range(n):
                    z = cut[:j]+w[i:i+1]+cut[j:]
                    for m in range(n):
                        for b in range(m+1):
                            assert abs(direct(w, m, b)-direct(z, m, b)) <= 2
                            cases += 1
    print('Short relocation checks', cases)


def main(source, tools='tools'):
    tiny()
    r = Roster(source, tools)
    full = r.panel()
    solve(full)
    solve([p for p in full if p.rank != r.days.index(r.largest)+1])


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with checks enabled')
    main(*sys.argv[1:])
