"""Recount the published timing audit without opening individual events."""
import csv
from collections import Counter
import hashlib
from pathlib import Path
import sys

DIGEST = '1cd75b29e2ad11ecc80894d956de19cc7252b345e3a5f274d70ca49484f51574'


def recount(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError('Expected the original #5562 pairs.csv')
    rows = list(csv.DictReader(raw.decode('utf-8-sig').splitlines()))
    same = [r for r in rows if r['same_date']=='1']
    supported = [r for r in rows if r['status'] in {'consistent','hour_error'}]
    print('Pair comparisons',len(rows))
    print('Same date',len(same))
    for k,n in sorted(Counter(r['status'] for r in same).items()):
        print(k,n)
    print('Both timing checks passed',len(supported))
    for r in supported:
        print(r['A'],r['B'],r['status'])
    print('This table cannot verify callers, coverage or response outcomes.')


if __name__=='__main__':
    recount(Path(sys.argv[1]))
