"""Small synthetic boundary tests. No archive files needed."""

from collections import Counter
from pathlib import Path
from runpy import run_path

import numpy as np

score = run_path(str(Path(__file__).with_name('score.py')))
check = run_path(str(Path(__file__).with_name('check.py')))


def trial(times, clip=None):
    samples = np.zeros(960000)
    samples[np.array(times) * 16] = 0.5
    if clip is not None:
        samples[clip * 16] = 1
    marks, clipped = score['detect'](samples)
    assert marks == check['peaks'](samples)
    rows = list(score['forecasts'](marks, clipped, Counter()))
    other = list(check['rebuild'](samples, marks))
    assert [list(map(str, r)) for r in other] == [
        ['' if x is None else str(x) for x in r] for r in rows
    ]
    return rows


if __name__ == '__main__':
    prefix = [1050, 1370, 1690, 1790]
    for wait, expected in [(205, 0), (235, 0), (100, 1), (335, 2), (180, 3), (260, 4)]:
        assert trial(prefix + [1790 + wait])[0][6:] == tuple(int(i == expected) for i in range(5))
    assert trial(prefix)[0][4] is None
    assert trial(prefix + [2126])[0][4] is None
    assert trial(prefix + [1890, 2010])[0][6:8] == (0, 1)
    assert trial(prefix + [2010], clip=1790) == []
    assert trial(prefix[:3] + [1850]) == []
    assert trial([1100, 1360, 1620, 1774, 1825])[0][9] == 1
    assert trial([1100, 1360, 1620, 1775]) == []
    assert trial([59000, 59300, 59600, 59700]) == []
    assert trial([1050, 1370, 1690, 1900, 2010])[0][6] == 1
    assert trial([1050, 1370, 1690, 1790, 1815]) == []
    print('synthetic cases passed')
