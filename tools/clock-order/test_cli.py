"""Test the public entry point as a separate process and pin input rejection."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from records import parse

SOURCE = (HERE / 'compatible.json').read_text()


def call(value):
    return subprocess.run([sys.executable, '-IB', str(HERE / 'order.py'), '-'],
                          input=value, capture_output=True)


class Inputs(unittest.TestCase):
    def test_units(self):
        for value in (True, 0.11, 1e12, '1/0', None, ' 3', 'NaN', '1e+3', '9'*25):
            with self.subTest(value=value), self.assertRaises(ValueError):
                obj = json.loads(SOURCE)
                obj['queries'][1]['b_s'] = value
                parse(json.dumps(obj))

    def test_bad_intervals(self):
        for field, value in [('drift_ppm', [-1000000, 0]), ('offset_s', [1, -1]),
                             ('offset_s', [-1]), ('anchors', None), ('queries', [])]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                parse(json.dumps({**json.loads(SOURCE), field: value}))

    def test_bad_query(self):
        for field, value in [('id', 'sync'), ('id', ''), ('travel_s', [-1, 0]),
                             ('error_s', -1), ('horizon_s', 0), ('travel_ms', 3)]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                obj = json.loads(SOURCE)
                obj['queries'][1][field] = value
                parse(json.dumps(obj))

    def test_atomic_failure(self):
        for value in (SOURCE.replace('"a_s": 19', '"a_s": 0, "a_s": 19').encode(),
                      SOURCE.replace('"horizon_s": "1.2"', '"horizon_s": false').encode(),
                      b'\xff', b'[]', b'{'):
            proc = call(value)
            self.assertEqual(proc.returncode, 2)
            self.assertEqual(proc.stdout, b'')
            self.assertNotIn(b'Traceback', proc.stderr)

    def test_permutation(self):
        obj = json.loads(SOURCE)
        obj['queries'].reverse()
        output = call(json.dumps(obj).encode())
        self.assertEqual(output.returncode, 0)
        self.assertEqual(json.loads(output.stdout)['joint'], 'possible')

    def test_invalid_anchor_set(self):
        obj = json.loads(SOURCE)
        obj['anchors'][0]['residual_s'] = [5, 6]
        output = call(json.dumps(obj).encode())
        self.assertEqual(output.returncode, 0)
        self.assertEqual(json.loads(output.stdout)['joint'], 'inconsistent_anchors')


if __name__ == '__main__':
    unittest.main()
