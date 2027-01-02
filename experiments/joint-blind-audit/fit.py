"""Five independent fits on the same pair groups. Cache probabilities, never models."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate import nb, design, np


def models(x):
    labels = np.arange(len(x) * 2) % 2
    assert len(labels) == 8000 and labels.sum() == 4000
    random = np.random.default_rng(151008).integers(0, 4, len(x)).repeat(2)
    print('random training offsets by pair', *np.bincount(random[::2]))
    x = x.reshape(len(labels), 4, 172)
    for k in range(5):
        d = x[:, k].copy() if k < 4 else x[np.arange(len(x)), random]
        yield nb.pp.vt.ft.fit(d, True)


def run(folder):
    with np.load(folder / 'train.npz') as data:
        assert np.array_equal(data['keys'], design.keys('train'))
        fitted = list(models(data['z']))
    for name in ('cal', 'dev', 'check'):
        with np.load(folder / (name + '.npz')) as data:
            z = data['z']
            assert np.array_equal(data['keys'], design.keys(name))
            p = np.stack([m.predict_proba(z.reshape(-1, 172))[:, 1]
                          for m in fitted], axis=-1).reshape(len(z), 2, 4, 5)
            assert np.isfinite(p).all() and (p >= 0).all() and (p <= 1).all()
            np.savez(folder / (name + '-scores.npz'), p=p, alt=data['alt'], keys=data['keys'])
            print(name, p.shape, nb.digest(p))


if __name__ == '__main__':
    run(Path(sys.argv[1]))
