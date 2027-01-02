"""Secondary continuous exclusions and a changing one-path control."""
from collections import Counter
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recordings
import score
import drift
import verify


MARGIN = score.EPS+1e-7
CORNERS = np.array([(a, b) for a in (-1, 1) for b in (-1, 1)])


def local_levels(x, y, points):
    phase = (2j*np.pi*score.FREQ*points[:, 0, None]*1e-6 +
             np.log(10)/20*points[:, 1, None])
    factor = np.exp(phase[..., None]*np.array([-.25, .25]))
    return score.distance(score.normalized(x*factor), score.normalized(y/factor))


def refine_edge(x, y, threshold, tally):
    smallest = drift.levels(x, y).min()
    if smallest < threshold-MARGIN:
        return 1
    if smallest-drift.BETWEEN > threshold+MARGIN:
        return -1
    tally['edges'] += 1
    examined = 0
    points = np.array([(t, g) for t in np.arange(-2, 2, drift.STEP)
                       for g in np.arange(-1, 1, drift.STEP)]) + drift.STEP/2
    for level in range(13):
        if examined+len(points) > 250000:
            break
        error = drift.BETWEEN/2**level
        results = local_levels(x, y, points)
        examined += len(results)
        tally['centers'] += len(results)
        tally['max_depth'] = max(tally['max_depth'], level)
        i = results.argmin()
        assert abs(verify.corrected(x, y, *points[i])-results[i]) < 1e-7
        if results[i] < threshold-MARGIN:
            return 1
        pending = points[results-error <= threshold+MARGIN]
        if not len(pending):
            return -1
        if examined+len(pending)*4 > 250000:
            break
        shift = CORNERS*(drift.STEP/2**(level+2))
        points = (pending[:, None, :] + shift).reshape(-1, 2)
    return 0


def widened(uv, key, threshold, tally):
    status = []
    for order in score.CHOICES:
        pairs = [(uv[i], uv[j]) for i, j in order]
        grid = max(drift.levels(x, y).min() for x, y in pairs)
        if grid < threshold-MARGIN:
            status.append(1)
        elif grid-drift.BETWEEN > threshold+MARGIN:
            status.append(-1)
        else:
            tally['assignments'] += 1
            status.append(min(refine_edge(x, y, threshold, tally) for x, y in pairs))
    if 0 in status:
        return 'unresolved'
    if status[0] == status[1]:
        return 'both' if status[0] == 1 else 'neither'
    return 'listed' if status[key] == 1 else 'reversed'


def profile(uv, lag):
    """Frequency-domain scalar source and a shared two-channel delay at each instant."""
    amp = np.linalg.norm(uv, axis=-1)/np.sqrt(2)
    phi = np.pi*1e-6*lag[:, None]*score.FREQ
    return np.stack((amp*np.exp(-1j*phi), amp*np.exp(1j*phi)), axis=-1)


def artificial(uv, centers):
    t = (np.array(centers)-centers[0])/recordings.FS
    yield 'fixed', profile(uv, np.zeros(4))
    yield 'cosine', profile(uv, 8*np.cos(2*np.pi*t))
    yield 'quarter', profile(uv, 8*np.cos(2*np.pi*t+np.pi/2))
    yield 'linear', profile(uv, -4+8*t/t[-1])


def example():
    # One 20 kHz bin, one sinusoidally varying path, a quarter second between clicks.
    original = np.zeros((4, 33, 2), dtype=complex)
    original[:, score.FREQ == 20000, :] = 1.
    x = profile(original, np.array([4., -4., 4., -4.]))
    costs = score.scores(x)['stereo']
    assert costs[0] < score.EPS and abs(costs[1]-np.sin(.08*np.pi)) < 1e-7
    print('one-path synthetic costs', *(f'{c:.8f}' for c in costs))


def main():
    example()
    if len(sys.argv) == 1:
        return
    keep, refs, allowed = recordings.assemble(recordings.arguments())
    limits = score.thresholds(refs, allowed)
    outcomes, tally = Counter(), Counter()
    simulated = {}
    chronological = Counter()
    for item in keep:
        key, threshold = item.answers[0], limits[item.group]
        if threshold is None:
            continue
        uv = np.array([score.spectrum(c) for c in item.cuts])
        outcomes[widened(uv, key, threshold, tally)] += 1
        for name, waves in artificial(uv, item.centers):
            values = score.scores(waves)['stereo']
            status = score.evaluate(values, key, threshold)
            simulated.setdefault(name, Counter())[status] += 1
            if status in ('listed', 'reversed') and values[0] < values[1]:
                chronological[name] += 1
    print('subdivision', *(f'{k}={tally[k]}' for k in sorted(tally)))
    print('continuous', *(f'{k}={outcomes[k]}' for k in
                          ('listed', 'reversed', 'both', 'neither', 'unresolved')))
    for name, counts in simulated.items():
        met = len(keep) >= 8 and len({v.group for v in keep}) >= 2
        met = met and counts['listed']*2 >= len(keep) and counts['reversed'] <= 1
        print(name, *(f'{k}={counts[k]}' for k in ('listed', 'reversed', 'both', 'neither', 'edge')),
              'chronological unique', chronological[name], 'criterion', met)


if __name__ == '__main__':
    main()
