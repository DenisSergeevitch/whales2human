#!/usr/bin/env python3
"""Chosen after the score. The first sound file of each Hawaiian recording in NOAA's public archive, whose times are universal
("All recordings are collected in UTC", https://catalog.data.gov/dataset/pacific-islands-passive-acoustic-network-pipan-200-khz-data),
against the first hour of the same recording in the table. Only file names are read, no sound.

  python3 -I first_files.py INPUTS
"""
import csv, datetime as dt, json, re, sys, urllib.parse, urllib.request

B = 'https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?'
def ls(prefix, delimiter='/', n=1000): return json.load(urllib.request.urlopen(B + urllib.parse.urlencode(dict(prefix=prefix, maxResults=n, **({'delimiter': delimiter} if delimiter else {}))), timeout=90))
def first(prefix):
    """earliest time in the first names below a folder"""
    t = [dt.datetime.strptime(m[1] + m[2], '%y%m%d%H%M%S') for i in ls(prefix, None, 60).get('items', []) for m in [re.search(r'_(\d{6})_(\d{6})\.', i['name'])] if m]
    return min(t) if t else None

files = []
for top in ('pifsc/audio/pipan_200/', 'pifsc/audio/pipan_10/'):
    for p in ls(top).get('prefixes', []):
        if re.search(r'hawaii|kauai|kona|pearl|phr|manawai', p, re.I):
            for q in ls(p).get('prefixes', []):
                t = first(q)
                if t: files.append((t, q))
print('recordings with a first file name', len(files))
seen = {}
for s in ('Hawaii', 'Kauai', 'Manawai'):
    H = sorted({round(float(r[0]) * 24) for r in csv.reader(open(f'{sys.argv[1]}/ziegenhorn-2022-hawaii-hourly/{s}_allCounts.csv')) if r[0] != 'hours'})
    for a, b in zip([-99] + H, H):
        if b - a > 6:
            x = dt.datetime.fromordinal(b // 24 - 366) + dt.timedelta(hours=b % 24)
            near = [(abs((t - x).total_seconds()), t, q) for t, q in files if abs((t - x).total_seconds()) < 36 * 3600 and ('hawaii' in q.lower() or 'kona' in q.lower()) == (s == 'Hawaii')]
            if near: _, t, q = min(near); print(f'{s}: table {x:%Y-%m-%d %H:%M}, archive {t:%Y-%m-%d %H:%M:%S} {q.split("/")[-2]}: table minus archive {(x - t).total_seconds() / 3600:+.2f} h')
