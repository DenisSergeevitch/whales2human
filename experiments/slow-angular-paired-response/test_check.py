"""Run with python3 -I experiments/slow-angular-paired-response/test_check.py."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent


class Replay(unittest.TestCase):
    def test_saved_report_and_corruptions(self):
        report = json.loads((HERE / 'result.json').read_text())
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'report.json'

            def replay(data):
                path.write_text(json.dumps(data))
                return subprocess.run(
                    [sys.executable, '-I', str(HERE / 'check.py'),
                     str(HERE.parent / 'slow-listeners'), str(path)],
                    capture_output=True, text=True)

            clean = replay(report)
            self.assertEqual(clean.returncode, 0, clean.stderr)
            self.assertEqual(clean.stdout, (HERE / 'check.txt').read_text())
            for mode in ('primary', 'late'):
                for change in ('verdict', 'weekly counts'):
                    with self.subTest(mode=mode, change=change):
                        data = copy.deepcopy(report)
                        run = data['runs'][mode]
                        if change == 'verdict':
                            run['verdict'][0] = 'PASS'
                        else:
                            run['test']['weekly'].pop()
                        bad = replay(data)
                        self.assertNotEqual(bad.returncode, 0)
                        self.assertIn(change, bad.stderr)


if __name__ == '__main__':
    unittest.main()
