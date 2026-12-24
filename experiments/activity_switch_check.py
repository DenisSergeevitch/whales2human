"""Independent primary replay for #1225, plus post hoc calibration and local shifts."""

from collections import defaultdict
import importlib
from itertools import permutations
import json
from math import log
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, logit

sys.path.insert(0, str(Path(__file__).resolve().parent))
reader = importlib.import_module("buzz-timing.check")


def extract(tags, names):
    for a, b in permutations(names.split(), 2):
        at, ar = tags[a][:2]
        bt, br, base, fired, _, depth = tags[b]
        for i in range(5, len(bt)):
            if not base[i] or not np.isfinite(fired[i]) or depth[i] < 20:
                continue
            end = (bt[i] - 30000 - at[0]) // 60000
            left, right = reader.features(tags[a], end), reader.features(tags[b], i)
            if not left or not right:
                continue
            x, y = [list(map(int, r[-5:])) for r in (left, right)]
            state = y[-1]
            k = x[1:4].count(state)
            if y[-2] != state or x[4] == state or k not in (1, 2):
                continue
            lag = (bt[i] - at[end]) / 1000
            assert 30 <= lag < 90
            own = y[:4] + right[:8]
            both = own + [x[0], k, k * state] + left[:8] + [abs(left[0] - depth[i]), lag]
            key = (a + ">" + b, int(ar[end - 1]), int(br[i]))
            flags = "".join(map(str, x + y))
            yield key, (flags, own, both, int(state != fired[i]), int(bt[i]))


def fit(train, test, field):
    # Refit with a quasi-Newton optimizer, without the scorer's fitting code.
    x = np.array([r[field] for r in [*train, *test]])
    n = len(train)
    scale = x[:n].std(0)
    scale[scale < 1e-10] = 1
    design = np.column_stack([np.ones(len(x)), (x - x[:n].mean(0)) / scale])
    y = np.array([r[3] for r in train])

    def objective(w):
        z = design[:n] @ w
        val = np.logaddexp(0, z).sum() - z @ y + 5 * w[1:] @ w[1:]
        return val, design[:n].T @ (expit(z) - y) + np.r_[0, 10 * w[1:]]

    res = minimize(
        objective, np.zeros(design.shape[1]), jac=True, method="BFGS", options={"gtol": 1e-8}
    )
    assert np.max(abs(res.jac)) < 1e-4
    return design[n:] @ res.x


def own_rates(tags):
    # All earlier B-eligible targets, whether or not A qualified.
    forecasts = {}
    for b, tag in tags.items():
        tm, _, ok, mark, _, depth = tag
        states = [[1, 2], [1, 2]]
        for i in range(5, len(tm)):
            if reader.features(tag, i) is None or depth[i] < 20 or mark[i - 2] != mark[i - 1]:
                continue
            counter = states[int(mark[i - 1])]
            forecasts[b, tm[i]] = counter[0] / counter[1]
            if ok[i] and np.isfinite(mark[i]):
                counter[0] += int(mark[i] != mark[i - 1])
                counter[1] += 1
    return forecasts


def main():
    root = Path(sys.argv[1])
    with open(sys.argv[2]) as src:
        audit = {
            (r["pair"], r["row_a"], r["row_b"]): r
            for r in map(json.loads, src)
            if r["run"] in ("early", "late0")
        }
    early, late = [reader.read(root, i) for i in (0, 1)]

    def verified(tags, names):
        result = {}
        for key, row in extract(tags, names):
            r = audit.pop(key)
            assert r["a"] + r["b"] == row[0] and r["y"] == row[3]
            for field, values in zip(("own", "both"), row[1:3]):
                np.testing.assert_allclose(r[field], values, atol=1e-8, rtol=0)
            result[key] = (row, r["loss"])
        return result

    train = [r for names in reader.EARLY for r, _ in verified(early, names).values()]
    rng = np.random.default_rng(1209)
    scores, nulls, observed = [], [], []
    own_history = own_rates(late)
    for names in reader.LATE:
        group = verified(late, names)
        test, expected = zip(*group.values())
        own, base = [fit(train, test, f) for f in (1, 2)]
        cells, counts = defaultdict(list), defaultdict(lambda: [1, 2])
        fresh, k, online, y, older = [], [], [], [], []
        rates = []
        for i, ((pair, _, _), (s, _, _, target, time)) in enumerate(zip(group, test)):
            fresh.append(int(s[3] == s[-1]))
            older.append(int(s[1] == s[-1]))
            k.append(s[1:4].count(s[-1]))
            y.append(target)
            rates.append(own_history[pair.split(">")[1], time])
            cells[pair, s[-1], k[-1], time // 1800000].append(i)
            # One other whale in each group. Each B outcome occurs only once.
            counter = counts[pair, s[-1]]
            online.append(counter[0] / counter[1])
            counter[0] += target
            counter[1] += 1

        def update(x):
            return log(1.5) * (np.asarray(x) - np.asarray(k) / 3)

        def error(z):
            return (expit(z) - y) ** 2

        loss = np.stack(
            [
                error(z)
                for z in (
                    own,
                    base,
                    base + update(fresh),
                    base + update(older),
                    logit(online),
                    logit(online) + update(fresh),
                    logit(rates),
                    logit(rates) + update(fresh),
                )
            ]
        )
        np.testing.assert_allclose(loss[:4].T, expected, atol=1e-6, rtol=0)
        scores.append(loss.mean(1))
        shifted = np.empty((999, len(test)))
        movable = 0
        for ids in cells.values():
            values = np.array(fresh)[ids]
            movable += len(ids) * int(len(set(values)) == 2)
            steps = rng.integers(len(ids), size=(999, 1))
            shifted[:, ids] = values[(np.arange(len(ids)) - steps) % len(ids)]
        # Keep the original errors for the rotation rank to avoid optimizer tie drift.
        ref = np.asarray(expected).T
        observed.append(np.mean(ref[1] - ref[2]))
        p = np.abs(np.asarray(y) - np.sqrt(ref[1]))
        nulls.append((ref[1] - error(logit(p) + update(shifted))).mean(1))
        print(names, len(test), sum(y), movable, np.round(scores[-1], 8).tolist())
    assert not audit
    result = np.mean(scores, axis=0)
    gain = np.mean(observed)
    print(
        "equal groups",
        np.round(result, 8).tolist(),
        "30-min shifts",
        sum(np.mean(nulls, axis=0) >= gain - 1e-12),
    )


if __name__ == "__main__":
    main()
