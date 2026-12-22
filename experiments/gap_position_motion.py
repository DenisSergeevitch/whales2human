import sys
from hashlib import sha256
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gap_position import TAGS, disputed, opportunities, read, score


def prior_motion(folder, cues):
    manifest = Path(__file__).with_name('inputs.sha256')
    hashes = {name: digest for digest, name in map(str.split, manifest.read_text().splitlines())}
    motion = {}
    for tag, day in TAGS.items():
        path = folder / f'sw{day[2:4]}_{tag[2:]}prh10.mat'
        if sha256(path.read_bytes()).hexdigest() != hashes['S06/' + path.name]:
            raise ValueError(path.name)
        data = loadmat(path, squeeze_me=True, variable_names=['p', 'pitch', 'fs'])
        assert data['fs'] == 10
        trace = np.column_stack((data['p'], data['pitch']))
        for a in cues:
            if a.rec[:6] != tag:
                continue
            end = int(10 * (a.start - 1))
            window = trace[end-54:end+1]
            if end >= 54 and len(window) == 55 and np.isfinite(window).all():
                last = np.median(window[-5:], axis=0)
                motion[a.row] = [*last, *(last - np.median(window[:5], axis=0))]
    return motion


marks = read(Path(sys.argv[1]))
by_row = {c.row: c for c in marks}
motion = prior_motion(Path(sys.argv[2]), [c for c in marks if c.role == 2])
for bad in (disputed(marks), set()):
    rows = opportunities(marks, bad)
    print('Minimum B lead after A ends', min(by_row[b].start - by_row[a].end
                                            for _, (_, a, b), *_ in rows))
    covered = [r for r in rows if r[1][1] in motion]
    print('Covered', len(covered), 'of', len(rows))
    score(covered, False)
    for _, (_, a, _), x, *_ in covered:
        x.extend(motion[a])
    print('With prior motion')
    score(covered, True)
