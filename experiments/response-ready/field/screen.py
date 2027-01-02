"""Recount the availability search. No event records or waveform downloads."""
import csv
import hashlib
import json
from pathlib import Path
import re
import sys
import urllib.parse

TITLE='(titles.title:"sperm whale" OR titles.title:"sperm whales" OR titles.title:"Physeter macrocephalus") AND types.resourceTypeGeneral:Dataset'
CONTEXT='("sperm whale" OR "sperm whales" OR "Physeter macrocephalus") AND (DTAG OR DTAGs OR biologging OR "animal-borne" OR "suction cup" OR "acoustic tags" OR "coda" OR "codas") AND types.resourceTypeGeneral:Dataset'
NAMES=['screen','page2','full','context']
FIELDS='doi,titles,created,publisher,publicationYear'
PATTERN=r'\b(?:dtag\w*|tags?|tagged|tagging|bio-?logg\w*|codas?|dives?|diving|sensors?|foraging|sonar|acoustic\w*|echolocation|clicks?|audio|movement\w*|telemetry|vocal\w*|sound|hydrophone\w*|biosonar|behavio\w*|pam|accelerat\w*|track\w*)\b'
HERE=Path(__file__).resolve().parent


def urls():
    for name in NAMES:
        params={'query':CONTEXT if name=='context' else TITLE}
        if name in ('screen','page2'):
            params.update({'sort':'-created','page[size]':250})
            if name=='page2':
                params['page[number]']=2
            params['fields[dois]']=FIELDS
        else:
            params.update({'page[size]':1000,'fields[dois]':FIELDS+',descriptions'})
        print(name+'.json','https://api.datacite.org/dois?'+urllib.parse.urlencode(params))


def parse(root,ledger):
    text=ledger.read_text().lower()
    sources={}
    for name in NAMES:
        raw=(root/(name+'.json')).read_bytes()
        doc=json.loads(raw)
        print(name, len(doc['data']),doc['meta']['total'],hashlib.sha256(raw).hexdigest())
        for item in doc['data']:
            doi=item['id'].lower()
            title=item['attributes']['titles'][0]['title']
            rec=sources.setdefault(doi,dict(doi=doi,pages='',keyword=0,ledger=0))
            rec['pages']+=str(NAMES.index(name)+1)
            rec['keyword'] |= int(bool(re.search(PATTERN,title,re.I)))
            rec['ledger']=int(bool(re.search(re.escape(doi)+r'(?![a-z0-9._/-])',text)))
    return sorted(sources.values(),key=lambda d:d['doi'])


def report(rows):
    assert len({r['doi'] for r in rows})==len(rows)
    groups=[{r['doi'] for r in rows if str(i) in r['pages']} for i in range(1,5)]
    a,b,c,d=groups
    print('Distinct DOI by query page',*(len(g) for g in groups))
    print('Overlap of pages 1 and 2',len(a&b))
    print('Extra by large title request',len(c-(a|b)))
    print('Extra by context',len(d-(a|b|c)))
    print('Union',len(rows))
    matches=[r for r in rows if int(r['keyword']) or '4' in r['pages']]
    print('Title keyword',sum(int(r['keyword']) for r in rows))
    print('Title keyword or context',len(matches))
    print('Selected DOI string in source ledger',sum(int(r['ledger']) for r in matches))
    print('No exact ledger string found among selected')
    for r in matches:
        if not int(r['ledger']):
            print(r['doi'])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    if sys.argv[1:]==['--urls']:
        urls()
    elif len(sys.argv)==4:
        rows=parse(Path(sys.argv[1]),Path(sys.argv[2]))
        with Path(sys.argv[3]).open('x') as out:
            writer=csv.DictWriter(out,fieldnames=['doi','pages','keyword','ledger'],lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
        report(rows)
    elif len(sys.argv)==1:
        with (HERE/'index.csv').open() as f:
            report(list(csv.DictReader(f)))
    else:
        raise SystemExit('Use --urls or INPUT_FOLDER SOURCES.md NEW_CSV')
