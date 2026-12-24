"""Audit T-1570 history membership independently by scanning backwards."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adeon_listener as al
from id_adeonline_extract import candidates


def history(t, labels, j):
    seen = {}
    for i in range(j - 1, -1, -1):
        gap = t[j] - t[i]
        if gap < .05 or gap > 2.50:
            break
        label = labels[i]
        if label not in seen and len(seen) == 2:
            continue
        track = seen.setdefault(label, [])
        if len(track) < 2:
            track.append(i)
        if len(seen) == 2 and all(len(v) == 2 for v in seen.values()):
            return list(seen), sum(seen.values(), [])
    return None


def audit(folder):
    # A new one-click track must block, never fall back to an older track.
    toy = list(candidates(np.arange(6)*.25, [1, 2, 1, 2, 3, 1]))
    assert toy == [(4, [2, 1], [3, 1, 2, 0])]
    for sp in al.HOLDOUT_MANIFEST:
        with np.load(folder/(sp.date_utc+".npz"), allow_pickle=False) as data:
            t, labels, q, y, x = [data[k] for k in ("times", "labels", "q", "y", "x")]
        assert np.all(np.diff(t) > 0) and len(labels) == len(t)
        assert len(y) == len(q) == len(x)
        row = 0
        for j in range(len(t)):
            candidate = history(t, labels, j)
            if candidate is None:
                continue
            ids, idx = candidate
            assert list(q[row]) == idx + [j]
            target = ids.index(labels[j]) if labels[j] in ids else 2
            assert y[row] == target
            temporal = x[row].reshape(4, 20)
            np.testing.assert_allclose(temporal[:, 0], t[j]-t[idx])
            np.testing.assert_array_equal(temporal[:, 4], j-np.array(idx)-1)
            row += 1
        assert row == len(q)
        print(sp.date_utc, len(t), row)


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
