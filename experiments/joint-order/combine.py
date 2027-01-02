"""Join per-block profiles and bracket the optimum, including rounding."""
from dataclasses import dataclass
from fractions import Fraction as Q
import numpy as np
from repair import packed, witness

SCALE = 10**9
END = 600


def budgets(panel):
    n = sum(map(len, panel))
    return n//100, n//20


def frontier(num, size):
    """Round U-S down per block and remove dominated options."""
    table = (num*SCALE)//(size+np.arange(num.shape[1]))
    running = np.maximum.accumulate(np.maximum.accumulate(table, 0), 1)
    keep = (running == table)
    keep[1:] &= table[1:] > running[:-1]
    keep[:, 1:] &= table[:, 1:] > running[:, :-1]
    return [(int(i), int(j), int(table[i, j]), int(num[i, j]))
            for i, j in zip(*np.nonzero(keep))]


def extend(old, options):
    rows, cols = old.shape
    assert options[0][:2] == (0, 0)
    new = old + options[0][2]
    for i, j, value, _ in options[1:]:
        view = new[i:, j:]
        np.maximum(view, old[:rows-i, :cols-j]+value, out=view)
    return new


@dataclass
class Attained:
    errors: int
    misses: int
    s: int
    u: Q

    @property
    def excess(self):
        return self.s-self.u


class Panel:
    def __init__(self, blocks, delta, cap=1, max_misses=None, trim=True):
        self.blocks = blocks
        self.delta, self.cap = delta, cap
        self.e, self.m = budgets(blocks)
        maximum = self.m if max_misses is None else max_misses
        self.trimmed = trim and cap != 1
        self.steps = [np.zeros((self.e+1, maximum+1), np.int64)]
        self.options = []
        for b in blocks:
            num = packed(b, delta, self.e, cap, maximum, trim)
            options = frontier(num, len(b))
            self.options.append(options)
            self.steps.append(extend(self.steps[-1], options))
        self.table = self.steps[-1]
        assert np.all(np.diff(self.table, axis=0) >= 0)
        assert np.all(np.diff(self.table, axis=1) >= 0)

    def upper(self, e, m):
        """Add a strict one-tick allowance per block.

        Beyond n insertions any completion can be shortened to at most
        n while losing at most half a unit of U-S per removed start.
        """
        x = self.table[e, m]
        if self.trimmed:
            bonus = np.arange(m, -1, -1, dtype=np.int64)*(SCALE//2)
            x = max(self.table[e, :m+1]+bonus)
        return int(x)+len(self.blocks)

    def erased(self, e=None, m=None):
        e = self.e if e is None else e
        m = self.m if m is None else m
        if self.table[e, m] >= 0:
            return True
        if self.upper(e, m) <= 0:
            return False
        raise ArithmeticError('Unresolved interval')

    def excess(self, e, m):
        # Print the upper endpoint of the enclosure for minimum S-U.
        x = int(self.table[e, m])
        assert self.upper(e, m)-x == len(self.blocks)
        self.erased(e, m)
        return -x/SCALE

    def threshold(self, e):
        rows = np.flatnonzero(self.table[e] >= 0)
        if not len(rows):
            assert not self.erased(e, self.table.shape[1]-1)
            return None
        k = int(rows[0])
        assert self.erased(e, k) and (not k or not self.erased(e, k-1))
        return k

    def attain(self, e, m):
        """Backtrack and test a feasible strict order with actual insertions."""
        row, col = e, m
        s, u = 0, Q(0)
        for k in reversed(range(len(self.blocks))):
            i, j, _, num = next(
                z for z in self.options[k] if z[0] <= row and z[1] <= col
                and self.steps[k][row-z[0], col-z[1]]+z[2] == self.steps[k+1][row, col])
            p, q = witness(self.blocks[k], self.delta, i, j, self.cap, num)
            s += p
            u += q
            row -= i
            col -= j
        assert int(self.table[e, m]) <= SCALE*(u-s) < self.upper(e, m)
        assert (s <= u) == self.erased(e, m)
        return Attained(e-row, m-col, s, u)

    def omissions(self):
        """Single-date omissions by opposite prefix and suffix allocations."""
        assert self.cap == 1
        suffix = np.zeros_like(self.table)
        ranks = sorted({b.rank for b in self.blocks})
        for d in reversed(ranks):
            positions = [i for i, b in enumerate(self.blocks) if b.rank == d]
            i, k = positions[0], positions[-1]+1
            assert positions == list(range(i, k))
            e, m = budgets(self.blocks[:i]+self.blocks[k:])
            value = int((self.steps[i][:e+1, :m+1]+suffix[e::-1, m::-1]).max())
            assert value >= 0 or value+len(self.blocks)-(k-i) <= 0
            yield d, e, m, -value/SCALE
            for j in reversed(positions):
                suffix = extend(suffix, self.options[j])


def critical(blocks):
    """Cells are open at a reversal difference and closed at the next."""
    gaps = {v-t for b in blocks for i, t in enumerate(b.times) for v in b.times[i+1:]
            if v-t <= 1}
    cut = sorted(gaps | {Q(0), Q(1)})
    a, b = 0, len(cut)-1
    if Panel(blocks, cut[a]).erased():
        return Q(0), None, None
    if not Panel(blocks, cut[b]).erased():
        return None, None, None
    while b-a > 1:
        mid = (a+b)//2
        if Panel(blocks, cut[mid]).erased():
            b = mid
        else:
            a = mid
    at = Panel(blocks, cut[a])
    above = Panel(blocks, (cut[a]+cut[b])/2)
    assert not at.erased() and above.erased()
    assert above.table[above.e, above.m] == Panel(blocks, cut[b]).table[above.e, above.m]
    return cut[a], at.attain(at.e, at.m), above.attain(above.e, above.m)
