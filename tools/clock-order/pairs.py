"""Reconcile already selected acoustic peaks, without assigning a speaker."""
import csv
from fractions import Fraction as Q
from hashlib import sha256
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from anchors import fit
from records import Trial, Anchor

CSV = Path(__file__).resolve().parents[2] / 'experiments' / 't01-onset' / 'matches.csv'
PIN = 'ec2b2feb7a1e3b950c0e3715ad2ef7c6b565aa151c82ad25c823fcafb4e8b5eb'
CORRECTION_MS = {('a15', 'b19'): -1191, ('a16', 'b21'): 18275}


def groups():
    if sha256(CSV.read_bytes()).hexdigest() != PIN:
        raise ValueError('T01 match table changed, check the source before replay')
    batches = {key: [] for key in CORRECTION_MS}
    with CSV.open(newline='') as f:
        for i, row in enumerate(csv.DictReader(f), 2):
            if row['disjoint'] == '1':
                batches[row['A'], row['B']].append((i, row))
    if sum(map(len, batches.values())) != 23:
        raise ValueError('T01 disjoint count changed')
    return batches


def design(rows, center, ppm, ms, peaks):
    anchors = []
    for line, row in rows:
        for k in peaks:
            a, b = [Q(int(row[tag + str(k)]), 60000) for tag in 'AB']
            tol = ms / Q(1000)
            anchors.append(Anchor(f'{line}:{k}', a, b, (-tol, tol)))
    return Trial((Q(center-30, 1000), Q(center+30, 1000)), (-ppm, ppm), anchors, ())


def report(recount=None):
    for tags, rows in groups().items():
        print('/'.join(tags), len(rows), 'disjoint windows')
        print('ppm tolerance_ms individual_first joint_first joint_first_fifth')
        for ppm in (0, 100):
            for ms in (Q('0.1'), Q(2), Q(30)):
                def possible(subset, peaks):
                    trial = design(subset, CORRECTION_MS[tags], ppm, ms, peaks)
                    poly, _ = fit(trial)
                    if recount is not None and bool(poly) != recount(trial):
                        raise ArithmeticError('calibration methods disagree')
                    return int(bool(poly))
                count = sum(possible([r], [1]) for r in rows)
                first = possible(rows, [1])
                both = possible(rows, [1, 5])
                if ms == 30 and not first:
                    raise ArithmeticError('first-peak selection rule failed')
                print(ppm, float(ms), count, first, both)


if __name__ == '__main__':
    report()
