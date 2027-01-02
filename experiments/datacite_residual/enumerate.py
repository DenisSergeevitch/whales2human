"""Enumerate every DataCite dataset record matching the fixed toothed-whale + device query.

Reads every page with cursor pagination (no cap). Saves the raw pages under --raw
(outside the repository) and writes one compact JSON line per record to --out.

Usage: python3 -I enumerate.py --raw DIR --out records.jsonl
"""
import argparse
import datetime
import json
import os
import time
import urllib.parse
import urllib.request

TAXA = ['odontocete*', '"toothed whale*"', '"sperm whale*"', 'Physeter', 'narwhal*', 'Monodon',
        'beluga*', 'Delphinapterus', '"pilot whale*"', 'Globicephala', '"killer whale*"', 'orca',
        'orcas', 'Orcinus', '"false killer whale*"', 'Pseudorca', '"beaked whale*"', 'Ziphius',
        'Mesoplodon', 'Hyperoodon', 'Berardius', 'dolphin*', 'Tursiops', 'Stenella', 'Delphinus',
        'Grampus', 'Lagenorhynchus', 'Sotalia', 'Sousa', 'Cephalorhynchus', 'porpoise*', 'Phocoena',
        'Neophocaena', 'Kogia']
DEVICE = ['tag', 'tags', 'tagged', 'DTAG*', 'Acousonde*', 'biologg*', '"bio-logg*"', 'CATS',
          '"suction cup"', 'acceleromet*', '"dive profile*"', 'hydrophone*', 'array', 'arrays',
          'localization', 'localisation', '"animal-borne"']
QUERY = '(' + ' OR '.join(TAXA) + ') AND (' + ' OR '.join(DEVICE) + ')'
BASE = 'https://api.datacite.org/dois'


def get(url):
    for attempt in range(8):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'whales2human-data-screen/1.0'})
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except Exception as e:  # retry transient errors
            if attempt == 7:
                raise
            time.sleep(5 * (attempt + 1))


def compact(rec):
    a = rec['attributes']
    return {
        'doi': (a.get('doi') or rec['id']).lower(),
        'titles': [t.get('title', '') for t in a.get('titles') or []],
        'descriptions': [d.get('description', '') or '' for d in a.get('descriptions') or []],
        'subjects': [s.get('subject', '') for s in a.get('subjects') or []],
        'publisher': a.get('publisher') if isinstance(a.get('publisher'), str) else (a.get('publisher') or {}).get('name'),
        'year': a.get('publicationYear'),
        'url': a.get('url'),
        'rights': [r.get('rights') or r.get('rightsIdentifier') or r.get('rightsUri') for r in a.get('rightsList') or []],
        'related': [(r.get('relationType'), (r.get('relatedIdentifier') or '').lower()) for r in a.get('relatedIdentifiers') or []],
        'client': ((rec.get('relationships') or {}).get('client') or {}).get('data', {}).get('id'),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--raw', required=True)
    ap.add_argument('--out', required=True)
    args = ap.parse_args()
    os.makedirs(args.raw, exist_ok=True)
    started = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
    recs, passes, n_page = {}, [], 0
    total = None

    def save(body):
        nonlocal n_page
        n_page += 1
        with open(os.path.join(args.raw, 'page%04d.json' % n_page), 'wb') as f:
            f.write(body)
        return json.loads(body)

    def run_cursor(query, label):
        params = {'query': query, 'resource-type-id': 'dataset', 'page[size]': '1000', 'page[cursor]': '1'}
        url = BASE + '?' + urllib.parse.urlencode(params)
        got, tot = set(), None
        while url:
            d = save(get(url))
            tot = d['meta']['total'] if tot is None else tot
            for rec in d['data']:
                c = compact(rec)
                recs[c['doi']] = c
                got.add(c['doi'])
            url = (d.get('links') or {}).get('next') if d['data'] else None
        passes.append({'pass': label, 'api_total': tot, 'unique': len(got)})
        return tot

    def run_numbered(query, size, label):
        got, tot, n = set(), None, 0
        while True:
            n += 1
            params = {'query': query, 'resource-type-id': 'dataset', 'page[size]': str(size), 'page[number]': str(n)}
            d = save(get(BASE + '?' + urllib.parse.urlencode(params)))
            tot = d['meta']['total'] if tot is None else tot
            if not d['data']:
                break
            for rec in d['data']:
                c = compact(rec)
                recs[c['doi']] = c
                got.add(c['doi'])
            if n >= (d['meta'].get('totalPages') or 0):
                break
        passes.append({'pass': label, 'api_total': tot, 'unique': len(got)})

    # Pass A: cursor pagination of the full query (the plan's method).
    total = run_cursor(QUERY, 'A cursor, full query')
    # Dated note 2026-12-26 (settled while coding, before any record was screened): the API
    # returned 484 of a stated 657 by cursor and 549 by numbered pages of 200, with pages of
    # uneven length. So the enumeration is the union of passes A-C, and the gap to the stated
    # total is reported.
    # Pass B: numbered pages of 200 on the full query.
    run_numbered(QUERY, 200, 'B numbered 200, full query')
    # Pass C: one cursor query per taxon term (same device group).
    dev = '(' + ' OR '.join(DEVICE) + ')'
    for t in TAXA:
        run_cursor('(' + t + ') AND ' + dev, 'C taxon ' + t)
    tmp = args.out + '.tmp'
    with open(tmp, 'w') as f:
        for doi in sorted(recs):
            f.write(json.dumps(recs[doi], ensure_ascii=False) + '\n')
    os.replace(tmp, args.out)
    with open(args.out + '.meta.json', 'w') as f:
        json.dump({'query': QUERY, 'run_utc': started, 'api_total_full_query': total, 'pages': n_page,
                   'unique_records_union': len(recs), 'passes': passes}, f, indent=1)
    print('api_total', total, 'pages', n_page, 'union', len(recs))


if __name__ == '__main__':
    main()
