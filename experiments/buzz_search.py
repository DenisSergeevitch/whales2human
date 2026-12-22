"""T-300. Public DataCite metadata only. Store responses outside this repo."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

TERMS = [
    'DTAG OR DTAGs', '"acoustic tag" OR "acoustic tags"', 'biologging OR "bio logging"',
    '"animal borne" OR "whale borne" OR "on animal"', 'deployment OR deployments',
    'buzz OR buzzes OR buzzing', 'creak OR creaks', 'echolocation OR echolocating',
    'foraging', '"prey capture"', 'synchronized OR synchronised OR synchronization OR synchronisation',
    'simultaneous OR simultaneously', 'paired OR pairing', '"multi tag" OR multitag OR "multiple tags"',
    'conspecific OR conspecifics', 'arrival OR arrivals', 'received OR receiver OR receivers',
    'hydrophone OR hydrophones', 'audio OR sound OR sounds', 'click OR clicks OR clicking',
    'pressure', 'depth OR depths', 'dive OR diving OR dives', 'accelerometer OR accelerometers',
    'movement OR movements', 'calf OR calves', 'maternal OR mother OR mothers',
    'group OR groups', 'social', 'communication OR vocalisations OR vocalizations',
]


def either(expr):
    return f'(titles.title:({expr}) OR descriptions.description:({expr}))'


def screen(folder, i):
    path = folder/f'screen-{i:02d}.json'
    species = either('"sperm whale" OR "sperm whales" OR "Physeter macrocephalus"')
    query = species+' AND '+either(TERMS[i-1])
    if not path.exists():
        url = 'https://api.datacite.org/dois?'+urlencode({
            'query': query, 'resource-type-id': 'dataset', 'page[size]': 1000,
            'fields[dois]': 'doi,titles,descriptions,publicationYear'})
        with urlopen(Request(url, headers={'User-Agent': 'T300 research metadata'}), timeout=90) as r:
            result = json.load(r)
        if len(result['data']) != result['meta']['total']:
            raise ValueError('Incomplete results, paginate before using')
        path.write_text(json.dumps(dict(query=query, data=result['data'])))
    response = json.loads(path.read_text())
    assert query == response['query']
    return {row['id']: row['attributes'] for row in response['data']}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--titles', action='store_true')
    args = parser.parse_args()
    args.folder.mkdir(exist_ok=True, parents=True)
    seen = set()
    for i, term in enumerate(TERMS, 1):
        records = screen(args.folder, i)
        print(i, len(records), len(records.keys()-seen), term, flush=True)
        if args.titles:
            for doi in sorted(records.keys()-seen):
                print(' ', doi, records[doi]['titles'][0]['title'])
        seen.update(records)
    print('distinct DOIs including versions', len(seen))
