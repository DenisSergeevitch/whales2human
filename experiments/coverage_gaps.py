"""Recheck T-1015 from measured zero-origin differences, without a table file."""
from pathlib import Path
from hashlib import sha256
import runpy
import sys

# Deployment, excess grid length, excess occupied bins. Each difference
# compares S429C on a zero-origin grid through its last mark with S1015W.
# Negative means fewer bins on that grid. These are descriptive results.
GAPS = """
sw01_200 2 -1
sw01_204 -3 0
sw01_208b -9 1
sw01_209c 2 2
sw02_235c 1 0
sw02_237a -2 -1
sw02_238a 8 3
sw02_238b 0 0
sw02_239a 2 1
sw02_239b -1 0
sw02_240a -1 0
sw02_240c 2 -1
sw02_248a 0 0
sw02_249a -1 1
sw02_253a 2 1
sw02_254a 2 2
sw02_254b -4 0
sw02_254c -4 0
sw03_156a 1 -2
sw03_162a 0 1
sw03_163a 1 1
sw03_164a -10 -1
sw03_165a 14 2
sw03_167a 1 -1
sw03_173b -1 0
sw03_197a 0 2
sw03_197b -4 1
sw03_201b -7 -1
sw03_202a -9 1
sw03_206c 0 -3
sw03_207a 2 1
"""


def audit(clicks):
    api = runpy.run_path(str(Path(__file__).with_name('ten_minutes.py')))
    gaps = {}
    for line in GAPS.strip().splitlines():
        tag, span, used = line.split()
        gaps[tag] = int(span), int(used)
    assert len(gaps) == 31
    scores, check = {}, sha256()
    # The shared loader verifies clall.txt and disambiguates unsuffixed tags.
    keys = [(t, None, None) for t in gaps]
    for tag, _, _, times in api['load'](clicks, keys):
        occupied = {int(t//600) for t in times}
        span, used = gaps[tag]
        n = max(occupied) + 1 - span
        v = len(occupied) - used
        check.update(f'{tag}\t{n}\t{v}\n'.encode('ascii'))
        fixed, free, extra = api['possible'](times, n)
        assert (v not in fixed) == (span > 0 or used != 0)
        scores[tag] = (v not in fixed, v not in free, v not in extra,
                       all(abs(k-v) > 1 for k in extra))
        print('conflicts', tag, *(int(x) for x in scores[tag]))
    if check.hexdigest() != api['ROWS']:
        raise ValueError('differences do not reproduce the original comparison inputs')
    print('reconstructed comparison digest', check.hexdigest())
    api['summarize']('overall', scores)


if __name__ == '__main__':
    audit(Path(sys.argv[1]))
