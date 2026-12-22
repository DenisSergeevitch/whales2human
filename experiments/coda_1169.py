"""T-1169: earlier file overlap of later jointly novel coda types, Hellenic S782M."""
import csv
import sys
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from fractions import Fraction as F
from functools import cache
from hashlib import sha256
from itertools import combinations
from math import comb, lcm
from pathlib import Path
from random import Random


def read(path, trim):
    if sha256(path.read_bytes()).hexdigest() != '67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71':
        raise ValueError('Use S782M as frozen in the replay instructions')
    kept = defaultdict(list)
    days = defaultdict(list)
    with path.open(encoding='utf-8-sig') as fp:
        for row in csv.DictReader(fp):
            u = row['socunit']
            if row['loc'] != 'HEL' or u in ('', 'Zakpylos', 'PylosVeneti') or 'UNK' in u:
                continue
            d = datetime.strptime(row['date'], '%m/%d/%Y').date()
            n = int(row['nclicks'])
            if not 3 <= n <= 10:
                continue
            gaps = tuple(1000 * Decimal(row[f'ICI{i}']) for i in range(1, n))
            if min(gaps) <= 0:
                continue
            if trim and any(max(abs(a-b) for a,b in zip(gaps, old)) < 2 for old in kept[d,n]):
                continue
            kept[d,n].append(gaps)
            days[u,d].append(((n, row['codatype']), row['file']))
    return days


def overlap_model(rows, a, b):
    """Margin-only eligibility and unconditional mean within the fixed margins."""
    labels = Counter(t for t, f in rows)
    files = sorted({f for t, f in rows})
    slots = Counter((t[0], f) for t, f in rows)
    m, n = labels[a], labels[b]
    shared = a[0] == b[0]
    caps = [(slots[a[0], f], slots[b[0], f]) for f in files]
    M, N = map(sum, zip(*caps))

    def none(total, hits, size):
        return F(comb(total-hits, size), comb(total, size))

    expectation = F()
    for i, j in caps:
        x = none(M, m, i)
        y = none(N, n, j)
        expectation += 1 - x - y + (none(M, m+n, i) if shared else x*y)

    # For integer means check whether the margins permit another overlap.
    # A noninteger expectation already proves the support has multiple values.
    if expectation.denominator == 1:
        @cache
        def other(k, r, s, left):
            if r == s == 0:
                return left != 0
            if k == len(caps):
                return False
            i, j = caps[k]
            for x in range(min(r, i)+1):
                for y in range(min(s, j-x if shared else j)+1):
                    if other(k+1, r-x, s-y, left-int(x*y > 0)):
                        return True
            return False

        if not other(0, m, n, int(expectation)):
            return None
    return expectation


def find(days, threshold):
    totals = {k: Counter(t for t, f in rows) for k, rows in days.items()}
    groups = defaultdict(list)
    lookup = {}
    variable_cases = 0
    for (u, d), today in sorted(totals.items()):
        earlier = [k for k in days if k[1] < d]
        history = Counter(v for v, e in earlier)
        if history[u] < threshold:
            continue
        known = {t for k in earlier if k[0] == u for t in totals[k]}
        if len(today.keys() - known) < 2:
            continue
        previous = Counter()
        for k in earlier:
            previous.update(totals[k])
        limit = previous.total() // 20
        for v, e in sorted(earlier):
            if v == u or history[v] < threshold:
                continue
            rows = days[v,e]
            if len({f for t, f in rows}) < 2:
                continue
            eligible = sorted(t for t in totals[v,e] if t not in known and previous[t] <= limit)
            if len(set(eligible) & today.keys()) < 2:
                continue
            pools = defaultdict(list)
            cases = []
            for a, b in combinations(eligible, 2):
                key = (v,e,a,b)
                if key not in lookup:
                    lookup[key] = overlap_model(rows, a, b)
                if lookup[key] is None:
                    continue
                if a in today and b in today:
                    cases.append(key)
                else:
                    pools[a[0],b[0]].append(key)
            variable_cases += len(cases)
            for key in cases:
                controls = pools[key[2][0],key[3][0]]
                if controls:
                    groups[u,d,v,e].append((key, controls))
    print('variable cases before matching', variable_cases)
    return groups, lookup


def weights(groups):
    # Cases get equal mass inside a stratum, control mass sums to minus
    # the case mass. Repeated use of the same earlier pair is accumulated.
    members = Counter((u,d) for u,d,v,e in groups)
    dates = Counter(u for u,d in members)
    case, contrast = Counter(), Counter()
    for (u,d,v,e), pairs in groups.items():
        w = F(1, len(dates)*dates[u]*members[u,d]*len(pairs))
        for key, controls in pairs:
            case[key] += w
            contrast[key] += w
            for k in controls:
                contrast[k] -= w / len(controls)
    return case, contrast


def score(coeff, values):
    return tuple(sum(w * values[k] for k,w in c.items()) for c in coeff)


def fmt(row):
    return ' '.join(f'{float(x):.9f}' for x in row)


def ranks(days, coeff, observed):
    # Comparing raw weighted overlaps gives the same ranks as subtracting
    # a constant expected value from all draws. Integer scaling retains ties.
    rng = Random(47)
    count = 4999
    scale = lcm(*(w.denominator for c in coeff for w in c.values()))
    target = tuple(int(x*scale) for x in score(coeff, observed))
    trials = [[0,0] for _ in range(count)]
    terms = defaultdict(list)
    for k in sorted(coeff[1]):
        v,e,a,b = k
        terms[v,e].append((a,b,*(int(scale*c[k]) for c in coeff)))
    for key, tests in terms.items():
        rows = days[key]
        files = {f:1 << i for i,f in enumerate(sorted({f for t,f in rows}))}
        by_len = defaultdict(list)
        for t, f in rows:
            by_len[t[0]].append((t,files[f]))
        batches = [tuple(zip(*s)) for n,s in sorted(by_len.items())]
        for trial in trials:
            seen = defaultdict(int)
            for labels, flags in batches:
                shuffled = list(labels)
                rng.shuffle(shuffled)
                for t, flag in zip(shuffled, flags):
                    seen[t] |= flag
            for a,b,w,z in tests:
                hits = (seen[a] & seen[b]).bit_count()
                trial[0] += hits*w
                trial[1] += hits*z
    for i in (0,1):
        ge = sum(pair[i] >= target[i] for pair in trials)
        print('upper rank', i+1, ge, 'of', count, (ge+1)/(count+1))


def run(days, trim, threshold):
    print('trim', trim, 'previous dates', threshold, 'calls', sum(map(len, days.values())))
    groups, expected = find(days, threshold)
    print('target units, days, earlier units, days', *(len(set(z)) for z in zip(*groups)))
    print('strata', len(groups), 'cases', sum(map(len, groups.values())),
          'matched links', sum(len(ctrl) for pairs in groups.values() for key,ctrl in pairs))
    if not groups:
        return
    coeff = weights(groups)
    observed = {}
    for k in coeff[1]:
        v,e,a,b = k
        fa, fb = ({f for t,f in days[v,e] if t == x} for x in (a,b))
        observed[k] = len(fa & fb)
    print('unique earlier pairs', len(observed), 'case pairs', len(coeff[0]))
    residual = {k:o-expected[k] for k,o in observed.items()}
    print('observed', fmt(score(coeff, observed)), 'expected', fmt(score(coeff, expected)))
    print('means', fmt(score(coeff, residual)))
    if trim or threshold > 1:
        return
    for u,d in sorted({(u,d) for u,d,v,e in groups}):
        sub = {k:g for k,g in groups.items() if k[:2] == (u,d)}
        print('target', u,d, sum(map(len, sub.values())), fmt(score(weights(sub), residual)))
    for unit in sorted({x for u,d,v,e in groups for x in [u,v]}):
        sub = {k:g for k,g in groups.items() if unit not in (k[0],k[2])}
        print('omit', unit, fmt(score(weights(sub), residual)))
    ranks(days, coeff, observed)


if __name__ == '__main__':
    for trim in (False, True):
        data = read(Path(sys.argv[1]), trim)
        for threshold in (1,2):
            run(data, trim, threshold)
