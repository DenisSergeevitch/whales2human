"""Verify the shortcut for extracting phases on actual first blocks, before training."""

from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate import nb, design, np


def check(folder):
    for name in design.STARTS:
        with np.load(folder / (name + '.npz'), allow_pickle=False) as data:
            z, alt, keys = data['z'], data['alt'], data['keys']
        assert np.array_equal(keys, design.keys(name))
        for index, (tag, arm, start, *_) in enumerate(design.tasks(name)):
            if (start - design.STARTS[name][0]) % design.STARTS[name][1]:
                continue
            x, tau, flags = nb.pp.vt.ff.data(tag, arm, start)
            j = index * 10
            assert np.array_equal(alt[j:j+10], flags[::2])
            assert (np.linalg.norm((x[1::2] - x[::2]).reshape(10, -1), axis=1) > 0).all()
            for k in range(4):
                direct = nb.pp.phase(x, tau, k)
                assert np.array_equal(z[j:j+10, :, k].reshape(20, 172), direct)
        print(name, 'phase replay ok')


if __name__ == '__main__':
    check(Path(sys.argv[1]))
