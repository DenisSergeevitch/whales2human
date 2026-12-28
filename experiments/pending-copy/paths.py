"""Conditional tag-to-head corrections. Distances in m and times in ms."""
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pending


SPEED, MOTION, ERROR = 1450, 10, 2
SIZES = (F(3, 10), F(1, 2), F(1))


def width(distance):
    return F(1000*distance, SPEED-MOTION)


def change(pair, H, scenario):
    if scenario == 'fixed':
        return F(0)
    if scenario == 'free':
        return 3*H
    assert scenario == 'motion'
    X, Y = pair.x + 2*ERROR, pair.y + 2*ERROR
    ratio = F(SPEED+MOTION, SPEED-MOTION)
    return min(3*H, F(MOTION, SPEED)*(2*ratio*X + 2*X + 2*Y + 3*H))


def envelope(pair, H, scenario):
    # The worst D at the lower end need not occur at the corner
    # optimizing D-b*d. The latter corner is common to all b in [0,1].
    K = change(pair, H, scenario)
    return pair.d - 2*ERROR + H - K, pair.D - 2*ERROR - 2*H, pair.D + 2*ERROR + H


def leave_out(pairs, boxes, top):
    days = {p.day for p in pairs}
    if len(days) <= 1:
        print('insufficient dates for omission')
        return
    summary = []
    for day in days:
        retained = [v for p, v in zip(pairs, boxes) if p.day != day]
        c, _, free = pending.ceiling(retained, top)
        summary.append([pending.sweep(retained, b, top)[0] for b in SIZES] +
                       [float(c), float(free)])
    print('omit one date ranges', *(f'{min(col):.8g}..{max(col):.8g}' for col in zip(*summary)))


def main():
    pairs = pending.select(pending.arguments(), verbose=False)
    print('each cell = minimum common/free exceptions at .30 .50 1.00')
    print('R N dates model max_t cells common_cap type free_cap')
    for strict in (False, True):
        print('restricted' if strict else 'all views')
        for R in (0, 5, 15, 20):
            H = width(R)
            v = pending.eligible(pairs, strict, H+ERROR)
            for model in ('fixed', 'motion', 'free'):
                boxes = [envelope(p, H, model) for p in v]
                for top in (50, 100):
                    c, attains, free = pending.ceiling(boxes, top)
                    cells = []
                    for b in SIZES:
                        minimum, _, variable = pending.sweep(boxes, b, top)
                        cells.append(f'{minimum}/{variable}')
                    print(R, len(v), len({p.day for p in v}), model, top, *cells,
                          f'{float(c):.9f}', 'max' if attains else 'sup', f'{float(free):.9f}')
                    if R == 15 and model == 'motion':
                        leave_out(v, boxes, top)


if __name__ == '__main__':
    main()
