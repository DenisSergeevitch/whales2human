"""Count synthetic S/X/M alerts for #4995. Run beside checks.py after run.py all."""
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
from checks import REFERENCE


def limits(h, b):
    # Oracle lookup by bit pattern. Optimize separately in each panel.
    points = {(sum(i*j for i, j in zip(p, b)), sum(i*j for i, j in zip(p, h)))
              for p in product((0, 1), repeat=8)}
    fixed = max(y for x, y in points if x <= 40)
    mix = max([Fraction(fixed)] +
              [y + Fraction((40-x)*(v-y), u-x) for x, y in points if x < 40
               for u, v in points if u > 40])
    return fixed, mix


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    expected = json.loads(Path(__file__).with_name('expected.json').read_text())
    print('panel group 000 001 010 011 100 101 110 111')
    for t in 'NV':
        path = Path(sys.argv[1]) / f'strict_{t}.npy'
        assert sha256(path.read_bytes()).hexdigest() == REFERENCE[path.name]
        z = np.load(path, allow_pickle=False)
        assert z.shape == (8000, 3) and np.isfinite(z).all()
        key = (z >= [.5, .5, .93]) @ [4, 2, 1]
        h = np.bincount(key[1::4], minlength=8).tolist()
        b = np.bincount(key[::2], minlength=8).tolist()
        w, a = (expected[t]['strict'][k] for k in ('weak', 'total'))
        assert sum(h) == w['each'] and sum(b) == a['each']
        assert sum(h[2:]) == w['old_tp'] and sum(b[2:]) == a['old_fp']
        assert sum(h[1::2]) == w['tp'] and sum(b[1::2]) == a['fp']
        assert h[1] == w['gained'] and sum(h[2::2]) == w['lost']
        print(t, 'weak', *h)
        print(t, 'background', *b)
        print(t, 'best fixed and expected weak hits at 40 alarms or fewer:', *limits(h, b))
        # Merge S and X into O. Zero-pad so the same enumeration applies.
        def collapse(v):
            return v[:2] + [sum(v[2::2]), sum(v[3::2])] + [0]*4
        print(t, 'after merging S and X into O:', *limits(collapse(h), collapse(b)))
