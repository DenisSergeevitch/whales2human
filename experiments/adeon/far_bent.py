"""Score of a table of `far.py write` with the vertical as fitted and bent in six ways, station-days drawn again.    python3 far_bent.py TABLE [TABLE ...]"""
import sys

import far

for path in sys.argv[1:]:
    print(path.split("/")[-1])
    for k, files in enumerate(far.read(path)):
        day, x = far.pairs(files)
        s, q, N, _ = far.agree(day, *x[:, :3].T)
        print(f"  {'bent, way ' + str(k) if k else 'as fitted':12s} {s:+.2f} ({q[0]:+.2f} to {q[1]:+.2f}), {len(day)} pairs, {len(N)} station-days")
