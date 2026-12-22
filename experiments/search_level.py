"""Soft opening forecast on two paired Norwegian deployments."""
import csv
import hashlib
import math
import random
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from statistics import median, mean
from typing import NamedTuple

SHA = '6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d'
CLOCKS = {'182': (60953, 62236, 62236, 108052), '186': (61431, 83338, 83333, 128792)}


class Train(NamedTuple):
    row: int
    start: int
    end: int
    level: float
    depth: float
    pitch: float
    noise: float
    bp: bool
    quality: bool


def extract(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA
    rows = defaultdict(dict)
    counts = defaultdict(Counter)
    with path.open(newline='') as f:
        for r in csv.DictReader(f):
            tag = r['ind'][5:]
            day = tag[:3]
            if day not in CLOCKS or not r['ind'].startswith('sw17_') or r['label'] != 'RC':
                continue
            c = counts[tag]
            c['RC'] += 1
            base = CLOCKS[day][int(tag[-1] == 'b')]
            start = base*1000 + round(1000*float(r['sfromtot']))
            stamp = datetime.fromisoformat(r['GMTtime'])
            assert start//1000 % 86400 == stamp.hour*3600+stamp.minute*60+stamp.second
            dur = round(float(r['duration'])*1000)
            if dur <= 0:
                c['empty'] += 1
                continue
            k = (start, dur)
            if k in rows[tag]:
                diff = {name for name in r if r[name] != rows[tag][k][name]}
                assert diff <= {'', 'nextLabel'}
                c['duplicate'] += 1
                continue
            rows[tag][k] = r
    by_tag = defaultdict(list)
    for tag in sorted(rows):
        c = counts[tag]
        times = sorted(rows[tag])
        for i, (start, dur) in enumerate(times):
            # Reject an unexpected overlap before using either row.
            if i:
                assert sum(times[i-1]) <= start, tag
            r = rows[tag][start, dur]
            def val(key):
                return math.nan if r[key] in ('NA', '') else float(r[key])
            level = val('zpeak0')
            q = val('ClickN')
            valid = q > 5 and q*1000 <= 5*dur
            by_tag[tag].append(Train(int(r['']), start, start+dur, min(level, 187.9),
                                     val('depth_first'), val('pitch_first'), val('rms1_25'),
                                     r['ExposureType'] == 'BP', valid))
            c['missing level'] += not math.isfinite(level)
            c['censored'] += level >= 187.9
        print(tag, dict(c), 'unique', len(by_tag[tag]))
    return by_tag


class Forecast(NamedTuple):
    tag: str
    b: int
    a: int
    block: int
    old: float
    context: float
    cue: bool
    soft: bool
    adequate: bool
    new: bool
    bp: bool


def soft(r, previous):
    return r.level <= median(x.level for x in previous)-3


def trials(rows, tag):
    other = tag[:3]+('a' if tag[-1] == 'b' else 'b')
    _, _, lo, hi = CLOCKS[tag[:3]]
    counts = Counter()

    def eligible(r):
        return r.quality and all(math.isfinite(v) for v in r[3:7])

    for target in rows[tag]:
        issue = target.start-5000
        if issue < lo*1000 or target.start >= hi*1000:
            counts['bounds'] += 1
            continue
        if not math.isfinite(target.level):
            counts['no level'] += 1
            continue
        histories = [[r for r in rows[source] if r.start >= max(lo*1000, issue-1800000)
                      and r.end <= issue-5000 and eligible(r)][-6:] for source in (tag, other)]
        if min(map(len, histories)) < 6:
            counts['few'] += 1
            continue
        b, a = histories
        if min(b[-1].end, a[-1].end) < issue-180000:
            counts['stale'] += 1
            continue
        counts['scored'] += 1
        ref = b[-1]
        cut = median(r.level for r in b[1:])-3

        def distance(r):
            return (abs(ref.depth-r.depth)/100 + abs(ref.pitch-r.pitch)/.5
                    + abs(ref.noise-r.noise)/5 + (ref.bp != r.bp), -r.start)

        last = sorted(b, key=distance)[:3]
        own = (1+sum(r.level <= cut for r in b))/8
        local = (1+sum(r.level <= cut for r in last))/5
        yield Forecast(tag, target.row, a[-1].row, (issue-lo*1000)//1800000,
                       own, (own+local)/2, soft(a[-1], a[:-1]), target.level <= cut,
                       target.quality, not soft(ref, b[:-1]), ref.bp and a[-1].bp)
    assert sum(counts.values()) == len(rows[tag])
    print('excluded and scored', tag, dict(counts))


def gain(row, cue):
    return .2*(row.soft-row.context)-.01 if cue else 0.


def report(label, rows):
    if not rows:
        print(label, 'empty')
        return
    def loss(item):
        old, p, a = item.old, item.context, .1*item.cue
        return [(item.soft-q)**2 for q in (old, p, p+a, p-a, p+.1)]
    print(label, len(rows), 'soft A', sum(r.cue for r in rows), 'soft B', sum(r.soft for r in rows),
          'both', sum(r.soft and r.cue for r in rows), 'Brier',
          *(f'{mean(z):.6f}' for z in zip(*map(loss, rows))))


def main(path, details):
    rows = extract(path)
    rng = random.Random(182186)
    for day in CLOCKS:
        groups = [list(trials(rows, day+s)) for s in 'ab']
        all_rows = groups[0]+groups[1]
        report(day, all_rows)
        for tag, group in zip('ab', groups):
            report('  B='+tag, group)
        unique = {}
        for r in all_rows:
            unique.setdefault(r.a, r)
        report('  first use', list(unique.values()))
        for key in ('adequate', 'new', 'bp'):
            report('  '+key, [r for r in all_rows if getattr(r, key)])
        observed = sum(gain(r, r.cue) for r in all_rows)
        null = []
        for _ in range(999):
            total = 0.
            for group in groups:
                if len(group) < 2:
                    continue
                shift = rng.randrange(1, len(group))
                total += sum(gain(r, q.cue) for r, q in zip(group, group[shift:]+group[:shift]))
            null.append(total)
        blocks = sorted({r.block for r in all_rows})
        omit = [(mean(gain(r, r.cue) for r in all_rows if r.block != b), b) for b in blocks]
        print('  gain', round(observed/len(all_rows), 6), 'rotations >=', sum(
              v >= observed-1e-10 for v in null), 'of 999 | omit range',
              *(f'{g:+.6f} (block {b})' for g, b in (min(omit), max(omit))))
        if details:
            for r in all_rows:
                print('case', r.tag, r.b, r.a, r.block, r.old, f'{r.context:.4f}',
                      int(r.cue), int(r.soft), int(r.adequate), int(r.new), int(r.bp))


if __name__ == '__main__':
    main(Path(sys.argv[1]), '--details' in sys.argv)
