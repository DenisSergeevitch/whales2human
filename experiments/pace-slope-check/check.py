"""One-predictor least squares through zero on two constructed series."""
from fractions import Fraction


def fit(x, y):
    xx = sum(v*v for v in x)
    xy = sum(v*w for v, w in zip(x, y))
    b = Fraction(xy, xx)
    residual = [w-b*v for v, w in zip(x, y)]
    loss = sum(e*e for e in residual)
    assert sum(v*e for v, e in zip(x, residual)) == 0
    assert loss == sum(w*w for w in y) - b*b*xx
    return b, loss


if __name__ == '__main__':
    x = (-1, 0, 1)
    for y, expected in [(x, 0), ((0, -2, 2), 6)]:
        slope, sse = fit(x, y)
        assert (slope, sse) == (1, expected)
        print(y, 'slope', slope, 'squared error sum', sse)
