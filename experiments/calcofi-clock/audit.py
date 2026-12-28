"""Check dates and native sample spans, never infer a whale from a channel."""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import datetime, timedelta
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import quote, urlencode

ROOT = 'https://storage.googleapis.com/'
BUCKET = 'noaa-passive-bioacoustic'
VISUAL = ('https://raw.githubusercontent.com/MarineBioAcousticsRC/'
          'CalCOFI_visual_survey_data_2004_2025/991ffdbd3596dd9738d8a6059bdd9b2ef85497b4/')
INPUTS = {
    'CalCOFI_visual_survey_metadata_2005-2025.csv':
        'd87abd969fc6b2092b49c179b04a3ec1502f6d9306ebbf572b66684966add8cf',
    'CalCOFI_cetacean_sightings_on_effort_2004-2025.csv':
        'ecff58d86d80539e7ec28bfad7251a682861aa322014055cd1b27c5fe3a14811',
}
CRUISES = ('0903jd 0907m2 1001nh 1008nh 1011nh 1101nh 1104sh 1108nh '
           '1202nh 1207sh 1210nh 1301sh 2107sr').split()
DAY = timedelta(days=1)
MIN = timedelta(minutes=1)
EVENTS = {'SB', 'SP', 'SE', 'SB/SE'}


def fetch(url, *args):
    return subprocess.check_output(['curl', '-fsSL', '--retry', '3', '--max-time', '60',
                                    *args, url])


def inventory(cache, cruise):
    file = cache / ('swal_' + cruise)
    if not file.exists():
        rows = []
        params = dict(prefix=f'mbarc_calcofi/audio/swal_{cruise}/',
                      fields='items(name,size,generation,md5Hash),nextPageToken')
        while True:
            page = json.loads(fetch(ROOT + 'storage/v1/b/' + BUCKET + '/o?' + urlencode(params)))
            rows.extend(page['items'])
            if 'nextPageToken' not in page:
                break
            params['pageToken'] = page['nextPageToken']
        file.write_text(json.dumps(rows))
    return json.loads(file.read_text())


def header_path(cache, name):
    return cache / (sha256(name.encode()).hexdigest() + '.hdr')


def header(cache, item):
    name = item['name']
    file = header_path(cache, name)
    if not file.exists():
        url = ROOT + BUCKET + '/' + quote(name) + '?generation=' + item['generation']
        data = fetch(url, '--range', '0-41', '--max-filesize', '42')
        if len(data) != 42:
            raise ValueError(name)
        file.write_bytes(data)
    raw = file.read_bytes()
    if len(raw) != 42 or raw[:4] != b'fLaC' or raw[4] & 127 or raw[5:8] != b'\x00\x00"':
        raise ValueError(name)
    bits = int.from_bytes(raw[18:26], 'big')
    return bits >> 44, ((bits >> 41) & 7) + 1, bits % (1 << 36)


def visual(cache):
    tracks = defaultdict(set)
    probes = []
    for index, (name, digest) in enumerate(INPUTS.items()):
        file = cache / name
        if not file.exists():
            file.write_bytes(fetch(VISUAL + name))
        if sha256(file.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        with file.open(encoding='utf-8', newline='') as stream:
            rows = list(csv.DictReader(stream))
        counts = Counter()
        for row in rows:
            species = {v.strip().upper() for k, v in row.items() if k.startswith('Species')}
            pm = 'PM' in species
            event = row.get('Event Code', 'effort')
            if not pm and (event not in EVENTS or species - {'', 'NA'}):
                continue
            if pm:
                counts[event] += 1
            local = datetime.fromisoformat(row.get('Date/Time (local)') or row['Date_Time_Local_'])
            offset = -float(row['UTC_offset_h']) if index else float(row['GMT Diff'])
            derived = local + timedelta(hours=offset)
            utc = datetime.fromisoformat(row['Date/Time (GMT)']) if row.get('Date/Time (GMT)') else derived
            if pm and utc != derived:
                print('clock mismatch', row['Cruise'], derived, utc)
            number = row.get('Sighting No.', '').strip()
            key = row['Cruise'], local.date(), number
            if event in EVENTS and number not in ('', 'NA'):
                tracks[key].add(utc)
            if pm:
                probes.append((index, utc, local, event, key))
        print(name, len(rows), counts)
    return tracks, probes


def shifts(utc, local):
    return utc, local, utc-DAY, utc+DAY, utc-60*MIN, utc+60*MIN


def coverage(t, intervals):
    near = [(a, b, cruise) for a, b, cruise, _ in intervals if t-DAY <= a <= t+MIN]
    point = any(a <= t < b for a, b, _ in near)
    full = any(a <= t-MIN and b >= t+MIN for a, b, _ in near)
    reach = defaultdict(lambda: t-MIN)
    for a, b, cruise in near:
        if a <= reach[cruise]:
            reach[cruise] = max(reach[cruise], b)
    return point, full, any(end >= t+MIN for end in reach.values())


def report(probes, tracks, dates, intervals):
    labels = ['UTC', 'local', '-24h', '+24h', '-1h', '+1h']
    print('clock rows day point full union triple joint')
    for j, label in enumerate(labels):
        by_day = defaultdict(Counter)
        keys = set()
        for utc, local, event, key in probes:
            t = shifts(utc, local)[j]
            triple = False
            if event in EVENTS:
                keys.add(key)
                times = tracks[key]
                triple = (any(utc-MIN <= v < utc for v in times)
                          and any(utc < v <= utc+MIN for v in times))
            point, full, union = coverage(t, intervals)
            by_day[t.date()].update(rows=1, day=t.date() in dates, point=point, full=full,
                                    union=union, triple=triple, joint=full and triple)
            if point and not j:
                for a, b, _, name in intervals:
                    if a <= t < b:
                        print('hit', t, event, key[-1], Path(name).name, a, b)
        total = Counter()
        for d, counts in sorted(by_day.items()):
            if not j and (counts['day'] or counts['point'] or counts['triple']):
                print(d, *map(int, counts.values()))
            total.update(counts)
        print(label, *total.values())
        if not j:
            print('dates, shared dates', len(by_day), len(by_day.keys() & dates))
            if keys:
                print('distinct times per sighting key', Counter(len(tracks[k]) for k in keys))
                for k in sorted(keys):
                    if len(tracks[k]) > 2:
                        print('longer sighting', k, *sorted(tracks[k]))


def main(cache):
    cache.mkdir(exist_ok=True, parents=True)
    tracks, probes = visual(cache)
    times = {t for _, utc, local, _, _ in probes for t in shifts(utc, local)}
    files = []
    for cruise in CRUISES:
        for item in inventory(cache, cruise):
            name = Path(item['name']).name
            if not name.lower().endswith('.flac'):
                continue
            stamp = re.search(r'(?:20)?(\d{6})[-_](\d{6})(?!\d)', name)
            start = datetime.strptime('20' + ''.join(stamp.groups()), '%Y%m%d%H%M%S')
            files.append((start, cruise, item))
    manifest = sorted((item for _, _, item in files), key=lambda x: x['name'])
    digest = sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest()
    if digest != 'a0223e92ef2402dd5520309d24f6c97cb2ca408b2be3bdf21437f31b39787047':
        raise ValueError('FLAC list or generations changed')
    dates = {start.date() for start, _, _ in files}
    needed = [f for f in files if any(t-DAY <= f[0] <= t+MIN for t in times)]
    print('files, dates, needed', len(files), len(dates), len(needed), flush=True)
    with ThreadPoolExecutor(6) as pool:
        headers = list(pool.map(lambda f: header(cache, f[2]), needed))
    paths = sorted(header_path(cache, item['name']) for _, _, item in needed)
    digest = sha256(b''.join(p.read_bytes() for p in paths)).hexdigest()
    if digest != '8f2400e92c94e9cd649d0e35bc35c6e44c02d2bc5998c509db84b4b1bf07d97e':
        raise ValueError('changed header set')
    print(Counter((rate, channels) for rate, channels, _ in headers))
    intervals = []
    for (start, cruise, item), (rate, channels, samples) in zip(needed, headers):
        if not samples or not rate:
            print('unknown duration', item['name'])
        elif channels >= 2:
            intervals.append((start, start+timedelta(seconds=samples/rate), cruise, item['name']))
    intervals.sort()
    print("sighting events only")
    report([p[1:] for p in probes if p[3] in EVENTS], tracks, dates, intervals)
    for i in [0, 1]:
        print('full log' if not i else 'on effort')
        report([p[1:] for p in probes if p[0] == i], tracks, dates, intervals)


if __name__ == '__main__':
    main(Path(sys.argv[1]))
