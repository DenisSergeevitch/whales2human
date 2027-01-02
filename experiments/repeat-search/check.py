"""T-4547. Check all assignments against a second, explicit state process."""
from dataclasses import replace
from fractions import Fraction as F
from itertools import combinations, permutations
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from model import PAIRS,add,scale,benchmark,exact_answers
from recover import recover
from absorb import answers


def collect(model):
    """Construct the solver input by absorption, separately retaining all answers."""
    data, full = {}, {}
    total_cells = 0
    for s in [(0,), (1,), *PAIRS]:
        words = [(),(0,),(1,)] if len(s)==1 else [()]
        for w in words:
            bits = answers(model,s,w)
            total_cells += 4*len(bits)
            assert bits == exact_answers(model,s,w)
            full[s,w] = bits
            all_marks = add(*bits.values())
            assert data.setdefault(((), w),all_marks) == all_marks
            data[s,w] = bits[0]
            for index,k in enumerate(s):
                single = add(*(v for mask,v in bits.items() if not ((mask >> index)&1)))
                assert data[(k,),w] == single
        for group in ([()],words[1:]) if len(words)>1 else ([()],):
            assert sum(sum(map(sum,data[(),w])) for w in group) == 1
    return data,full,total_cells


def main():
    totals = [0,0,0,0,0]
    for family in ("primary","double","boundary"):
        counts = [0]*len(totals)
        for alarm in ((True,) if family=="boundary" else (False,True)):
            for shift in ((-1,0,1) if family=="boundary" else (0,)):
                for order in permutations(range(3),2):
                    m = benchmark(family,alarm,F(shift,1000),order)
                    for divisor in (1,2):
                        h = F(1,divisor)
                        model = replace(m,planted=tuple(scale((h,h),a) for a in m.planted))
                        data,full,cells = collect(model)
                        counts[0] += 1
                        counts[1] += cells
                        for pair in combinations(PAIRS,2):
                            subset = {(s,w):v for (s,w),v in data.items() if len(s)<2 or s in pair}
                            result = recover(subset)
                            assert result in (model, model.swapped())
                            assert result.rate == model.rate and result.lam == model.lam
                            assert (result.natural==result.planted) == (divisor==1)
                            counts[2] += 1
                            counts[3] += int(result.lam==0)
                            other, = set(PAIRS)-set(pair)
                            predicted = exact_answers(result,other,())
                            assert predicted == full[other,()]
                            counts[4] += 4*len(predicted)
        print(family,*counts)
        totals = [v+w for v,w in zip(totals,counts)]
    print("models, cells, fits, zero determinants, held-out cells",*totals)
    assert totals == [84,8064,252,36,4032]
    print("no abstentions, complete agreement up to a common swap")


if __name__ == "__main__":
    main()
