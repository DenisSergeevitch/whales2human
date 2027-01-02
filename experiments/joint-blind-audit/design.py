"""Paired splits. A task has ten consecutive indices, each with two labels."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np

STARTS = {'train': (15100000, 500), 'cal': (15200000, 500),
          'dev': (15300000, 250), 'check': (15400000, 1000)}
ARMS = ('free', 'linked', 'double', 'silent')
MODELS = ('F0', 'F1', 'F2', 'F3', 'R')


def tasks(split):
    start, number = STARTS[split]
    for j, arm in enumerate(ARMS if split == 'train' else ('free', 'double')):
        first = start + (1000 * j if split == 'train' else 0)
        for panel in 'NV':
            for index in range(first, first + number, 10):
                yield panel, arm, index, False, False


def inventory():
    occupied = set()
    for split in STARTS:
        groups = {}
        for tag, arm, i, _, _ in tasks(split):
            assert not i % 10
            for index in range(i, i + 10):
                arms = groups.setdefault((tag, index), set())
                assert arm not in arms
                arms.add(arm)
        assert not occupied.intersection(groups)
        occupied.update(groups)
        assert all(len(a) == 1 if split == 'train' else a == {'free', 'double'}
                   for a in groups.values())
        print(split, 'groups', len(groups), 'pairs', sum(map(len, groups.values())))


def keys(split):
    return np.array([(p, a, i + j) for p, a, i, _, _ in tasks(split) for j in range(10)],
                    dtype=[('panel', 'U1'), ('arm', 'U6'), ('index', 'i8')])


if __name__ == '__main__':
    inventory()
