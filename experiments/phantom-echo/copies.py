"""Look for overlooked direct-path replicas on each rival set of delays."""
from itertools import permutations
from pathlib import Path
import sys

import numpy as np
from scipy.signal import correlate, sosfiltfilt
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mirror as m

HALF, FLEX = 400, 75
SHIFTS = (0, -100, -80, -60, -40, 40, 60, 80, 100)
PLANTS = [(1., 0), (.5, 0), (1., 12)]
RATE = m.MS*1000
ORIGIN = 42*RATE


def channels_at(y, centers, diff, channels, bounds, shift=0, plant=None):
    """Cosines and earlier/target RMS at every allowed common gap for this end."""
    lo, hi = bounds
    scores = []
    for k in channels:
        p = centers[k]-ORIGIN
        target = y[k, p-HALF:p+HALF]
        # At gap g, sample the candidate centered on p - diff[k] - g.
        base = p-diff[k]+shift*m.MS
        start = base-hi-HALF
        segment = y[k, start:base-lo+HALF]
        assert start >= 0 and len(segment) == hi-lo+2*HALF
        if plant is not None:
            gap, gain, jitter = plant
            pos = hi-gap-jitter[k]
            segment = segment.copy()
            a, b = max(0, pos), min(len(segment), pos+len(target))
            segment[a:b] -= gain*target[a-pos:b-pos]
        dots = correlate(segment, target, mode='valid', method='fft')[::-1]
        power = np.r_[0., np.cumsum(segment**2)]
        energy = (power[2*HALF:]-power[:-2*HALF])[::-1]
        ref = target @ target
        cos = dots/np.sqrt(np.maximum(ref*energy, 1e-30))
        ok = energy >= ref/4
        # The last three diagnostics were added after seeing the amplitude vetoes.
        scores.append([np.where(ok, -cos, -1.), np.where(ok, cos, -1.),
                       np.sqrt(np.maximum(0, energy)/ref), -cos, cos])
    return np.array(scores)


def best(front, rear, f, r):
    # Rows are rear gaps. Columns are front adjustments from -75 to +75 samples.
    lo, hi = max(r[0], f[0]-FLEX), min(r[1], f[1]+FLEX)
    spread = np.pad(front, 2*FLEX, constant_values=-np.inf)
    grid = np.lib.stride_tricks.sliding_window_view(spread, 2*FLEX+1)
    grid = grid[lo-f[0]+FLEX:hi-f[0]+FLEX+1]
    common = np.minimum(rear[lo-r[0]:hi-r[0]+1], grid.max(axis=1))
    i = int(np.argmax(common))
    offset = int(np.argmax(grid[i] >= common[i]))-FLEX
    return common[i], lo+i, lo+i+offset


def search(y, mark, rival, log):
    diff = (mark-mark[5])-(rival-rival[5])
    upper = np.floor(m.ceiling(m.depths(log, mark[5]))*m.MS+1e-9).astype(int)
    lower = 2*HALF
    ranges = [(max(lower-diff[c]), min(upper[c]-diff[c]))
              for c in (slice(3), slice(3, 6))]
    f, r = ranges
    if (any(hi < lo for lo, hi in ranges)
            or max(r[0], f[0]-FLEX) > min(r[1], f[1]+FLEX)):
        return None

    def front(shift=0, plant=None):
        return np.median(channels_at(y, mark, diff, range(3), f, shift, plant), axis=0)

    def rear(plant=None):
        return np.median(channels_at(y, mark, diff, range(3, 6), r, plant=plant), axis=0)

    a, b = front(), rear()
    picks, ungated = [], []
    for shift in SHIFTS:
        shifted = front(shift) if shift else a
        picks.append(best(shifted[0], b[0], f, r)[0])
        ungated.append(best(shifted[3], b[3], f, r)[0])
    picks.append(best(a[1], b[1], f, r)[0])
    ungated.append(best(a[4], b[4], f, r)[0])
    rms = best(a[2], b[2], f, r)[0]
    lo, hi = max(f[0], r[0]), min(f[1], r[1])
    g = (lo+hi)//2
    recovery = []
    for gain, delta in PLANTS:
        jitter = np.tile([-delta, delta], 3)
        gaps = g+diff+jitter
        if lo > hi or np.any(gaps < lower) or np.any(gaps > upper):
            recovery.append(-1)
            continue
        plant = g, gain, jitter
        score, back, ahead = best(front(plant=plant)[0], rear(plant)[0], f, r)
        recovery.append(int(score >= .5 and max(abs(back-g), abs(ahead-g)) <= 50))
    return np.array([picks, ungated]), recovery, rms


def observed_pair(y, groups):
    """Post-score comparison admitting the close pair excluded by the primary grid."""
    width = m.MS//2
    bounds = (-width, width)
    pairs = {}
    for earlier in groups[1]:
        for later in groups[2]:
            diff = later-earlier
            per_phone = channels_at(y, later, diff, range(6), bounds)
            # Ignore RMS ratios here. Compare inverted and upright shapes.
            per_phone = per_phone[:, [0, 1, 3, 4]].reshape(2, 3, 4, 2*width+1)
            ends = np.median(per_phone, axis=1)
            exact = ends[:, :, width].min(axis=0)
            joint = [best(a, b, bounds, bounds)[0] for a, b in zip(*ends)]
            free = np.median(per_phone.max(axis=-1), axis=1).min(axis=0)
            pairs[earlier[5], later[5]] = np.array([exact, joint, free])
    target = pairs.pop(m.PIVOTS[1:])
    rivals = np.array(list(pairs.values()))
    print('observed: rows zero/joint/free, columns inverted/upright then ungated')
    print('critical', target.round(6))
    print('decoys at least as high', (rivals >= target).sum(axis=0))
    print('decoys >= .50', (rivals >= .5).sum(axis=0), 'of', len(rivals))
    print('best decoy', rivals.max(axis=0).round(6))


def run(folder):
    det, paths = m.setup(folder)
    log = m.depth_log(folder)
    with sf.SoundFile(folder/(m.NAME+'.flac')) as audio:
        audio.seek(ORIGIN)
        y = audio.read().T.copy()
    assert y.shape == (6, 18*RATE) and np.max(np.abs(y)) < 32767/32768
    for ch in y:
        ch[:] = sosfiltfilt(det.BAND, ch)
    print('rows gated/ungated; columns inverted, shifts', SHIFTS[1:], 'then upright')
    for start, groups in m.windows(folder, paths):
        marks = {x[5]: np.zeros((2, len(SHIFTS)+1), dtype=int) for g in groups for x in g}
        for i, j in permutations(range(3), 2):
            trials, plants = [], []
            for mark in groups[i]:
                t = mark[5]
                rival = min(groups[j], key=lambda z: (abs(t-z[5]), z[5]))
                result = search(y, mark, rival, log)
                if result is None:
                    print('empty', t/RATE, j+1)
                    continue
                values, recovery, rms = result
                marks[t] |= (values >= .5).astype(int)
                trials.append(values)
                plants.append(recovery)
                print('trial', t/RATE, 'via', j+1, rival[5]/RATE,
                      'inverted', round(values[0, 0], 6), 'upright', round(values[0, -1], 6),
                      'plants', recovery, 'RMS', round(rms, 6),
                      'ungated', values[1, [0, -1]].round(6))
            if trials:
                counts = np.sum(np.array(trials) >= .5, axis=0)
                plant = np.array(plants)
                print('direction', start, i+1, 'via', j+1, 'eligible', len(trials),
                      'repeats', bool(counts[0, 0] >= 3 and counts[0, 0] > max(counts[0, 1:-1])),
                      'recovered', (plant == 1).sum(axis=0), 'of', (plant >= 0).sum(axis=0))
                print('hits', counts, 'maxima', np.max(trials, axis=0).round(6))
        for i, group in enumerate(groups, 1):
            print('distinct', start, i, np.sum([marks[x[5]] for x in group], axis=0))
        print('window', start, np.sum(list(marks.values()), axis=0))
        if start == 57:
            observed_pair(y, groups)


if __name__ == '__main__':
    run(Path(sys.argv[1]).resolve())
