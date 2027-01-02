"""Post-score diagnosis of the one false local completion on reference erasure."""
from pathlib import Path
import sys
import numpy as np
import run
import detector as m


def main(folder):
    source = run.pilot(folder)
    bed, args = run.fixture(8, 23)
    _, seed, row, onset = args
    x, wide, _, truth = source['render'](bed, *args, 'C', -8, 'B')
    a, _, w, _ = source['make'](seed, row, onset, path='E', noise=False)
    scale = np.sqrt(np.median(bed**2, axis=1))
    gains = np.random.default_rng(1078023).uniform(.5, 1.9, (8, 2))
    for j, t in enumerate(truth['echo']):
        sl = slice(t-128, t+160)
        x[:, sl] += (gains[j, 0]-1)*a[:, sl]
        wide[sl] += (gains[j, 1]-1)*w[sl]
    t = truth['late'][7]
    sl = slice(t-128, t+160)
    # Construct the erased region independently, with no second contribution.
    x[:, sl] = bed[:3, sl]+(scale[:3, None]+gains[7, 0]-1)*a[:, sl]
    ref = m.first(x, 'slot')
    d = m.witness(ref, wide, 'slot')
    assert d.call == 'complete'
    y = x/np.sqrt(np.median(x[:, ::8]**2, axis=1, keepdims=True))
    centres = ref.onset+m.START[7]+m.GRID[ref.row, :3, 7]
    direct = np.mean([y[i, c+m.T] for i, c in enumerate(centres)], axis=0)
    u = m.LATE[7] @ np.linalg.lstsq(m.EARLY[7], direct, rcond=None)[0]
    echo = -m.B*u/np.linalg.norm(u)
    c = ref.onset+m.START[7]+m.IMAGE[ref.row, 0, 7]
    off = 8 if ref.late[7] > c else -8
    extra = (m.basis(m.T-off)+.8*m.basis(m.T-off-m.D[:, None]))[7]
    full = np.column_stack((echo, extra))
    gain = np.clip(np.linalg.lstsq(full, y[0, c+m.T], rcond=None)[0][0], 0, 2.5)
    y[0, c+m.T] -= gain*echo
    peaks = []
    for k in range(c+off-4, c+off+5):
        coef = np.linalg.lstsq(m.LATE[7], y[0, k+m.T], rcond=None)[0]
        peaks.append(np.linalg.norm(m.LATE[7]@coef))
    assert c+off-4+np.argmax(peaks) == ref.late[7] and max(peaks) >= m.B/2
    print('true gain, fitted gain, local strength, cutoff, lag')
    print(gains[7, 0], gain, max(peaks), m.B/2, d.wide[7]-ref.late[7])


if __name__ == '__main__':
    main(Path(sys.argv[1]))
