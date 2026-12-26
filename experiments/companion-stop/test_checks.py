"""Small counterexamples from the T-1229 review. No recording files needed."""
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import checks  # noqa: E402


def test_fitted():
    # The 70-minute hunt cannot fit the first slot. Equality at 480 s is allowed.
    starts = np.array([0., 30., 108., 140.]) * 60
    lengths = np.array([20., 70., 22., 0.]) * 60
    order = checks.fitted(starts, lengths, np.arange(3), 100, np.random.default_rng(42))
    assert set(map(tuple, order)) == {(0, 1, 2, 3), (2, 1, 0, 3)}
    assert (starts[:-1] + lengths[order[:, :-1]] + 480 <= starts[1:]).all()


def test_joint_draw():
    # Two companions stop during the same dive, at two different ages.
    g = SimpleNamespace(tags=["a", "b", "c"])
    events = [(0, np.array([0]), np.array([c]), None, np.array([True])) for c in range(2)]

    def score(values):
        with patch.object(checks, "find", return_value=events):
            return checks.shortest(["d"], {"d": [g]}, {"d": [None]}, {"d": [[np.array(values)]]})

    assert score([[8, 8], [9, 9]]) == (2, 2, 1, 1., .5)
    assert score([[8, 8], [9, 9], [7, np.nan]]) == (1, 2, 1, .5, .5)
    assert score([[8, 8], [8, 8]]) == (2, 2, 1, 2., 1.)


if __name__ == "__main__":
    test_fitted()
    test_joint_draw()
