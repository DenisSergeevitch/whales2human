"""Reproduce the later T-3645 mixtures and retain local clean-window masks."""
import csv
from pathlib import Path
import sys
from unittest.mock import patch

import duckdb
import numpy as np

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root/'weaker-arrivals'), str(root/'adeon')]
import held
import lander
import score


def extract(tables, audio):
    test = held.held(tables, audio)
    meta = {r['recorder']:r for r in score.rows(root/'whale-minutes/recorders.csv')}
    published = score.rows(root/'weaker-arrivals/held-results.csv')
    original = score.sets
    output = []
    with duckdb.connect(config={'threads':1}) as db:
        for i in range(0, len(test), 2):
            calls = []

            def capture(ref, idx, peaks):
                seen, clean = original(ref, idx, peaks)
                calls.append((idx[:, 0], clean))
                return seen, clean

            with patch.object(score, 'sets', capture):
                result = score.pair(test[i:i+2], lander, db, tables, audio, meta, None, guards=True)
            keys = ['histories', 'clean', 'id']
            for name in ('recent_past', 'loud_past'):
                keys.extend(name+'_'+suffix for suffix in ('restored', 'spoiled', 'n'))
            expected = published[i//2]
            for key in keys:
                if int(result[key]) != int(expected[key]):
                    raise ValueError((i//2+1, key, result[key], expected[key]))
            # score.pair calls sets for base and each selected method on each side.
            methods = ['base']+[key[:-2] for key in result if key.endswith('_n')]
            assert len(calls) == 2*len(methods)
            for s, side in enumerate('AB'):
                block = calls[s*len(methods):(s+1)*len(methods)]
                starts = block[0][0]
                assert len(starts) == int(test[i+s]['histories'])
                assert all(np.array_equal(a, starts) for a, _ in block)
                masks = [block[methods.index(k)][1] for k in ('base','recent_past','loud_past')]
                for row in zip(starts, *masks, strict=True):
                    output.append((i//2+1, side, *map(int, row)))
    return output


if __name__ == '__main__':
    rows = extract(*map(Path, sys.argv[1:]))
    w = csv.writer(sys.stdout, lineterminator='\n')
    w.writerow(['pair','side','start','base','recent','level'])
    w.writerows(rows)
