"""Generate shuffled six-click scenes and a separate count key."""
import json
import sys
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from runpy import run_path

import numpy as np


DIGEST = '2056f6dd12700c0acca8d132eaf937d0216b800259f7c3667491d224fbef24f9'
PANELS = [
    ('one', (6, 0, 0)),
    ('two', (3, 3, 0)),
    ('three', (2, 2, 2)),
    ('two_rare', (5, 1, 0)),
    ('three_rare', (3, 2, 1)),
]


def make(folder, engine, out, seed):
    if sha256(engine.read_bytes()).hexdigest() != DIGEST:
        raise ValueError('Expected the T-2909 stereo engine')
    if not 0 <= seed < 2**32:
        raise ValueError('Expected an unsigned 32-bit seed')
    if out.exists() and any(out.iterdir()):
        raise ValueError('Use an empty output directory')
    clips = run_path(str(engine))['load'](folder)
    pool = {name: patches for name, (_, patches) in clips.items() if len(patches) >= 6}
    if len(pool) != 9:
        raise ValueError('Expected nine eligible files')

    rng = np.random.default_rng(seed)
    cases = []
    for trio in combinations(pool, 3):
        files = [trio[i] for i in rng.permutation(3)]
        train = np.array(sorted(set(pool) - set(trio)), dtype=str)
        for panel, counts in PANELS:
            parts = []
            for file, k in zip(files, counts):
                if k:
                    x = pool[file]
                    parts.append(x[rng.choice(len(x), k, replace=False)])
            patches = np.concatenate(parts, axis=0)[rng.permutation(6)]
            if patches.shape != (6, 384, 2) or patches.dtype != np.float64:
                raise ValueError('Unexpected patch format')
            label = dict(panel=panel, files=files, truth=sum(k > 0 for k in counts))
            cases.append((patches, train, label))

    blind = out / 'blind'
    blind.mkdir(parents=True, exist_ok=True)
    key = {}
    for j, i in enumerate(rng.permutation(len(cases))):
        patches, train, label = cases[i]
        name = f'{j:03d}'
        np.savez(blind / f'{name}.npz', patches=patches, train=train)
        key[name] = label
    (out / 'key.json').write_text(json.dumps(key, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    if len(sys.argv) != 5:
        raise SystemExit('python3 -I make.py INPUT ENGINE OUT SEED')
    make(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), int(sys.argv[4]))
