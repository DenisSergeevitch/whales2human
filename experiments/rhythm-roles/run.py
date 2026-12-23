"""Test within-coda evidence first, then two possible exchange roles."""
import argparse
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from itertools import pairwise
from math import dist, log
from pathlib import Path
from statistics import fmean

import numpy as np
import xlrd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/'onset-order')]
from length import history, length, mean, show
from score import DEV, MS, read

SEC = 1000 * MS
G, TREE = 'guy_coda_type', 'decision_tree_coda_type'


def may(root):
    data = {}
    manifest = Path(__file__).parents[1] / 'inputs.sha256'
    for line in manifest.read_text().splitlines():
        digest, name = line.split()
        if not name.startswith('S04/'):
            continue
        path = root / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        if (not set(sheet.col_values(1)[1:]) <= {0, 1}
                or path.stem in {'sw140b_Coda_27', 'sw143a_Coda_8'}):
            print('omit', path.stem, sheet.nrows-1)
            continue
        data[path.stem] = {}
        for k in range(1, sheet.nrows):
            row = sheet.row_values(k)
            t = tuple(round(x*SEC) for x in row[4:] if x != '')
            assert len(t) == row[0] and list(t) == sorted(set(t))
            data[path.stem][k+1] = int(row[1]), t
    return data


def before(rows, i, t):
    a, marks = rows[i]
    s = marks[0]
    if sum(v <= t for v in marks) != 5 or marks[4] >= t:
        return 'opening'
    recent = sorted((x[0], k, role) for k, (role, x) in rows.items()
                    if t-16*SEC <= x[0] <= t)
    own = [r for r in recent if r[2] == a]
    others = [r for r in recent if r[2] != a and r[0] >= t-8*SEC]
    if len(own) < 2 or own[-1][1] != i or not others:
        return 'A or B missing'
    u, j, b = others[-1]
    past = [r for r in recent if r[2] == b]
    if len(past) < 2:
        return 'B history'
    p, h, _ = own[-2]
    q, k, _ = past[-2]
    freq = Counter(r[0] for r in recent)
    if any(freq[v] > 1 for v in (s, p, u, q)):
        return 'tie'
    return (b, h, k, j), [(s-p)/SEC, (u-q)/SEC, (t-u)/SEC, abs(s-u)/SEC,
                          (marks[4]-s)/SEC, sum(v >= t-8*SEC for v, _, _ in own),
                          len(others), int(u > s)]


def next_pair(rows, a, b, t):
    targets = []
    for role in (a, b):
        if any(x[0] <= t < x[-1] for r, x in rows.values() if r == role):
            return 'ongoing'
        later = sorted((x[0], k) for k, (r, x) in rows.items() if r == role and x[0] > t)
        if not later or later[0][0] > t+8*SEC:
            return 'unbounded'
        if len(later) > 1 and later[0][0] == later[1][0]:
            return 'return tie'
        targets.append(later[0])
    (v, l), (w, m) = targets
    return l, m, int(abs(v-w) <= SEC//2)


def sample(data, meta, centers, label, shift, details):
    pairs, entries = [], []
    exclusions, joins, proxy = Counter(), Counter(), Counter()
    for rec, raw in sorted(data.items()):
        rows = {i: (a, tuple(v+shift*(a != 1) for v in x)) for i, (a, x) in raw.items()}
        starts = sorted((x[0], i, a) for i, (a, x) in rows.items())
        freq = Counter(v for v, _, _ in starts)
        for s, i, a in starts:
            _, xs = rows[i]
            if len(xs) != 5:
                continue
            logs = [log((y-x)/SEC) for x, y in pairwise(xs)]
            inferred = min(centers, key=lambda k: dist(logs, centers[k]))
            if meta:
                proxy[meta[i][G], inferred] += 1
            typ = inferred if label == 'proxy' else meta[i][label]
            if typ not in centers:
                joins['unknown'] += 1
                continue
            key = rec, a, i
            earlier = [(v, r) for v, _, r in starts if v < s]
            if freq[s] > 1 or not any(r != a and s-v <= 8*SEC for v, r in earlier):
                joins['tied or no other'] += 1
            else:
                own = [v for v, r in earlier if r == a]
                stage = 'first' if not own else ('return' if s-own[-1] > 8*SEC else 'continue')
                entries.append((key, stage, int(typ == '5R1')))
                joins[stage] += 1
                if details:
                    print('entry', *key, stage, typ)

            t, flag = s+2*SEC, int(typ == '1+1+3')
            x = before(rows, i, t)
            masked = {j: (r, tuple(z for z in v if z <= t))
                      for j, (r, v) in rows.items() if v[0] <= t}
            assert x == before(masked, i, t)
            if isinstance(x, str):
                exclusions[flag, x] += 1
                continue
            (b, h, k, j), features = x
            result = next_pair(rows, a, b, t)
            if isinstance(result, str):
                exclusions[flag, result] += 1
                continue
            l, m, y = result
            pairs.append((key+(b, h, k, j, l, m), features, flag, y))
            exclusions[flag, 'scored'] += 1
    print('flow', label, shift/MS, dict(exclusions), dict(joins))
    if meta and label == 'proxy':
        for typ in ('1+1+3', '5R1'):
            print('proxy true/agreed/predicted', typ, sum(v for (x, _), v in proxy.items() if x == typ),
                  proxy[typ, typ], sum(v for (_, y), v in proxy.items() if y == typ))
    return pairs, entries


def contrast(rows):
    groups = [[v for key, v in rows if key == level] for level in (True, False)]
    return [fmean(g) for g in groups] if all(groups) else None


def joint(pairs, source, details, verbose):
    mixed, losses = [], []
    for day in sorted({key[0][2:5] for key, *_ in pairs}):
        test = [r for r in pairs if r[0][0][2:5] == day]
        train = source if source is not None else [r for r in pairs if r[0][0][2:5] != day]
        rates = contrast([(f, y) for _, _, f, y in test])
        if rates:
            mixed.append(rates)
        if not train:
            continue
        y = np.array([r[-1] for r in train])
        actual = np.array([r[-1] for r in test])
        tr, te = (np.array([x+[f] for _, x, f, _ in data], dtype=float) for data in (train, test))
        decoy = te.copy()
        groups = defaultdict(list)
        for n, (key, *_) in enumerate(test):
            groups[key[:2]].append(n)
        for ix in groups.values():
            decoy[ix, -1] = np.roll(te[ix, -1], 1)
        estimates = []
        for width in [8, 9]:
            x = tr[:, :width]
            mu, sd = x.mean(0), x.std(0)
            sd[sd < 1e-12] = 1
            z = (x-mu)/sd
            beta = np.linalg.solve(z.T@z+10*np.eye(width), z.T@(y-y.mean()))
            for design in ([te] if width == 8 else [te, decoy]):
                estimates.append(np.clip(y.mean()+((design[:, :width]-mu)/sd)@beta, 0, 1))
        loss = [fmean((actual-v)**2) for v in estimates]
        losses.append(loss)
        if verbose:
            print('joint day', day, Counter((f, v) for _, _, f, v in test), rates,
                  'changed', int(sum(decoy[:, -1] != te[:, -1])), *loss)
        if details:
            for (key, _, f, v), predictions in zip(test, zip(*estimates)):
                print('joint', *key, f, v, *predictions)
    show(f'joint n={len(pairs)} mixed={len(mixed)} days={len(losses)}',
         (*mean(mixed), *mean(losses)))


def entry(entries, verbose):
    byday, controls = defaultdict(list), defaultdict(list)
    for key, stage, flag in entries:
        byday[key[0][2:5]].append((key, stage, flag))
        if stage == 'continue':
            controls[key[:2]].append(flag)
    for mode in (['either', 'first', 'return'] if verbose else ['either']):
        mixed, paired, matched = [], [], 0
        for day, rows in sorted(byday.items()):
            sample = [(k, s, f) for k, s, f in rows if mode == 'either' or s in (mode, 'continue')]
            rates = contrast([(s != 'continue', f) for _, s, f in sample])
            if rates:
                mixed.append(rates)
            pairs = [(f, fmean(controls[k[:2]])) for k, s, f in sample
                     if s != 'continue' and controls[k[:2]]]
            if pairs:
                paired.append(mean(pairs))
                matched += len(pairs)
            if verbose and mode == 'either':
                print('entry day', day, Counter((s, f) for _, s, f in rows), rates, len(pairs), mean(pairs))
        counts = Counter((s, f) for _, s, f in entries if mode == 'either' or s in (mode, 'continue'))
        show(f'{mode} {dict(counts)} mixed={len(mixed)} paired={matched}/{len(paired)}d',
             (*mean(mixed), *mean(paired)))


def panel(name, data, meta, centers, refs=None):
    sources = {}
    dev = name == 'dev'
    for label, shift in ([(G, 0), (TREE, 0), (G, -2*MS), (G, 2*MS), ('proxy', 0)]
                         if meta else [('proxy', 0)]):
        print(name, label, shift/MS)
        primary = not shift and label == (G if meta else 'proxy')
        details = args.details and primary
        pairs, entries = sample(data, meta, centers, label, shift, details)
        sources[label, shift] = pairs
        joint(pairs, None if dev else refs[label, shift], details, primary)
        entry(entries, primary)
        if dev and primary:
            for drop in ['061', '078', '085', '090', '106', '114', '119', '078+085']:
                print('omit', drop)
                joint([r for r in pairs if r[0][0][2:5] not in drop.split('+')], None, False, False)
                entry([r for r in entries if r[0][0][2:5] not in drop.split('+')], False)
    return sources


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--details', action='store_true')
    args = parser.parse_args()
    root = args.root
    calls, centers = history(root/'DominicaCodas.csv')
    length(calls, args.details)
    path = root/'roles.csv'
    data = read(path, DEV, retagged=True, collapse_zeros=True)
    for rec in ('sw061b002_14375', 'sw085a001_1109', 'sw085a002_9376'):
        print('omit', rec, len(data.pop(rec)))
    with path.open(encoding='utf-8-sig') as f:
        meta = dict(enumerate(csv.DictReader(f), 2))
    refs = panel('dev', data, meta, centers)
    panel('103a', read(path, ['103a']), meta, centers, refs)
    panel('May', may(root), None, centers, refs)
