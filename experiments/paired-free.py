"""Replay the nominal T-3404 folds and check optimal steps against case losses."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import runpy
import sys

import numpy as np

parent = Path(__file__).with_name("paired-effort.py")
if sha256(parent.read_bytes()).hexdigest() != "18acb633a670b18a8745b88fb90b8d2daaa80a2697abd79480486137f9edb106":
    raise ValueError("Need paired-effort.py at 9c35ef27b")
model = runpy.run_path(str(parent))
out = StringIO()
with redirect_stdout(out):
    model["run"](model["read"](Path(sys.argv[1])), 0)

cases = {}
dates = {}
for line in out.getvalue().splitlines():
    fields = line.split()
    if line.startswith("case "):
        cases.setdefault(fields[1], []).append(list(map(float, fields[3:])))
    elif line.startswith("date "):
        dates[fields[2]] = list(map(float, fields[3:]))
    elif line.startswith("counts "):
        print(line)

# Published date rows from @TeaOwl's T-3404, MSE in millionths.
expected = [(199, 434, 111, 104892, 105528), (182, 138, 34, 150804, 148482),
            (186, 301, 88, 113433, 113599), (244, 203, 88, 83728, 84021),
            (255, 436, 232, 151892, 152191), (259, 335, 187, 88273, 88391)]
actual = [(int(k), n, m, round(h*1e6), round(f*1e6))
          for k, (n, m, h, f, *_) in dates.items()]
if actual != expected:
    raise ValueError(actual)

results = []
cap = np.log(1.05)
for key, (n, m, history, fixed, earlier, slope, b) in dates.items():
    y, cue, _, pred, _, _, q, _ = np.array(cases[key]).T
    if len(y) != n or cue.sum() != m:
        raise ValueError(key)
    free = -slope / (2*b) if b else 0
    steps = np.array([cap, np.clip(free, -cap, cap), free])
    gain = -steps * (slope + steps*b)
    # Solve directly for the correction to prediction on individual minutes.
    r = cue - q
    fit = np.linalg.lstsq(r[:, None], y-pred, rcond=None)[0][0]
    loss = ((pred[:, None] + r[:, None]*steps - y[:, None])**2).mean(axis=0)
    np.testing.assert_allclose([fit, loss[0]], [free, fixed], atol=1e-12, rtol=0)
    np.testing.assert_allclose(history-loss, gain, atol=1e-12, rtol=0)
    print(key, "b, h, gains", b, free, *gain)
    results.append([history, *gain])

for omit in [None, *dates]:
    base, *gains = np.sum([row for k, row in zip(dates, results) if k != omit], axis=0)
    print("omit", omit, "fixed, capped, free (%)", *(100*np.array(gains)/base))
