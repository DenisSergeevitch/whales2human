"""Independent exact thresholds and rescored panels, derived only from the plan."""
from pathlib import Path
import math
import sys
from fractions import Fraction as F
from dataclasses import dataclass
from collections import defaultdict
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from margin_check import read, score, turns, info

LIMIT = 560


def flips(word):
    # Mark the changed set rather than the output stream. Only its boundary
    # edges can change the switch total. Entering/leaving this set costs
    # +1 at an original same edge and -1 at an original switch.
    n, b = len(word), word.count("1")
    shape = (n-b+1, b+1)
    plain = np.full(shape, 30000, dtype=np.int32)
    plain[0, 0] = turns(word)
    marked = np.full(shape, 30000, dtype=np.int32)
    history = []
    for j, r in enumerate(word):
        delta = 0 if not j else 1 if word[j-1] == r else -1
        history.append((marked + delta < plain, marked < plain + delta))
        forward = np.full_like(marked, 30000)
        best = np.minimum(plain + delta, marked)
        if r == "1":
            forward[:, 1:] = best[:, :-1]
        else:
            forward[1:, :] = best[:-1, :]
        plain, marked = np.minimum(plain, marked + delta), forward

    best = {}
    for zero in range(n-b+1):
        for one in range(b+1):
            k = zero + one
            # A complement has the same score and flips n-k.
            if 2*k > n:
                continue
            size = b + zero - one
            edge_count = min(plain[zero,one], marked[zero,one])
            numerator = int(edge_count)*n - 2*size*(n-size)
            if k not in best or numerator < best[k][0]:
                best[k] = numerator, zero, one
    options = []
    for k, (num, zero, one) in sorted(best.items()):
        if options and num >= options[-1][1]*n:
            continue
        changed = int(plain[zero, one] > marked[zero, one])
        chars = list(word)
        for j in reversed(range(n)):
            if changed:
                chars[j] = "10"[int(word[j])]
                if word[j] == "1":
                    one -= 1
                else:
                    zero -= 1
            changed = int(history[j][changed][zero, one])
        out = ''.join(chars)
        assert zero == one == 0
        assert sum(a != b for a,b in zip(out,word)) == k
        assert score(out) == F(num,n)
        options.append((k, F(num,n), out))
    return options


def inserted(word):
    # Opposite-endpoint edges can absorb any additions at no extra turn.
    # A constant word requires two turns if any opposite symbol is introduced.
    n = len(word)
    yield 0, score(word), word
    if n == 1:
        return
    left = word[0]
    right = '10'[int(left)]
    at = word.find(right)
    mixed = at != -1
    if not mixed:
        at = 1
    r = word.count(right)
    for k in range(1, LIMIT+1):
        target = max(r, min((n+k)//2, r+k))
        value = F(turns(word) if mixed else 2) - F(2*target*(n+k-target), n+k)
        if not mixed and value >= 0:
            continue
        add = target-r
        yield k, value, word[:at]+left*(k-add)+right*add+word[at:]


def check_word(orig, new, kind):
    if kind == 'wrong':
        assert len(orig)==len(new)
        return sum(a != b for a,b in zip(orig,new))
    assert orig[0] == new[0] and orig[-1] == new[-1]
    assert len(orig)>1 or orig==new
    tail = iter(new[1:-1])
    assert all(r in tail for r in orig[1:-1])
    return len(new) - len(orig)


@dataclass
class Tree:
    costs: list
    branch: object

    def witness(self, idx):
        if isinstance(self.branch, dict):
            k = max(k for k in self.branch if k <= idx)
            return [self.branch[k]]
        a,b = self.branch
        left = next(k for k in range(idx+1) if a.costs[k]+b.costs[idx-k] == self.costs[idx])
        return a.witness(left)+b.witness(idx-left)

    def __add__(self, other):
        if not other:
            return self
        a, b = self.costs, other.costs
        # b[k] strictly improves on b[k-1] at the only useful budgets.
        if sum(a[i] != a[i-1] for i in range(1,len(a))) < sum(b[i] != b[i-1] for i in range(1,len(b))):
            a,b = b,a
        v = [x+b[0] for x in a]
        for k in range(1,len(b)):
            if b[k] < b[k-1]:
                y = b[k]
                for j, x in enumerate(a[:len(a)-k], k):
                    if x+y < v[j]:
                        v[j] = x+y
        return Tree(v, (self,other))


def solve(data, kind):
    maxn = max(map(len, sum(data.values(), [])))
    denominator = math.lcm(*range(1, maxn + (LIMIT if kind == 'missing' else 0) + 1))
    def leaf(word):
        base = {k:(v,w) for k,v,w in (flips(word) if kind == 'wrong' else inserted(word))}
        values = []
        for k in range(LIMIT+1):
            if k in base:
                val = base[k][0]*denominator
                assert val.denominator == 1
            values.append(val.numerator)
        return Tree(values, {k:(word,b[1]) for k,b in base.items()})

    def join(blocks):
        if not blocks:
            return None
        if len(blocks)==1:
            return blocks[0]
        pos = len(blocks)//2
        return join(blocks[:pos])+join(blocks[pos:])

    def format_row(label,t):
        k = next(k for k,v in enumerate(t.costs) if v<=0)
        for idx in (k-1,k) if k else (0,):
            pairs = t.witness(idx)
            total = sum(score(new) for _,new in pairs)
            assert total*denominator == t.costs[idx]
            assert sum(check_word(x,y,kind) for x,y in pairs) <= idx
        print(kind, label, sum(len(x) for x,y in pairs), k,
              f"{t.costs[k-1]/denominator:.10f}" if k else '-',
              f"{t.costs[k]/denominator:.10f}", flush=True)
        return k

    trees = [join([leaf(word) for word in panel]) for panel in data.values()]
    full = join(trees)
    k = format_row("all",full)
    if k:
        for idx in (k-1,k):
            changed = full.witness(idx)
            ledger = [(j,check_word(x,y,kind),y) for j,(x,y) in enumerate(changed) if x!=y]
            print(kind,'witness',idx, 'blocks',len(ledger),'edits',sum(c for j,c,y in ledger),
                  'score',F(full.costs[idx],denominator),flush=True)
    left = [None]
    for sub in trees:
        left.append(sub + left[-1])
    right = None
    # Tree values are invariant under block permutation.
    for i in reversed(range(len(trees))):
        day = list(data)[i]
        omit = left[i]+right if left[i] else right
        format_row('-'+day, omit)
        format_row(day,trees[i])
        right = trees[i] + right


if __name__ == "__main__":
    data = read(sys.argv[1])
    info(data)
    for method in ('wrong', 'missing'):
        solve(data, method)
