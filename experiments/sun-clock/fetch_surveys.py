"""Fetch the whales and dolphins of the 41 ship surveys named in stated.csv from the public GBIF interface (no login).

  python3 -I fetch_surveys.py OUT.jsonl [first letters of one dataset key]

One line per sighting: survey, id, time as written, place, order. The study read a copy of 24 December 2026 that also holds birds and fish.
"""
import csv, json, os, sys, time, urllib.request

keys = [r['gbif_dataset'] for r in csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stated.csv')))]
with open(sys.argv[1], 'w') as f:
    for k in keys:
        if len(sys.argv) > 2 and not k.startswith(sys.argv[2]): continue
        o = 0
        while True:
            d = json.load(urllib.request.urlopen(f'https://api.gbif.org/v1/occurrence/search?datasetKey={k}&taxonKey=733&limit=300&offset={o}', timeout=120))
            for r in d['results']:
                if r.get('decimalLatitude') is not None: print(json.dumps(dict(ds=k, id=r['key'], t=r.get('eventDate'), lat=r['decimalLatitude'], lon=r['decimalLongitude'], order='Cetacea')), file=f)
            o += 300; time.sleep(.3)
            if d['endOfRecords']: break
        print(k, d['count'], flush=True)
