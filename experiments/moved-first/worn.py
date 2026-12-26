"""The test of a tag at the surface again, only while the tag was surely on a whale. After T-877.

Usage: python3 -I experiments/moved-first/worn.py S19A.csv S06_DIR
A tag that is not yet on a whale, or has come off, also reads 0 m. This keeps the time between
the first and the last moment deeper than 20 m, and gives the same scores as deaf.py and
the depth classes of deaf_more.py.
"""
import pathlib
import sys

import numpy as np

here = pathlib.Path(__file__).parent
mark = "out = {" if "--classes" not in sys.argv else "rows = []"
name = "deaf.py" if "--classes" not in sys.argv else "deaf_more.py"
code = (here / name).read_text()
assert code.count(mark) == 1
screen = '''
for tag, z in depth.items():
    down = np.flatnonzero(z > 20)
    print(f"{tag}: worn from {down[0]} to {down[-1]} s of {len(z)}")
    z[:down[0]] = z[down[-1] + 1:] = np.nan
'''
code = code.replace(mark, screen + mark)
if name == "deaf.py":
    # moments without a worn tag belong to neither class
    code = code.replace("top = q.min(1) < 2\n        return top, ~top & (q.max(1) <= 50)", "worn = np.isfinite(q).all(1)\n        return worn & (q.min(1) < 2), worn & (q.min(1) >= 2) & (q.max(1) <= 50)")
    assert "worn &" in code
exec(compile(code, name, "exec"))
