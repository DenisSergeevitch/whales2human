"""T-3797. Post hoc gap orientations, restricted to the original windows."""
import itertools
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.io import loadmat

loc = Path(__file__)
sel = runpy.run_path(str(loc.with_name('selection.py')))
score = sel['s']
stays = runpy.run_path(str(score['BASE'] / 'tools/s06.py'))['stays']


def replay(root):
    variants = [[], [], []]
    gap_id, names = [], []
    for bundle in score['tables'](root):
        tag, group, events, fs, original, *rest = bundle
        parts = sorted(stays(tag), key=lambda row: row[0])
        left, right = original.copy(), original.copy()
        base = score['panel'](bundle, 'main')[0]
        onsets = {n: t for t, n, _ in events}
        gap = np.full(len(base), -1)
        if len(parts) > 1:
            file, = (root / 'S06').glob(tag+'prh*.mat')
            raw = loadmat(file, variable_names=('A',), squeeze_me=True)['A'][:len(original)]
            time = np.arange(len(raw))/fs
            for (_, a, earlier), (b, _, later) in zip(parts, parts[1:]):
                assert a <= b
                ix = (time >= a) & (time < b)
                # The mirror correction reverses lateral axes, not the nose.
                for turn, dst in [(earlier, left), (later, right)]:
                    acc = raw[ix].astype(float) @ turn.T
                    sine = acc[:, 0] / np.linalg.norm(acc, axis=1)
                    dst[ix] = np.degrees(np.arcsin(np.clip(sine, -1, 1)))
                present = np.array([a <= onsets[row[2]] < b for row in base], bool)
                if present.any():
                    print('gap', tag, int(a), int(b), int(present.sum()))
                    gap[present] = len(names)
                    names.append((tag, a, b))
        variants[0].extend(base)
        for dest, angles in zip(variants[1:], (left, right)):
            new = score['panel']((tag, group, events, fs, angles, *rest), 'main')[0]
            assert [v[:3] for v in new] == [v[:3] for v in base]
            assert all(u == v for i, (u, v) in enumerate(zip(base, new)) if gap[i] < 0)
            dest.extend(new)
        gap_id.extend(gap)
    return variants, np.array(gap_id), names


def evaluate(seq, keep):
    data = list(map(np.array, zip(*seq)))[:5]
    def gain(omit):
        return sel['save'](sel['calc'](data, keep, False, omit)[0])
    return np.r_[gain(None), np.min([gain(k) for k in sorted(set(data[0]))], axis=0)]


def main(root):
    variants, gid, gaps = replay(root)
    base, early, late = variants
    print('starts', len(base), 'in gaps', int((gid >= 0).sum()))
    query = sel['masks'](root)
    print('rows, F/H F/A G/F then minima over one-group refits (%)')
    def output(label, keep, value):
        print(label, int(keep.sum()), *(f'{x:+.5f}' for x in value))
    for name in ('all', 'by3', 'both'):
        keep = np.array([query(row[2])[name] for row in base])
        print(name, 'in gaps', int((keep & (gid >= 0)).sum()))
        output('published mix', keep, evaluate(base, keep))
        clean = keep & (gid < 0)
        output('outside gaps', clean, evaluate(base, clean))
        results = []
        for bits in itertools.product((0, 1), repeat=len(gaps)):
            seq = [x if k < 0 or not bits[k] else y for k, x, y in zip(gid, early, late)]
            gain = evaluate(seq, keep)
            results.append(gain)
            output(''.join('L' if b else 'E' for b in bits), keep, gain)
        print('positive F/H and F/A after every deletion',
              sum(int(min(v[3:5]) > 0) for v in results), 'of', len(results))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
