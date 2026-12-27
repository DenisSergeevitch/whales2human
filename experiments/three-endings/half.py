"""Independent integer check of a supplemental result, using only the standard library."""
import csv
from decimal import Decimal
from fractions import Fraction
from hashlib import file_digest
from pathlib import Path
import sys


# Keys are tenths of a second. A separate solution after inspecting the example,
# found by widening duration intervals and rounding nine free coefficients.
A = {15: -551885401030558510, 20: 551885401030558510, 22: 42337776250000000,
     23: 527340313792500000, 25: -441066029470510639, 30: 275942700515279255,
     35: -110819371560047871, 37: -527340313792500000, 38: -42337776250000000,
     52: 25904866363404255, 53: 12096507500000000, 54: 8107684151875000,
     65: 895141555000000000, 66: 477812046250000000, 71: -1379001855000000000,
     75: 235881896250000000}
B = {15: 499380510226808510, 20: -499380510226808510, 23: -501776937300000000,
     25: 441066029470510639, 30: -249690255113404255, 35: 58314480756297871,
     37: 501776937300000000, 52: -25904866363404255, 53: -12096507500000000,
     60: 48386030000000000, 66: -1796331363750000000, 70: 1536256452500000000}
C = {k: -A.get(k, 0)-B.get(k, 0) for k in A.keys() | B.keys()}
DEN = 6170360880507234040


def check(path):
    with path.open('rb') as f:
        assert file_digest(f, 'sha256').hexdigest() == (
            '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    with path.open(encoding='utf-8-sig', newline='') as f:
        table = dict(enumerate(csv.DictReader(f), 2))
    last = Decimal('-Infinity')
    for line, row, d in zip((644, 838, 845), (A, B, C), (226, 126, 117)):
        src = table[line]
        assert src['Tag'] == 'sw061b' and int(src['nClicks']) == 8
        assert Decimal(src['TsTo']) - last > 18
        last = Decimal(src['TsTo'])
        gaps = [Fraction(src[f'ICI{i}']) for i in range(1, 8)]
        assert d <= 100*sum(gaps) <= d+1
        p = 100*min(3, 7*gaps[0])
        assert all(15 <= k <= 75 for k in row)
        assert sum(map(abs, row.values())) <= DEN
        assert sum(row.values()) == sum(k*w for k, w in row.items()) == 0

        def integral(a, b, coeffs):
            return sum(w*max(0, min(10*k+50, b)-max(10*k-50, a)) for k, w in coeffs.items())

        assert all(integral(300-t, 300+t, row) == 0 for t in range(50, 151, 10))
        assert integral(200+p, 400+p, row) == 0
        # Twice the least favorable weight under independent retention in [.5,1].
        worst = {k: min(w, 2*w) for k, w in row.items()}
        lo, hi = 300+d-15, 300+d+1+15
        low = min(integral(a, a+h, worst)
                  for a in range(lo-150, hi-50+1)
                  for h in range(100, 301) if 2*lo <= 2*a+h <= 2*hi)
        floor = Fraction(low, 200*DEN)
        assert floor > Fraction(22, 10000)
        print(line, floor, f'{float(floor):.10f}')


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check(Path(sys.argv[1]) / 'S19A/retag.csv')
