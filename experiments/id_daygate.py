"""Cross-fit an absence cutoff at the training site. Export only summaries."""
import csv
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent


def load(source):
    for name, digest in {
        'id_many.py': '6ecd4cde6a62b619a800c081c4bb78571a2b5804fdfcd0bb48936020ada9d018',
        'id_many_roll.py': '5e59fb0fcf1bb2b524c544c750fb83e5c506fee39fae39182e36d1a569a0aef2'
    }.items():
        if sha256((source/name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    sys.path.insert(0, str(source.resolve()))
    import id_many_roll as roll
    import id_adeonline_repeat as rep
    from id_adeonline_extract import base, al
    return roll, rep, base, al


def write(path, rows):
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def calibrate(many, train, site):
    scores, counts = {}, {}
    for day, test in train.items():
        fit = many.fit([v for d, v in train.items() if d != day], 20, 'weight')
        two = test['k'] == 2
        counts[day] = int(two.sum())
        if counts[day]:
            p = fit(dict(x=test['x'][two], k=test['k'][two]))[:, :2].max(axis=1)
            scores[day] = p[test['y'][two] == many.OUT].tolist()
        else:
            scores[day] = []
    log = [dict(training=site, held=d, score=p) for d in scores for p in scores[d]]
    pooled = sorted((r['score'] for r in log), reverse=True)
    cutoff = pooled[len(pooled)//50] if pooled else 1.
    assert sum(p > cutoff for p in pooled) <= len(pooled)//50
    counts['all'] = sum(counts.values())
    summary = [dict(training=site, held=d, queries=counts[d], absent=len(seq),
                    cutoff=cutoff, above=sum(p > cutoff for p in seq),
                    equal=sum(p == cutoff for p in seq))
               for d, seq in [*scores.items(), ('all', pooled)]]
    return cutoff, log, summary


def feedback(root, source, data, models, cuts, roll, rep, base, al):
    for site in ('BLE', 'SAV', 'repeat'):
        training = 'BLE' if site == 'SAV' else 'SAV'
        model = models[training]

        # #1584's two-history callback is followed by a fixed .95 gate.
        # Return the strict decision as an indicator so that this last
        # operation passes precisely the desired choice or abstention.
        def calibrated(x):
            p = model(dict(x=x, k=np.full(len(x), 2)))[:, :2]
            passed = p.max(axis=1) > cuts[training]
            return np.eye(2)[p.argmax(axis=1)] * passed[:, None]

        if site == 'repeat':
            raw, cache = root/'ADEON1152', root/'ble-rep'
            hashes = al.load_sha256_map(rep.source/'audio.sha256')
            specs = rep.manifest()
        else:
            raw, cache = root/'ADEON', root/'adeonline-data'
            hashes = al.load_sha256_map(source/'adeon-listener.sha256')
            specs = [s for s in al.HOLDOUT_MANIFEST if s.site == site]
        for date in data[site]:
            for s in specs:
                if s.date_utc != date:
                    continue
                key = Path(s.filename).stem if site == 'repeat' else date
                r = rep.read(cache/(key+'.npz'))
                audio = al.load_flac_4ch(raw/s.filename, hashes[s.filename])[:, 0].copy()
                out = roll.replay(r, audio, calibrated, model, base, al)
                for (j, seed, labels), (truth, gate, baseline, _) in zip(roll.blocks(r), out, strict=True):
                    if len(seed) != 2:
                        continue
                    assert list(truth) == labels
                    row = dict(site=site, date=date, filename=s.filename, start=j, k=2)
                    for name, calls in zip(('truth', 'baseline', 'calibrated'), (truth, baseline, gate)):
                        assert set(calls) <= {0, 1, 6}
                        row[name] = ''.join(map(str, calls))
                    yield row


def summarize(rows, group, subset):
    truth, baseline, calibrated = (np.array([list(r[name]) for r in rows]).reshape(-1, 5)
                                   for name in ('truth', 'baseline', 'calibrated'))
    unseeded = truth == '6'
    out = dict(group=group, subset=subset, blocks=len(rows), unseeded=unseeded.sum())
    for name, calls in (('baseline', baseline), ('calibrated', calibrated)):
        issued = calls != '6'
        out[name+'_hits'] = (issued & (calls == truth)).sum()
        out[name+'_issues'] = issued.sum()
        out[name+'_false'] = (issued & unseeded).sum()
        out[name+'_exact'] = (calls == truth).all(axis=1).sum()
    old = (baseline == truth).all(axis=1)
    new = (calibrated == truth).all(axis=1)
    out.update(both=(old & new).sum(), gained=(new & ~old).sum(),
               lost=(old & ~new).sum(), neither=(~old & ~new).sum())
    return out


def aggregate(rows):
    expected = {'BLE': (501, 129, 1257, 1260, 1, 77),
                'SAV': (339, 78, 338, 338, 0, 6),
                'original': (840, 207, 1595, 1598, 1, 83),
                'repeat': (1452, 137, 2312, 2338, 7, 43)}
    for group in expected:
        batch = [r for r in rows if r['site'] == group or
                 (group == 'original' and r['site'] != 'repeat')]
        total = summarize(batch, group, 'all')
        assert tuple(total[k] for k in ('blocks', 'unseeded', 'baseline_hits',
                     'baseline_issues', 'baseline_false', 'baseline_exact')) == expected[group]
        yield total
        for d in sorted({r['date'] for r in batch}):
            if group != 'original':
                yield summarize([r for r in batch if r['date'] == d], group, d)
            yield summarize([r for r in batch if r['date'] != d], group, 'omit-'+d)


def run(source, root):
    root = root.resolve()
    if root.is_relative_to(HERE.parent):
        raise ValueError('Keep intermediate logs outside the repository')
    roll, rep, base, al = load(source)
    many = roll.many
    data = many.read(root/'many')
    cuts, logs, folds = {}, [], []
    for site in ('BLE', 'SAV'):
        cuts[site], entries, summary = calibrate(many, data[site], site)
        logs.extend(entries)
        folds.extend(summary)
        print(summary[-1], flush=True)
    write(root/'daygate-absent.csv', logs)
    write(HERE/'id-daygate-calibration.csv', folds)
    models = {s: many.fit(list(data[s].values()), 20, 'weight') for s in cuts}
    rows = list(feedback(root, source, data, models, cuts, roll, rep, base, al))
    assert len({(r['filename'], r['start']) for r in rows}) == len(rows) == 2292
    summaries = list(aggregate(rows))
    write(root/'daygate-blocks.csv', rows)
    write(HERE/'id-daygate-summary.csv', summaries)
    print(len(rows), 'blocks')


if __name__ == '__main__':
    run(*map(Path, sys.argv[1:]))
