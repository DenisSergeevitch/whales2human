"""Rebuild the input table of T-2799 from GBIF's open interface and check its SHA-256.

  python3 -I fetch.py OUTFILE        (standard library only, 28 requests, 4.7 MB)

Dataset key 3855e887-6d48-43a5-ac36-59efa6e18d7d (doi 10.82144/7629ad4a), whole dataset, no other filter.
Pages of 300 rows from offset 0, kept in the order in which GBIF returns them. Of each row the twelve fields below,
in this order, a missing one as null, written with json.dumps at its defaults (ASCII, ", " and ": "), one row per line.
"""
import sys, json, time, hashlib, urllib.request as u

KEY = '3855e887-6d48-43a5-ac36-59efa6e18d7d'
FIELDS = ('occurrenceID', 'eventDate', 'decimalLatitude', 'decimalLongitude', 'individualCount', 'organismID',
          'sex', 'lifeStage', 'occurrenceRemarks', 'recordedBy', 'countryCode', 'key')
WANT = '86f896f9e837dda7a833312d5f5e745e55f45c1bd0d23916bda64f34e6996dea'

def page(o):
    q = u.Request(f'https://api.gbif.org/v1/occurrence/search?datasetKey={KEY}&limit=300&offset={o}', headers={'User-Agent': 'research-script'})
    for k in range(5):
        try: return json.load(u.urlopen(q, timeout=90))
        except OSError:
            if k == 4: raise
            time.sleep(5)

o = n = 0; h = hashlib.sha256()
with open(sys.argv[1], 'wb') as f:
    while True:
        d = page(o)
        for r in d['results']:
            b = (json.dumps({k: r.get(k) for k in FIELDS})+'\n').encode(); f.write(b); h.update(b); n += 1
        o += 300
        if d['endOfRecords']: break
print('rows', n, 'of', d['count'], '| SHA-256', h.hexdigest(), '|', 'same file as in the plan' if h.hexdigest() == WANT else 'NOT the file of the plan')
