"""All checks can run offline from a checkout with the two pinned tables."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from test_input import Inputs
from test_removals import Remove


def invoke(*args, success=True):
    result = subprocess.run([sys.executable, '-IB', *args], cwd=HERE,
                            capture_output=True, text=True)
    if result.returncode != (0 if success else 2):
        raise ValueError(result.stderr)
    return result


class EndToEnd(unittest.TestCase):
    def test_json(self):
        doc = json.loads(invoke('compare.py', 'example.csv', '--mode', 'hits', '--json').stdout)
        self.assertEqual(doc['schema'], 1)
        self.assertEqual(doc['per_group']['gain'], '1/2')
        self.assertEqual(doc['per_group']['erase'], ['b', 'c'])
        self.assertEqual(doc['per_case']['omit']['b']['shift'], '-1/5')

    def test_losses_and_errors(self):
        with TemporaryDirectory() as location:
            source = Path(location) / 'trial.csv'
            source.write_text('case,group,reference,candidate\np,1,1,.2\nq,2,.8,.5\n',
                              encoding='utf-8-sig')
            self.assertIn('gain 11/20', invoke('compare.py', source, '--mode', 'loss').stdout)
            failed = invoke('compare.py', source, '--mode', 'hits', success=False)
            self.assertFalse(failed.stdout)
            self.assertIn('line 2', failed.stderr)

    def test_public_checks(self):
        for name in ('w02', 'lead'):
            with self.subTest(adapter=name):
                expected = (HERE / (name + '.txt')).read_text(encoding='utf-8')
                self.assertEqual(invoke(name + '.py').stdout, expected)


if __name__ == '__main__':
    unittest.main()
