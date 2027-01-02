import hashlib
import io
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path
from unittest.mock import patch

import openwhale
import serve


class OpenWhale(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_each_table_loads_offline(self):
        for name, level, trust in [('expert', 'A', 'labelled'), ('candidates', 'C', 'likely')]:
            data = ('id,recording,place,click_times_s,level,trust\n'
                    f'coda-test,example,Test,0.1 0.2 0.4,{level},{trust}\n').encode()
            pin = len(data), hashlib.sha256(data).hexdigest()
            with patch.dict(openwhale.TABLES, {name: pin}), \
                    patch.object(openwhale, 'urlopen', return_value=io.BytesIO(data)) as get:
                path = openwhale.fetch(name, self.root)
                get.assert_called_once_with(f'{openwhale.BASE}/{name}.csv', timeout=30)
                rows, audio = serve.load(Namespace(csv=path, tags=None, example=None, audio=None))
                self.assertEqual(rows['coda-test']['trust'], trust)
                self.assertFalse(audio)
                with self.assertRaises(FileExistsError):
                    openwhale.fetch(name, self.root)
                self.assertEqual(path.read_bytes(), data)

    def test_refuses_changed_truncated_or_oversized_table(self):
        pin = 3, hashlib.sha256(b'abc').hexdigest()
        for data in (b'bad', b'ab', b'abcd'):
            with patch.dict(openwhale.TABLES, {'expert': pin}), \
                    patch.object(openwhale, 'urlopen', return_value=io.BytesIO(data)):
                with self.assertRaises(ValueError):
                    openwhale.fetch('expert', self.root)
                self.assertFalse((self.root / 'expert.csv').exists())
