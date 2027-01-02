"""One alarm per background. Show the cost of scanning origins vs matching them."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import contextlib
import io
import numpy as np
from audit import calibrate, load, MODELS


def report(folder):
    with contextlib.redirect_stdout(io.StringIO()):
        cut = calibrate(folder)
    p, alt, keys = load(folder, 'check')
    vote = p > cut
    weak = keys['index'] % 2 == 0

    def tally(label, flags):
        assert flags.shape == (4000, 2)
        alarm = flags[:, 0]
        hit = flags[:, 1]
        print(label, alarm.sum(), hit[weak].sum(), hit[~weak].sum(),
              (hit & weak & ~alt).sum(), (hit & weak & ~alt & ~alarm).sum())

    print('rule background/4000 weak/2000 strong/2000 weak_unchanged erased')
    for j, model in enumerate(MODELS):
        x = vote[:, :, :, j]
        for k in range(4):
            tally(model + '-' + str(k), x[:, :, k])
        tally(model + '-any', x.any(axis=2))
    match = np.diagonal(vote[:, :, :, :4], axis1=2, axis2=3)
    tally('matched-origins-any', match.any(axis=2))
    tally('all-any', vote.any(axis=(2, 3)))
    tally('all-majority-strict', vote.sum(axis=(2, 3)) > 10)
    print('weak unchanged denominator', (weak & ~alt).sum())


if __name__ == '__main__':
    report(Path(sys.argv[1]))
