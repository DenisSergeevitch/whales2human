"""Apply the patch in a temporary directory and test synthetic histories."""
import ast
import bisect
import hashlib
import math
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
from types import SimpleNamespace

import numpy as np

HERE = Path(__file__).resolve().parent
DIR = Path('experiments/caller-hunts')
HASHES = {'callers.py': '26d79660bbe007376511d300b1da1c9641a860b4e6c9b02a5a1b9fc1fa75ff6b',
 'second.py': 'bae1dcfca32db8205968a1a5f8535289d3b2e0f22f9202b5ee3edb64c710b1b5',
 'second_tags.py': '044d154b584c9b5b36f74c362645cf2bc7d41a51fe9d783919534611e1e3be77',
 'steady.py': '47a32628bc2044e0c8746228128264f2765d014f658fa013cb989502733e3315'}


def extract(path, names):
    # Neither the command line nor data readers of the scalar checks run.
    tree = ast.parse(path.read_text())
    tree.body = [f for f in tree.body if isinstance(f, ast.FunctionDef)
                 and f.name in names]
    env = dict(bisect=bisect, COS={k: math.cos(math.radians(k))+1e-9
                                 for k in (6, 10)})
    exec(compile(tree, str(path), 'exec'), env)
    return env


def planted(m, reverse, extra, moved):
    # Call at [60,61], or the same call moved forward by 10 seconds.
    x = (60 if reverse else 61) + 10*moved
    t = np.sort(x + (-1 if reverse else 1)*np.array([2.90]+extra))
    u = np.array([1., 0., 0.])
    info = m.steady(t, np.tile(u, (len(t), 1)), u, 140)
    return int(m.moved(info, 60, 1, 140)[10*moved, 3 if reverse else 1])


def check(old, new, scalar, tags):
    for rev in (False, True):
        for moved in (False, True):
            before = [planted(old, rev, x, moved) for x in ([], [3.15], [2.65])]
            after = [planted(new, rev, x, moved) for x in ([], [3.15], [2.65])]
            assert before == [0, 1, 1] and after == [0, 0, 1]
            print('reverse', rev, 'moved', moved, before, after)
    rng = np.random.default_rng(4223)
    u = np.array([1., 0., 0.])
    starts = np.arange(50., 90.)
    count = 0
    for same in (True, False):
        for _ in range(10):
            t = np.sort(np.r_[rng.integers(4800, 9500, 160)/100,
                              50., 50.25, 52.75, 53., 53.25, 56.])
            angles = np.zeros(len(t)) if same else rng.integers(-14, 15, len(t))
            v = new.unit(angles, np.zeros(len(t)))
            raw = scalar['slow'](list(zip(t, v)), u)
            tags.update(heard={0: list(t)}, hunts={0: []}, end={0: 150})
            for first in (False, True):
                index = new.neighbours(t, v, u, first)
                for rev in (False, True):
                    quiet = new.quiet(index, starts, starts+3, rev)
                    for x, ok in zip(starts, quiet):
                        y = x+3
                        visible = t >= x if rev else t < y
                        slow = old.slow(t[visible], v[visible], u, first)
                        assert ok == (not np.any((slow >= x) & (slow < y)))
                        if not first:
                            assert ok != scalar['clicked'](raw, x, y, rev)
                            if same:
                                a = y if rev else x-1
                                assert ok == (tags['answer'](0, a, a+1, not rev) is not None)
                        count += 1
    print('cutoff comparisons', count)


def main(root):
    with tempfile.TemporaryDirectory() as folder:
        target = Path(folder)/DIR
        target.mkdir(parents=True)
        for name, sha in HASHES.items():
            data = (root/DIR/name).read_bytes()
            if hashlib.sha256(data).hexdigest() != sha:
                raise ValueError('Unexpected parent file '+name)
            (target/name).write_bytes(data)
        def load():
            return SimpleNamespace(**runpy.run_path(str(target/'steady.py')))
        old = load()
        subprocess.run(['git', 'apply', str(HERE/'cutoff.patch')], cwd=folder, check=True)
        for path in target.glob('*.py'):
            ast.parse(path.read_text())
        check(old, load(), extract(target/'second.py', {'within', 'slow', 'clicked'}),
              extract(target/'second_tags.py', {'answer'}))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
