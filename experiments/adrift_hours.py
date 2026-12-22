"""ADRIFT paired hourly marks and interval order. See adrift-hours-plan.md."""
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
from pathlib import Path
from random import Random
from statistics import mean
import sys
import warnings

import rdata

H = 3600000
A, B = 'Slow Clicks', 'Clicks'
PINS = {
    'pmBin_adrift.rdata': 'e677f5a57f8f0118bec95f1a7040551a43fa60bd7545165080174e85049fd656',
    'ADRIFT_pmLogs.rds': '52fc23b56a3e1d2f689bbc782bfddd91ea454b7aa16f984bc16aa6c3ef3fd2b3',
    'PmMasking.rds': '8fb0be0aaa8b0d4283359ccccca38eed82a43ee14987b2d373a28b62ad26fb4a'
}


def read(folder):
    result = []
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore', 'Missing constructor for R class')
        for name, pin in PINS.items():
            f = folder/name
            assert hashlib.sha256(f.read_bytes()).hexdigest() == pin
            result.append(rdata.read_rds(f) if name.endswith('.rds') else rdata.read_rda(f))
    return result


def events(frame):
    out = defaultdict(list)
    for r in frame.itertuples():
        u, v = round(r.UTC*1000), round(r.end*1000)
        assert v > u
        out[r.DriftName, r.call].append((u, v))
    for group in out.values():
        group.sort()
    return out


def stamp(key):
    d, h = key
    return d+' '+datetime.fromtimestamp(h/1000, timezone.utc).strftime('%Y-%m-%dT%H')


def overlap(group, h, shrink=0):
    return [(u+shrink, v-shrink) for u, v in group if
            max(u+shrink, h) < min(v-shrink, h+H)]


def order(logs, key, shrink):
    d, h = key
    a = overlap(logs[d, A], h, shrink)
    b = overlap(logs[d, B], h, shrink)
    span = max([0]+[min(v, y, h+H)-max(u, x, h) for u, v in a for x, y in b])
    start = a[0][0] if a else None
    prior = start is not None and any(x <= start-5000 and y >= start+5000 for x, y in b)
    ended = bool(b and start is not None and max(y for x, y in b) <= start)
    return span/1000, int(prior), int(ended)


def load(frames, event_rows, mask_rows):
    tables = {}
    for name, label in [('pmBinClick_adrift', B), ('pmBinSlow_adrift', A)]:
        frame = frames[name]
        assert set(frame.call.dropna()) == {label}
        table = {}
        for r in frame.itertuples():
            key = r.DriftName, int(r.UTC)*1000
            assert r.UTC % 3600 == 0 and key not in table
            table[key] = r.pctEff, str(r.call) == label
        tables[label] = table
    assert set(tables[A]) == set(tables[B])
    logs, masks = events(event_rows), events(mask_rows)
    test = {d for d, label in logs if label == A}
    active = {j: {k for k, v in table.items() if v[1]} for j, table in tables.items()}
    keys = sorted(tables[A])
    valid = set()
    flow = Counter()
    for k in keys:
        d, h = k
        assert tables[A][k][0] == tables[B][k][0]
        if tables[A][k][0] != 1:
            flow['partial'] += 1
        elif overlap(masks[d, 'Masking'], h):
            flow['masked'] += 1
        else:
            valid.add(k)
    print('coverage', len(keys), len(valid), len(test), dict(flow))
    for j in (A, B):
        rebuilt = {(d, h) for d, h in keys if overlap(logs[d, j], h)}
        print('audit', j, len(active[j]), len(rebuilt), len(active[j]-rebuilt),
              len(rebuilt-active[j]), len((active[j]^rebuilt) & valid))
    for k in sorted(active[A] & active[B]):
        d, h = k
        nxt = overlap(logs[d, B], h+H)
        print('joint', stamp(k), int(k in valid), *order(logs, k, 0), *order(logs, k, 5000),
              int(any(x < h+H for x, y in nxt)), int(any(x >= h+H for x, y in nxt)))
    return test, valid, active[A], active[B]


def dates(k):
    return {(k[1]+h)//(24*H) for h in (-H, 0, H)}


def score(loaded, direction):
    test, valid, slow, regular = loaded
    ok = [k for k in sorted(regular) if
          all((k[0], k[1]+i) in valid for i in (-H, 0, H))]
    target = [k for k in ok if k[0] in test]
    reserved = set().union(*(dates(k) for k in target))
    train = [k for k in ok if k[0] not in test and not dates(k) & reserved]
    print('split', direction, len(ok), len(train), len(target), len(reserved),
          len(ok)-len(train)-len(target))
    cells = defaultdict(list)

    def inputs(k):
        d, h = k
        return (d, h-direction*H) in regular, (h//H % 24)//12

    def outcome(k):
        return int((k[0], k[1]+direction*H) not in regular)

    for k in train:
        prev, tod = inputs(k)
        for j in (tod, None):
            cells[prev, j].append(outcome(k))
    rates = {j: (sum(g)+1)/(len(g)+2) for j, g in cells.items()}
    for j, g in sorted(cells.items(), key=lambda p: str(p[0])):
        print('cell', j, len(g), sum(g), rates[j])
    rows = {}
    for k in target:
        prev, tod = inputs(k)
        ctx, own, y = rates[prev, tod], rates[prev, None], outcome(k)
        up, down = min(1., ctx+.1), max(0., ctx-.1)
        if k in slow:
            print('flag', stamp(k), int(prev), y, own, ctx, up)
        rows[k] = (y, (own-y)**2, (ctx-y)**2, (up-y)**2, (down-y)**2)

    def report(label, group):
        scored = [rows[k][:3]+(rows[k][3:] if k in slow else (rows[k][2],)*2) for k in group]
        if not scored:
            print('empty', label)
            return
        y, own, ctx, up, down = zip(*scored)
        print('score', label, len(group), len({d for d, _ in group}), sum(y),
              *[round(mean(v), 8) for v in (own, ctx, up, down)], round(mean(ctx)-mean(up), 8))

    warned = sorted(slow.intersection(rows))
    report('all', target)
    report('warned', warned)
    report('first', list({k[0]: k for k in reversed(warned)}.values()))
    for d in sorted(test):
        report(d, [k for k in target if k[0] == d])
        if any(k[0] == d for k in warned):
            report('omit-'+d, [k for k in warned if k[0] != d])

    # Sum of changes is proportional to mean change on the fixed test set.
    total = sum(rows[k][2]-rows[k][3] for k in warned)
    by = []
    for d in sorted(test):
        g = sorted(k for k in valid if k[0] == d)
        where = [i for i, k in enumerate(g) if k in slow]
        gain = [rows[k][2]-rows[k][3] if k in rows else 0 for k in g]
        if g:
            by.append([sum(gain[(i+j) % len(g)] for i in where) for j in range(len(g))])
    rng = Random(397)
    sims = [sum(rng.choice(opts) for opts in by) for _ in range(999)]
    print('tail', (1+sum(x >= total-1e-12 for x in sims))/1000)


if __name__ == '__main__':
    source = load(*read(Path(sys.argv[1])))
    score(source, 1)
    score(source, -1)
