"""Supply the actual six pool sizes from S04. See may-plan.md."""
from collections import Counter, defaultdict
from contextlib import redirect_stdout
import csv
import io
import random
from runpy import run_path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import soundfile as sf

from inputs import rows, verify


MANIFESTS = {
    'may-audio.sha256': '79b905ad4ea01a7eb9f2bc1d3777592b3ef12242848f2f08089458058c8f8a86',
    'sensor-shape.sha256': 'bf967176bb164c1a0a5417f8783483c2d13f7b7dca2a13dedde3c06201a6baac',
    'inputs.sha256': '8b8f1088ce7c7d3f60a476c839350a12c2680c49f4d7087fe890307aaebb742e',
}


def pools(a):
    hashes = {}
    for name in MANIFESTS:
        src = a.experiments / name
        verify(src, name, MANIFESTS)
        for line in src.read_text().splitlines():
            h, _, rel = line.partition('  ')
            base = rel.split('/')[-1]
            if base.startswith('sw14') and (rel.startswith('S04/') or '/' not in rel):
                hashes[base] = h
    sheets = {k for k in hashes if k.endswith('.xls')}
    assert len(sheets) == 30 == len(hashes) - len(sheets)
    assert {v.name for v in a.may.glob('sw14*_Coda_*.xls')} == sheets
    for name in sheets:
        verify(a.may / name, name, hashes)
    ca = SimpleNamespace(**run_path(str(a.experiments / 'caller_audio.py')))
    table = ca.read_s04(a.may)
    assert len(table) == 847
    assert Counter(v['focal'] for v in table) == {1: 329, 0: 275, None: 243}
    by_audio = defaultdict(list)
    for v in table:
        if v['focal'] is not None:
            by_audio[v['file']].append(v)
    assert len(by_audio) == 22
    records = []
    for path, batch in sorted(by_audio.items()):
        verify(path, path.name, hashes)
        x, fs = sf.read(path, always_2d=True)
        assert x.shape[1] == 1 and fs == 60000
        for v in batch:
            _, out = a.ipi.measure(x[:, 0], fs, v['clicks'], v['size'])
            records.append((v['key'], 'S04', v['focal'], out['conf'], out['ipi'], v['table_ipi']))
    gaps = [abs(x-y) for *_, x, y in records if None not in (x, y)]
    print('S04 worksheets / views / labelled files / views / paired',
          len(sheets), len(table), len(by_audio), len(records), len(gaps))
    print('Closest S04 |gap minus threshold| at .03, .10, .25 ms',
          *(f'{min(abs(d-t) for d in gaps):.8f}' for t in (.03, .1, .25)))
    return records


def sizes(records):
    counts = Counter()
    for _, _, focal, _, audio, table in records:
        if None in (audio, table):
            continue
        d = abs(audio-table)
        group = 0 if d <= .03 else 1 if d > .25 else 2 if d > .10 else 3
        counts[focal, group] += 1
    return [counts[f, g] for f in (0, 1) for g in range(3)]


def from_sizes(lengths, early, full):
    """Take simulated prefix samples with the same counts, then S07 keys."""
    rng = random.Random(20261221)
    selected = []
    for k, n in zip((2, 6, 6, 2, 6, 6), lengths, strict=True):
        selected.extend([None] * len(rng.sample(range(n), min(n, k))))
    groups = defaultdict(list)
    for v in early:
        if not v.paired:
            continue
        group = 'control' if v.discrepancy <= .03 else v.group
        if group != 'agree':
            groups[v.focal, group].append(v.key)
    for (_, g), seq in sorted(groups.items()):
        selected.extend(rng.sample(sorted(seq), min(2 if g == 'control' else 6, len(seq))))
    rng.shuffle(selected)
    key = {k: name for k, name in enumerate(selected, 1) if name}
    census = sorted(v.key for v in full if v.focal == 0 and v.group == 'large' and v.key not in selected)
    random.Random(20261222).shuffle(census)
    key.update(enumerate(census, 101))
    return key


def original_sampler(a, records, early, full):
    """Run the pinned combined T-748 sampler on temporary local view tables."""
    from pathlib import Path
    with TemporaryDirectory() as tmp:
        d = Path(tmp)
        for name, batch in (('first', early), ('full', full)):
            data = d / (name + '.csv')
            with data.open('w', newline='') as fp:
                w = csv.writer(fp)
                w.writerow(('key', 'source', 'focal', 'conf', 'ipi', 'table_ipi'))
                w.writerows(records)
                w.writerows((v.key, 'S07', v.focal, v.flag, v.audio, v.table) for v in batch)
        with redirect_stdout(io.StringIO()):
            a.audit.sample(d / 'first.csv', d / 'sample')
            a.audit.census_sample(d / 'full.csv', d / 'sample', d / 'census')
        return {int(r['case']): r['key'] for sub in ('sample', 'census')
                for r in rows(d / sub / 'key.csv') if r['source'] == 'S07'}


def identify(a, small, full, maps):
    records = pools(a)
    print('S04 Focal 0,1 pool sizes, each control / large / small', *sizes(records))
    assert min(sizes(records)) >= 2
    early = [v for v in full if v.clip in small]
    key = from_sizes(sizes(records), early, full)
    assert key == original_sampler(a, records, early, full)
    if key not in maps:
        raise ValueError('S04 does not select a compatible key')
    print('Map selected by S04', 'ABC'[maps.index(key)])
    variants = Counter()
    for name in sorted({k.split(':')[0] for k, *_ in records}):
        reduced = [r for r in records if r[0].split(':')[0] != name]
        trial = from_sizes(sizes(reduced), early, full)
        label = ('same' if key == trial else 'ABC'[maps.index(trial)] if trial in maps
                 else 'other key' if trial.keys() == key.keys() else 'positions differ')
        variants[label] += 1
        print('without', name, *sizes(reduced), label)
    print('Omissions', dict(sorted(variants.items())))
    return key
