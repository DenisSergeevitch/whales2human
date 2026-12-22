"""T-300. Live search leads, one query per grid row. Save metadata outside Git."""
import argparse
import json
import re
import time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

QUERIES = [
    ('Z', '"DETEKT" AND (whale OR whales OR Azores OR Açores)'),
    ('D', '"ACORES2030-FEDER-01912600"'),
    ('D', 'relatedIdentifiers.relatedIdentifier:("10.5281/zenodo.24692389" OR "10.5281/zenodo.24692390")'),
    ('Z', 'creators.orcid:"0000-0002-3590-2915" AND (whale OR whales OR cetaceans)'),
    ('Z', 'creators.orcid:"0000-0001-6231-0483" AND (whale OR whales OR cetaceans)'),
    ('D', 'creators.name:"Oliveira, Cláudia" AND (whale OR whales OR cetaceans)'),
    ('D', 'creators.name:"Cascão, Irma" AND (whale OR whales OR cetaceans)'),
    ('Z', 'BOMBYX AND (Açores OR Azores OR Physeter)'),
    ('D', '(Açores OR Faial OR Pico) AND (cachalote OR cachalotes OR Physeter)'),
    ('O', '"sperm whale" AND "Azores" AND "tag"'),
    ('Z', '(OKEANOS OR IMAR) AND ("sperm whale" OR "sperm whales" OR cachalote)'),
    ('D', '(Azores OR Açores) AND (DTAG OR DTAGs OR "acoustic tag" OR "acoustic tags")'),
    ('Z', '(Faial OR Azores) AND (DTAG OR DTAGs OR "sound recording tags" OR "multisensor tags")'),
    ('D', '(Azores OR Madeira OR Macaronesia) AND ("sperm whale" OR Physeter) AND (sound OR acoustic OR clicks)'),
    ('O', '"cachalote" AND "Açores"'),
    ('O', '"sperm whale" AND "DTAG"'),
    ('O', '"Physeter macrocephalus" AND "buzzes"'),
    ('O', '"sperm whales" AND "simultaneously tagged"'),
    ('O', '"sperm whale" AND "animal-borne"'),
    ('O', '"sperm whale" AND "multi-sensor"'),
    ('D', '(Physeter OR "sperm whale") AND (DTAG3 OR Acousonde OR CATS OR "digital tag")'),
    ('D', '(Physeter OR "sperm whales") AND ("simultaneous tags" OR "simultaneously tagged" OR "double tagging" OR "paired deployments")'),
    ('D', '("sperm whale" OR Physeter) AND ("3S" OR "SWSS" OR "LATTE" OR "SOWER" OR "WHAM")'),
    ('D', '(Pottwal OR Pottwale OR cachalots OR capodoglio OR cachalotes) AND (DTAG OR balises OR cliquetis OR clics OR mergulho)'),
    ('Z', '("Project CETI" OR "Dominica Sperm Whale Project") AND (audio OR movement OR tags)'),
    ('D', '("sperm whale" OR Physeter) AND ("click trains" OR "buzz onset" OR "prey capture attempts")'),
    ('D', '("sperm whale" OR Physeter) AND ("time depth" OR "depth profile" OR "pressure sensor")'),
    ('Z', '(Physeter OR "sperm whales") AND (acceleration OR accelerometer OR pitch OR "dive profiles")'),
    ('O', '"sperm whale" AND "echolocation" AND "depth"'),
    ('O', '"sperm whales" AND "synchronized"'),
]


def search(source, query):
    if source == 'Z':
        base = 'https://zenodo.org/api/records'
        args = dict(q=query, size=25)
    elif source == 'O':
        base = 'https://api.openalex.org/works'
        args = dict(search=query, filter='type:dataset', per_page=100, select='id,title,doi')
    else:
        base = 'https://api.datacite.org/dois'
        args = {'query': query, 'page[size]': 1000, 'fields[dois]': 'doi,titles,descriptions,types'}
    rows = []
    for page in range(1, 101):
        url = base+'?'+urlencode({**args, 'page[number]' if source == 'D' else 'page': page})
        with urlopen(Request(url, headers={'User-Agent': 'whale research metadata screen',
                                          'Accept': 'application/json'}), timeout=60) as r:
            result = json.load(r)
        if source == 'Z':
            total = result['hits']['total']
            rows.extend((x['doi'] if 'doi' in x else str(x['id']), x['metadata']['title'])
                        for x in result['hits']['hits'])
        elif source == 'D':
            total = result['meta']['total']
            rows.extend((x['id'], x['attributes']['titles'][0]['title']) for x in result['data'])
        else:
            total = result['meta']['count']
            rows.extend((x['doi'] or x['id'], x['title']) for x in result['results'])
        if len(rows) >= total:
            assert len(rows) == total == len(set(x[0] for x in rows))
            return rows
        time.sleep(1)
    raise ValueError('incomplete search')


def profiles(root, hits):
    # A second tag on the same date is a lead. Metadata cannot prove overlap.
    by_date = {}
    for ref, title in hits:
        if not (title.startswith('Physeter macrocephalus') and title.endswith('Depth Profile')):
            continue
        key = ref.rsplit('/', 1)[-1]
        assert re.fullmatch(r'W[0-9]+', key)
        path = root/f'{key}.json'
        if not path.exists():
            with urlopen('https://api.openalex.org/works/'+key, timeout=60) as response:
                record = json.load(response)
            path.write_text(json.dumps(record))
            time.sleep(1)
        record = json.loads(path.read_text())
        assert record['title'] == title
        words = record['abstract_inverted_index']
        description = ' '.join(w for i, w in sorted((i, w) for w, ids in words.items() for i in ids))
        day, animal = title.split(' Animal ')
        link = record['primary_location']['landing_page_url']
        by_date.setdefault(day, []).append((animal.split()[0], link))
        print('profile', key, link, title, description)
    for day, records in sorted(by_date.items()):
        if len(records) >= 2:
            print('shared date', day, sorted(records))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache', type=Path, help='new directory outside checkout, reuse for same snapshot')
    parser.add_argument('--profiles', action='store_true', help='follow OpenAlex DTAG depth records')
    args = parser.parse_args()
    root = args.cache.resolve()
    assert not root.is_relative_to(Path(__file__).resolve().parents[1])
    root.mkdir(parents=True, exist_ok=True)
    errors = []
    for n, (source, query) in enumerate(QUERIES, 1):
        path = root/f'{n}.json'
        if not path.exists():
            try:
                hits = search(source, query)
            except Exception as error:
                print('incomplete', n, error, flush=True)
                errors.append(n)
                continue
            path.write_text(json.dumps([source, query, hits]))
            time.sleep(1)
        archive, term, hits = json.loads(path.read_text())
        assert (archive, term) == (source, query)
        print(n, source, len(hits), query, flush=True)
        if args.profiles and n == 16:
            profiles(root, hits)
    if errors:
        raise SystemExit(f'Retry failed queries {errors}')
