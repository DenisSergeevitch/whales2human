"""Synthetic cases with fixed marginal probabilities. Uses Decimal only."""
from decimal import Decimal as D, localcontext


def cells(p, q, odds):
    """Solve the 2-by-2 table by bisection on its feasible interval."""
    lo, hi = max(0, p + q - 1), min(p, q)
    for _ in range(160):
        x = (lo + hi) / 2
        if x * (1 - p - q + x) < odds * (p - x) * (q - x):
            lo = x
        else:
            hi = x
    result = (x, p - x, q - x, 1 - p - q + x)
    assert min(result) > 0
    return result


def fixture():
    with localcontext() as ctx:
        ctx.prec = 54
        for label, p, k in [('unchanged', D('.25'), 1),
                            ('odds doubled', D('.25'), 2),
                            ('return probability doubled', D('.5'), 1)]:
            q = D('.5')
            # Forecasts on unexposed windows and on E are identical.
            ref, update, truth = (cells(p, q, j) for j in (1, 2, k))
            gain = sum(x * (a / b).ln() for x, a, b in zip(truth, update, ref))
            full = D('.25') * D('.7') * gain
            print(f'{label:<27} {full:+.9f} nats per opportunity')
            assert (full > 0) == (k == 2)


if __name__ == '__main__':
    fixture()
