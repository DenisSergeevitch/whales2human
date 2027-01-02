"""Group repeated decisions without disclosing call identifiers."""
from itertools import product
from pathlib import Path
import runpy
import sys

both = runpy.run_path(str(Path(__file__).with_name('both.py')))
rows, refs = both['near']['catalog'](Path(sys.argv[1]))
ledger = dict(refs)
ledger.update((b, a) for a, b in refs)
assert len(ledger) == 2*len(refs)
print('day query hidden issues queries edges offers listed_offers rival_links_passing')
for day in both['near']['clock']:
    hits = both['edges'](rows, day, 3)
    all_edges = set()
    for side, hidden in product((0, 1), repeat=2):
        bad = []
        for (s, query, i, j), pool in hits.items():
            if side != s or query not in ledger:
                continue
            choices = pool-{ledger[query]} if hidden else pool
            if len(choices) == 1 and ledger[query] not in choices:
                offer, = choices
                passed = ledger.get(offer) in hits.get((1-side, offer, i, j), set())
                bad.append((query, offer, passed))
                all_edges.add((query, offer) if not side else (offer, query))
        offers = {o for q, o, ok in bad}
        print(day, 'AB'[side], hidden, len(bad), len({q for q, o, ok in bad}),
              len({(q, o) for q, o, ok in bad}), len(offers), len(offers & ledger.keys()),
              sum(ok for q, o, ok in bad))
    print(day, 'distinct edges across conditions', len(all_edges))
