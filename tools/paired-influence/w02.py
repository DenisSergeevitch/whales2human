"""Build the paired tempo and movement check from the W02 decision table."""
import csv
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import audit, pair
from compare import display

DATA = Path(__file__).resolve().parents[2] / 'experiments'


def verified(rel, expected):
    path = DATA / rel
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f'unexpected revision of {rel}')
    return path


def events():
    path = verified('dive-events.csv',
                    '12b3e74147c3ee497712ee967bd9b88346ae4936aa61e3519be10cac7efb1429')
    with path.open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def check():
    rows = []
    for r in events():
        hits = ['1' if r[key] == r['away'] else '0' for key in ('fast', 'descending')]
        rows.append(pair(r['dialogue_row'], r['date'], *hits, 'hits'))
    out = audit(rows)
    a = out['per_case']
    if (len(out['groups']), out['cases'], a['reference'], a['candidate'],
            out['better'], out['worse']) != (7, 45, Q(42, 45), Q(43, 45), 3, 2):
        raise ValueError('W02 panel did not reconcile')
    return dict(mode='hits', **out)


if __name__ == '__main__':
    display(check())
