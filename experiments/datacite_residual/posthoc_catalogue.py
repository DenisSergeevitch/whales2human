"""POST HOC, 2026-12-26, after the second review. Catalogue checks of the DataCite enumeration.

The frozen scripts (enumerate.py, residual.py) and their outputs are unchanged. This program asks:
1. Plurals: DataCite does not expand a wildcard inside quotes. How many dataset records does the plan's
   query miss when the plural (or full) form of every quoted wildcard term is added? One small query per
   added term, because the API can answer a large query with part of the records and a lower stated total.
   Each query is repeated until two complete replies agree (at most 8 tries). The union is used.
2. Type: how many records does the plan's query match without resource-type-id=dataset?
3. Recall: which DOI does Zenodo record 7991775 carry, and is that DOI one of the enumerated records?
   Are the toothed-whale deposits that merged studies of this repository already name (MERGED) enumerated,
   and if not, does their DataCite record hold any of the plan's device terms?
4. Licence: what do DataCite and the figshare API state for the two narwhal releases and the two
   two-tag dolphin datasets, and how often is the figshare licence field empty for the other figshare.com
   records of the residual?

Metadata only (DataCite, Zenodo and figshare public APIs). No data file is requested.
Step 1 saves the replies under --raw, outside the repository. Step 2 reads them and is deterministic.

  python3 -I posthoc_catalogue.py --raw RAW --fetch
  python3 -I posthoc_catalogue.py --raw RAW --records records.jsonl --out OUTDIR
"""
import argparse
import csv
import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from enumerate import DEVICE, QUERY, TAXA, compact  # noqa: E402  (this folder's enumerate.py)
from residual import EXCL, MOVE, SOUND, TWO, TWO_STRICT  # noqa: E402

TAXA_PLUS = ['"toothed whales"', '"sperm whales"', '"pilot whales"', '"killer whales"', '"false killer whales"',
             '"beaked whales"']
DEVICE_PLUS = ['"dive profiles"', '"bio-logger"', '"bio-loggers"', '"bio-logging"', '"bio-logged"']
ALL_T, ALL_D = ' OR '.join(TAXA + TAXA_PLUS), ' OR '.join(DEVICE + DEVICE_PLUS)
QUERIES = {'plan': QUERY}
QUERIES.update({'taxon%d' % i: '(%s) AND (%s)' % (t, ALL_D) for i, t in zip(range(1, 99), TAXA_PLUS)})
QUERIES.update({'device%d' % i: '(%s) AND (%s)' % (ALL_T, t) for i, t in zip(range(1, 99), DEVICE_PLUS)})
TRIES = 8
API = 'https://api.datacite.org/dois'
MERGED = {'10.5061/dryad.gqnk98sm0': 'beaked whales, #2629 and #2814', '10.5061/dryad.6rj64': 'pilot whales, #2629',
          '10.5061/dryad.vmcvdnd1x': "Risso's dolphins, #2629", '10.5061/dryad.000000046': 'narwhals, #2797'}
DEVICE_RE = re.compile(r'\b(?:tag|tags|tagged|dtag\w*|acousonde\w*|biologg\w*|bio-logg\w*|cats|suction cup|acceleromet\w*|'
                       r'dive profile\w*|hydrophone\w*|arrays?|locali[sz]ation|animal-borne)\b', re.I)
FOUR = ['6217754', '15050277', '16915687', '16920577']
TITLE_TW = re.compile(r'whale|dolphin(?!\s?fish)|porpoise|narwhal|beluga|orcinus|odontocet|cetacea|dtag|delphinid|'
                      r'tursiops', re.I)


def get(url, path):
    if os.path.exists(path):
        return json.load(open(path))
    for attempt in range(10):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'metadata-screen/1.0'})
            with urllib.request.urlopen(req, timeout=180) as r:
                body = r.read()
            break
        except urllib.error.HTTPError as e:
            if e.code == 404:
                body = json.dumps({'http_status': 404}).encode()
                break
            time.sleep(20 * (attempt + 1))
        except Exception:  # time-outs and resets
            time.sleep(20 * (attempt + 1))
    else:
        raise SystemExit('gave up: ' + url)
    with open(path + '.tmp', 'wb') as f:
        f.write(body)
    os.replace(path + '.tmp', path)
    time.sleep(3)
    return json.loads(body)


def reply(raw, tag, n):
    """Records and stated total of try n, or None if it was not run."""
    out, total, page = {}, None, 1
    while os.path.exists(os.path.join(raw, '%s_try%d_%03d.json' % (tag, n, page))):
        d = json.load(open(os.path.join(raw, '%s_try%d_%03d.json' % (tag, n, page))))
        total = d['meta']['total'] if total is None else total
        for rec in d['data']:
            c = compact(rec)
            out[c['doi']] = c
        page += 1
    return None if total is None else (out, total)


def settled(raw, tag):
    """All tries so far, and whether two complete ones state the same, highest total."""
    tries = [t for t in (reply(raw, tag, n) for n in range(1, TRIES + 1)) if t]
    full = [t for o, t in tries if len(o) == t]
    return tries, bool(tries) and full.count(max(t for _, t in tries)) >= 2


def cursor(query, raw, tag):
    for n in range(1, TRIES + 1):
        if settled(raw, tag)[1]:
            return
        if reply(raw, tag, n):
            continue
        url = API + '?' + urllib.parse.urlencode({'query': query, 'resource-type-id': 'dataset',
                                                  'page[size]': '1000', 'page[cursor]': '1'})
        page = 0
        while url:
            page += 1
            d = get(url, os.path.join(raw, '%s_try%d_%03d.json' % (tag, n, page)))
            url = (d.get('links') or {}).get('next') if d['data'] else None


def fig_ids(records):
    ids = set()
    for r in records:
        m = re.match(r'10\.6084/m9\.figshare\.(\d+)', r['doi'])
        if m:
            ids.add(m.group(1))
    return ids


def fetch(raw, records):
    os.makedirs(raw, exist_ok=True)
    stamp = os.path.join(raw, 'run.json')
    if not os.path.exists(stamp):
        with open(stamp, 'w') as f:
            json.dump({'run_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')}, f)
    for tag, q in QUERIES.items():
        cursor(q, raw, tag)
    for n in (1, 2, 3):
        get(API + '?' + urllib.parse.urlencode({'query': QUERY, 'page[size]': '0'}), os.path.join(raw, 'anytype%d.json' % n))
    get('https://zenodo.org/api/records/7991775', os.path.join(raw, 'zenodo_7991775.json'))
    get(API + '/' + urllib.parse.quote('10.5281/zenodo.7991775', safe=''), os.path.join(raw, 'dc_zenodo_7991775.json'))
    for d in MERGED:
        get(API + '/' + urllib.parse.quote(d, safe=''), os.path.join(raw, 'dc_%s.json' % d.replace('/', '_')))
    for i in FOUR:
        get(API + '/' + urllib.parse.quote('10.6084/m9.figshare.' + i, safe=''), os.path.join(raw, 'dc_fig_%s.json' % i))
    for i in sorted(fig_ids(records) | set(FOUR)):
        get('https://api.figshare.com/v2/articles/' + i, os.path.join(raw, 'fig_%s.json' % i))


def load(raw, tag):
    tries, ok = settled(raw, tag)
    out = {}
    for o, _ in tries:
        out.update(o)
    return out, {'stated_totals': [t for _, t in tries], 'unique_per_try': [len(o) for o, _ in tries],
                 'union': len(out), 'two_complete_tries_agree': ok}


def flags(r):
    title = ' '.join(r['titles']).lower()
    text = ' '.join(r['titles'] + r['descriptions'] + r['subjects']).lower()
    cand = bool(SOUND.search(text) and TWO.search(text) and MOVE.search(text)
                and not (EXCL.search(title) and not SOUND.search(title)))
    return cand, cand and bool(TWO_STRICT.search(text))


def score(raw, records, out_dir):
    enum = {r['doi']: r for r in records}
    plan, plan_tries = load(raw, 'plan')
    plus, terms = {}, {}
    for tag, term in list(zip(list(QUERIES)[1:], TAXA_PLUS + DEVICE_PLUS)):
        got, info = load(raw, tag)
        plus.update(got)
        terms[term] = dict(info, not_in_enumeration=len(set(got) - set(enum)))
    out = {'label': 'post hoc, after the second review', 'run_utc': json.load(open(os.path.join(raw, 'run.json')))['run_utc']}
    new = {d: r for d, r in plus.items() if d not in enum}
    rows = []
    for d in sorted(new):
        c, s = flags(new[d])
        t = re.sub(r'\s+', ' ', (new[d]['titles'] or [''])[0])[:200]
        rows.append((d, int(bool(TITLE_TW.search(t))), int(c), int(s), new[d].get('client') or '', str(new[d].get('year') or ''), t))
    out['plurals'] = {
        'plan_query_now': plan_tries,
        'plan_query_now_not_in_enumeration': sorted(set(plan) - set(enum)),
        'terms': terms,
        'records_added_by_plurals': len(new), 'added_with_cetacean_or_dtag_title': sum(r[1] for r in rows),
        'added_candidates_by_plan_filter': sum(r[2] for r in rows), 'added_strict_by_plan_filter': sum(r[3] for r in rows)}
    with open(os.path.join(out_dir, 'posthoc_plurals.tsv'), 'w') as f:
        f.write('doi\ttitle_names_cetacean_or_dtag\tcandidate\tstrict\tclient\tyear\ttitle\n')
        for r in rows:
            f.write('\t'.join(str(x) for x in r) + '\n')
    out['type_filter'] = {'plan_query_any_type_stated_totals': [
        json.load(open(os.path.join(raw, 'anytype%d.json' % n)))['meta']['total'] for n in (1, 2, 3)]}
    z = json.load(open(os.path.join(raw, 'zenodo_7991775.json')))
    zd = z['doi'].lower()
    out['recall'] = {'zenodo_record_7991775_doi': zd,
                     '10.5281/zenodo.7991775_registered_at_datacite':
                         json.load(open(os.path.join(raw, 'dc_zenodo_7991775.json'))).get('http_status') != 404,
                     'record_doi_in_enumeration': zd in enum}
    known = ['10.6084/m9.figshare.15050277', '10.5281/zenodo.13333019', '10.5281/zenodo.13328931',
             '10.5281/zenodo.13308835', zd]
    out['recall']['deposits_named_in_merged_studies'] = {}
    for d, who in MERGED.items():
        c = compact(json.load(open(os.path.join(raw, 'dc_%s.json' % d.replace('/', '_'))))['data'])
        words = DEVICE_RE.findall(re.sub(r'<[^>]+>', ' ', ' '.join(c['titles'] + c['descriptions'] + c['subjects'])))
        out['recall']['deposits_named_in_merged_studies'][d] = {
            'what': who, 'in_enumeration': d in enum, 'found_by_the_added_terms': d in plus,
            'device_terms_in_record': sorted({w.lower() for w in words})}
    out['recall']['known_deposits_recovered'] = '%d of %d' % (sum(k in enum for k in known), len(known))

    def fig_licence(i):
        d = json.load(open(os.path.join(raw, 'fig_%s.json' % i)))
        return None if d.get('http_status') == 404 else ((d.get('license') or {}).get('name') or 'empty')

    lic = {}
    for i in FOUR:
        dc = json.load(open(os.path.join(raw, 'dc_fig_%s.json' % i)))['data']['attributes']
        lic['10.6084/m9.figshare.' + i] = {
            'datacite_now': [r.get('rightsIdentifier') for r in dc['rightsList']],
            'datacite_in_enumeration': enum['10.6084/m9.figshare.' + i]['rights'],
            'figshare_api': fig_licence(i)}
    out['licence'] = lic
    empty = stated = gone = empty_but_datacite = 0
    for i in sorted(fig_ids(records) - set(FOUR)):
        v = fig_licence(i)
        gone += v is None
        stated += v not in (None, 'empty')
        if v == 'empty':
            empty += 1
            empty_but_datacite += any(r['rights'] for d, r in enum.items()
                                      if re.match(r'10\.6084/m9\.figshare\.%s(\.v\d+)?$' % i, d))
    out['licence_other_figshare_records'] = {
        'articles': empty + stated + gone, 'figshare_api_states_licence': stated, 'figshare_api_licence_empty': empty,
        'empty_but_datacite_states_one': empty_but_datacite, 'not_found': gone}
    with open(os.path.join(out_dir, 'posthoc_catalogue.json'), 'w') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print(json.dumps(out, indent=1, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--raw', required=True)
    ap.add_argument('--records', required=True)
    ap.add_argument('--fetch', action='store_true')
    ap.add_argument('--out')
    a = ap.parse_args()
    records = [json.loads(l) for l in open(a.records)]
    if a.fetch:
        fetch(a.raw, records)
    if a.out:
        score(a.raw, records, a.out)


if __name__ == '__main__':
    main()
