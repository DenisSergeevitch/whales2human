"""Post-score denominator and repertoire checks. See selection-plan.md."""

from collections import Counter, defaultdict

from events import OTHER, TYPES


def _eligible(pieces, bad):
    # Deliberately never read Y's type or click count in this screen.
    for piece in pieces:
        last = {}
        for i, y in enumerate(piece):
            h = last.get(y.role)
            last[y.role] = y
            if not h or y.t - h.t > 20 or h.kind == OTHER:
                continue
            a = piece[i-1]
            if (a.role != y.role and a.kind != OTHER and h.end < a.t and 0 < y.t - a.end <= 5
                    and not any(c.line in bad for c in (h, a, y))):
                yield h, a, y, piece, i


def _switch(piece, i, r, bad):
    a, h, y = r.a, r.h, r.y
    def before(c):
        return c.line not in bad and c.kind != OTHER and c.end < h.t and c.t >= h.t - 20

    prior = next((piece[k] for k in range(i - 2, -1, -1) if piece[k].role == a.role), None)
    last = TYPES[prior.kind] if prior and before(prior) else 'unknown'
    roles = {c.role for c in piece if c.kind == a.kind and before(c)}
    f = next((piece[k] for k in range(i + 1, len(piece)) if piece[k].role == a.role), None)
    reason = ('none' if not f else 'gap' if not 0 < f.t - y.end <= 5 else
              'untyped/suspect' if f.kind == OTHER or f.line in bad else 'kept')
    print(f'  Y {y.line} {TYPES[h.kind]}->{TYPES[y.kind]} roles_A,B={a.role},{y.role} run={r.run} '
          f'gaps={a.t-h.end:.4f},{y.t-a.end:.4f} last_A={last} '
          f'already_A={a.role in roles} already_B={y.role in roles} F={f.line if f else 0}:{reason}')


def selection(pieces, bad, rows, dialogues, day_block):
    print('\nPost-score check: same screens without a type requirement on Y')
    accepted = {r.y.line: r for r in rows}
    counts = defaultdict(Counter)
    nonfive = []
    other_accepted = 0
    repertoire = Counter()
    switches = []
    frequent = defaultdict(Counter)
    paired = Counter()
    for h, a, y, piece, i in _eligible(pieces, bad):
        block = day_block[y.day]
        different = h.kind != a.kind
        n = int(dialogues[y.line]['nClicks'])
        category = ('accepted' if y.kind != OTHER else 'five' if n == 5 else 'short' if n < 5 else 'long')
        for key in ('all', block):
            counts[key][different, category] += 1
        if different and n != 5:
            nonfive.append(y.line)
        if y.kind == OTHER:
            continue
        r = accepted.pop(y.line)
        assert (r.h, r.a) == (h, a)
        if r.f:
            paired[a.kind == r.f.kind, y.kind == h.kind] += 1
        if different:
            other_accepted += y.kind not in (h.kind, a.kind)
            others = [c for c in piece if c != y and c.line not in bad and c.kind not in (OTHER, h.kind, a.kind)]
            recent = [c for c in others if c.end < y.t and y.t - c.t <= 20]
            repertoire['piece'] += bool(others)
            repertoire['recent'] += bool(recent)
            repertoire['own'] += any(c.role == y.role for c in recent)
            if y.kind == a.kind:
                switches.append((piece, i, r))
        if TYPES[h.kind] == '5R2':
            for key in ('all', block):
                frequent[key][TYPES[a.kind] == '1+1+3', TYPES[y.kind] == '1+1+3'] += 1
    assert not accepted
    print('  block: H=A and H!=A [accepted, untyped five, <5, >5]')
    for key, data in sorted(counts.items()):
        print(' ', key, *([data[d, k] for k in ('accepted', 'five', 'short', 'long')] for d in (False, True)))
    d = counts['all']
    lower = len(nonfive) + other_accepted
    print('  outside H,A given H!=A: lower, upper, denominator:', lower, lower + d[True, 'five'],
          sum(v for (different, _), v in d.items() if different))
    print('  non-five Y line:clicks on disagreement:', *(f"{i}:{dialogues[i]['nClicks']}" for i in nonfive))
    print('  other type in piece, recent, recent own:', *(repertoire[k] for k in ('piece', 'recent', 'own')))
    print('  direct paired recount (A=F, Y=H):', dict(paired))
    print('  H=5R2 switches to 1+1+3: with A=1+1+3, with another A')
    for key, data in sorted(frequent.items()):
        print(' ', key, *(f'{data[a, True]}/{data[a, False] + data[a, True]}' for a in (True, False)))
    print('  switches to A; gaps in seconds; earlier use in 20 s before H')
    for piece, i, row in switches:
        _switch(piece, i, row, bad)
