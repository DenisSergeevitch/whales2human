"""Between-grid and curved copies, each split by its own observed times."""
import csv
from fractions import Fraction
from itertools import accumulate
from pathlib import Path
import random
import runpy
import sys

HERE = Path(__file__).resolve().parent
SHAPES = {'grid': (0, 0), 'between': (25, 0), 'up': (25, 2500), 'down': (25, -2500)}


def delay(t, end, ms, twice_slope, bend):
    dt = 2 * t - end
    return (ms * 1000 + Fraction(twice_slope * dt, 4_000_000)
            + bend * Fraction(dt, end) ** 2)


def generate(i):
    rng = random.Random(73190 + i)
    gaps = [rng.randint(550000, 1150000) for _ in range(120)]
    a = list(accumulate(gaps))
    end = a[-1] + 1000000
    ms = (-317, 183, 409)[i % 3]
    slope = (-825, -350, 175, 725)[i % 4]
    errors = [rng.randint(-2500, 2500) for _ in a]
    for shape, (step, bend) in SHAPES.items():
        params = (ms, 2 * slope + step, bend)
        clean = [round(t + delay(t, end, *params)) for t in a]
        noisy = [t + e for t, e in zip(clean, errors)]
        for arm, b in [('clean', clean), ('noise', noisy), ('deleted', noisy)]:
            indices = [j for j in range(len(a)) if arm != 'deleted' or j % 4]
            copies = [b[j] for j in indices]
            cross = sum((2 * a[j] < end) != (2 * b[j] < end) for j in indices)
            yield shape, arm, a, copies, end, params, cross
    inside = gaps[1:]
    rng.shuffle(inside)
    yield 'foil', 'shuffled', a, list(accumulate([a[0]] + inside)), end, None, 0


def collect(score):
    rows = {}
    for i in range(24):
        for shape, arm, a, b, end, params, cross in generate(i):
            assert b == sorted(b) and 0 <= b[0] <= b[-1] <= end
            result = score(a, b, end)
            for rule in ('old', 'new'):
                fit = result[rule]
                ok = bool(fit['flag'])
                if params is not None:
                    for t in (Fraction(end, 2), end):
                        predicted = delay(t, end, fit['lag'], 2 * fit['slope'], 0)
                        ok &= abs(predicted - delay(t, end, *params)) <= 5000
                rows.setdefault((shape, arm, rule), []).append((fit['flag'], ok, cross))
    return rows


def summary(rows):
    for (shape, arm, rule), cases in rows.items():
        flags, success, crosses = zip(*cases)
        assert len(success) == 24
        out = dict(shape=shape, arm=arm, rule=rule, streams=len(cases), flags=sum(flags))
        if shape == 'foil':
            out.update(crossings='', streams_crossing='', recovered='', gained='', lost='')
        else:
            base = [ok for flag, ok, cross in rows['between', arm, rule]]
            out.update(crossings=sum(crosses), streams_crossing=sum(x > 0 for x in crosses),
                       recovered=sum(success),
                       gained=sum(x and not y for x, y in zip(success, base)),
                       lost=sum(y and not x for x, y in zip(success, base)))
        yield out


if __name__ == '__main__':
    score = runpy.run_path(str(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE/'tie.py'))['score']
    output = list(summary(collect(score)))
    with (HERE/'tieoff.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=output[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(output)
