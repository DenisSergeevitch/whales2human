"""FLAC header rate and length against the Watkins catalogue, by HTTP range request.

usage: python3 -I headers.py D O [--all] [--threads N]

Reads D/raw-source.csv (the catalogue of the Internet Archive item wmmsdb; SHA-256 checked),
selects the sperm whale cuts recorded off Dominica (or every catalogue row with --all), fetches
only the first kilobyte of each FLAC from archive.org and parses its STREAMINFO block (sample
rate, channels, total frames). No audio is downloaded. Each cut gets one class:

  ok                      header rate = catalogue rate, frames / rate = catalogue duration
  RATE_AMBIGUOUS          rates differ, and the duration fits both rates (too short to decide)
  HEADER_RATE_WRONG       rates differ, frames / catalogue rate = catalogue duration, header rate does not fit
  CAT_RATE_AGGREGATE      rates differ, frames / header rate = catalogue duration, catalogue rate = 2 or 4 x header
  CAT_RATE_WRONG          rates differ, frames / header rate = catalogue duration, other catalogue rate
  CAT_DUR_x4/3            rates equal, catalogue duration = 4/3 x frames / rate
  CAT_DUR_near_x4/3       Kay rate, as above within 15 ms but outside the rounding tolerance
  CAT_DUR_other           rates equal, durations differ otherwise
  RATE_AND_DUR_DIFFER     neither reading fits
  no_catalogue_values     catalogue rate or duration empty
  no_file / fetch_error   no FLAC in the item, or the request failed

Tolerance: |duration - catalogue| <= 1.5 ms + 10 ppm (5.1 ms if the catalogue gives 2 decimals).
Writes O/headers_<set>.csv (one row per cut; local only, it contains catalogue values that the
WHOI terms forbid reposting) and prints class counts, every rate mismatch by class and (header,
catalogue) rate with its cut numbers, the spread of the 4/3 ratio, and per-tape counts and locator
lists for the Dominica set.
"""
import collections
import concurrent.futures as cf
import csv
import hashlib
import os
import struct
import sys
import time
import urllib.error
import urllib.request

CAT_SHA256 = '55cacbcdf3aa94fb461f2e83761def8198f5bdb8f8b914f4d3aa5a45f1d84570'
BASE = 'https://archive.org/download/wmmsdb/'
KAY = (320, 640, 1280, 2560, 5120, 10240, 20480, 40960, 81920)   # Kay DSP Sona-Graph rates
RATE_CLASSES = ('RATE_AMBIGUOUS', 'HEADER_RATE_WRONG', 'CAT_RATE_AGGREGATE', 'CAT_RATE_WRONG', 'RATE_AND_DUR_DIFFER')


def secs(s):
    s = s.strip().split('|')[0].strip()
    if not s:
        return None, 0
    try:
        v = 0.0
        for x in s.split(':'):
            v = v * 60 + float(x)
    except ValueError:
        return None, 0
    dec = len(s.rsplit('.', 1)[1]) if '.' in s else 0
    return v, dec


def rate(s):
    s = s.replace(',', '').strip().split('|')[0].strip()
    try:
        return int(float(s))
    except ValueError:
        return None


def dominica(r):
    return 'Physeter' in r['GS'] and ('Dominica' in r['GB'] or 'DOMINICA' in r['GB'] or 'Roseau' in r['GB']
                                      or r['GC'].startswith('N15'))


def get(url, a, b):
    req = urllib.request.Request(url, headers={'Range': f'bytes={a}-{b}', 'User-Agent': 'whales2human-replay/1.0'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read(b - a + 1)


def streaminfo(rn):
    url = BASE + rn + '.flac'; err = ''
    for attempt in range(4):
        try:
            buf = get(url, 0, 1023); off = 0
            if buf[:3] == b'ID3':
                sz = buf[6:10]; off = 10 + ((sz[0] << 21) | (sz[1] << 14) | (sz[2] << 7) | sz[3])
                buf = get(url, off, off + 1023); off = 0
            if buf[:4] != b'fLaC':
                return dict(err='no fLaC magic')
            if buf[4] & 0x7f != 0 or int.from_bytes(buf[5:8], 'big') != 34:
                return dict(err='first block is not STREAMINFO')
            x = int.from_bytes(buf[18:26], 'big')
            return dict(hdr_sr=x >> 44, ch=((x >> 41) & 7) + 1, frames=x & ((1 << 36) - 1), err='')
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return dict(err='no_file')
            err = repr(e)[:100]
        except Exception as e:  # network: retry
            err = repr(e)[:100]
        time.sleep(2 + 3 * attempt)
    return dict(err=err)


def classify(cs, dec, csr, hs, fr):
    if cs is None or csr is None:
        return 'no_catalogue_values'
    tol = (0.0051 if dec == 2 else 0.0015) + 1e-5 * cs
    hd = fr / hs
    if hs == csr:
        if abs(hd - cs) <= tol:
            return 'ok'
        if abs(cs - hd * 4 / 3) <= tol:
            return 'CAT_DUR_x4/3'
        if hs in KAY and abs(cs - hd * 4 / 3) <= 0.015:
            return 'CAT_DUR_near_x4/3'
        return 'CAT_DUR_other'
    fits_cat, fits_hdr = abs(fr / csr - cs) <= tol, abs(hd - cs) <= tol
    if fits_cat and fits_hdr:
        return 'RATE_AMBIGUOUS'
    if fits_cat:
        return 'HEADER_RATE_WRONG'
    if fits_hdr:
        return 'CAT_RATE_AGGREGATE' if csr in (2 * hs, 4 * hs) else 'CAT_RATE_WRONG'
    return 'RATE_AND_DUR_DIFFER'


def main(argv):
    D, O = argv[1], argv[2]
    full = '--all' in argv
    nthr = int(argv[argv.index('--threads') + 1]) if '--threads' in argv else 8
    cat = os.path.join(D, 'raw-source.csv')
    if hashlib.sha256(open(cat, 'rb').read()).hexdigest() != CAT_SHA256:
        raise SystemExit('raw-source.csv differs from the pinned SHA-256')
    rows = [r for r in csv.DictReader(open(cat, encoding='latin-1')) if full or dominica(r)]
    print('catalogue rows selected', len(rows), flush=True)
    t0 = time.time()
    with cf.ThreadPoolExecutor(nthr) as ex:
        info = list(ex.map(lambda r: streaminfo(r['RN']), rows))
    out = []
    for r, si in zip(rows, info):
        cs, dec = secs(r['CS']); csr = rate(r['SR'])
        d = dict(RN=r['RN'], tape=r['RN'][:5], cat_sr=csr, cat_dur=cs, hdr_sr=si.get('hdr_sr', ''),
                 ch=si.get('ch', ''), frames=si.get('frames', ''), cls='')
        if si['err']:
            d['cls'] = 'no_file' if si['err'] == 'no_file' else 'fetch_error'
        else:
            d['cls'] = classify(cs, dec, csr, si['hdr_sr'], si['frames'])
        out.append(d)
    name = 'all' if full else 'dominica'
    os.makedirs(O, exist_ok=True)
    with open(os.path.join(O, f'headers_{name}.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    cnt = collections.Counter(d['cls'] for d in out)
    print('fetched in', round(time.time() - t0), 's', file=sys.stderr)
    print('classes', ' '.join(f'{k}={v}' for k, v in sorted(cnt.items())))
    flac = [d for d in out if d['cls'] not in ('no_file', 'fetch_error')]
    print('flacs read', len(flac), 'fetch errors', cnt['fetch_error'], 'no file', cnt['no_file'])
    wrong = collections.Counter((d['hdr_sr'], d['cat_sr']) for d in out if d['cls'] == 'HEADER_RATE_WRONG')
    print('header rate wrong (header, catalogue): count', dict(wrong))
    for d in out:
        if d['cls'] == 'HEADER_RATE_WRONG':
            print('  HEADER_RATE_WRONG', d['RN'], 'header', d['hdr_sr'], 'catalogue rate', d['cat_sr'])
    mism = collections.defaultdict(list)
    for d in out:
        if d['cls'] in RATE_CLASSES:
            mism[(d['cls'], d['hdr_sr'], d['cat_sr'])].append(d['RN'])
    print('rate mismatches (header rate differs from catalogue rate):', sum(len(v) for v in mism.values()))
    for (c, h, k), rns in sorted(mism.items()):
        print(f'  {c} header {h} catalogue {k}: {len(rns)}:', ' '.join(rns))
    kay = [d for d in flac if d['hdr_sr'] in KAY]
    kx = collections.Counter(d['hdr_sr'] for d in kay if d['cls'] == 'CAT_DUR_x4/3')
    ka = collections.Counter(d['hdr_sr'] for d in kay)
    print('Kay-rate cuts', len(kay), 'catalogue duration 4/3 x file', sum(kx.values()),
          'by rate', ' '.join(f'{k}:{kx[k]}/{ka[k]}' for k in sorted(ka)))
    other = collections.Counter(d['hdr_sr'] for d in out if d['cls'] == 'CAT_DUR_x4/3' and d['hdr_sr'] not in KAY)
    print('4/3 at other header rates', sum(other.values()), dict(sorted(other.items())))
    rat = sorted(d['cat_dur'] / (d['frames'] / d['hdr_sr']) for d in out if d['cls'] == 'CAT_DUR_x4/3'
                 and d['frames'] / d['hdr_sr'] >= 1.0)
    if rat:
        print('4/3 files of at least 1 s:', len(rat), 'catalogue/file %.4f-%.4f, median %.5f'
              % (rat[0], rat[-1], rat[len(rat) // 2]))
    if not full:
        by = collections.defaultdict(collections.Counter)
        for d in out:
            by[d['tape']][d['cls']] += 1
        for t in sorted(by):
            n = sum(by[t].values())
            rest = ', '.join(f'{k} {v}' for k, v in sorted(by[t].items()) if k != 'ok')
            print(f'tape {t} cuts {n} ok {by[t]["ok"]}' + (f' | {rest}' if rest else ''))
        for c in ('CAT_DUR_x4/3', 'CAT_DUR_near_x4/3', 'CAT_DUR_other', 'no_catalogue_values', 'no_file'):
            rns = [d['RN'] for d in out if d['cls'] == c]
            if rns:
                print(f'list {c} ({len(rns)}):', ' '.join(rns))
    return 1 if cnt['fetch_error'] else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
