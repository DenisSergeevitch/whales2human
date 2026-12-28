"""Offline replay checks. Run directly under python -I."""

import hashlib
import json
import runpy
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

scoring_models = runpy.run_path(str(Path(__file__).with_name("whose.py")))["scoring_models"]


class Replay(unittest.TestCase):
    def test_pinned_weights(self):
        data = {"0.pt": b"first", "1.pt": b"second"}
        hashes = {name: hashlib.sha256(body).hexdigest() for name, body in data.items()}
        changed = hashlib.sha256(b"changed").hexdigest()
        with TemporaryDirectory() as tmp:
            frozen = Path(tmp) / "ways.json"
            frozen.write_text(json.dumps({"files": hashes}))
            release = Path(tmp) / "release"
            release.mkdir()
            for name, body in data.items():
                (release / name).write_bytes(body)
            with patch.dict(scoring_models.__globals__, FROZEN_WAYS=frozen, network=Mock()):
                load = Mock(side_effect=AssertionError("torch.load must not run on a mismatched release"))
                torch = SimpleNamespace(load=load, cuda=SimpleNamespace(is_available=lambda: False))
                with patch.dict(sys.modules, torch=torch):
                    for name, body in data.items():
                        with self.subTest(asset=name):
                            (release / name).write_bytes(b"changed")
                            # Even a release manifest matching the replacement is not trusted.
                            (release / "ways.json").write_text(json.dumps({"files": hashes | {name: changed}}))
                            with self.assertRaises(SystemExit) as stopped:
                                scoring_models(release, False)
                            self.assertEqual(str(stopped.exception), f"{release / name}: SHA-256 mismatch (expected {hashes[name]}, found {changed})")
                            load.assert_not_called()
                            (release / name).write_bytes(body)
                    load.side_effect = lambda source, *, map_location, weights_only: source.read()
                    scoring_models(release, False)
                    self.assertEqual([call.args[0].getvalue() for call in load.call_args_list], list(data.values()))
                    self.assertTrue(all(call.kwargs["weights_only"] is True for call in load.call_args_list))


if __name__ == "__main__":
    unittest.main()
