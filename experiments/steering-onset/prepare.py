"""Stage exactly the eight previously published tables outside the repository."""
import argparse
import hashlib
from pathlib import Path
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
REV = '4f5ad7db28040a5a0b0ba26a8a57b484b000c187'
RAW = f'https://raw.githubusercontent.com/DenisSergeevitch/whales2human/{REV}/experiments/'


def stage(folder, download=False):
    source = HERE.parent
    project = source.parent if source.name == 'experiments' else HERE
    if folder == project or project in folder.parents:
        raise SystemExit('Choose a data folder outside the repository.')
    folder.mkdir(exist_ok=True, parents=True)
    for item in (HERE / 'inputs.sha256').read_text().splitlines():
        digest, name = item.split()
        rel = ('aeon/' if name.endswith('.gz') else 'slow-listeners/') + name
        dest = folder / name
        incoming = source / rel
        if dest.exists():
            data = dest.read_bytes()
        elif incoming.is_file():
            data = incoming.read_bytes()
            if name.endswith('.csv') and hashlib.sha256(data).hexdigest() != digest:
                # A Windows checkout can translate the git blob's LF to CRLF.
                data = data.replace(b'\r\n', b'\n')
        elif download:
            with urlopen(RAW+rel, timeout=60) as r:
                data = r.read(1000000)
        else:
            raise SystemExit('Missing local table '+rel+'. For the pinned public tables use --download.')
        if hashlib.sha256(data).hexdigest() != digest:
            raise SystemExit('Digest mismatch for '+name+'. No file overwritten.')
        if not dest.exists():
            with dest.open('xb') as f:
                f.write(data)
        print('Verified', name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('--download', action='store_true',
                        help='Allow missing files from the pinned public GitHub revision.')
    args = parser.parse_args()
    stage(args.data.resolve(), args.download)
