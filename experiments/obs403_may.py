"""S04 test of later-marker negatives. Data only from the pinned #296 JSONs."""
import csv
import hashlib
import json
import sys
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent
MANIFEST = 'split_manifest_sha256.json'
PRIMARY = 'seed137_per_window_disjoint_sw143a.json'
CONTROL = 'seed137_per_window_same_encounter_sw140a.json'
HASH = {
    MANIFEST: 'e981309e37d8967bee7dc61e85954660f27544be8d3031fb723a753513b784f5',
    PRIMARY: 'bb2698721e3af5fe7b25a5b64c2acdf8cb73839872645abdea2f66538970811e',
    CONTROL: '8e6d3d5301ac09539e9b72ec9e910041d939884875d90cba5a272e8073cdb3d2',
}
TOL = D('0.045')
SPAN = D('0.00030')


def checked(folder, name):
    data = (folder/name).read_bytes()
    if hashlib.sha256(data).hexdigest() != HASH[name]:
        raise ValueError('Input mismatch ' + name)
    return json.loads(data, parse_float=D)


def starts(times):
    batches = []
    for x in sorted(times):
        if not batches or x - batches[-1][0] > SPAN:
            batches.append([x])
        else:
            batches[-1].append(x)
    return [(g[0]+g[-1])/2 for g in batches]


def coverage(crops, t, h):
    # Windows [a,b). The target excludes its left edge and includes h.
    end = t
    for a, b in sorted(crops):
        if a > end:
            break
        end = max(end, b)
    return end > h


def targets(meta, wins):
    def absolute(key):
        return sorted(w['t0_s']+dt for w in wins for dt in w[key])
    reference = starts(absolute('truth_starts_s'))
    hits = absolute('pred_starts_s')  # existential test, no vote for repeats
    duration = meta['duration_s']
    if len(reference) != meta['n_codas']:
        raise ValueError('Unresolved reference count ' + meta['stem'])
    crops = [(w['t0_s'], w['t0_s']+3) for w in wins]
    for t in reference:
        a, b = t+TOL, t+3
        actual = [x for x in reference if a < x <= b]
        predicted = any(a < x <= b for x in hits)
        witness = [x for x in hits if b < x <= b+30]
        strict = [x for x in actual if a+TOL < x < b-TOL
                  and all(abs(y-x)>TOL for y in hits)]
        proxy = not predicted and bool(witness)
        yield dict(stem=meta['stem'], t=t, cue=int(any(abs(x-t)<=TOL for x in hits)),
                   reference=int(bool(actual)), predicted=int(predicted),
                   proxy=int(proxy), file_end=int(duration<=b),
                   full=int(b<duration and coverage(crops,a,b)),
                   contradicted=int(proxy and bool(actual)),
                   strict=int(proxy and bool(strict)),
                   strict_times=' '.join(map(str,strict)) if proxy else '',
                   first_later=witness[0] if witness else '')


def click_views(manifest, groups, rows):
    """Post hoc. Describe clicks only after the original start labels are scored."""
    spec = manifest['matching_spec']
    assert spec['coda_tol_ms'] == TOL * 1000 and spec['click_tol_ms'] == 15
    for row in rows:
        if not (row['cue'] and row['contradicted']):
            continue
        stem = row['stem']
        for onset in map(D, row['strict_times'].split()):
            for w in sorted(groups[stem], key=lambda v: v['win_id']):
                origin = w['t0_s']
                assert all(abs(origin + p - onset) > TOL for p in w['pred_starts_s'])
                refs = [x for x in w['truth_starts_s'] if abs(origin + x - onset) <= SPAN]
                if not refs:
                    continue
                start, = refs
                def offsets(key):
                    return sorted(1000 * (x - start) for x in w[key])
                predictions = offsets('pred_clicks_s')
                truth = offsets('truth_clicks_s')
                nearest = min(predictions, key=abs)
                yield (stem, row['t'], origin + start, w['win_id'],
                       origin + start + nearest / 1000, abs(nearest) <= spec['click_tol_ms'],
                       predictions, truth)


def summary(name, rows):
    return dict(group=name, n=len(rows),
                reference=sum(x['reference'] for x in rows),
                predicted=sum(x['predicted'] for x in rows),
                at_end=sum(x['file_end'] for x in rows),
                rejected_negative=sum(not x['predicted'] and not x['proxy'] for x in rows),
                accepted_negative=sum(x['proxy'] for x in rows),
                contradicted=sum(x['contradicted'] for x in rows),
                strict=sum(x['strict'] for x in rows),
                distinct_strict=len({(x['stem'],t) for x in rows for t in x['strict_times'].split()}))


def write(path, rows):
    with path.open('w', newline='', encoding='utf-8') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def main(folder, out):
    out.mkdir(exist_ok=True,parents=True)
    manifest = checked(folder, MANIFEST)
    assert manifest['matching_spec']['window_s'] == 3
    info = {f['stem']: f for f in manifest['s04_files']}
    inventory = {}
    for name in ['inputs.sha256','may-audio.sha256']:
        for line in (HERE/name).read_text().splitlines():
            if line.strip() and not line.startswith('#'):
                digest, path = line.split(maxsplit=1)
                inventory[Path(path).name] = digest
    all_rows, table = [], []
    for source, tag in [(PRIMARY,'sw143a'),(CONTROL,'sw140a')]:
        groups = defaultdict(list)
        for w in checked(folder, source):
            groups[w['stem']].append(w)
        assert set(groups) == {s for s in info if s.startswith(tag+'_')}
        rows = []
        for stem, wins in sorted(groups.items()):
            m = info[stem]
            assert all(w['date_utc']==m['date_utc'] for w in wins)
            for ext in ('xls','flac'):
                assert inventory[m[ext+'_filename']] == m[ext+'_sha256']
            rows.extend(targets(m,wins))
        if source == PRIMARY:
            for view in click_views(manifest, groups, rows):
                stem, anchor, start, crop, nearest, matched, predicted, truth = view
                print('click view', stem, 'anchor', anchor, 'reference', start, crop,
                      'nearest', nearest, 'matched', matched,
                      'predicted offsets ms', *predicted, 'reference offsets ms', *truth)
        all_rows.extend(rows)
        for rule, z in [('cue', [x for x in rows if x['cue']]),('all',rows)]:
            for mask, q in [('any',z),('full',[x for x in z if x['full']])]:
                label = f'{tag}_{rule}_{mask}'
                table.append(summary(label,q))
                by_file = {s:[x for x in q if x['stem']==s] for s in sorted(groups)}
                for s, r in by_file.items():
                    table.append(summary(label+'_'+s,r))
                largest = max(by_file,key=lambda s:len(by_file[s]))
                table.append(summary(label+'_omit_'+largest,[x for x in q if x['stem']!=largest]))
    write(out/'may_windows.csv',all_rows)
    write(out/'may_summary.csv',table)


if __name__=='__main__':
    if len(sys.argv)!=3 or not __debug__:
        raise SystemExit('python3 -I experiments/obs403_may.py INPUT OUTPUT')
    main(Path(sys.argv[1]),Path(sys.argv[2]))
