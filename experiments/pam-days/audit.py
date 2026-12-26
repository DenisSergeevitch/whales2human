"""Audit the released WeakDetector split recipe without loading code, tensors or models."""
from collections import Counter, defaultdict
import csv
from datetime import date, datetime, timedelta
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import permutations, product
from math import fsum, prod
from pathlib import Path
import sys

import torch
from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
FOLDS = ('train', 'val', 'test')
SOURCES = ['AS', 'BAL_1', 'BAL_2', 'BAL_3', 'CAL', 'CS', 'ICE', 'MED']


def require(ok, message):
    if not ok:
        raise ValueError(message)


def verify(pam, runs, book):
    roots = {'pam': pam, 'runs': runs, 'experiments': HERE.parent}
    for line in (HERE / 'inputs.sha256').read_text().splitlines():
        digest, key = line.split()
        group, name = key.split('/')
        data = (book if group == 's28v' else roots[group] / name).read_bytes()
        if group == 'experiments':
            data = data.replace(b'\r\n', b'\n')
            if name.endswith('.tsv'):
                data = data.replace(b'\n', b'\r\n')
        require(sha256(data).hexdigest() == digest, f'Digest mismatch for {key}')


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f, delimiter='\t' if path.suffix == '.tsv' else ',')


def save(path, fields, records):
    with path.open('w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(fields.split())
        writer.writerows(records)


def key(name):
    source, stamp, suffix = name.rsplit('_', 2)
    require(len(stamp) == 8 and stamp.isdigit() and suffix.endswith('.wav'), 'Bad file key')
    return source, date.fromisoformat(stamp)


def labels(path):
    table = {}
    for r in rows(path):
        name = r['FileName']
        require(name not in table and key(name)[0] == r['Dataset'], 'Duplicate or source mismatch')
        require(r['Label'] in {'0', '1'}, 'Invalid label')
        table[name] = int(r['Label'])
    return table


def partition(n, seed):
    # Rebuild the documented CPU assignment, never importing the external project.
    a, b = int(n * .70), int(n * .15)
    pieces = torch.utils.data.random_split(
        range(n), [a, b, n - a - b], generator=torch.Generator().manual_seed(seed))
    order = [i for chunk in pieces for i in chunk.indices]
    fold = [''] * n
    for part, chunk in zip(FOLDS, pieces):
        for i in chunk.indices:
            fold[i] = part
    return fold, set(order[:int(.85 * n)])


def classifiers(runs, parents):
    split = {}
    for seed, tag in enumerate(('hc', 'vae')):
        path = runs / (tag + '-dataset.csv')
        require(labels(path) == parents, f'{tag} parent label mismatch')
        found = {r['FileName']: r['split'] for r in rows(path)}
        expected, _ = partition(len(parents), seed)
        hits = sum(found[f] == e for f, e in zip(parents, expected))
        print(tag, 'calibration', hits, '/', len(parents), dict(Counter(found.values())))
        require(hits == len(parents), 'Split calibration failed. Stop before projection.')
        split[tag] = found
    matrix = Counter((split['hc'][f], split['vae'][f]) for f in parents)
    print('RMS x VAE (train val test)', [[matrix[i, j] for j in FOLDS] for i in FOLDS])
    return split


def provenance(pam, runs, parents, clips):
    current = {r['FileName']: Decimal(r['PMR']) for r in rows(pam / '4minDataset.csv')}
    for revision in ('391c6061', 'ce4b74d3', '6f3a1e2f', '8ef6e919'):
        path = runs / ('4min-' + revision + '.csv')
        then = labels(path)
        stats = {r['FileName']: Decimal(r['SNR_999']) for r in rows(path)}
        common = parents.keys() & then.keys()
        print(revision, 'files', len(then), 'extra by source',
              dict(Counter(key(f)[0] for f in then if f not in parents)),
              'missing', len(parents) - len(common),
              'label changes', sum(parents[f] != then[f] for f in common),
              'numeric changes', sum(current[f] != stats[f] for f in common),
              'unlinked children', sum(f not in then for f in clips))
        if revision == '391c6061':
            before = then
        elif revision == 'ce4b74d3':
            removed = before.keys() - then.keys()
            print('June removal', [key(f)[0] for f in sorted(removed)],
                  'children', sum(f in removed for f in clips))


def exposures(runs, parents, fold, pam):
    raw = list(rows(runs / 'short_clips.csv'))
    clips = [r['ParentFile'] for r in raw]
    n = len(raw)
    require(len({r['Tensor_name'] for r in raw}) == n, 'Repeated tensor')
    for r, f in zip(raw, clips):
        require(r['Dataset'] == key(f)[0] and r['Tensor_name'].startswith(f[:-4] + '_'),
                'Inconsistent clip identity')
    provenance(pam, runs, parents, clips)
    print('children', n, 'unique parents', len(set(clips)), 'parents without links',
          len(parents.keys() - set(clips)), 'unlinked children', sum(f not in parents for f in clips))

    assign, scaler = partition(n, 1)
    scale = [i in scaler and r['Dataset'] in SOURCES for i, r in enumerate(raw)]
    m = assign.count('train')
    print('encoder train', m, 'scaling prefix', len(scaler), 'after source filter', sum(scale))
    counts = Counter(clips)
    print('parent groups >15 children', sum(c > 15 for c in counts.values()),
          'largest', max(counts.values()))
    train = Counter(f for f, a in zip(clips, assign) if a == 'train')
    scaled = Counter(f for f, s in zip(clips, scale) if s)
    reverse = Counter(f for f, a in zip(reversed(clips), assign) if a == 'train')
    linked = [f for f in clips if f in parents]
    clean = Counter(f for f, a in zip(linked, partition(len(linked), 1)[0]) if a == 'train')
    tests = [f for f in parents if fold[f] == 'test']
    for part in FOLDS:
        cohort = [f for f in parents if fold[f] == part]
        print(part, 'parents', len(cohort), 'with children/train/scaling',
              *(sum(c[f] > 0 for f in cohort) for c in (counts, train, scaled)),
              'child rows', *(sum(c[f] for f in cohort) for c in (counts, train, scaled)))
    # Number of families needed if training can take all non-test children first.
    needed = max(0, m - (n - sum(counts[f] for f in tests)))
    minimum = 0
    for f in sorted(tests, key=lambda f: counts[f], reverse=True):
        if needed <= 0:
            break
        minimum += 1
        needed -= counts[f]
    expected = sum(1 - prod((n - m - i) / (n - i) for i in range(counts[f])) for f in tests)
    print('test exposures minimum', minimum, 'uniform mean', f'{expected:.6f}',
          'reverse', sum(reverse[f] > 0 for f in tests),
          'drop unlinked', sum(clean[f] > 0 for f in tests))
    for y in [0, 1]:
        part = [f for f in tests if parents[f] == y]
        print('test label', y, sum(train[f] > 0 for f in part), '/', len(part))
    for source in SOURCES:
        part = [f for f in tests if key(f)[0] != source]
        print('without', source, sum(train[f] > 0 for f in part), '/', len(part))
    busy = busiest(tests)
    rest = [f for f in tests if key(f)[1] != busy]
    print('without date', busy, sum(train[f] > 0 for f in rest), '/', len(rest))
    return clips, assign, scale, counts, train, scaled, reverse, clean


def busiest(files):
    n = Counter(key(f)[1] for f in files)
    return min(n, key=lambda d: (-n[d], d))


def day_scores(out, parents, split):
    """Only train donors. Conditional expected loss of a same-size random draw."""
    scores = []
    for tag, group in split.items():
        train, by_day = defaultdict(list), defaultdict(list)
        tests = [f for f in parents if group[f] == 'test']
        busy = busiest(tests)
        for f, y in parents.items():
            if group[f] == 'train':
                train[key(f)[0]].append(y)
                by_day[key(f)].append(y)
        metrics = {}
        for f in tests:
            s, d = key(f)
            y = parents[f]
            same, all_rows = by_day.get((s, d), []), train[s]
            k, n = len(same), len(all_rows)
            others = [(abs(day - d), values) for (src, day), values in by_day.items()
                      if src == s and day != d]
            gap = min((v for v, _ in others), default=None)
            nearby = [label for v, cells in others if v == gap for label in cells]

            def loss(donors):
                return ((sum(donors) + 1) / (len(donors) + 2) - y) ** 2

            mu = sum(all_rows) / n if n else 0
            var = k * mu * (1 - mu) * (n - k) / (n - 1) if n > 1 else 0
            shuffled = ((k * mu + 1 - y * (k + 2)) ** 2 + var) / (k + 2) ** 2
            metrics[f] = (int(k > 0), int(not nearby), loss(same), loss(all_rows),
                          loss(nearby), shuffled, .25)
        for group_name in ['all', 'omit-' + str(busy)] + SOURCES:
            chosen = [v for f, v in metrics.items() if group_name in ('all', key(f)[0])
                      or (group_name.startswith('omit-') and key(f)[1] != busy)]
            totals = list(map(fsum, zip(*chosen)))
            record = [tag, group_name, len(chosen), *map(int, totals[:2]),
                      *(f'{x / len(chosen):.8f}' for x in totals[2:])]
            scores.append(record)
            if group_name not in SOURCES:
                print('day score', *record)
    save(out / 'scores.csv', 'run sample test same_day no_neighbor day source nearest shuffled blind',
         scores)


def group_days(files):
    # Use the same key on a calendar day. A study spanning midnight joins both days.
    studies = defaultdict(set)
    for f in files:
        s, d = key(f)
        studies[d].add(s.split('_')[0])
    blocks = {}
    for d in sorted(studies):
        earlier = d - timedelta(days=1)
        blocks[d] = blocks[earlier] if studies[d] & studies.get(earlier, set()) else d
    return blocks


def assign_blocks(wide_names, short_names, blocks):
    """Only names enter this assignment. Applying all seven folds requires a refit."""
    size = Counter()
    groups = defaultdict(Counter)
    for seconds, files in [(240, wide_names), (30, short_names)]:
        for name in files:
            s, d = key(name)
            size[seconds, s] += 1
            groups[blocks[d]][seconds, s] += 1
    totals = [Counter() for _ in range(7)]
    result = {}
    for b in sorted(groups, key=lambda b: (-sum(Fraction(v, size[k]) ** 2
                                               for k, v in groups[b].items()), b)):
        def increase(fold):
            return sum(Fraction(v * totals[fold][k], size[k] ** 2) for k, v in groups[b].items())

        number = min(range(7), key=increase)
        totals[number].update(groups[b])
        result[b] = number
    return result, relabel(result, groups)


def relabel(primary, groups):
    """Post hoc. Renumber sets together wherever a cell links them, changing no set."""
    families = []
    for b in sorted(groups):
        family, cells = {b}, set(groups[b])
        for members, seen in families.copy():
            if cells & seen:
                families.remove((members, seen))
                family.update(members)
                cells.update(seen)
        families.append((family, cells))

    def by_size(pair):
        family, _ = pair
        return (-sum(n for b in family for (s, _), n in groups[b].items() if s == 240),
                min(family))

    total = Counter()
    for g in groups.values():
        for (s, _), v in g.items():
            total[s] += v
    assigned, result = Counter(), {}
    for family, cells in sorted(families, key=by_size):
        distribution = {c: set() for c in cells}
        load = Counter()
        for b in family:
            for c, v in groups[b].items():
                distribution[c].add(primary[b])
                load[c[0], primary[b]] += v

        def objective(mapping):
            missing = 0
            for present in distribution.values():
                ids = {mapping[i] for i in present}
                missing += sum(ids <= {j, (j+1) % 7} for j in ids)
            # Common denominator for the two length-normalized squared loads.
            cost = sum((assigned[s, new] + load[s, old])**2 * total[other]**2
                       for s, other in [(240, 30), (30, 240)] for old, new in enumerate(mapping))
            return missing, cost

        number = min(permutations(range(7)), key=objective)
        for b in family:
            new = result[b] = number[primary[b]]
            for (s, _), v in groups[b].items():
                assigned[s, new] += v
    print('renumbered families', len(families), 'four-minute files per fold',
          [assigned[240, i] for i in range(7)])
    return result


def support(out, table, name, column):
    counts = Counter()
    cells = sorted({tuple(r[:2]) for r in table})
    for r in table:
        for y in (0, 1):
            counts[r[column], tuple(r[:2]), y] += r[4 + y]
    outputs = []
    for i in range(7):
        active = {'train': [n for n in range(7) if n not in {i, (i+1) % 7}],
                  'val': [(i+1) % 7], 'test': [i]}
        all_roles = []
        for role, parts in active.items():
            covered = total = 0
            for cell in cells:
                pair = [sum(counts[n, cell, y] for n in parts) for y in (0, 1)]
                outputs.append([i, role, *cell, *pair])
                total += sum(pair)
                covered += min(pair) > 0
            all_roles.append((total, covered))
        print(name, 'test fold', i, 'files/both classes by train-val-test', all_roles)
    save(out / (name + '.csv'), 'test_fold role seconds source neg pos', outputs)


def partitions(out, parents, thirty, split, evidence):
    clips, assign, scale, counts, train, scaled, reverse, clean = evidence
    vae = split['vae']
    blocks = group_days(set(clips) | thirty.keys() | parents.keys())
    folds, alt = assign_blocks(parents.keys(), thirty.keys(), blocks)
    file_fold = {f: folds[blocks[key(f)[1]]] for f in parents.keys() | thirty.keys()}
    print('blocks in new folds', len(folds), 'four-minute files per fold',
          [sum(file_fold[f] == i for f in parents) for i in range(7)])
    test_days = {key(f)[1] for f in parents if vae[f] == 'test'}
    val_days = {key(f)[1] for f in parents if vae[f] == 'val'} - test_days
    blocked = {}
    for f, original in vae.items():
        day = key(f)[1]
        allowed = 'test' if day in test_days else 'val' if day in val_days else 'train'
        blocked[f] = original if original == allowed else 'exclude'
    print('date groups', len(blocks), 'adjacent blocks', len(set(blocks.values())))
    print('unlinked short rows by split', dict(Counter(a for f, a in zip(clips, assign)
                                                     if f not in parents)))
    for scheme, mapping in [('parent', vae), ('day', blocked)]:
        test = [f for f in parents if mapping[f] == 'test']
        donors = [f for f in parents if mapping[f] == 'train']
        cells = {key(f) for f in donors}
        linked = {key(f) for f in donors if counts[f]}
        require(not (set(test) & set(donors)), 'Parent collision')
        if scheme == 'day':
            require(not ({key(f)[1] for f in donors} & (test_days | val_days)), 'Training date leak')
        print(scheme, 'parent counts', dict(Counter(mapping.values())),
              'children', dict(Counter(mapping.get(f, 'exclude') for f in clips)),
              'test with train day and source', sum(key(f) in cells for f in test),
              'with linked donor', sum(key(f) in linked for f in test))

    # Row numbers include header line 1. Only local joins require row locators.
    index = {f: i for i, f in enumerate(parents, 2)}
    save(out / 'parents.csv',
         'row source day block label rms vae children in_train in_scale reverse reduced day_split fold alt',
         ((i, *key(f), blocks[key(f)[1]], parents[f], split['hc'][f], vae[f],
           counts[f], train[f], scaled[f], reverse[f], clean[f], blocked[f], file_fold[f],
           alt[blocks[key(f)[1]]])
          for f, i in index.items()))
    save(out / 'children.csv', 'row parent_row block encoder scaling parent_split day_split fold alt',
         ((i, index.get(f, ''), blocks[key(f)[1]], a, int(z), vae.get(f, 'exclude'),
           blocked.get(f, 'exclude'), file_fold[f] if f in parents else 'exclude',
           alt[blocks[key(f)[1]]] if f in parents else 'exclude')
          for i, (f, a, z) in enumerate(zip(clips, assign, scale), 2)))
    save(out / 'thirty.csv', 'row source day block fold alt',
         ((i, *key(f), blocks[key(f)[1]], file_fold[f], alt[blocks[key(f)[1]]])
          for i, f in enumerate(thirty, 2)))

    table = []
    for seconds, cohort in [(240, parents), (30, thirty)]:
        groups = defaultdict(list)
        for f in cohort:
            groups[key(f)].append(f)
        for (src, d), files in sorted(groups.items()):
            positives = sum(cohort[f] for f in files)
            info = [seconds, src, d, blocks[d], len(files) - positives, positives]
            extra = [''] * 12
            if seconds == 240:
                test = [f for f in files if vae[f] == 'test']
                extra = ([sum(mapping[f] == g for f in files) for mapping in
                          (split['hc'], vae, blocked) for g in FOLDS]
                         + [sum(train[f] > 0 for f in test), sum(train[f] for f in test),
                            sum(scaled[f] > 0 for f in test)])
            table.append(info + extra + [folds[blocks[d]], alt[blocks[d]]])
        for src in sorted({s for s, d in groups}):
            cells = [r for r in table if r[:2] == [seconds, src]]
            print(seconds, src, 'dates/negative/positive/mixed', len(cells),
                  sum(r[4] for r in cells), sum(r[5] for r in cells),
                  sum(min(r[4:6]) > 0 for r in cells))
    save(out / 'days.csv',
         'seconds source day block neg pos rms_train rms_val rms_test vae_train vae_val vae_test '
         'kept_train kept_val kept_test exposed train_children_from_test used_in_scaling fold alt', table)
    support(out, table, 'support', -2)
    support(out, table, 'renumbered', -1)
    for s in ['AS', 'MED']:
        wide, short = (Counter(key(f)[1] for f in cohort if key(f)[0] == s)
                       for cohort in (parents, thirty))
        shared = wide.keys() & short.keys()
        print(s, 'shared dates/4m/30s', len(shared), sum(wide[d] for d in shared),
              sum(short[d] for d in shared), '2007 rows', sum(wide[d] for d in wide if d.year == 2007),
              sum(short[d] for d in short if d.year == 2007))


def calendar(out, parents, book):
    codes = Counter((key(f)[0], key(f)[1], y) for f, y in parents.items())
    files = defaultdict(set)
    for f in parents:
        files[key(f)[0]].add(f[:-4].lower())
    names, rows_by_day = defaultdict(set), Counter()
    wb = load_workbook(book, read_only=True, data_only=True)
    data = wb['FULL'].iter_rows(max_col=9, values_only=True)
    header = list(next(data))
    cols = [header.index(col) for col in ('Year', 'Month', 'Day', 'REC')]
    for row in data:
        year, month, day, rec = (row[i] for i in cols)
        if int(year) in (2019, 2020):
            d = date(int(year), int(month), int(day))
            rows_by_day[d] += 1
            if rec is not None:
                names[d].add(str(rec))
    wb.close()
    cases = defaultdict(list)
    for r in rows(HERE.parent / 'w04-transfer-cases.csv'):
        cases[date.fromisoformat(r['date'])].append(r)
    files_1425 = list(rows(HERE.parent / 'dclde15-pace-coupling-files.tsv'))
    cal = {date.fromisoformat(r['date_utc']): r for r in files_1425}
    require(len(cal) == len(files_1425), 'Multiple T-1425 rows on a date')
    recs = set().union(*names.values(), {r['rec'] for calls in cases.values() for r in calls})
    for src, records in [('CS', recs), ('CAL', [r['file'] for r in files_1425])]:
        stems = {s.lower().removesuffix('.wav').removesuffix('.x.flac') for s in records}
        print(src, 'reference file stems', len(stems), 'equal', len(stems & files[src]))

    table = []
    for src, refs in [('CS', set(rows_by_day) | set(cases)), ('CAL', set(cal))]:
        for d in sorted(refs | {d for s, d, y in codes if s == src}):
            calls = cases[d] if src == 'CS' else []
            table.append([src, d, codes[src, d, 0], codes[src, d, 1],
                          rows_by_day[d] if src == 'CS' else 0, len(names[d]),
                          sum(s.startswith(d.strftime('%Y%m%d')) for s in names[d]),
                          len(calls), sum(bool(r['peer_codas']) for r in calls),
                          sum(int(r['seven']) for r in calls), cal.get(d, {}).get('split', ''),
                          cal.get(d, {}).get('n_rows_ab', ''), cal.get(d, {}).get('status', '')])
    save(out / 'references.csv', 'source day neg pos s28v_rows rec rec_date_prefix sharp matched '
         'seven t1425_split t1425_rows t1425_status', table)

    sets = [('CS', 'FULL', set(rows_by_day)), ('CS', 'T28', {d for d in cases if cases[d]}),
            ('CS', 'matched', {d for d, calls in cases.items() if any(r['peer_codas'] for r in calls)}),
            ('CAL', 'T1425', set(cal)),
            ('CAL', 'at_least_ten', {d for d, r in cal.items() if int(r['n_rows_ab']) >= 10}),
            ('CAL', 'scored', {d for d, r in cal.items()
                               if int(r['n_rows_ab']) >= 10 and r['status'].startswith('ok')})]
    shifts = []
    for src, sample, days in sets:
        for offset in (0, -7, -1, 1, 7):
            shifted = {d + timedelta(days=offset) for d in days}
            covered = {d for d in shifted if codes[src, d, 0] + codes[src, d, 1]}
            shifts.append((src, sample, offset, len(days), len(covered),
                           *(sum(codes[src, d, y] for d in covered) for y in (0, 1))))
            if not offset:
                print('calendar', *shifts[-1])
    save(out / 'shifts.csv', 'source reference offset_days ref_days covered neg pos', shifts)
    print('S28V rows and exact-date candidates', sum(rows_by_day.values()),
          sum(r[4] for r in table if r[2] + r[3]))


def cal_limits(out, runs, parents):
    """Earlier starts leave the most room for later ones. Touches count."""
    days = {key(f)[1] for f in parents if key(f)[0] == 'CAL'}
    require(len(days) == 1, 'Expected one CAL date stamp')
    midnight = datetime.combine(days.pop(), datetime.min.time())
    width = timedelta(seconds=240)
    ranges = []
    for line in (HERE / 'inputs.sha256').read_text().splitlines():
        filename = Path(line.split()[1]).name
        if not filename.startswith(('dev-', 'eval-')):
            continue
        with (runs / filename).open(encoding='utf-8-sig') as f:
            for row in csv.reader(f):
                if row and row[2].strip() == 'Pm':
                    a, b = map(datetime.fromisoformat, row[3:5])
                    ranges.append(('-'.join(row[:2]), a, b, row[2]))
    table = []
    for trim, screen in product((False, True), repeat=2):
        used = [(s, a, b) for s, a, b, species in ranges if trim or species == 'Pm'
                if not screen or a <= b <= a + timedelta(days=1)]
        for pad, step in ((0, 240), (1, 240), (0, 120), (0, 60)):
            bounds = defaultdict(list)
            for site, a, b in used:
                start = max(midnight - timedelta(days=pad), min(a, b) - width)
                stop = min(midnight + timedelta(days=pad + 1), max(a, b))
                if start <= stop:
                    bounds[site].append((start, stop))
            count = 0
            for spans in bounds.values():
                available = datetime.min
                for start, stop in sorted(spans):
                    available = max(available, start)
                    while available <= stop:
                        count += 1
                        available += timedelta(seconds=step)
            table.append([int(trim), int(screen), pad, step, len(used), sum(map(len, bounds.values())),
                          len(bounds), count])
            print('CAL bounds', *table[-1])
    save(out / 'california.csv', 'trim screen pad_days min_step_s pm_rows touching sites ceiling', table)


def audit(pam, runs, book, out):
    verify(pam, runs, book)
    require(not out.resolve().is_relative_to(HERE.parents[1]), 'Write outside the checkout')
    out.mkdir(exist_ok=True, parents=True)
    parents = labels(pam / '4minDataset.csv')
    thirty = labels(pam / '30secDataset.csv')
    print('4m / 30s', len(parents), len(thirty), 'common names', len(parents.keys() & thirty.keys()))
    split = classifiers(runs, parents)
    fold = split['vae']
    evidence = exposures(runs, parents, fold, pam)
    partitions(out, parents, thirty, split, evidence)
    day_scores(out, parents, split)
    calendar(out, parents, book)
    cal_limits(out, runs, parents)


if __name__ == '__main__':
    audit(*map(Path, sys.argv[1:]))
