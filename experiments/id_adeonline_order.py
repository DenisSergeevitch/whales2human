"""Reproduce the fixed-order feedback policy against recency sorting."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from id_adeonline_repeat import read, manifest, source, al, direct, roll


def report(day, a):
    y = a[:, 0]
    row = [day, len(a), (y == 2).sum()]
    for p in (a[:, 1], a[:, 2]):
        ok = p == y
        issued = p < 2
        row.extend([(ok & issued).sum(), issued.sum(),
                    ((y == 2) & issued).sum(), ok.all(axis=1).sum()])
    print(*row)


def main(root):
    original = {}
    for sp in al.HOLDOUT_MANIFEST:
        r = read(root/'adeonline-data'/(sp.date_utc+'.npz'))
        if np.bincount(r['y'], minlength=3)[:2].min() >= 20:
            original[sp] = r
    print('subset blocks outside fixed_hits issued false_out exact sorted_hits issued false_out exact')
    all_rows = []
    for group in ('BLE', 'SAV', 'repeat'):
        site = 'BLE' if group == 'repeat' else group
        model = direct.fit([r for s, r in original.items() if s.site != site])
        if group == 'repeat':
            raw = root/'ADEON1152'
            hashes = al.load_sha256_map(source/'audio.sha256')
            files = {s: read(root/'ble-rep'/(Path(s.filename).stem+'.npz')) for s in manifest()}
        else:
            raw = root/'ADEON'
            hashes = al.load_sha256_map(Path(__file__).with_name('adeon-listener.sha256'))
            files = {s: r for s, r in original.items() if s.site == site}
        subset = []
        for day in sorted({s.date_utc for s in files}):
            batch = [(s, r) for s, r in files.items() if s.date_utc == day]
            if min(sum(np.bincount(r['y'], minlength=3) for _, r in batch)[:2]) < 20:
                continue
            rows = []
            for s, r in batch:
                audio = al.load_flac_4ch(raw/s.filename, hashes[s.filename])[:, 0].copy()
                rows.append(roll.run(r, audio, {'direct': model}, ['direct', 'ordered']))
            subset.extend(rows)
            report(day, np.concatenate(rows))
        report(group, np.concatenate(subset))
        if group != 'repeat':
            all_rows.extend(subset)
    report('original', np.concatenate(all_rows))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
