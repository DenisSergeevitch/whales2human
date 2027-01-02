"""Can each B19 strong pulse identify the earlier samples at its own click?"""
from collections import Counter
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import subprocess
import sys

import numpy as np
from scipy.signal import butter, hilbert, sosfiltfilt
import xlrd

PINS = Path(__file__).resolve().parents[1] / 'sensor-shape.sha256'
STEM = 'sw140b_Coda_19'
ROWS = (3, 5, 4)
MODES = ('real', 'shift', 'copy', 'smooth', 'common')
N = 5
FS = 60000
FILTER = butter(4, [2000, 24000], btype='bandpass', fs=FS, output='sos')


def load(folder):
    sha = {s: h for h, s in map(str.split, PINS.read_text().splitlines())}
    pcm, sheet = [folder/(STEM+ext) for ext in ('.flac', '.xls')]
    for f in (pcm, sheet):
        assert sha256(f.read_bytes()).hexdigest() == sha[f.name]
    data = subprocess.check_output(['ffmpeg', '-nostdin', '-v', 'error', '-i',
                                    str(pcm), '-f', 's16le', '-'])
    x = np.frombuffer(data, '<i2')
    assert x.size == 13445304
    s = xlrd.open_workbook(str(sheet)).sheet_by_index(0)
    marks = {(r+1, j): round(float(v)*FS) for r in range(1, s.nrows)
             for j, v in enumerate(s.row_values(r)[4:], 1) if v != ''}
    return x, marks


def extract(x, marks, row):
    peaks, flags, rivals = [], [], []
    for k, m in sorted(marks.items()):
        if k[0] != row:
            continue
        patch = x[m-6000:m+6000].astype(float)
        assert patch.size == 12000
        env = abs(hilbert(sosfiltfilt(FILTER, patch)))
        smooth = np.convolve(env, np.ones(12)/12, mode='same')
        p = m-120+int(np.argmax(smooth[5880:6121]))
        peaks.append(p)
        flags.append(bool(abs(x[p-300:p+301].astype(int)).max() >= 32760))
        rivals.append(sum(j != k and abs(t-p) <= 600 for j, t in marks.items()))
    assert len(peaks) == N
    print('row', row, 'flagged', [i+1 for i, b in enumerate(flags) if b],
          'nearby marks', rivals)
    # Each candidate slice covers all 76 centres. Its last point is p-111.
    strong = np.array([x[p-24:p+25] for p in peaks], float)
    early = np.array([x[p-234:p-110] for p in peaks], float)
    shift = np.array([x[p-834:p-710] for p in peaks], float)
    return strong, early, shift, flags


def cuts(x):
    # Candidate centres p-135, ..., p-210, each 49 samples.
    return np.lib.stride_tricks.sliding_window_view(x, 49, axis=-1)[:, ::-1, :]


def backgrounds(strong, early, shift):
    out = {'real': early, 'shift': shift}
    amplitude = cuts(early).std(axis=-1).max(axis=1)
    for mode in MODES[2:]:
        planted = shift.copy()
        for j in range(N):
            z = strong[0 if mode == 'common' else j].copy()
            z -= z.mean()
            if mode == 'smooth':
                z = np.convolve(z, [.25, .5, .25], mode='same')
                z -= z.mean()
            # p-172 is offset 62 from the left edge at p-234.
            planted[j, 38:87] += (-1)**j * z * amplitude[j]/z.std()
        out[mode] = planted
    return out


def normalized(a):
    centered = a - a.mean(axis=-1, keepdims=True)
    length = np.linalg.norm(centered, axis=-1, keepdims=True)
    return centered / np.where(length == 0, 1., length)


def scores(strong, earlier):
    all_scores = abs(np.einsum('ik,jdk->ijd', normalized(strong), normalized(cuts(earlier))))
    rounded = np.round(all_scores, 9)
    # Independent: centred sums of products from uncentred matrix products.
    other = np.zeros_like(all_scores)
    for d in range(135, 211):
        y = earlier[:, 210-d:259-d]
        a, b = strong.sum(axis=1), y.sum(axis=1)
        numerator = 49*(strong @ y.T) - np.outer(a, b)
        denominator = np.sqrt(np.outer(49*(strong**2).sum(axis=1)-a*a,
                                       49*(y**2).sum(axis=1)-b*b))
        np.divide(abs(numerator), denominator, where=denominator > 0, out=other[:, :, d-135])
    assert np.max(abs(other-all_scores)) < 1e-8
    assert np.array_equal(np.round(other, 9).argmax(axis=-1), rounded.argmax(axis=-1))
    score, repeat = rounded.max(axis=-1), np.round(other, 9).max(axis=-1)
    assert np.array_equal(score.argsort(), repeat.argsort())
    assert np.array_equal(score == score.max(axis=1)[:, None],
                          repeat == repeat.max(axis=1)[:, None])
    return score, rounded.argmax(axis=-1)+135


def rank(matrix):
    true = matrix.diagonal()[:, None]
    starts = (matrix > true).sum(axis=1) + 1
    ends = (matrix >= true).sum(axis=1)
    return starts, ends


def summarize(mode, matrix, lag, flags):
    starts, ends = rank(matrix)
    ok = ends == 1
    wins = int(ok.sum())
    print(' ', mode, 'hits', wins, 'rank intervals', list(zip(starts.tolist(), ends.tolist())))
    same = matrix.diagonal()
    diff = (matrix.sum(axis=1)-same)/(N-1)
    print('   mean same, other, excess', *(f'{v:.6f}' for v in
          (same.mean(), diff.mean(), (same-diff).mean())))
    if mode == 'real':
        for i in range(N):
            winner = int(matrix[i].argmax())
            print('   click', i+1, 'self lag', int(lag[i, i]), 'best candidate', winner+1,
                  'scores', *(f'{v:.5f}' for v in matrix[i]))
    keep = np.flatnonzero(~np.array(flags))
    subset = matrix[np.ix_(keep, keep)]
    few = int(sum(rank(subset)[1] == 1)) if len(keep) >= 2 else 0
    return Counter(hits=wins, unflagged=len(keep), all_rivals=int(ok[keep].sum()),
                   restricted=len(keep) if len(keep) >= 2 else 0, restricted_hits=few,
                   tied=int(sum(starts != ends)))


def null(matrix):
    winners = matrix == matrix.max(axis=1, keepdims=True)
    winners[winners.sum(axis=1) != 1] = False
    out = Counter()
    for perm in permutations(range(N)):
        out[sum(int(winners[i, j]) for i, j in enumerate(perm))] += 1
    # Check by subset recursion, reevaluating each possible assignment directly.
    counts = {0: Counter({0: 1})}
    for i in range(N):
        nxt = {}
        for mask, dist in counts.items():
            for j in range(N):
                if mask >> j & 1:
                    continue
                z = int(matrix[i, j] > max(np.delete(matrix[i], j)))
                nxt.setdefault(mask | (1 << j), Counter()).update({h+z: n for h, n in dist.items()})
        counts = nxt
    assert counts[31] == out and out.total() == 120
    return out


def joint(matrix):
    """Post hoc: if each candidate must be used once, how many links survive?"""
    unit = np.rint(matrix*1e9).astype(int)
    totals = Counter()
    for order in permutations(range(N)):
        score = sum(int(unit[i, j]) for i, j in enumerate(order))
        correct = sum(i == j for i, j in enumerate(order))
        totals[score, correct] += 1
    best = max(t for t, _ in totals)
    print('   post hoc: joint best hits', [c for t, c in totals if t == best],
          'better than true', sum(n for (t, c), n in totals.items() if t > unit.trace()),
          'largest self correlation', f'{max(matrix.diagonal()):.9f}')


def main(folder):
    x, marks = load(folder)
    hist = Counter({0: 1})
    records = {}
    for row in ROWS:
        strong, early, shift, flags = extract(x, marks, row)
        for mode, signal in backgrounds(strong, early, shift).items():
            matrix, lag = scores(strong, signal)
            records[row, mode] = summarize(mode, matrix, lag, flags)
            if mode == 'real':
                joint(matrix)
                block = null(matrix)
                print('   assignment counts', sorted(block.items()))
                combined = Counter()
                for a, n in hist.items():
                    for b, m in block.items():
                        combined[a+b] += n*m
                hist = combined
    observed = sum(records[r, 'real']['hits'] for r in ROWS)
    assert hist.total() == 120**3
    print('joint', sorted(hist.items()), 'at least observed',
          sum(n for k, n in hist.items() if k >= observed), 'of', hist.total())
    for mode in MODES:
        total = Counter()
        for row in ROWS:
            total.update(records[row, mode])
        print(mode, sorted(total.items()), 'omit rows 3,5,4',
              [total['hits']-records[r, mode]['hits'] for r in ROWS])


if __name__ == '__main__':
    main(Path(sys.argv[1]))
