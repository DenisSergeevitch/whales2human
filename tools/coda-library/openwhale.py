"""Fetch one pinned OpenWhale timing table. No recordings or code are fetched."""
import argparse
import hashlib
from pathlib import Path
from urllib.request import urlopen

REVISION = 'c1c4d3a796f801c2a478df1eff87da6c0a18c134'
BASE = f'https://huggingface.co/datasets/crimeacs/OpenWhale/resolve/{REVISION}/extra/coda-library-v1'
TABLES = {
    'expert': (39731, 'f04990179fdc7a223f92126f06fd890723385af310ca9d84881e0d4b80f37143'),
    'candidates': (1750393, '0e4746bcbe43fe72223e57e7db46643cbf7da5f1e4c625e9835d7dde8171afc1'),
}


def fetch(table, directory):
    size, digest = TABLES[table]
    target = directory / f'{table}.csv'
    if target.exists():
        raise FileExistsError(target)
    with urlopen(f'{BASE}/{table}.csv', timeout=30) as response:
        data = response.read(size + 1)
    if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'Unexpected OpenWhale v1 content for {table}')
    with target.open('xb') as stream:
        stream.write(data)
    return target


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('table', choices=TABLES)
    parser.add_argument('directory', type=Path, help='Existing directory outside this checkout')
    args = parser.parse_args()
    try:
        print(fetch(args.table, args.directory))
    except (ValueError, OSError) as error:
        parser.error(str(error))
