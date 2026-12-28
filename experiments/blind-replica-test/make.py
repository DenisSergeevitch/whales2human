"""Construct the shuffled stereo challenge and a separate scoring key."""
import json
import sys
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from runpy import run_path
from shutil import copyfile
from tempfile import TemporaryDirectory

import numpy as np


ENGINE_SHA256 = '2056f6dd12700c0acca8d132eaf937d0216b800259f7c3667491d224fbef24f9'


def make(folder, engine, out, seed):
    if sha256(engine.read_bytes()).hexdigest() != ENGINE_SHA256:
        raise ValueError('Expected the frozen stereo engine')
    if not 0 <= seed < 2 ** 32:
        raise ValueError('Use a uint32 draw')
    if out.exists() and any(out.iterdir()):
        raise ValueError('Output must be empty')
    api = run_path(str(engine))
    clips = api['load'](folder)
    if len(clips) != 14:
        raise ValueError('Expected fourteen eligible source clips')
    rng = np.random.default_rng(seed)
    blind = out / 'blind'
    blind.mkdir(parents=True, exist_ok=True)
    rows = []
    with TemporaryDirectory(dir=out) as tmp:
        stage = Path(tmp)
        for first, second in combinations(clips, 2):
            if rng.integers(2):
                first, second = second, first
            offset = int(rng.integers(0, 19201))
            gain = float(rng.choice([.5, 1.]))
            for panel in ('clean', 'echo', 'single'):
                # With zero B gain the engine retains both templates and full length.
                x, templates, times = api['mix'](
                    clips[first], clips[second], offset, 0. if panel == 'single' else gain)
                direct = [times[0].tolist(), [] if panel == 'single' else times[1].tolist()]
                echo = []
                if panel != 'clean':
                    delay = int(rng.integers(1104, 1777))
                    x[delay:] += .5 * x[:-delay]
                    echo = [c + delay for seq in direct for c in seq if c + delay < len(x)]
                z = rng.standard_normal(x.shape)
                x = x + z * (np.sqrt(np.mean(x**2)) * 10**(-10/20))
                np.savez(stage / f'{len(rows)}.npz',
                         audio=np.asarray(x, dtype=np.float64),
                         templates=np.asarray(templates, dtype=np.float64))
                rows.append(dict(panel=panel, files=[first, second], direct=direct, echo=echo))
        if len(rows) != 273:
            raise ValueError('Incomplete challenge')
        key = {}
        for position, source in enumerate(rng.permutation(len(rows))):
            name = f'{position:03d}'
            copyfile(stage / f'{source}.npz', blind / f'{name}.npz')
            key[name] = rows[source]
    (out / 'key.json').write_text(json.dumps(key, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    if len(sys.argv) != 5:
        raise SystemExit('python3 -I make.py INPUT ENGINE OUT SEED')
    make(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), int(sys.argv[4]))
