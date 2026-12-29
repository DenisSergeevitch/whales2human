"""The association change is limited to a noncausal witness in a stress test."""

from pathlib import Path
from types import SimpleNamespace
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from study import admissible
from layer import veto


class Controls(unittest.TestCase):
    def test_change_only_for_incompatible_noncausal_relabeling(self):
        no_reply = SimpleNamespace(feasible=(False, False))
        bad = ("inconsistent",) * 2
        for sorted_marks, changed in [(False, False), (False, True), (True, False)]:
            with self.assertRaises(ValueError):
                admissible(no_reply, bad, sorted_marks, changed)
        admissible(no_reply, bad, True, True)
        self.assertFalse(veto(bad))
        for truth in ((True, False), (False, True)):
            with self.assertRaises(ValueError):
                admissible(SimpleNamespace(feasible=truth), bad, True, True)

    def test_forbidden_rejection(self):
        for flip in (False, True):
            row = SimpleNamespace(feasible=(not flip, flip))
            with self.assertRaises(ValueError):
                admissible(row, ("layers-0", "order"), False)
            with self.assertRaises(ValueError):
                admissible(row, ("order", "open"), True)


if __name__ == "__main__":
    unittest.main()
