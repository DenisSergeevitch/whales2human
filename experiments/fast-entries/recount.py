"""Rebuild eligibility and source separation from S19A, sharing only pieces and flags."""

from bisect import bisect_left, bisect_right
from collections import defaultdict
from decimal import Decimal
from functools import cache
from itertools import accumulate, pairwise
from statistics import median


def _pulse(row):
    values = []
    for k in range(1, 41):
        field = row[f'IPI{k}'].strip()
        if field and field != 'NA':
            x = Decimal(field)
            if x.is_finite() and x > 0 and x != 65535:
                values.append(x)
    return median(values) if len(values) >= 3 else None


def _separated(a, p, b):
    if None in (a, p, b):
        return False
    limit = Decimal('.10') + Decimal('1e-12')
    return abs(a - p) <= limit < min(abs(a - b), abs(p - b))


def _line(call):
    return call.line if call is not None else None


def recount(pieces, raw, rows, expected):
    remaining = {r.a.line: r for r in rows}
    assert len(remaining) == len(rows), 'duplicate comparison'
    classifications = {}

    @cache
    def pulse(line):
        return _pulse(raw[line]) if line is not None else None

    for piece in pieces:
        ordered = sorted((Decimal(raw[c.line]['TsTo']), c.line) for c in piece)
        starts, lines = zip(*ordered)
        ends = [t + Decimal(raw[n]['Duration']) for t, n in ordered]
        last_end = list(accumulate(ends, max))
        forms = [raw[n]['guy_coda_type'].strip() for n in lines]
        bad = {c.line for c in piece if c.bad}
        roles = defaultdict(list)
        for i, n in enumerate(lines):
            roles[raw[n]['Whale']].append(i)
        previous = {i: j for indices in roles.values() for j, i in pairwise(indices)}
        wearer = roles['1']

        def exclusion(j, t):
            if j is None:
                return 'absent'
            if lines[j] in bad:
                return 'flagged'
            if starts[j] < t - 30:
                return 'old'
            if ends[j] >= t:
                return 'unfinished'

        for i, (t, n) in enumerate(ordered):
            if n in bad:
                continue
            j = previous.get(i)
            why = exclusion(j, t)
            if not why and forms[j] == '10i':
                why = 'continuation'
            if forms[i] == '10i':
                classifications[n] = why or 'entry'
            if why:
                continue

            assert n in remaining, ('missing comparison', n)
            r = remaining.pop(n)
            kind = 'entry' if forms[i] == '10i' else 'control' if forms[i] == forms[j] else 'other'
            assert (r.p.line, r.kind) == (lines[j], kind), n
            # Adjacent in the role index: every strictly intervening start is another role.
            lo = bisect_right(starts, starts[j], j + 1, i)
            hi = bisect_left(starts, t, lo, i)
            assert _line(r.intervene) == (lines[hi - 1] if lo < hi else None), n
            assert r.fast_between == any(forms[k] == '10i' for k in range(lo, hi)), n
            earlier = i > 0 and last_end[i - 1] >= t
            later = i + 1 < len(lines) and starts[i + 1] <= ends[i]
            assert r.overlap == (earlier or later), n

            anchor = None
            if raw[n]['Whale'] != '1':
                pos = bisect_left(wearer, t, key=starts.__getitem__)
                if pos and not exclusion(wearer[pos - 1], t):
                    anchor = lines[wearer[pos - 1]]
                separated = _separated(pulse(n), pulse(lines[j]), pulse(anchor))
                assert (r.status == 'separated') == separated, n
            assert _line(r.b) == anchor, n

    assert not remaining, ('extra comparisons', list(remaining))
    assert classifications == expected, classifications.items() ^ expected.items()
