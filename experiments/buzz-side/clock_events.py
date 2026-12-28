"""T-1286. Enumerate independent ±1 s event errors on the nominal windows."""
from collections import defaultdict

import numpy as np


def _boundaries(keys, names, tags, starts):
    """Map each movable event to all windows whose flags it can affect."""
    windows = defaultdict(set)
    crossing = {}
    for side, name in enumerate(names, 1):
        tag = tags[name]
        index = {int(row): i for i, row in enumerate(tag.row)}
        fixed = set()
        edges = defaultdict(list)
        for event, ms in starts[name]:
            minute, offset = divmod(int(ms) - int(tag.t[0]) * 100, 60_000)
            if 1000 <= offset < 59_000:
                fixed.add(minute)
                continue
            # Minimum signed move to cross a half-open minute on the ms grid.
            step = -offset - 1 if offset < 1000 else 60_000 - offset
            crossing[event] = step
            edges[minute].append(event)
            edges[minute + (1 if step > 0 else -1)].append(event)
        for w, key in enumerate(keys):
            for lag in (0, 2, 3, 4, 5, 6):
                minute = index[key[side]] - lag
                if minute not in fixed:
                    for event in edges.get(minute, ()):
                        windows[event].add(w)
    return windows, crossing


def _components(windows):
    """Events sharing a window must be scored together, even across tags."""
    remaining = set(windows)
    while remaining:
        events = {min(remaining)}
        while True:
            remaining -= events
            affected = set.union(*(windows[e] for e in events))
            linked = {e for e in remaining if windows[e] & affected}
            if not linked:
                break
            events.update(linked)
        yield sorted(events), sorted(affected)


def _terms(check, train, test):
    """Add the numerators and denominators separately as singles can change."""
    y = test[2]
    p, _ = check["forecast"](train, test)
    odds = np.log(p / (1 - p))
    single = y.sum(axis=1) == 1
    side = np.logaddexp(0, (odds[:, :, 0] - odds[:, :, 1]) * (1 - 2*y[:, :1]))
    full = np.logaddexp(0, odds * (1 - 2*y[:, None, :])).sum(axis=2)
    return np.column_stack((single, (side[:, 1] - side[:, 2]) * single,
                            (side[:, 0] - side[:, 2]) * single, full[:, 1] - full[:, 2]))


def independent(check, original, starts, paired, moved):
    """Bound mean gains and return a minimum set of moves losing a winning pair."""
    train = check["samples"](original, check["TRAIN"])
    minima, losses = [], []
    for group, names in check["TEST"].items():
        test = check["samples"](paired, {group: names})
        base = _terms(check, train, test)
        windows, step = _boundaries(test[0], names, paired, starts)

        def changes(events, mask):
            return {e: 1000 if step[e] > 0 else -1000
                    for i, e in enumerate(events) if mask & (1 << i)}

        # Each component contributes a table of changes on disjoint windows.
        order, tables = [], []
        for events, rows in _components(windows):
            delta = np.zeros((1 << len(events), 4))
            for mask in range(1, len(delta)):
                trial = check["samples"](moved(changes(events, mask)), {group: names})
                if trial[0] != test[0]:
                    raise ValueError("Moving starts changed the window keys")
                diff = _terms(check, train, trial) - base
                np.testing.assert_allclose(np.delete(diff, rows, axis=0), 0, atol=1e-11)
                delta[mask] = diff[rows].sum(axis=0)
            tables.append((len(order), delta))
            order.extend(events)

        # One bit per event, shared across every use of that event. Batch the
        # Cartesian product so the largest pair needs no 2^21-row matrix.
        n = 1 << len(order)
        total = base.sum(axis=0)
        low, high = np.full(4, np.inf), np.full(4, -np.inf)
        failed = 0
        for first in range(0, n, 32768):
            masks = np.arange(first, min(n, first + 32768), dtype=np.int64)
            score = np.tile(total, (len(masks), 1))
            for shift, delta in tables:
                score += delta[(masks >> shift) & (len(delta) - 1)]
            if (score[:, 0] == 0).any():
                raise ValueError("No single-tag outcomes")
            score[:, 1:3] /= score[:, :1]
            score[:, 3] /= len(base)
            low = np.minimum(low, score.min(axis=0))
            high = np.maximum(high, score.max(axis=0))
            bad = masks[score[:, 1] <= 0]
            failed += len(bad)
            if total[1] > 0:
                for mask in bad.tolist():
                    moves = changes(order, mask)
                    losses.append((max(abs(step[e]) for e in moves), moves))
        minima.append(low[1:])
        print(group, "events/components", len(order), len(tables), "nonpositive C-F",
              failed, "of", n, "singles", int(low[0]), int(high[0]),
              "H-F range", f"{low[2]:.9f}", f"{high[2]:.9f}",
              "C-F range", f"{low[1]:.9f}", f"{high[1]:.9f}")
    print("Minimum mean side C-F, H-F, joint C-F",
          *(f"{x:.9f}" for x in np.mean(minima, axis=0)))
    if not losses:
        raise ValueError("No winning pair lost its sign")
    witness = min((moves for _, moves in losses), key=len)
    print("Minimum moves", len(witness), "minimum radius ms", min(r for r, _ in losses))
    print("Event row and shift ms", *sorted(witness.items()))
    return witness
