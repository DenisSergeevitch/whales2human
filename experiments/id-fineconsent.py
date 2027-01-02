"""Strict agreement on frozen #2540 fractional decisions."""
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

here = Path(__file__).resolve().parent
path = here / 'id-finepolicy-slots.csv'
assert sha256(path.read_bytes()).hexdigest() == '3980a63a9b7b9465bd0af6d5c5312922b1e14f8163886ffadd0b5f6a9a9e0ffe'
rules = ['high_high', 'high_low', 'low_high', 'low_low', 'residual']
slots = defaultdict(dict)
with path.open() as stream:
    for row in csv.DictReader(stream):
        key = tuple(row[k] for k in ('panel', 'day', 'clip', 'pair'))
        assert row['policy'] not in slots[key]
        slots[key][row['policy']] = row

groups = defaultdict(list)
errors = []
for (panel, day, clip, pair), rows in slots.items():
    assert set(rows) == set(rules + ['original'])
    orig = rows['original']
    assert all(orig[k] == rows['high_high'][k] for k in ('offer','limit','winner','distance'))
    offers = {p: rows[p]['offer'] for p in rules}
    retained = orig['offer'] if len(set(offers.values())) == 1 else ''
    assert len({r['truth'] for r in rows.values()}) == 1
    truth = orig['truth']
    if any(v and v != truth for v in offers.values()):
        errors.append(dict(panel=panel, day=day, clip=clip, pair=pair, truth=truth,
                           original=orig['offer'], **offers, consent=retained))
    for rule, offer in [('original', orig['offer']), ('consent', retained)]:
        status = 'hold' if not offer else 'hit' if offer == truth else 'error'
        for d, c in [('all','all'), (day,'all'), (day,clip)]:
            groups[panel, d, c, rule].append((clip, status))

summary = []
for (panel, day, clip, rule), values in groups.items():
    counts = Counter(s for c,s in values)
    hits = Counter(c for c,s in values if s == 'hit')
    top = max(hits.values(), default=0)
    summary.append(dict(panel=panel, day=day, clip=clip, rule=rule, slots=len(values),
                        issued_clips=len({c for c,s in values if s != 'hold'}),
                        hits=counts['hit'], errors=counts['error'], holds=counts['hold'],
                        top_hit_clips=' '.join(sorted(c for c in hits if hits[c]==top)), top_hits=top))
assert len(slots) == 1753 + 34
for suffix, records in [('summary',summary), ('errors',errors)]:
    with (here / f'id-fineconsent-{suffix}.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=records[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)
