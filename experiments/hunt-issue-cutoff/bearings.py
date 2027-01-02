"""Fixed two-bearing challenge for T-4223 rule 5, no field observations."""
import hashlib
from pathlib import Path
import runpy
import sys

import numpy as np


def direct(events, start):
    # The bearings are separated by >3 degrees. Each cluster consists of
    # a single bearing. Only the seven evenly spaced target clicks can pass.
    inside = [(t, b) for t, b in events if start <= t < start+15]
    target = [t for t, b in inside if b == 8]
    if len(target) < 7:
        return False
    assert all(abs(y-x-.75) < 1e-9 for x, y in zip(target, target[1:]))
    other = [(t, b) for t, b in inside if b != 8]
    if not other:
        return True
    first = len(other) > 7 or (len(other) == 7 and other[0][0] < target[0])
    return not (first and abs(other[0][1]-8) < 6)


def check(parent, reverse, name, angle, count):
    events = [(40.1+.75*i, 8) for i in range(7)]
    events += [(40.2+.60*i, angle) for i in range(count)]
    events = sorted((121-t if reverse else t, b) for t, b in events)
    t, b = map(np.array, zip(*events))
    v = np.column_stack((np.cos(np.radians(b)), np.sin(np.radians(b)),
                         np.zeros(len(b))))
    info = parent['steady'](t, v, np.array([1., 0., 0.]), 130)
    expected = [direct(events, s) for s in range(116)]
    assert np.array_equal(info[0], expected)
    # No clicks in either three-second gate. Only steady windows matter.
    assert not any(57 <= time < 64 for time in t)
    gate = expected[57:92] if reverse else expected[15:50]
    eligible = bool(parent['beside'](info, 60., 1.)[0, 3 if reverse else 1])
    assert eligible == (not any(gate))
    print('reverse' if reverse else 'forward', name, sum(gate), int(eligible))
    return eligible


if __name__ == '__main__':
    source = Path(sys.argv[1])
    digest = 'c2843777cd1ec77f7b5eb8e5f522ac86679130f7ed2bd5a13abd69efa35edcf7'
    if hashlib.sha256(source.read_bytes()).hexdigest() != digest:
        raise ValueError('Expected steady.py at 34bdcab1')
    parent = runpy.run_path(str(source))
    print('direction condition steady_windows eligible')
    cases = [('alone', 12, 0), ('near', 12, 8), ('opposite', -12, 8),
             ('sparse', 12, 6)]
    for reverse in (False, True):
        got = [check(parent, reverse, *case) for case in cases]
        assert got == [False, True, False, False]
