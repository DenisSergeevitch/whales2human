"""T-3404. Compare identical designs in hindsight and in sequence."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
from pathlib import Path
import runpy

import numpy as np


def account(x, y):
    # Batch objectives, with and without the penalty.
    p = x.shape[1]
    residual = y - x @ np.linalg.lstsq(x, y, rcond=None)[0]
    gram = 10 * np.eye(p)
    beta = np.linalg.solve(x.T @ x + gram, x.T @ y)
    ridge = np.sum((y - x @ beta)**2) + 10 * (beta @ beta)

    # Each new observation increases the minimum penalized objective
    # by its squared prediction error divided by one plus leverage.
    rhs = np.zeros(p)
    online = adjusted = 0.
    for v, target in zip(x, y):
        w = np.linalg.solve(gram, v)
        loss = (target - w @ rhs)**2
        online += loss
        adjusted += loss / (1 + w @ v)
        gram += np.outer(v, v)
        rhs += v * target
    np.testing.assert_allclose(ridge, adjusted, atol=1e-9, rtol=0)
    return np.array([residual @ residual, ridge, online])


parent = Path(__file__).with_name("paired-online.py")
if sha256(parent.read_bytes()).hexdigest() != "ba7378ca4764db1dea9c3e9c6a32e3c21244e95bafad02dc216a055e5239a676":
    raise ValueError("Need #4563 paired-online.py")
with redirect_stdout(StringIO()):
    replay = runpy.run_path(str(parent))
totals = {key: np.zeros((3, 3)) for key in replay["dates"]}
recoded = {key: np.zeros(2) for key in totals}
for (key, tag), stream in replay["streams"].items():
    t, rows, y, cue, old, history, _, _, q, qo = np.array(sorted(stream)).T
    x = np.column_stack((np.ones(len(t)), q, qo))
    error = y - history
    base = account(x, error)
    totals[key][0] += base
    # Independent check of U savings by projecting the mark off the baseline.
    qbasis, _ = np.linalg.qr(x)
    for i, mark in enumerate((cue, old), start=1):
        full = account(np.c_[x, mark], error)
        residual = mark - qbasis @ (qbasis.T @ mark)
        gain = (residual @ error)**2 / (residual @ residual)
        np.testing.assert_allclose(base[0] - full[0], gain, atol=1e-9, rtol=0)
        totals[key][i] += full

        # Post hoc check suggested by @abarsegov. Keep both rate columns.
        centered = account(np.c_[x, mark - x[:, i]], error)
        np.testing.assert_allclose(centered[0], full[0], atol=1e-9, rtol=0)
        recoded[key][i-1] += centered[2]

print("Rows adapted, recent, older. Columns U R S")
for key, matrix in totals.items():
    losses = np.array(replay["losses"][key])
    matrix /= len(losses)
    recoded[key] /= len(losses)
    np.testing.assert_allclose(matrix[:, 2], losses[:, 1:4].mean(axis=0), atol=1e-12, rtol=0)
    delta = losses[:, 2] - losses[:, 1]
    print(key, matrix, "worst", *replay["locators"][key][delta.argmax()], delta.max())

for omit in [None, *totals]:
    m = np.mean([v for k, v in totals.items() if k != omit], axis=0)
    if omit is None:
        np.testing.assert_array_equal(np.rint(m[:, 2]*1e6), [110359, 110534, 110614])
        centered = np.mean(list(recoded.values()), axis=0)
        print("mark minus rate, sequential savings (%)", 100*(1 - centered / m[0, 2]))
        print("mean", m, "costs R-U S-R", np.diff(m))
    print("omit", omit, "recent and older savings (%)", 100*(1 - m[1:] / m[0]))
