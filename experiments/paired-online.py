"""Sequential T-3404 calibration. Parent replay adapted from paired-free.py."""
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
    tracks = model["read"](Path(sys.argv[1]))
    model["run"](tracks, 0)

# Each target tag has exactly one source in the parent cycle.
lookup = {row: (tag, t) for tag, track in tracks.items()
          for row, t in zip(track.row, track.time)}
streams = {}
dates = {}
for line in out.getvalue().splitlines():
    f = line.split()
    if line.startswith("case "):
        row = int(f[2])
        tag, time = lookup[row]
        streams.setdefault((f[1], tag), []).append((time, row, *map(float, f[3:])))
    elif line.startswith("date "):
        dates[f[2]] = list(map(float, f[3:]))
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


def sequential(x, y):
    p = x.shape[1]
    gram = 10*np.eye(p)
    rhs = np.zeros(p)
    predictions = []
    for i, v in enumerate(x):
        prediction = v @ np.linalg.solve(gram, rhs)
        # Independent fit from scratch without the current or later outcomes.
        z = np.vstack((x[:i], np.sqrt(10)*np.eye(p)))
        check = np.linalg.lstsq(z, np.r_[y[:i], np.zeros(p)], rcond=None)[0]
        if abs(v @ check - prediction) > 1e-10:
            raise ValueError(i)
        predictions.append(prediction)
        gram += np.outer(v, v)
        rhs += v*y[i]
    return np.array(predictions)


losses = {key: [] for key in dates}
locators = {key: [] for key in dates}
if len(streams) != 13:
    raise ValueError("missing direction")
for (key, tag), stream in streams.items():
    t, rows, y, cue, old, history, _, _, q, qo = np.array(sorted(stream)).T
    if np.any(np.diff(t) < 60000):
        raise ValueError(tag)
    error = y-history
    x = np.column_stack((np.ones(len(t)), q, qo))
    corrections = [sequential(z, error) for z in (x, np.c_[x, cue], np.c_[x, old])]
    r = cue-q
    oracle = r * ((r @ error)/(r @ r) if r @ r else 0)
    loss = (np.column_stack([np.zeros(len(t)), *corrections, oracle])-error[:, None])**2
    losses[key].extend(loss)
    locators[key].extend(zip([tag]*len(t), rows.astype(int), cue.astype(int)))

print("date raw adapted recent older hindsight | largest increase: B row cue delta")
means = []
for key, values in losses.items():
    a = np.array(values)
    mean = a.mean(axis=0)
    np.testing.assert_allclose([len(a), mean[0]], [dates[key][0], dates[key][2]], atol=1e-12, rtol=0)
    means.append(mean)
    delta = a[:, 2]-a[:, 1]
    print(key, *mean, "|", *locators[key][delta.argmax()], delta.max())

for omit in [None, *dates]:
    m = np.mean([v for k, v in zip(dates, means) if k != omit], axis=0)
    hindsight = 100*(1-m[4]/m[0])
    if omit is None and round(hindsight, 6) != 2.121340:
        raise ValueError(hindsight)
    print("omit", omit, *m, "recent, older % vs adapted", *list(100*(1-m[2:4]/m[1])),
          "hindsight % vs raw", hindsight)
