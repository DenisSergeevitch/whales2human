"""Replay the original join, sampler and census using T-748's own code.

No dependency on the replacement estimators, samplers or grades. Use the
six S04 sample sizes published here or compare with the full May replay.
"""
from contextlib import redirect_stdout
import csv
from hashlib import sha256
import io
from pathlib import Path
from runpy import run_path
import shutil
import sys
from tempfile import TemporaryDirectory
from types import FunctionType, SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inputs import CLIPS, inputs, rows


def limited_range(*args):
    """Visit only the stereo inventory in caller_audio.join_s07."""
    return CLIPS if args == (1, 1502) else range(*args)


def sampling_rows(path, subset, full):
    with path.open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=full[0].keys())
        w.writeheader()
        # Only counts are needed. T-748 skips agreements and unpaired views.
        for focal, counts in enumerate([(61, 90, 33), (121, 17, 39)]):
            for t, count in zip((3., 4., 3.2), counts, strict=True):
                for i in range(count):
                    w.writerow(dict(key=f'pad-{focal}-{t}-{i}', source='S04',
                                    focal=focal, ipi=3., table_ipi=t))
        w.writerows(r for r in full if r['key'] in subset)


def main():
    a = inputs()
    caller = SimpleNamespace(**run_path(str(a.experiments / 'caller_audio.py')))
    fn = caller.join_s07
    join = FunctionType(fn.__code__, {**fn.__globals__, 'range': limited_range},
                        fn.__name__, fn.__defaults__)
    first, counts = join(a.s07, a.original)
    assert len(first) == 189 and counts['clips'] == 219
    caller.measure_views(first)
    assert caller.join_check(first)['pass'] == 177
    picked = {v['key']: v for v in first if v['join_ok']}
    full = a.ipi.map_s07(a.s07, a.original, 'sequence')
    assert len(full) == 218 and picked.keys() <= {v['key'] for v in full}
    for v in full:
        if v['key'] in picked:
            for field in ('file', 'size', 'clicks', 'table_ipi', 'focal'):
                assert v[field] == picked[v['key']][field]
    print('T-748 join', len(picked), 'contained in', len(full))
    a.ipi.measure_all(full)
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        a.ipi.write_views(full, d)
        data = d / 'views.csv'
        sampling_rows(d / 'first.csv', picked, rows(data))
        first, census = d / 'sample', d / 'census'
        with redirect_stdout(io.StringIO()):
            a.audit.sample(d / 'first.csv', first)
            a.audit.census_sample(data, first, census)
        mapping = {int(r['case']): r['key'] for folder in (first, census)
                   for r in rows(folder / 'key.csv') if r['source'] == 'S07'}
        assert mapping.keys() == a.reads.keys() and len(set(mapping.values())) == 38
        material = ''.join(f'{k},{v}\n' for k, v in sorted(mapping.items()))
        print('SHA-256 of 38 S07 case links', sha256(material.encode()).hexdigest())
        for folder, sheet in [(first, 'sample-s07'), (census, 'census')]:
            shutil.copyfile(a.experiments / 'audio-ipi-readings' / (sheet+'.csv'),
                            folder / 'readings.csv')
        with redirect_stdout(io.StringIO()) as log:
            a.audit.census(data, first, census)
        msg = log.getvalue()
        for phrase in ['table wrong 11, audio wrong 6, both wrong 9, both right 0, ambiguous 3',
                       "'table half': 5", '99 views with both values', 'table: 22.5%', 'audio: 16.9%']:
            assert phrase in msg
        print(msg.rstrip())


if __name__ == '__main__':
    main()
