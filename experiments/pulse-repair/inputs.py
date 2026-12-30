"""Check pins, recreate repairs locally and restore S19A-to-clip links."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
import csv
from hashlib import sha256
import io
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
PINS = {k: v for v, k in [line.split() for line in
        (HERE / 'pins.sha256').read_text().splitlines()]}
CLIPS = range(1204, 1423)
LINES = range(2, 220)


def verify(path, name, known=PINS):
    if sha256(path.read_bytes()).hexdigest() != known[name]:
        raise ValueError(f'Wrong bytes for {name}. Use the LF snapshot.')


def rows(path):
    with path.open(encoding='utf-8', newline='') as fp:
        return list(csv.DictReader(fp))


def inputs():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('s07', type=Path)
    parser.add_argument('s19a', type=Path)
    parser.add_argument('s01', type=Path)
    parser.add_argument('--experiments', type=Path, default=HERE.parent)
    parser.add_argument('--mender', type=Path, required=True)
    parser.add_argument('--may', type=Path, help='S04 folder for the follow-up')
    a = parser.parse_args()
    verify(a.s19a, 'S19A')
    verify(a.s01, 'S01')
    for name in PINS:
        if '.' in name:
            folder = a.mender if name in ('mend.py', 'rows.csv') else a.experiments
            verify(folder / name, name)
    manifest = (a.experiments / 'stereo-caller-label.sha256').read_text()
    hashes = {k: v for v, k in [line.split() for line in manifest.splitlines()]}
    for c in CLIPS:
        verify(a.s07 / f'{c}.wav', f'S07/{c}.wav', hashes)
    # Only import after verification. Discard each script's command-line entry point.
    a.ipi = SimpleNamespace(**run_path(str(a.experiments / 'audio_ipi.py')))
    a.audit = SimpleNamespace(**run_path(str(a.experiments / 'audio_ipi_audit.py')))
    a.reads = {}
    for name in ('sample-s07', 'census'):
        sheet = rows(a.experiments / f'audio-ipi-readings/{name}.csv')
        a.reads.update({int(r['case']): r['reading'] for r in sheet})
    assert len(a.reads) == 38 and set(range(101, 124)) <= a.reads.keys()
    a.original = rows(a.s19a)
    assert all(a.original[i - 2]['Tag'] == 'sw061b' for i in LINES)
    return a


def repaired(a, version):
    """Gather late parts by construction order. Verify their IDs and source fields."""
    assert version in ('clicks', 'both', 's01-time')
    mend = run_path(str(a.mender / 'mend.py'))['main']
    with TemporaryDirectory() as tmp:
        dst = Path(tmp) / 'copy.csv'
        with redirect_stdout(io.StringIO()):
            mend(a.s19a, dst, what='clicks' if version == 'clicks' else 'both',
                 s01=a.s01 if version == 's01-time' else None)
        verify(dst, version)
        table = rows(dst)
    parts = {i: [table[i-2]] for i in LINES}
    extra = iter(table[len(a.original):])
    number = 900000
    if version != 'clicks':
        for cut in sorted(rows(a.mender / 'rows.csv'), key=lambda r: int(r['line'])):
            i = int(cut['line'])
            for n in cut['clicks'].split()[1:]:
                part = next(extra)
                number += 1
                assert int(part['codaNUM2018']) == number and int(part['nClicks']) == int(n)
                assert all(part[k] == a.original[i-2][k] for k in ('Tag', 'Whale', 'Focal', 'REC'))
                if i in parts:
                    parts[i].append(part)
    assert next(extra, None) is None
    return parts
