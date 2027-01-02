"""Black-box command checks including rejection with empty stdout."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
HEADER = 'group,net,opportunities\n'


def command(body, *args):
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / 'panel.csv'
        path.write_text(body)
        return subprocess.run([sys.executable, '-IB', HERE / 'audit.py', path,
                               '--margin', '0.04', *args], capture_output=True, text=True)


class Command(unittest.TestCase):
    def test_bad_panel(self):
        for body in ('missing\n', HEADER, HEADER + 'x,1,1\n', HEADER + 'x,1,2\nx,0,5\n',
                     HEADER + 'x,0,0\ny,0,1\n', HEADER + ',1,1\ny,1,2\n',
                     HEADER + 'x,2,1\ny,1,1\n', HEADER + 'x,0.2,1\ny,0,1\n',
                     HEADER + 'x,0,1\n\ny,0,2\n', HEADER + '"unfinished,1,2\n'):
            result = command(body)
            self.assertEqual((result.returncode, result.stdout), (2, ''), body)
            self.assertNotIn('Traceback', result.stderr)

    def test_bad_fraction(self):
        for arg in ('1/0', '0', '0.5', 'nan', '-1', '2e50'):
            r = command(HEADER + 'x,1,2\ny,0,3\n', '--alpha', arg)
            self.assertEqual((r.returncode, r.stdout), (2, ''))

    def test_exact_counts(self):
        r = command(HEADER + 'a,1,25\nb,-1,25\n', '--json')
        self.assertEqual(r.returncode, 0, r.stderr)
        d = json.loads(r.stdout)
        self.assertEqual(d['observed'], '0')
        self.assertFalse(d['inside'])
        self.assertEqual(d['lower'], d['upper'])
        self.assertEqual(d['lower']['equal'], '1')
        self.assertEqual(d['draws'], '4')

    def test_zero(self):
        r = command(HEADER + 'x,0,1\ny,0,100\n')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('under budget: yes', r.stdout)


if __name__ == '__main__':
    unittest.main()
