"""Independent offline reconstruction from original audio, sheets and digests."""
import argparse
import csv
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import soundfile
import xlrd

RATIOS = [0, 2, 3, 4, 6, 8]
GATES = [12, 16, 20, 24, 32, 48, 64, 96, 128, np.inf]


def inventory(args):
    base = Path(__file__).resolve().parent.parent
    pairs = {}
    for manifest in ('inputs', 'may-audio', 'paired-opening'):
        for entry in (base / f'{manifest}.sha256').read_text().splitlines():
            digest, relative = entry.split()
            key = Path(relative)
            if key.parent.name not in ('S04', 'Remote'):
                continue
            folder = args.may if key.parent.name == 'S04' else args.remote
            file = folder / key.name
            if hashlib.sha256(file.read_bytes()).hexdigest() != digest:
                raise ValueError(file.name)
            pairs.setdefault(file.stem, {})[file.suffix] = file
    assert len(pairs) == 60
    remote = ['037', '038', '086', '104', '116', '157', '181', '184', '239']
    return [pairs[name] for name in sorted(pairs) if name.startswith('sw')] + [
        pairs['CETI23-' + suffix] for suffix in remote]


def read(pair):
    may = '.flac' in pair
    with soundfile.SoundFile(pair['.flac' if may else '.WAV']) as track:
        hz, length = track.samplerate, len(track)
        size = hz // 50
        before, last, picks = 0., -hz, []
        # A block matrix of unrelated frames, with a single carry sample.
        for block in track.blocks(blocksize=500*size, always_2d=True):
            count = len(block) // size
            if count == 0:
                break
            y = block[:count*size, 0]
            diffs = abs(np.diff(y, prepend=before)).reshape(count, size)
            before = y[-1]
            height = diffs.max(axis=1)
            s = height / np.maximum(1e-12, np.median(diffs, axis=1)/.67448975)
            indices = diffs.argmax(axis=1) + np.arange(count)*size + track.tell()-len(block)
            for j in np.flatnonzero(s >= 12):
                pos = int(indices[j])
                if (pos-last)*100 > hz:
                    picks.append((pos, float(height[j]), float(s[j])))
                    last = pos
    sheet = xlrd.open_workbook(file_contents=pair['.xls'].read_bytes()).sheet_by_index(0)
    targets, ignored = {}, 0
    for index in range(1 if may else 0, sheet.nrows):
        ts = [x for x in sheet.row_values(index, 4 if may else 0) if type(x) is float]
        if len(ts) >= 3 and 0 <= ts[0] < ts[1] < ts[2] < length/hz:
            targets[index+1] = ts
        elif ts:
            ignored += 1
    return hz, length, targets, ignored, picks


def openings(picks, hz, factor):
    # Build predecessor pointers from available tails, without live track objects.
    tails, linked, pairs = [], set(), []
    for j, (t, v, strength) in enumerate(picks):
        tails = [i for i in tails if (t-picks[i][0])*20 <= 11*hz]
        candidates = []
        for i in reversed(tails):
            amp = picks[i][1]
            distance = v/amp if v >= amp else amp/v
            if not factor or distance <= factor:
                candidates.append((distance, -i))
        if candidates:
            i = -min(candidates)[1]
            tails.remove(i)
            linked.add(j)
            if i not in linked and (t-picks[i][0])*40 >= hz:
                pairs.append((i, j, min(picks[i][2], strength)))
        tails.append(j)
    return pairs


def evaluate(raw, pairs, gate, detail=False):
    hz, length, targets, ignored, picks = raw
    by_row, metrics = {}, Counter()
    radius = .002000000001
    for i, j, confidence in pairs:
        if confidence < gate:
            continue
        metrics['alarms'] += 1
        x, y = picks[i][0]/hz, picks[j][0]/hz
        end = (picks[j][0] // (hz//50) + 2) / 50
        eligible = {k: abs(m[0]-x)+abs(m[1]-y) for k, m in targets.items()
                    if k not in by_row and abs(m[0]-x) <= radius and abs(m[1]-y) <= radius}
        success = False
        if eligible:
            winner = min(eligible, key=eligible.get)
            success = targets[winner][2] > end
            by_row[winner] = 'hit' if success else 'late'
            metrics['hits' if success else 'late'] += 1
        else:
            metrics['false'] += 1
        if detail:
            options = []
            for k in range(j, len(picks)):
                if 20*(picks[k][0]-picks[i][0]) > 11*hz:
                    break
                a, b = sorted((picks[i][1], picks[k][1]))
                options.append((b/a, k))
            if min(options)[1] != j:
                metrics['changed'] += 1
                if success:
                    metrics['changed_hit'] += 1
    if detail:
        times = np.array([p[0]/hz for p in picks])
        for k, marks in targets.items():
            others = [z for row, series in targets.items() if row != k for z in series]
            area = 'quiet' if all(z < marks[0]-.55 or z > marks[2] for z in others) else 'dense'
            metrics[area] += 1
            if k not in by_row:
                metrics[area+'_abstain'] += 1
                left = np.flatnonzero(abs(times-marks[0]) <= radius)
                right = np.flatnonzero(abs(times-marks[1]) <= radius)
                mode = 'ungrouped' if left.size and right.size and left[0] < right[-1] else 'missing'
                metrics[mode] += 1
                by_row[k] = mode
            elif by_row[k] == 'hit':
                metrics[area+'_hit'] += 1
    return metrics, by_row


def fit(training):
    table = {(r, q): Counter() for r in RATIOS for q in GATES}
    for data in training:
        for r in RATIOS:
            pairs = openings(data[4], data[0], r)
            for q in GATES:
                table[r, q].update(evaluate(data, pairs, q)[0])
    print('ratio,threshold,hits,false,late')
    for (r, q), c in table.items():
        print(r or 'gap', q, c['hits'], c['false'], c['late'], sep=',')
    budget = table[0, 16]['false']
    order = sorted(table, key=lambda pair: (table[pair]['hits'], -table[pair]['false'],
                                            pair[1], -pair[0]), reverse=True)
    valid = [pair for pair in order if table[pair]['false'] <= budget]
    best = [next(pair for pair in valid if pair[0] == 0), next(pair for pair in valid if pair[0])]
    print('budget count', budget, 'chosen', best, file=sys.stderr)
    return best


def sensitivity(pair, raw, selected, labels):
    """Reconstruct exclusions from first-sheet times and original PCM."""
    hz, length, targets, skipped, picks = raw
    arms = list(zip(('gap', 'level'), selected))
    report = {}
    if '.WAV' in pair:
        seen = set()
        kept = {}
        for row, times in targets.items():
            if tuple(times) not in seen:
                kept[row] = times
                seen.add(tuple(times))
        report['rows'] = len(kept)
        for key, (r, q) in arms:
            counts, _ = evaluate((hz, length, kept, skipped, picks),
                                 openings(picks, hz, r), q, True)
            report[key] = {k: counts[k] for k in ('hits', 'late', 'false', 'dense', 'dense_hit')}
        return report

    wave, fs = soundfile.read(pair['.flac'])
    assert fs == hz == 60000 and wave.ndim == 1
    rails = np.abs(wave) >= .999
    report['file_flag'] = bool(np.any(np.diff(np.where(rails)[0]) <= 60))
    reject = {i for i, (pos, _, _) in enumerate(picks)
              if np.count_nonzero(rails[max(0, pos-30):pos+31]) >= 2}
    report['flagged_peaks'] = len(reject)
    retained = []
    for row, times in targets.items():
        for time in times[:2]:
            lo = max(0, int(np.ceil(time*hz - 150 - 1e-12*hz)))
            hi = int(np.floor(time*hz + 150 + 1e-12*hz))
            if rails[lo:hi+1].sum() >= 2:
                break
        else:
            retained.append(row)
    report['safe_rows'] = len(retained)
    reduced = [p for i, p in enumerate(picks) if i not in reject]
    for (key, (r, q)), outcomes in zip(arms, labels):
        report[key] = {'safe_hits': sum(outcomes[k] == 'hit' for k in retained)}
        candidates = openings(picks, hz, r)
        groups = {'flagged': [], 'veto': [], 'regroup': openings(reduced, hz, r)}
        for a, b, strength in candidates:
            group = 'flagged' if reject.intersection((a, b)) else 'veto'
            groups[group].append((a, b, strength))
        for kind, events in groups.items():
            source = (hz, length, targets, skipped, reduced) if kind == 'regroup' else raw
            metrics, _ = evaluate(source, events, q)
            report[key][kind] = {k: metrics[k] for k in ('hits', 'late', 'false')}
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('may', type=Path)
    parser.add_argument('remote', type=Path)
    parser.add_argument('--cases', type=Path)
    parser.add_argument('--faults', type=Path, help='optional post-hoc JSON report')
    args = parser.parse_args()
    faults = {}
    files = inventory(args)
    training = [read(f) for f in files if f['.xls'].name.startswith('sw140')]
    assert len(training) == 18 and len(files) == 36
    selected = fit(training)
    if args.faults and selected != [(0, 16), (4, 128)]:
        raise ValueError('unexpected calibration')
    audit = []
    for i, pair in enumerate(files):
        data = training[i] if i < 18 else read(pair)
        hz, length, targets, skipped, picks = data
        name = pair['.xls'].stem
        record = dict(samples=length, rows=len(targets), excluded=skipped, peaks=len(picks))
        labels = []
        for key, (r, q) in zip(['gap', 'level'], selected):
            stats, result = evaluate(data, openings(picks, hz, r), q, True)
            record[key] = dict(stats)
            labels.append(result)
        record['both'] = sum(labels[0][k] == labels[1][k] == 'hit' for k in targets)
        print(name, json.dumps(record, sort_keys=True))
        audit.extend((name, k, labels[0][k], labels[1][k]) for k in targets)
        if args.faults:
            faults[name] = sensitivity(pair, data, selected, labels)
    if args.faults:
        args.faults.write_text(json.dumps(faults, sort_keys=True, indent=2) + '\n')
    if args.cases:
        with args.cases.open('w') as out:
            csv.writer(out).writerows([('file', 'row', 'gap', 'level'), *audit])


if __name__ == '__main__':
    main()
