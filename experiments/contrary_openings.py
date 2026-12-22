"""A three-role direction forecast and controls on the S19A table."""
import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from statistics import mean, median

DEV = 'sw106a sw114b sw119a sw061b sw078a sw085a sw090a'.split()
LATER = 'sw091a sw097a sw100b sw103a sw115b sw133a sw134a'.split()
END = {'sw061b': 26830, 'sw078a': 35600, 'sw085a': 34260,
       'sw106a': 30655, 'sw114b': 23390, 'sw119a': 33470}  # dive.py
HALF = F(1, 2)


@dataclass
class Mark:
    tag: str
    rec: str
    row: int
    role: str
    focal: str
    t: F
    end: F
    gap: F
    gaps: tuple
    ipi: F | None


def read(path):
    if sha256(path.read_bytes()).hexdigest() != (
            '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'):
        raise ValueError('Check S19A version')
    with path.open(newline='') as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            t, k = F(r['TsTo']), int(r['nClicks'])
            gaps = tuple(F(r.get(f'ICI{j}') or 0) for j in range(1, k))
            if not gaps or min(gaps) <= 0:
                gaps = ()
            vals = [F(r.get(f'IPI{j}') or 0) for j in range(1, k+1)]
            pulse = [v for v in vals if v > 0]
            yield Mark(r['Tag'], r['REC'], i, r['Whale'], r['Focal'], t,
                       t+(sum(gaps) if gaps else F(r['Duration'])), F(r['ICI1'] or 0),
                       gaps, median(pulse) if pulse else None)


def disputed(marks):
    idx = defaultdict(list)
    for m in marks:
        if m.gaps:
            idx[m.tag[2:5], len(m.gaps)].append(m)
    for group in idx.values():
        for m in group:
            if any(n.tag != m.tag and all(abs(a-b) <= F(2, 1000)
                   for a, b in zip(m.gaps, n.gaps)) for n in group):
                yield m.row


def vote(delta):
    return HALF if not delta else int(delta > 0)


def favor(p, choose_c):
    if choose_c == HALF:
        return p
    return 2*p/(1+p) if choose_c else p/(2-p)


@dataclass
class Choice:
    marks: tuple
    history: F
    sign: int
    c_sign: int
    follower: F
    near: F
    y: int
    substitute: F = HALF

    def losses(self):
        p, y = self.history, self.y
        match = self.sign == self.c_sign
        a, b = favor(p, match), favor(p, not match)
        return ((p-y)**2, (a-y)**2, (favor(p, self.near)-y)**2,
                self.substitute*(a-y)**2 + (1-self.substitute)*(b-y)**2)


def choices(seq, loss):
    pool = Counter()
    kept = []
    for i, a in enumerate(seq):
        if a.t >= END.get(a.tag, 10**9)-30 or a.gap <= 0:
            loss['release/invalid'] += 1
            continue
        past = [u for u in seq[:i] if u.t >= a.t-30]
        if len({u.t for u in past+[a]}) != len(past)+1 or (
                i+1 < len(seq) and seq[i+1].t == a.t):
            loss['tied'] += 1
            continue
        by_role = defaultdict(list)
        for u in reversed(past):
            by_role[u.role].append(u)
        others = [r for r in by_role if r != a.role]
        if len(others) < 2 or a.role not in by_role or min(
                len(by_role[r]) for r in others[:2]) < 2:
            loss['history'] += 1
            continue
        prev = by_role[a.role][0]
        b, pb = by_role[others[0]][:2]
        c, pc = by_role[others[1]][:2]
        if any(not u.gaps for u in [prev, pb, b, pc, c]) or any(
                u.end > a.t for u in seq[:i]):
            loss['invalid/active'] += 1
            continue
        if a.gap == prev.gap or (b.gap-pb.gap)*(c.gap-pc.gap) >= 0:
            loss['changes'] += 1
            continue
        r = seq[i+1] if i+1 < len(seq) else None
        now = a.t+a.gap
        if r and r.t <= now:
            loss['already started'] += 1
            continue
        sign = int(a.gap > prev.gap)
        pool[a.role, sign] += 1
        if not r or r.t > a.t+8 or r.t >= END.get(r.tag, 10**9)-30:
            loss['no observed follow-up'] += 1
            continue
        if r.t < now+F(1, 10) or (i+2 < len(seq) and seq[i+2].t == r.t):
            loss['early/tied outcome'] += 1
            continue
        if r.role not in others[:2]:
            loss['repeat' if r.role == a.role else 'outside'] += 1
            continue
        follower = next((int(u.role == c.role) for u, v in pairwise(reversed(past))
                         if v.role == a.role and u.role in others[:2]), HALF)
        freq = vote(len(by_role[c.role])-len(by_role[b.role]))
        clock = vote(abs(2*b.t-pb.t-now)-abs(2*c.t-pc.t-now))
        p = (F(1)+freq+clock+follower)/6  # recency votes B
        near = vote(abs(b.gap-a.gap)-abs(c.gap-a.gap))
        kept.append(Choice((prev, a, pb, b, pc, c, r), p, sign, int(c.gap > pc.gap),
                           follower, near, int(r.role == c.role)))
    for x in kept:
        role = x.marks[1].role
        same = pool[role, x.sign]-1
        total = same+pool[role, 1-x.sign]
        x.substitute = F(same, total) if total else F(1)
    return kept


def fmt(v):
    return ' '.join(f'{float(x):.9f}' for x in v)


def score(label, items):
    if not items:
        print(label, 'empty')
        return
    groups = defaultdict(list)
    for x in items:
        groups[x.marks[1].tag].append(x)

    def avg(fn):
        return mean(mean(fn(x) for x in day) for day in groups.values())

    h, m, near, swap = (avg(lambda x: x.losses()[i]) for i in range(4))
    # For a fixed shift d, improvement is 2*d*cov - d*d.
    cov = avg(lambda x: (x.y-x.history)*(1 if x.sign == x.c_sign else -1))
    best = max(F(0), min(F(1, 6), cov))
    contrary = [x for x in items if x.sign == x.c_sign]
    known = [x for x in items if x.follower != HALF]
    print(label, 'N', len(items), 'dates', len(groups), 'C actual', sum(x.y for x in items),
          'C picks/hits', len(contrary), sum(x.y for x in contrary),
          'match hits', sum((x.sign == x.c_sign) == x.y for x in items),
          'follower N/hits', len(known), sum(x.follower == x.y for x in known),
          'Brier', fmt([h, m, near, swap]), 'gain', fmt([h-m, near-m, swap-m]),
          'best shift/gain', fmt([best, 2*best*cov-best*best]))


def anchored(x):
    prev, a, pb, b, pc, c, r = x.marks
    anchors = [a, b, c]
    if not all(m.ipi for m in x.marks):
        return False
    if any(abs(u.ipi-v.ipi) <= F(1, 10) for u in anchors for v in anchors if u != v):
        return False
    return all(abs(m.ipi-v.ipi) < abs(m.ipi-u.ipi)
               for m, v in [(prev, a), (pb, b), (pc, c), (r, c if x.y else b)]
               for u in anchors if v != u)


def challenge(items):
    if not items:
        return
    counts = Counter(x.marks[1].tag for x in items)
    score('multiple', [x for x in items if counts[x.marks[1].tag] >= 2])
    groups = defaultdict(list)
    masked = observed = moves = wins = 0
    for x in items:
        prev, a, _, b, _, c, _ = x.marks
        groups[a.rec, a.role].append(x)
        w = F(1, counts[a.tag]*len(counts))
        sign = vote(b.gap+c.gap-2*prev.gap)
        choose = HALF if sign == HALF else int(sign == x.c_sign)
        e = (favor(x.history, choose)-x.y)**2
        actual = x.losses()[1]
        masked += w*e
        observed += w*actual
        moves += int(e != actual)
        wins += int(e > actual)
    print('masked loss, saved', fmt([masked, masked-observed]), 'differ, wins', moves, wins)
    hist = Counter({F(0): 1})
    movable = 0
    for group in groups.values():
        if len({x.sign for x in group}) > 1:
            movable += len(group)
        weight = F(1, counts[group[0].marks[1].tag]*len(counts))
        offsets = Counter()
        for j in range(len(group)):
            loss = sum((favor(x.history, y.sign == x.c_sign)-x.y)**2
                       for x, y in zip(group, group[j:]+group[:j]))
            offsets[weight*loss] += 1
        merged = Counter()
        for base, n in hist.items():
            for extra, k in offsets.items():
                merged[base+extra] += n*k
        hist = merged
    assert hist[observed] > 0
    print('movable, as good, total', movable,
          sum(n for v, n in hist.items() if v <= observed), sum(hist.values()))


def hard(label, items):
    """Descriptive comparisons added after both panels, ties favor recency."""
    if not items:
        return
    hits = Counter()
    dates = Counter(x.marks[1].tag for x in items)
    errors = Counter()
    for x in items:
        c = x.sign == x.c_sign
        f = int(x.follower > HALF)
        for name, pick in [('direction', c), ('recent', 0), ('follower', f),
                           ('history', x.history > HALF), ('updated', favor(x.history, c) > HALF)]:
            hits[name] += int(pick == x.y)
        for name, p in [('recent', F(1, 4)), ('follower', F(1+2*f, 4))]:
            weight = F(1, len(dates)*dates[x.marks[1].tag])
            errors[name] += weight*(p-x.y)**2
            errors[name+' updated'] += weight*(favor(p, c)-x.y)**2
    print('hard', label, len(items), dict(hits),
          'simple errors', {k: round(float(v), 9) for k, v in errors.items()})


def run(raw, tags, details):
    seqs = defaultdict(list)
    for m in raw:
        if m.tag in tags:
            seqs[m.tag, m.rec].append(m)
    loss = Counter()
    items = [x for _, seq in sorted(seqs.items())
             for x in choices(sorted(seq, key=lambda u: (u.t, u.row)), loss)]
    used = {m.row: m for x in items for m in x.marks}
    print('screen', sum(loss.values())+len(items), dict(loss))
    print('excerpts, marks, clicks', len({m.rec for m in used.values()}), len(used),
          sum(1+len(m.gaps) for m in used.values()))
    for tag in tags:
        score(tag, [x for x in items if x.marks[1].tag == tag])
    score('all', items)
    for tag in sorted({x.marks[1].tag for x in items}):
        score('omit '+tag, [x for x in items if x.marks[1].tag != tag])
    flags = set(disputed([m for m in raw if m.tag[2:5] in {t[2:5] for t in tags}]))
    seen = set()
    checks = defaultdict(list)
    for x in items:
        prev, a, pb, b, pc, c, r = x.marks
        keys = {m.row for m in x.marks}
        disjoint = seen.isdisjoint(keys)
        if disjoint:
            seen.update(keys)
        ipi = bool(b.ipi and c.ipi and r.ipi and abs(b.ipi-c.ipi) > F(1, 10))
        audit = dict(disjoint=disjoint, after=c.t > prev.t,
                     clear=min(abs(v.gap-u.gap) for u, v in
                               ((prev, a), (pb, b), (pc, c))) >= F(2, 1000),
                     undisputed=keys.isdisjoint(flags), separated=ipi,
                     consistent=ipi and (abs(b.ipi-r.ipi)-abs(c.ipi-r.ipi))*(2*x.y-1) > 0,
                     focal=bool(b.focal and c.focal and b.focal != c.focal))
        audit['anchored'] = audit['undisputed'] and anchored(x)
        for name, passed in audit.items():
            if passed:
                checks[name].append(x)
        if details:
            print('case', a.tag, a.rec, *(m.row for m in x.marks),
                  x.sign, x.c_sign, x.y, x.follower, x.near, x.history, x.substitute,
                  ''.join(str(int(v)) for v in audit.values()), fmt(x.losses()))
    for name in ('disjoint', 'after', 'clear', 'undisputed', 'separated', 'consistent', 'focal'):
        score(name, checks[name])
    score('anchored', checks['anchored'])
    challenge(items)
    score('after end', [x for x in items if x.marks[-1].t > x.marks[1].end])
    score('during', [x for x in items if x.marks[-1].t <= x.marks[1].end])
    hard("all", items)
    hard("known", [x for x in items if x.follower != HALF])


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('table', type=Path)
    p.add_argument('--details', action='store_true')
    p.add_argument('--later', action='store_true')
    args = p.parse_args()
    data = list(read(args.table))
    run(data, DEV, args.details)
    if args.later:
        run(data, LATER, args.details)
