"""#3914. Read the privately transcribed Rendell (2003) Table 5.1."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from datetime import datetime
from fractions import Fraction
from pathlib import Path
from statistics import mean


@dataclass(frozen=True)
class Bout:
    start: datetime
    group: int
    played: int
    stimulus: str
    clan: str
    match: str
    n1: int
    n2: int
    n3: int
    spaced: bool

    @property
    def key(self):
        return self.group, self.start.date()


def read(path):
    raw = Path(path).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != '9adcab96e2e433d7cf52ae71cde56335908dad4ecebfc9ed91f293ba42261e4d':
        raise ValueError('Check the private transcription and TSV format against README.md')
    rows = csv.reader(raw.decode('ascii').splitlines(), delimiter='\t')
    assert next(rows) == 'start group played stimulus clan match n1 n2 n3'.split()
    bouts = []
    for t, g, played, stim, clan, match, a, b, c in rows:
        start = datetime.fromisoformat(t)
        # Compute this before filtering on clan, type, match or quiet.
        distant = True
        if bouts:
            prev = bouts[-1].start
            assert start > prev
            distant = prev.date() != start.date() or (start-prev).total_seconds() >= 60
        if match in ('Y', 'N'):
            assert (stim == clan) == (match == 'Y')
        bouts.append(Bout(start, int(g), int(played), stim, clan, match,
                          int(a), int(b), int(c), distant))
    assert len(bouts) == 66
    return bouts


def fmt(x):
    return 'unsupported' if x is None else f'{x} ({100*float(x):+.2f} pp)'


def equal_groups(contrasts):
    groups = defaultdict(list)
    for (g, day), value in contrasts.items():
        groups[g].append(value)
    return {g:mean(x) for g,x in groups.items()}


def eligible(b, mode):
    if b.match not in ('Y', 'N'):
        return False
    if mode != 'plus' and b.stimulus == '+1':
        return False
    if mode == 'active':
        return b.n2 > 0
    if b.n2:
        return False
    return {'both quiet':b.n1 == 0, 'spaced':b.spaced, 'three':b.played == 3}.get(mode, True)


def cells(bouts, mode):
    table = {b.key:{'Y':[], 'N':[]} for b in bouts}
    for b in bouts:
        if eligible(b, mode):
            present = b.n1 > 0 if mode == 'before' else b.n3 > 0
            table[b.key][b.match].append(int(present))
    return table


def contrasts(table):
    out = {}
    for key, arms in table.items():
        y, n = arms['Y'], arms['N']
        if y and n:
            out[key] = Fraction(sum(y), len(y)) - Fraction(sum(n), len(n))
    return out


def aggregate(x):
    return mean(equal_groups(x).values()) if x else None


def report(mode, table):
    x = contrasts(table)
    print('\n'+mode, 'group date match mismatch difference')
    for (g, day), arms in table.items():
        print(g, day, *(f'{sum(v)}/{len(v)}' for v in arms.values()), fmt(x.get((g,day))))
    for g, value in equal_groups(x).items():
        print('group', g, fmt(value))
    print('mean', fmt(aggregate(x)))
    return x


def completion(table, maximize):
    data = {}
    for key, arms in table.items():
        if key[0] not in (1,2,3):
            continue
        def rate(arm):
            v = arms[arm]
            if v:
                return Fraction(sum(v), len(v))
            return Fraction((arm == 'Y') == maximize)
        data[key] = rate('Y') - rate('N')
    return aggregate(data)


def check(bouts):
    # Compare with the two stop counts in #475.
    print('bouts', len(bouts), 'match', sum(b.match == 'Y' for b in bouts),
          'mismatch', sum(b.match == 'N' for b in bouts),
          'unlabelled', sum(b.match not in ('Y','N') for b in bouts))
    for i, j in [('n1','n2'), ('n2','n3')]:
        at_risk = [b for b in bouts if getattr(b,i)]
        print(i, 'to', j, 'stops', sum(not getattr(b,j) for b in at_risk), '/', len(at_risk))
    table = cells(bouts, 'quiet')
    x = report('quiet', table)
    groups = equal_groups(x)
    by_clan = {}
    for clan in ('Short','Regular'):
        members = {b.group for b in bouts if b.clan == clan}
        by_clan[clan] = aggregate({k:v for k,v in x.items() if k[0] in members})
        print('recipient', clan, fmt(by_clan[clan]))
    for g in sorted(set(b.group for b in bouts)):
        print('omit group', g, fmt(aggregate({k:v for k,v in x.items() if k[0] != g})))
    if not {1,2,3}.issubset(groups):
        decision = 'inadequate overlap'
    elif min(by_clan.values()) > 0 and aggregate(x) >= Fraction(1,10):
        decision = 'descriptive lead'
    else:
        decision = 'direction or size failed'
    print('decision', decision)
    print('completion lower', fmt(completion(table, False)), 'upper', fmt(completion(table, True)))
    if x:
        stress = Counter()
        for i,b in enumerate(bouts):
            changed = bouts.copy()
            changed[i] = replace(b, n3=int(not b.n3))
            stress[aggregate(contrasts(cells(changed, 'quiet')))] += 1
        print('one n3 flag flipped, supported estimate')
        for v,count in sorted(stress.items()):
            print(count, 'of', len(bouts), fmt(v))
    report('before', cells(bouts, 'before'))
    active = report('active', cells(bouts, 'active'))
    shared = {k:x[k]-active[k] for k in x if k in active}
    print('quiet minus active on shared dates')
    for (g,day), value in shared.items():
        print(g, day, fmt(value))
    print('mean',fmt(aggregate(shared)))
    for mode in ['both quiet','spaced','three','plus']:
        report(mode, cells(bouts, mode))


if __name__ == '__main__':
    check(read(sys.argv[1]))
