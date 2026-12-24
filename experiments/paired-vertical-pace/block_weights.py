"""Post hoc comparison of equal-block and equal-overlap weights for T-1566."""
import os

for variable in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[variable] = '1'

import argparse
from collections import defaultdict
from datetime import datetime, timezone
from fractions import Fraction
import importlib.util
from pathlib import Path
from statistics import mean


def main(archive):
    path = Path(__file__).with_name('check.py')
    spec = importlib.util.spec_from_file_location('independent_pace_check', path)
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)
    events = checker.compute(checker.bottoms(checker.pressure(archive)))
    by_block = defaultdict(list)
    for key, scores in events.items():
        sums = scores.sum(axis=(0, 1))
        # An overlap gets one exact mean over its anchors and all nine clock offsets.
        delta = Fraction(int(2 * sums[0] - sums[1] - sums[2]), 2 * scores.shape[0] * scores.shape[1])
        by_block[key[2]].append((scores.shape[0], delta))
    block_effects = []
    for block, members in sorted(by_block.items()):
        start = datetime.fromtimestamp(block * 21600, timezone.utc).strftime('%Y-%m-%d %H:%M')
        delta = mean(excess for _, excess in members)
        block_effects.append(delta)
        print(f'{start} UTC  anchors={sum(n for n, _ in members):2}  overlaps={len(members):2}  excess={float(delta):+.6f}')
    overlap_effects = [excess for members in by_block.values() for _, excess in members]
    print(f'Equal blocks ({len(block_effects)}) {float(mean(block_effects)):+.9f}')
    print(f'Equal overlaps ({len(overlap_effects)}) {float(mean(overlap_effects)):+.9f}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    main(parser.parse_args().archive)
