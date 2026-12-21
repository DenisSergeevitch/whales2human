"""Synthetic #381 boundary tests. Run with python3 -IB experiments/return_deadline_tests.py."""
from pathlib import Path
from math import isclose
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import return_deadline as main
import return_deadline_check as check

s = 10**9
ms = 10**6
normal = (100*ms, 100*ms)
tests = 0


def probe(flags, lag=s, a=(500*ms, 400*ms), old=normal, b=normal,
          b2=-3*s, other=(), role=2, order=1):
    global tests
    # Origin is A's onset. A later qualifying B is always available.
    rows = [main.Start(1, 2, b2, *normal), main.Start(2, 1, -2*s, *old),
            main.Start(3, 2, -s, *b), main.Start(4, 1, 0, *a),
            main.Start(5, role, lag, *normal), main.Start(6, 2, 4*s, *normal)]
    if lag >= 4*s:
        rows.pop()
    rows.extend(main.Start(7+i, 3, t, *normal) for i, t in enumerate(other))
    rows.reverse()
    cases = [r for r in main.trials('fake', rows) if r.lines[0] == 4]
    alt = [check.Call(r.line, r.role, r.time, r.first, r.span() or 0) for r in rows]
    audit = [r for r in check.trials(alt) if r[0] == 4]
    tests += 1
    assert len(cases) == len(audit) == int(bool(flags)), (tests, cases, audit)
    if flags:
        r, u = cases[0], audit[0]
        assert r.lines == u[:4] == (4, 2, 3, 5) and r.lag == u[-1] == lag
        assert r.y == u[4] == int(role == 2) and r.sign == u[5] == order
        assert (r.early, r.wait, r.prefix, r.full) == u[8:12] == tuple(map(int, flags))
        p = .5 if b2 >= -30*s else .4
        q = {1: .6, -1: .4, 0: p}[order]
        assert all(isclose(x, p) for x in (r.count, u[6]))
        assert all(isclose(x, q) for x in (r.clock, u[7]))


probe('1111')
probe('1010', s-1, role=3)
probe('1010', 600*ms, role=1)  # retrospectively P, never W
probe('', 600*ms-1)
probe('', 50*ms)
probe('1111', 8*s)
probe('', 8*s+1)
probe('0001', a=(500*ms+1, 400*ms-1))
probe('1100', a=(500*ms, 400*ms+1))
probe('1100', a=(500*ms, 0))
probe('', a=(0, 1))
probe('1111', a=(1, 1))
probe('', old=(2*s, 1))
probe('1100', old=(2*s-1, 1))
probe('1111', old=(2*s-2, 1))
probe('1100', b=(s-1, 1))
probe('1111', b=(s-2, 1))
probe('1111', b2=-4*s, order=0)
probe('1111', b2=-30*s, order=-1)
probe('1111', b2=-30*s-1, order=0)
for tie in (-2*s, 0, s):
    probe('', other=(tie,))
probe('1111', other=(4*s,))  # a later tie cannot veto the immediate target
print(tests, 'synthetic #381 cases passed in both implementations')
