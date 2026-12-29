"""Audit recording and call reuse before passing eligible files to #3508."""
from collections import Counter, defaultdict
import csv
from datetime import datetime, timezone
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import re
import runpy
import sys

HERE = Path(__file__).resolve().parent
W = 'who-calls-next/'
P = 'distil-echoes/'
G = 'gulf-fast-start/'
DPC = 'deep-callers/'


def read(name):
    with (HERE/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


def stamp(path):
    dep, date, time = Path(path).name.split('.')[0].lower().rsplit('_', 2)
    return dep.removesuffix('_200'), '20'+date+'_'+time


def manifest(rows):
    by_key = defaultdict(set)
    for r in rows:
        path = r['file']
        if 'rockhopper/' in path or 'deep' in r:
            key = Path(path).parts[-3], Path(path).name[-21:-6]
            assert 'start' not in r or key == (r['deployment'], r['start'])
        else:
            key = stamp(path)
            assert 'deployment' not in r or key[0] == r['deployment']
        assert re.fullmatch('[0-9a-f]{64}', r['sha256']) and r['md5'] and int(r['bytes'])
        by_key[key].add((r['sha256'], r['md5'], r['bytes']))
    return by_key


def call(r):
    key = (r['deployment'], r['file']) if 'clock' in r else stamp(r['file'])
    assert key[0] == r['deployment']
    return key, D(r['start']), tuple(map(D, r['gaps'].split()))


def origin(key):
    return int(datetime.strptime(key[1], '%Y%m%d_%H%M%S').replace(tzinfo=timezone.utc).timestamp())


def audit(ocean):
    pac = ocean == 'Pacific'
    old = manifest([r for r in read(P+'recordings') if r['sea'].startswith(ocean)]
                   + ([] if pac else read(G+'recordings')))
    assert all(len(v) == 1 for v in old.values())
    original = (read(P+'pacific_calls') if pac else
                read(G+'calls') + read(G+'whole') + read(G+'practice-calls'))
    prior = {call(r) for r in original}
    assert all(k in old for k, _, _ in prior)
    days = {origin(k)//86400 for k in old}
    days.update(int(D(r['clock']) if 'clock' in r else origin(call(r)[0])+D(r['start']))//86400
                for r in original)
    starts = {(k, t) for k, t, _ in prior}
    source = read(W+('calls' if pac else 'gulf'))
    latest = read(W+'recordings') if pac else []
    deep = read(DPC+'recordings') + read(DPC+'samoa/recordings') if pac else []
    available = manifest(latest + deep)
    earlier = manifest(deep)
    aliases = defaultdict(set)
    for table in (old, available):
        for k, variants in table.items():
            for record in variants:
                for h in record[:2]:
                    aliases[h].add(k)
    groups, inventory = defaultdict(list), []
    for i, r in enumerate(source, 2):
        groups[call(r)[0]].append((i, r))

    def log(stage, records):
        inventory.append(dict(ocean=ocean, stage=stage, files=len({call(r)[0] for r in records}),
                              calls=len(records), days=len({int(D(r['clock']))//86400 for r in records})))

    log('catalogue', source)
    log('exact_old_call', [r for r in source if call(r) in prior])
    log('same_start_changed_gaps', [r for r in source if call(r) not in prior and call(r)[:2] in starts])
    log('other_start_old_file', [r for r in source if call(r)[0] in old and call(r)[:2] not in starts])
    freq = Counter(call(r)[:2] for r in source)
    log('repeated_start_members', [r for r in source if freq[call(r)[:2]] > 1])
    log('old_hash_confirmed', [r for r in source if call(r)[0] in old and
                                available.get(call(r)[0]) == old[call(r)[0]]])
    if pac:
        for action in ('in', 'out'):
            changes = [r for r in read(W+'mended-calls') if r['what'] == action]
            log('mended_'+action, changes)
            log('mended_'+action+'_old_file', [r for r in changes if call(r)[0] in old])
    excluded = defaultdict(list)
    files = {}
    for key, batch in groups.items():
        rec = [r for _, r in batch]
        dates = {origin(key)//86400, *(int(D(r['clock']))//86400 for r in rec)}
        if key in old:
            reason = 'old_key'
        elif len(available.get(key, ())) != 1:
            reason = 'no_unique_hash'
        elif any(len(aliases[h]) > 1 for h in next(iter(available[key]))[:2]):
            reason = 'hash_alias'
        elif dates & days:
            reason = 'old_date'
        elif any(abs(D(r['clock'])-origin(key)-D(r['start'])) > D('.002') for r in rec):
            reason = 'clock'
        elif any(freq[call(r)[:2]] > 1 for r in rec):
            reason = 'duplicate'
        else:
            reason = 'kept'
            files[key[0], key[0]+'_'+key[1][2:]] = [(D(r['start']), i, r['gaps']) for i, r in batch]
            if key in earlier:
                excluded['also_2994'].extend(rec)
        excluded[reason].extend(rec)
    for reason in ('old_key', 'no_unique_hash', 'hash_alias', 'old_date', 'clock',
                   'duplicate', 'kept', 'also_2994'):
        log(reason, excluded[reason])
    if pac:
        # Post-result provenance checks only. These cannot change the panel.
        kept = excluded['kept']
        practice = {call(r) for r in read(W+'practice')}
        previous = {call(r) for r in read(DPC+'whole') + read(DPC+'samoa/whole')}
        log('kept_exact_practice', [r for r in kept if call(r) in practice])
        log('kept_exact_2994', [r for r in kept if call(r) in previous])
        log('kept_other', [r for r in kept if call(r) not in practice | previous])
        edits = {(r['what'], call(r)) for r in read(P+'mended-calls')}
        log('shared_edits', [r for r in read(W+'mended-calls') if (r['what'], call(r)) in edits])
    return inventory, files


def main(helper, root):
    path = helper/'id_echotail.py'
    if sha256(path.read_bytes()).hexdigest() != 'c104fdf6ddde56fe732b1c082737545bc3416c8c647c5e87fceba3c71ff6ef5d':
        raise ValueError(path)
    if root.resolve().is_relative_to(HERE.parent):
        raise ValueError('Keep intermediate logs outside git')
    lib = runpy.run_path(str(path))
    inventory, summary, keys = [], [], []
    for ocean in ('Pacific', 'Gulf'):
        rows, files = audit(ocean)
        inventory.extend(rows)
        if files:
            pairs = list(lib['pairs'](files))
            keys.extend(dict(ocean=ocean, **r) for r in pairs)
            summary.extend(dict(ocean=ocean, **r) for r in lib['aggregate'](pairs, {k[0] for k in files}))
    lib['write'](HERE/'id-echofresh-audit.csv', inventory)
    if keys:
        lib['write'](root/'echofresh-pairs.csv', keys)
    if summary:
        lib['write'](HERE/'id-echofresh-summary.csv', summary)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))
