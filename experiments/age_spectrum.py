"""Audit support for a same-adult comparison. No outcome fitting."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vowel_move as vm
import masked
from recipient_turn import RELEASE

root = Path(sys.argv[1])
groups = defaultdict(list)
recording = {}
with masked.checked(root, 'Assayag/roles.csv').open(newline='') as stream:
    for row, r in enumerate(csv.DictReader(stream), 2):
        if r['Tag'][2:5] not in ('078','090','133'):
            continue
        c = vm.Coda(row, r)
        groups[c.tag].append(c)
        recording[row] = r['REC']
disputed = vm.flags(groups, {tag:tag[:3] for tag in groups})
hand, auto = [vm.labels(root, mode) for mode in (False, True)]


def valid(c):
    return (3 <= c.n <= 41 and min(c.gaps)>0 and
            c.end < RELEASE.get(c.tag, float('inf'))-30 and
            (c.tag,c.row) not in disputed)


def labelled(c, labels):
    v = labels.get(c.num)
    return bool(v and v[0] in ('a','i') and abs(v[1]-sum(c.gaps))<=.002)


def coverage(rows, t):
    """Post hoc annotation diagnostics only. Never filter planned matches."""
    nearest = min(rows, key=lambda p: abs(p.start-t))
    if t < 0:
        return 'before zero'
    if t > rows[-1].start:
        return 'after last mark'
    if abs(nearest.start-t) <= 5:
        return 'nearby'
    for left, right in zip(rows, rows[1:]):
        if left.start < t < right.start and right.start-left.start >= 600:
            print('gap', left.row, right.row, round(right.start-left.start, 3))
            return 'long gap'
    return 'no nearby row'


def audit(sender, partner):
    x, y = groups[sender], groups[partner]
    offset, n = vm.clock(x,y)
    assert offset is not None
    print(sender, partner, 'clock', offset, n)
    y = sorted(y, key=lambda p: p.start)
    can_link = any(p.claimed for p in y)
    print('companion rows, claimed', len(y), sum(p.claimed for p in y))
    counts = Counter()
    samples = defaultdict(list)
    by_rec = defaultdict(list)
    for c in x:
        by_rec[recording[c.row]].append(c)
    for seq in by_rec.values():
        seq.sort(key=lambda c:c.start)
        for i,b in enumerate(seq):
            if not b.claimed:
                continue
            counts['claimed'] += 1
            if not (b.valid and valid(b)):
                continue
            counts['valid'] += 1
            counts['hand'] += labelled(b,hand)
            counts['auto'] += labelled(b,auto)
            if i==0:
                continue
            a = seq[i-1]
            if not (valid(a) and a.focal_field=='0.0' and int(a.whale)>1):
                continue
            counts['following other'] += 1
            if not .3<=b.start-a.end<=5:
                continue
            counts['timed'] += 1
            samples['unverified'].append(b)
            t = a.start + offset
            status = coverage(y, t)
            counts[status] += 1
            print('predicted', b.row, round(t, 3), status)
            if a.row == 1379:
                # Reviewer diagnostic only. Leave original intervals intact.
                p = next(p for p in y if p.row == 1485)
                gaps = a.gaps.copy()
                gaps.remove(min(gaps))
                error = max(abs(u-v) for u, v in zip(gaps, p.gaps, strict=True))
                print('post hoc', a.row, p.row, 'omitted us', min(a.gaps)*1e6,
                      'max ms', error*1000, 'residual s', p.start-t, 'role', p.whale)
            counts['loose counterparts'] += sum(
                abs(p.start-t) <= 1 and p.n == a.n and
                all(abs(u-v) <= .005 for u, v in zip(a.gaps, p.gaps)) for p in y)
            links = [p for p in y if vm.same(a,p) and abs(p.start-a.start-offset)<=.5]
            print('previous, return, matches',a.row,b.row,[p.row for p in links])
            if len(links)!=1:
                continue
            p=links[0]
            if not (p.valid and valid(p)):
                continue
            if sum(vm.same(q,p) and abs(p.start-q.start-offset)<=.5 for q in x)!=1:
                continue
            counts[status] -= 1
            counts['partner'] += 1
            samples['partner'].append(b)
            print('linked', a.row, b.row, p.row, 'residual', p.start-t, 'delay', b.start-a.end)
    print(dict(counts))
    for stage in ['unverified','partner']:
        if stage == 'partner' and not can_link:
            print('cannot link')
            continue
        s=samples[stage]
        print(stage,len(s),'hand, auto, both',sum(labelled(c,hand) for c in s),
              sum(labelled(c,auto) for c in s),sum(labelled(c,hand) and labelled(c,auto) for c in s))
    return samples


young = audit('078a','078c')
adult = audit('090b','090a')
audit('133a','133b')
for stage in ('unverified','partner'):
    pairs=[(a,b) for a in young[stage] for b in adult[stage] if a.n==b.n and
           abs(sum(b.gaps)/sum(a.gaps)-1)<=.1]
    print(stage,'candidate edges',len(pairs),'hand/auto',
          [sum(labelled(a,k) and labelled(b,k) for a,b in pairs) for k in (hand,auto)])

    print('distinct calls by date', len({a.row for a,b in pairs}),
          len({b.row for a,b in pairs}))
