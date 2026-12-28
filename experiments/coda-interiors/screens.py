"""Resolve public catalogue quality screens locally, without copying identifiers."""
from datetime import date
from pathlib import Path
import csv
import re


ROOT = Path(__file__).resolve().parents[2]


def registry(path):
    with (ROOT/'tools'/path).open(encoding='utf-8-sig',newline='') as h:
        return list(csv.DictReader(h))


def section(text,label):
    return text.split('\n## '+label+'\n',1)[1].split('\n## ',1)[0]


def coarse_window(text):
    months = 'January February March April May June July August September October November December'.split()
    line, = [s for s in section(text,'S02 Pacific codas').splitlines() if '[T-3399]' in s]
    pairs = re.findall(r'([A-Z][a-z]+) (\d{4})',line)
    first,last = [f'{year}-{months.index(name)+1:02d}' for name,year in pairs]
    return first,last


def duplicates(text):
    s = section(text,'S782M Mediterranean dialects')
    detail = s.split('[T-3340]',1)[1].split('`codanum`',1)[1].split('.',1)[0]
    copies = set()
    for lo,hi in re.findall(r'(\d+)(?:[–-](\d+))?',detail):
        copies.update(range(int(lo),int(hi or lo)+1))
    if len(copies)!=33:
        raise ValueError('check the Mediterranean repeat rule')
    return copies


def calendar():
    faults = registry('known-faults.csv')
    fault, = [r for r in faults if r['id']=='dialogue-lost-clicks']
    names = {s.split('_')[-1] for s in fault['recordings'].split()}
    rows = [r for r in registry('encounters.csv') if 'S01:' in r['views']]
    excluded, = [r['date'] for r in rows if any('S01:'+s in r['views'].split() for s in names)]
    # The only adjacent days across this development/spent split
    # are treated as a single unit, a conservative grouping rule.
    left = max(r['date'] for r in rows if r['state']=='development')
    right = min(r['date'] for r in rows if r['state']=='spent')
    if (date.fromisoformat(right)-date.fromisoformat(left)).days!=1:
        raise ValueError('check the posting of the Dominica split')
    return excluded,left,right


ledger = (ROOT/'SOURCES.md').read_text(encoding='utf-8')
first_month,last_month = coarse_window(ledger)
repeats = duplicates(ledger)
excluded,earlier,later = calendar()
