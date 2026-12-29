"""T-4547. Same-table alternatives and assumptions needed by the test."""
from dataclasses import replace
from itertools import combinations_with_replacement, product
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from absorb import answers
from model import (PAIRS, CELLS, I, ID, F, Model, add, matrix, minus, scale,
                   benchmark, factors, exact_answers, quiet, table)
from recover import recover


def move(model, pair, changes):
    """Preserve both single-search laws and the indicated two-search law."""
    b = tuple(v+x for v,x in zip(model.b, changes))
    e = model.failures(model.natural)
    u = model.failures(model.planted)
    ratios = []
    for i in I:
        f = model.f[i][i]
        old = [f*(model.b[k]-e[k][i][i])/(1-f) for k in I]
        k,l = pair
        new_f = f*(1-changes[k]/old[k])*(1-changes[l]/old[l])
        ratios.append((1-new_f)/(1-f))
    g = minus(ID, scale(ratios, minus(ID,model.f)))
    d = tuple(scale(ratios,m) for m in model.d)

    def a(k,i,j):
        x = e[k][i][j]
        if i == j:
            x = (b[k]-ratios[i]*(model.b[k]-model.f[i][i]*x))/g[i][i]
        return 1-x/b[k]

    nat = tuple(matrix(lambda i,j:a(k,i,j)) for k in I)
    plant = tuple(matrix(lambda i,j:1-u[k][i][j]/b[k]) for k in I)
    result = Model(g,d,nat,plant,b)
    result.check()
    return result


def blind(model, amount):
    # Put the new mass on missed repetitions that no search can detect.
    invisible = scale((amount,amount),ID)
    row = (1-amount,1-amount)
    return replace(model, f=add(invisible,scale(row,model.f)), blind=invisible,
                   d=tuple(scale(row,m) for m in model.d))


def compare(a,b,pairs):
    a.check()
    b.check()
    assert a.lam*b.lam < 0
    row = tuple((1-b.f[i][i])/(1-a.f[i][i]) for i in I)
    cells = 0
    for s in [(), (0,), (1,), *pairs]:
        k,j = factors(a,s)
        l,h = factors(b,s)
        assert l == scale(row,k)
        assert h == tuple(scale(row,v) for v in j)
        if not s:
            continue
        for n in range(3):
            for word in product(I,repeat=n):
                expected = exact_answers(a,s,word)
                assert expected == answers(a,s,word) == answers(b,s,word)
                assert expected == exact_answers(b,s,word)
                cells += 4*len(expected)
    print("determinants",a.lam,b.lam,"rates",a.rate,b.rate,"cells",cells)


def name(pair):
    return "".join("AB"[i] for i in pair)


def main():
    size = F(1,1000)
    zero = benchmark()
    for pair in PAIRS:
        k,l = pair
        def shift(x):
            return (x,F(0)) if k==0 else (F(0),x)
        print(name(pair),"two perturbations")
        low,high = (move(zero,pair,shift(x)) for x in (-size,size))
        compare(low,high,[pair])
        assert low.planted != low.natural and high.planted != high.natural
        reference = benchmark(shift=size)
        print(name(pair),"one model with full transfer")
        amount = -2*size if k!=l else -size
        alt = move(reference,pair,shift(amount))
        assert reference.planted == reference.natural and alt.planted != alt.natural
        compare(reference,alt,[pair])
        if k!=l:
            for model in (reference,alt):
                print("joint quiet probabilities AA,AB,BB",
                      *(f"{float(sum(map(sum,quiet(model,s,())))):.9f}" for s in PAIRS))
                print("max transfer discrepancies",
                      *(max(abs(v[i][j]-w[i][j]) for i,j in CELLS)
                        for v,w in zip(model.natural,model.planted)))
        for other in PAIRS:
            if other != pair:
                assert quiet(reference,other,()) != quiet(alt,other,())
    print("proportional sensitivities")
    a,b = zero.natural
    tied = replace(zero,natural=(a,matrix(lambda i,j:a[i][j] if i==j else b[i][j])))
    delta = size,tied.b[1]*size/tied.b[0]
    left = move(tied, PAIRS[0],delta)
    right = move(tied, PAIRS[0],tuple(-v for v in delta))
    compare(left,right,PAIRS)
    try:
        recover(table(left,PAIRS))
    except ValueError as exc:
        assert str(exc) == "parallel alarm lines"
        print("abstain:",exc)
    else:
        raise AssertionError("collinear control accepted")

    print("dependent hidden repeats, known alarms")
    first = benchmark(shift=size)
    second = blind(first, F(1,100))
    compare(first,second,PAIRS)
    for n in range(3,7):
        for s in combinations_with_replacement(I,n):
            u,v = factors(first,s)
            x,y = factors(second,s)
            assert x == scale((F(99,100),)*2,u)
            assert y == tuple(scale((F(99,100),)*2,z) for z in v)
    assert recover(table(second,PAIRS)) in (first,first.swapped())

    print("held-out AA copy check")
    t = table(zero, PAIRS[1:])
    fitted = recover(t)
    expected = quiet(fitted,(0,0),())
    observed = matrix(lambda i,j:(7*expected[i][j]+t[(0,),()][i][j])/8)
    residual = minus(observed,expected)
    assert all(residual[i][j]>0 for i,j in CELLS)
    print("quiet AA mass error", sum(map(sum,residual)))


if __name__ == "__main__":
    main()
