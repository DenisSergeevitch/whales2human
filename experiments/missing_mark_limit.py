"""Post hoc. Exact deterministic recall under a fixed false-positive cap."""
from collections import Counter
from pathlib import Path
from types import SimpleNamespace
import hashlib
import runpy
import sys


def load():
    p = Path(__file__).with_name('missing_mark_graph.py')
    if (not __debug__ or p.is_symlink() or not p.is_file() or p.stat().st_size>100_000 or
        hashlib.sha256(p.read_bytes()).hexdigest()!=
        '6c6d012fda4ed3acdacfec236f0859ed3222289b3cc92818d6496ab52cf6d378'):
        raise ValueError('Check graph module and enable assertions')
    return SimpleNamespace(**runpy.run_path(str(p)))


h = load()


def optimum(graph, n, limit):
    """Choose <=limit rival rows to sacrifice. Accept every safe positive."""
    best = -1
    witness = 0
    nodes = solves = 0

    def feasible(included):
        nonlocal best, witness
        assert included.bit_count() <= limit
        attained = sum(not row & ~included for row in graph)
        if attained>best:
            best, witness = attained, included

    def visit(inside, outside):
        nonlocal nodes, solves
        assert not inside & outside
        nodes += 1
        left = limit - inside.bit_count()
        # A true positive cannot touch a protected rival or need too many permissions.
        rows = [r & ~inside for r in graph if not r & outside and (r & ~inside).bit_count()<=left]
        if len(rows)<=best:
            return
        pool = h.union(rows)
        if pool.bit_count()<=left:
            feasible(inside|pool)
            return
        # Both endpoints are feasible choices without the budget.
        x, y = 0, rows.count(0)
        X, Y = pool, len(rows)
        feasible(inside)
        while True:
            # Slope (Y-y)/(|X|-|x|). The flow check proves the weighted maximum.
            a, b = X.bit_count()-x.bit_count(), Y-y
            assert a>0 and b>0
            solves += 1
            cover = h.solve(rows,n,(a,b))
            mask = sum(1<<j for j in cover.right)
            hits = len(rows)-len(cover.left)
            assert hits == sum(not row & ~mask for row in rows)
            upper = (a*len(rows)-cover.cost+b*left)//a
            if mask.bit_count()<=left:
                feasible(inside|mask)
            if upper<=best:
                return
            if a*hits-b*mask.bit_count()==a*y-b*x.bit_count():
                break
            if mask.bit_count()<left:
                x, y = mask, hits
            else:
                X, Y = mask, hits

        # A lower bound only. Try trimming the large solution to the cap.
        candidate = X
        while candidate.bit_count()>left:
            counts = Counter(j for row in rows if not row & ~candidate for j in h.bits(row))
            candidate ^= 1<<min(h.bits(candidate),key=lambda j: counts[j])
        feasible(inside|candidate)
        if upper<=best:
            return
        # These children partition all possibilities, even if a tie changes the split.
        scores = Counter(j for row in rows if not row & ~X for j in h.bits(row & ~x))
        split = 1<<max(scores,key=scores.get)
        assert not split & (inside|outside)
        visit(inside|split,outside)
        visit(inside,outside|split)

    visit(0,0)
    assert witness.bit_count()<=limit and sum(not row & ~witness for row in graph)==best
    return best,witness,nodes,solves


def test():
    # Exhaustive tiny graphs, including isolated vertices and equal slopes.
    for encoded in range(512):
        graph = [(encoded>>j)&7 for j in (0,3,6)]
        for cap in range(4):
            expected = max(sum(not row & ~choice for row in graph)
                           for choice in range(8) if choice.bit_count()<=cap)
            assert optimum(graph,3,cap)[0]==expected
    print('Tiny constrained optima passed')


if __name__=='__main__':
    test()
    if len(sys.argv)>1:
        pos,neg = h.read(Path(sys.argv[1]))
        graph = h.conflicts(pos,neg,h.normal,2*h.RADIUS)
        value,allowed,nodes,solves = optimum(graph,len(neg),len(neg)//20)
        print('TP',value,'of',len(pos),'allowed FP',allowed.bit_count(),'of',len(neg))
        print('nodes',nodes,'weighted covers',solves)
        assert (value,allowed.bit_count())==(593,76)
