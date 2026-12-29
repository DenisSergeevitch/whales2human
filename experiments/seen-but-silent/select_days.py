"""How the station-days and clips were chosen. No packages.
python3 -I select_days.py clips   offline: picks the 500 clips again from candidates.csv
python3 -I select_days.py days    asks the open NOAA bucket and GBIF again and compares with days.csv and pilot.csv"""
import csv, collections, datetime, json, math, pathlib, re, sys, urllib.parse, urllib.request
H = pathlib.Path(__file__).parent; rows = lambda f: list(csv.DictReader(open(H/f)))
def clips():
    by = collections.defaultdict(list)
    for r in rows('candidates.csv'):
        if float(r['score']) >= .9 or r['live_rule'] == '1': by[r['station'], r['day']].append(r)
    pick = {(r['station'], r['start_utc']) for v in by.values() for r in sorted(v, key=lambda r: -float(r['score']))[:2]}
    read = {(r['station'], r['start_utc']) for r in rows('clips.csv')}
    late = [r for f in ('candidates.csv', 'clips.csv') for r in rows(f) if r['start_utc'][:10] != r['day']]
    print('picked', len(pick), '| read', len(read), '| same', pick == read, '| clips dated on another UTC day', len(late))
def get(u, **q): return urllib.request.urlopen(u + ('?' + urllib.parse.urlencode(q, doseq=True) if q else ''), timeout=60).read()
G = 'https://storage.googleapis.com/'; PLACE = {'MB01': (36.80, -121.98), 'MB02': (36.65, -121.91)}
def table(st):
    y = {}
    o = json.loads(get(G + 'storage/v1/b/noaa-passive-bioacoustic/o', prefix=f'sanctsound/products/detections/{st.lower()}/', maxResults=1000, fields='nextPageToken,items(name)'))
    assert 'nextPageToken' not in o
    for i in o['items']:
        if re.search(r'humpbackwhale_1d.*\.csv$', i['name']):
            for r in csv.reader(get(G + 'noaa-passive-bioacoustic/' + urllib.parse.quote(i['name'])).decode('utf-8-sig').splitlines()[1:]):
                if r and r[-1].strip(): y[r[0][:10]] = max(y.get(r[0][:10], 0), float(r[-1]))
    return y
def seen(st):
    la, lo = PLACE[st]; dl = .2/math.cos(math.radians(la)); D = set()
    for year in (2019, 2020, 2021):
        for month in (5, 6, 7, 8):
            o = 0
            while True:
                j = json.loads(get('https://api.gbif.org/v1/occurrence/search', taxonKey=733, hasCoordinate='true', year=year, month=month, decimalLatitude=f'{la-.2:.3f},{la+.2:.3f}', decimalLongitude=f'{lo-dl:.3f},{lo+dl:.3f}', limit=300, offset=o, basisOfRecord=['HUMAN_OBSERVATION', 'OBSERVATION', 'OCCURRENCE']))
                for r in j['results']:
                    a, b = r['decimalLatitude'], r['decimalLongitude']; dec = lambda v: len(str(v).partition('.')[2])
                    if r.get('species') != 'Megaptera novaeangliae' or dec(a) < 2 or dec(b) < 2 or len(r.get('eventDate', '')) < 10: continue
                    if r.get('datasetName', '').startswith('iNat') and (r.get('informationWithheld') or (r.get('coordinateUncertaintyInMeters') or 0) > 1e4): continue
                    p, q = math.radians(a), math.radians(la)
                    km = 12742*math.asin(math.sqrt(math.sin((p-q)/2)**2 + math.cos(p)*math.cos(q)*math.sin(math.radians(b-lo)/2)**2))
                    if km <= 20: D.add(r['eventDate'][:10])
                o += 300
                if j['endOfRecords']: break
    return D
def days():
    ours = {(r['station'], r['day']): r['group'] for f in ('days.csv', 'pilot.csv') for r in rows(f) if r['group'] != 'control'}; now = {}
    for st in PLACE:
        y = table(st)
        for d in seen(st):
            if d in y: now[st, d] = 'heard' if y[d] > 0 else 'silent'
    print('chosen by us', collections.Counter(ours.values()), '| by the same rules today', collections.Counter(now.values()))
    print('same day and group', sum(now.get(k) == v for k, v in ours.items()), '| only ours', sorted(k for k in ours if k not in now), '| only today', sorted(k for k in now if k not in ours), '| other group', [k for k in ours if k in now and now[k] != ours[k]])
if __name__ == '__main__': {'clips': clips, 'days': days}[sys.argv[1]]()
