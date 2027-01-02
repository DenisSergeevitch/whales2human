"""Input pins only. The two searches and assignment solvers are separate."""
import argparse
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path


@dataclass(frozen=True)
class Tables:
    folder: Path
    suffix: str
    digest: dict
    panels: tuple

    def read(self, name):
        source = self.folder / f'{name}-moments{self.suffix}.csv.gz'
        raw = source.read_bytes()
        if sha256(raw).hexdigest() != self.digest[name]:
            raise ValueError(f'input version: {source.name}')
        return raw

    def report(self, name):
        return Path(__file__).with_name(f'{name}{self.suffix}.txt').read_text().splitlines()


def inputs():
    parser = argparse.ArgumentParser()
    parser.add_argument('folder', type=Path, help='directory with the two gzip files')
    parser.add_argument('--mended', action='store_true', help='use the two -mended tables')
    args = parser.parse_args()
    if args.mended:
        return Tables(args.folder, '-mended', {
            'call': 'd89327ce5922987b9a2d08ca85b8baa050f604c3f21f8fe9ce6caecd00358ff5',
            'pool': '2174e5c91d0c912387911a5e651fcb081cbd65234f371de2ae80490ab470c32f',
        }, (('old', 67, 63, .094), ('fresh', 42, 39, .100)))
    return Tables(args.folder, '', {
        'call': 'e2de622fd77dd2d123978aeb384e0769a561b36bf0e8911fc2fc8612e6b9aaf4',
        'pool': '97c7d6890bdeb61f5b4cbfdd25f2ba4cb5b0ca98634c8cd00d1fc4916c43933b',
    }, (('old', 79, 71, .100), ('fresh', 57, 49, .098)))
