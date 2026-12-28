"""Exercise both 66-file sets and reject mixtures. No downloads or Git needed."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


class Versions(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        here = root / 'experiments/opposite-drift'
        here.mkdir(parents=True)
        data = root / 'experiments/whale-minutes'
        data.mkdir()
        stub = patch.object(score, 'HERE', here)
        stub.start()
        self.addCleanup(stub.stop)
        self.days, self.recorders = data / 'days.csv', data / 'recorders.csv'
        self.other = data / 'marks0'
        files = [self.days, self.recorders] + [data / f'marks{i}' for i in range(64)]

        def line(p):
            return f'{sha256(p.read_bytes()).hexdigest()}  {p.relative_to(root).as_posix()}\n'

        for path in files:
            path.write_bytes(b'original')
        (here / 'inputs.sha256').write_text(''.join(map(line, files)))
        self.days.write_bytes(b'updated day')
        self.recorders.write_bytes(b'updated recorder')
        self.update = here / 'metadata-3158.sha256'
        self.update.write_text(line(self.days) + line(self.recorders))

    def test_current_and_original(self):
        score.verify_inputs()
        self.days.write_bytes(b'original')
        self.recorders.write_bytes(b'original')
        score.verify_inputs()
        self.update.unlink()  # #3633 copies just the original manifest
        score.verify_inputs()

    def test_mixed_versions_and_missing_update(self):
        self.days.write_bytes(b'original')
        self.assertRaises(ValueError, score.verify_inputs)
        self.days.write_bytes(b'updated day')
        self.recorders.write_bytes(b'original')
        self.assertRaises(ValueError, score.verify_inputs)
        self.recorders.write_bytes(b'updated recorder')
        self.update.unlink()
        self.assertRaises(ValueError, score.verify_inputs)

    def test_altered_files(self):
        self.days.write_bytes(b'changed')
        self.assertRaises(ValueError, score.verify_inputs)
        self.days.write_bytes(b'updated day')
        self.other.write_bytes(b'changed')
        self.assertRaises(ValueError, score.verify_inputs)

    def test_unexpected_override(self):
        self.update.write_text(self.update.read_text().replace('days.csv', 'marks0'))
        self.assertRaises(ValueError, score.verify_inputs)


if __name__ == '__main__':
    unittest.main()
