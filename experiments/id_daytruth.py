"""Recompute both thresholds under supplied prior labels, no new calibration."""
import csv
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import id_daygate as gate

ARMS = ('baseline', 'calibrated')


def checked(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def replay(rows, stream, audio, fit, cutoff, base, al):
    times, labels = stream['times'], stream['labels']
    queries = {q[-1]: q[:-1].reshape(2, 2).tolist() for q in stream['q']}
    band, env = al.preprocess_bandpass_env(audio)
    track, error = base.run_causal_mono_tracker(times, None, 'ICI')

    @lru_cache(None)
    def feature(i):
        return base.extract_click_mono_features(times[i], audio, band, env)

    @lru_cache(None)
    def pair(i, j):
        timing = base.compute_ici_pair_features(times[i], times[j], times, track[i], track[j], error[j])
        level, spec, _ = base.compute_non_ici_pair_features(feature(i), feature(j))
        return np.r_[timing, level, spec]

    slots, comparisons = [], []
    for n, r in enumerate(rows):
        start = int(r['start'])
        history = queries[start].copy()
        ids = [labels[h[0]] for h in history]
        assert len(set(ids)) == 2 and r['k'] == '2'
        for step, target in enumerate(map(int, r['truth'])):
            j = start + step
            if all(.05 <= times[j] - times[i] <= 2.5 for h in history for i in h):
                slots.append((n, step))
                comparisons.append([[pair(i, j) for i in h] for h in history])
            # Only subsequent comparisons can use this label.
            assert target == (ids.index(labels[j]) if labels[j] in ids else 6)
            if target != 6:
                history[target] = [j, history[target][0]]
    p = fit(dict(x=np.asarray(comparisons), k=np.full(len(slots), 2)))[:, :2]
    choices = p.argmax(axis=1)
    confidence = p.max(axis=1)
    for name, keep in zip(ARMS, (confidence >= .95, confidence > cutoff)):
        calls = np.full((len(rows), 5), 6)
        calls[tuple(zip(*slots))] = np.where(keep, choices, 6)
        for r, seq in zip(rows, calls, strict=True):
            oracle = ''.join(map(str, seq))
            first = next((i for i in range(5) if r[name][i] != r['truth'][i]), 5)
            assert oracle[:first+1] == r[name][:first+1]
            assert (r[name] == r['truth']) == (oracle == r['truth'])
            r[name+'_oracle'] = oracle


def summarize(batch, group, subset):
    def array(key):
        return np.array([list(r[key]) for r in batch])

    y = array('truth')
    for arm in ARMS:
        own = array(arm)
        oracle = array(arm+'_oracle')
        for step in range(6):
            index = slice(step-1, step) if step else slice(None)
            target, a, b = y[:, index], own[:, index], oracle[:, index]
            absent = target == '6'
            row = dict(group=group, subset=subset, arm=arm, step=step, blocks=len(batch),
                       unseeded=absent.sum(), changed=(a != b).sum())
            for key, p in (('own', a), ('oracle', b)):
                issued = p != '6'
                row[key+'_hits'] = (issued & (p == target)).sum()
                row[key+'_issues'] = issued.sum()
                row[key+'_false'] = (issued & absent).sum()
                row[key+'_exact'] = (p == target).all(axis=1).sum()
            row.update(removed=(absent & (a != '6') & (b == '6')).sum(),
                       introduced=(absent & (a == '6') & (b != '6')).sum(),
                       persistent=(absent & (a != '6') & (b != '6')).sum(),
                       gained_hits=(~absent & (a != target) & (b == target)).sum(),
                       lost_hits=(~absent & (a == target) & (b != target)).sum())
            assert row['removed'] + row['persistent'] == row['own_false']
            assert row['introduced'] + row['persistent'] == row['oracle_false']
            assert row['gained_hits'] - row['lost_hits'] == row['oracle_hits'] - row['own_hits']
            yield row


def aggregate(rows):
    for group in ('BLE', 'SAV', 'original', 'repeat'):
        batch = [r for r in rows if r['site'] == group or
                 (group == 'original' and r['site'] != 'repeat')]
        yield from summarize(batch, group, 'all')
        for d in sorted({r['date'] for r in batch}):
            if group != 'original':
                yield from summarize([r for r in batch if r['date'] == d], group, d)
            for row in summarize([r for r in batch if r['date'] != d], group, 'omit-'+d):
                if not row['step']:
                    yield row


def run(source, root):
    root = root.resolve()
    if root.is_relative_to(HERE.parent):
        raise ValueError('Keep local logs outside git')
    roll, rep, base, al = gate.load(source)
    rows = checked(root/'daygate-blocks.csv',
                   '717510bb4bc7ad4312fd48418167884f53686b08ed11ebbc7369907457b6f596')
    calibration = checked(HERE/'id-daygate-calibration.csv',
                          '5e622d5020a2f0ee01a567f1b671d16c774f468e02398529f0d6fad7a3c9ba9c')
    cuts = {r['training']: float(r['cutoff']) for r in calibration if r['held'] == 'all'}
    data = roll.many.read(root/'many')
    models = {s: roll.many.fit(list(data[s].values()), 20, 'weight') for s in cuts}
    files = defaultdict(list)
    for r in rows:
        files[r['site'], r['date'], r['filename']].append(r)
    original = al.load_sha256_map(source/'adeon-listener.sha256')
    extra = al.load_sha256_map(rep.source/'audio.sha256')
    for (site, date, name), batch in files.items():
        training = 'BLE' if site == 'SAV' else 'SAV'
        if site == 'repeat':
            path = root/'ble-rep'/(Path(name).stem+'.npz')
            raw, digest = root/'ADEON1152'/name, extra[name]
        else:
            path = root/'adeonline-data'/(date+'.npz')
            raw, digest = root/'ADEON'/name, original[name]
        audio = al.load_flac_4ch(raw, digest)[:, 0].copy()
        replay(batch, rep.read(path), audio, models[training], cuts[training], base, al)
    gate.write(root/'daytruth-blocks.csv', rows)
    gate.write(HERE/'id-daytruth-summary.csv', list(aggregate(rows)))
    print(len(rows), 'paired blocks verified through each first discrepancy')


if __name__ == '__main__':
    run(*map(Path, sys.argv[1:]))
