"""Post hoc sensitivity for T-4496. Independent one-gap binary comparisons."""
from decimal import Decimal as D, getcontext, ROUND_CEILING
from fractions import Fraction as F
from replay import make, shift, tables


def dec(x):
    return D(x.numerator)/x.denominator


def bounds(model):
    f, d, a, p = model
    b = 1/(1-p[0])
    lower = max(1-b, -b*a[0].min())
    upper = min(b*a[0, i, i]*f[i, i]*(1-a[k, i, i]) /
                (1-f[i, i]+f[i, i]*a[k, i, i]) for i in (0, 1) for k in (1, 2))
    assert 1-b > -b*a[0].min()  # lower endpoint is allowed in this example
    assert shift(model, lower)[3][0] == 0
    assert shift(model, upper)[2].max() == 1
    tables(shift(model, lower))
    print('delta, lower included, upper excluded', lower, upper)
    print('det P, lower excluded, upper included', -F(81, 28)*upper, -F(81, 28)*lower)


def burden():
    getcontext().prec = 60
    base = make('boundary')
    bounds(base)
    p, q = [dec(tables(shift(base, F(i, 1000)))[0][6].sum()) for i in (-1, 1)]
    assert 0 < p < q < 1
    affinity = (p*q).sqrt()+((1-p)*(1-q)).sqrt()
    need = D('0.19').ln()/(2*affinity.ln())
    enough = 2*D(20).ln()/(q-p)**2
    print('BC silence difference', format(q-p, '.12f'))
    print('windows at 5% per side, rounded up',
          *(x.to_integral_value(rounding=ROUND_CEILING) for x in (need, enough)))


if __name__ == '__main__':
    burden()
