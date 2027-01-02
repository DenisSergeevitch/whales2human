"""Additional implementation check: reissue every linked forecast on cut audio."""
import csv
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from score import FS, digest, histories, pairs, pick


def main(data, out):
    with (out / 'decisions.csv').open() as f:
        rows = list(csv.DictReader(f))
    pins = (HERE / 'pcm.sha256').read_text().splitlines()
    tested = 0
    for day, left, right in pairs():
        daily = [r for r in rows if r['day'] == day]
        for field, name, offset in [('t384', left, 0), ('t705', right, 325*FS)]:
            p = data / (name+'.pcm')
            assert f'{digest(p.read_bytes())}  {p.name}' in pins
            x = np.memmap(p, dtype='<i4', mode='r').reshape(-1, 4)
            with (out/(name+'.csv')).open() as f:
                marks = {int(t): (float(level), tuple(map(int, d)))
                         for t, level, *d in csv.reader(f)}
            for t in sorted({int(r[field])-offset for r in daily}):
                # The longest qualifying triple spans 3.6 s. Keep an extra
                # second for the background, starting at an integer second.
                start = max(0, (t//FS-5)*FS)
                window = x[start:t+128]/2**31
                events = pick(window)
                for m in events:
                    assert (m.db, m.delays) == marks[m.t+start]
                assert any(h.anchor.t+start == t for h in histories(events))
                tested += 1
    print(len(rows), 'paired decisions,', tested, 'distinct local anchors reproduced at cutoff')


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
