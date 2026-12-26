"""Fetch the sperm whales of the 41 ship surveys in surveys.csv from the public GBIF interface (no login, a minute).
Standard library only.  python3 -I fetch_ships.py SHIPS.jsonl

The study read a copy of 24 December 2026 (inputs.sha256) that also holds other surveys, which hours.py skips. So a new file
has another checksum. GBIF serves the tables live: the counts can change."""
import csv, json, pathlib, sys, time, urllib.request

here = pathlib.Path(__file__).resolve().parent
with open(here / 'surveys.csv', encoding='utf-8') as f: keys = [r['gbif_dataset'] for r in csv.DictReader(f)]
total = 0
with open(sys.argv[1], 'w', encoding='utf-8') as out:
    for k in keys:
        at = 0
        while True:
            url = f'https://api.gbif.org/v1/occurrence/search?datasetKey={k}&taxonKey=8123917&limit=300&offset={at}'
            with urllib.request.urlopen(url, timeout=90) as r: d = json.load(r)
            for x in d['results']:
                out.write(json.dumps(dict(ds=k, t=x.get('eventDate') or '', lat=x.get('decimalLatitude'), lon=x.get('decimalLongitude'), n=x.get('individualCount'))) + '\n')
                total += 1
            at += 300; time.sleep(.2)
            if d['endOfRecords']: break
print(len(keys), 'surveys,', total, 'rows')
