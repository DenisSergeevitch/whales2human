"""Independent fixed-rule recount and exact finite stress tests."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio
import info


def toy():
    # Exhaust all ordered pairs of three-bin laws on a small simplex.
    laws = [v for v in product(range(5), repeat=3) if sum(v) == 4]
    total = 0
    for p0, p1 in product(laws, repeat=2):
        law = [(Q(x, 4), Q(y, 4)) for x, y in zip(p0, p1) if x+y]
        for rate in (Q(1, 100), Q(1, 5), Q(1, 3), Q(49, 100)):
            info.criterion(law, rate)
            total += 1
    for rate in (Q(1, 5), Q(1, 3)):
        # Both tests exactly on their boundary.
        s = 1-rate
        law = [(rate*rate, s*s), (s*s, rate*rate), (2*rate*s, 2*rate*s)]
        values, ok = info.criterion(law, rate)
        assert values == (s*s, s*s) and ok
    print('Exact primal, dual and simulation checks', total, 'plus two boundaries')


def probabilities(y):
    """Sum the four answer probabilities directly for the single chosen rule."""
    phases = audio.SLOTS
    all_values = []
    for c in range(2):
        base_e = y[:12000, c].reshape(-1, 60)
        base_t = y[:12000, 1-c].reshape(-1, 60)
        limit = np.sort((base_e**2).sum(axis=1))[197]
        threshold = np.sort(np.abs(base_t @ audio.T))[197]
        for sat in (False, True):
            probs = []
            for level in (0, 1, 8192, -1, -8192):
                pulse = np.sign(level) * audio.ADDS[audio.K.index(abs(level))]
                a = y[phases+3*c, c]+pulse
                z = y[phases+3*(1-c), 1-c]+pulse
                if sat:
                    a = a.clip(-32768, 32767)
                    z = z.clip(-32768, 32767)
                u = ((a*a).sum(axis=-1) > limit).sum(axis=-1)
                signed = z @ audio.T
                v = (abs(signed) > threshold).sum(axis=-1)
                coherent = ((signed > 0).sum(axis=-1) >= 4) | ((signed < 0).sum(axis=-1) >= 4)
                p = (18 + 70*(u >= 3))
                q = np.where(v == 5, 100, np.where(coherent,
                             np.take([29, 30, 100, 100, 100, 100], v), 0))
                table = np.stack([np.sum(x*b) for x in (100-p, p) for b in (100-q, q)])
                assert sum(table) == 32*10000
                probs.append(table)
            all_values.extend([np.stack(probs[:3]),
                               np.stack([2*probs[0], probs[1]+probs[3], probs[2]+probs[4]])])
    return np.stack(all_values)


def risk(table, truth):
    m = table.reshape(2, 2)
    return [Q(int(m[1-truth].sum()), int(m.sum()))] + [
        Q(int(row[1-truth]), int(row.sum())) for row in m]


def fixed(folder):
    cases = np.stack([probabilities(audio.read(p)) for p in audio.inputs(folder)])
    whole = cases.sum(axis=0)
    worst = [Q(0)]*6
    end = Q(214880, 2064347)
    for data in [whole] + [whole - v for v in cases]:
        for sham, weak, loud in data:
            metrics = risk(sham, 0) + risk(9*loud+weak, 1)
            worst = list(map(max, worst, metrics))
            assert max(risk(loud, 1)) <= Q(1, 5)
            assert max(risk((end.denominator-end.numerator)*loud + end.numerator*weak, 1)) <= Q(1, 5)
    assert max(worst) == Q(8513, 43600)
    assert any(max(risk((end.denominator-end.numerator-1)*loud +
                        (end.numerator+1)*weak, 1)) > Q(1, 5)
               for data in [whole] + [whole-z for z in cases] for _, weak, loud in data)
    print('Recount, first and second after -, +. Sham', *worst[:3], 'plant', *worst[3:])
    print('Both endpoints and a failure just beyond the upper one verified')


if __name__ == '__main__':
    toy()
    fixed(sys.argv[1])
