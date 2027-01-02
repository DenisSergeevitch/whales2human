"""Chronological BLE cutoffs. No outcomes in threshold construction."""
import csv
from datetime import datetime
import hashlib
import json
from pathlib import Path
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
folder = Path(sys.argv[1])


def checked(suffix, digest):
    p = folder / ('id-lagbias-'+suffix)
    if hashlib.sha256(p.read_bytes()).hexdigest()!=digest:
        raise ValueError(p)
    return p


def stamp(name):
    return datetime.strptime(name.split('.')[1], '%Y%m%dT%H%M%SZ')


def load(suffix, digest):
    with checked(suffix,digest).open() as f:
        return list(csv.DictReader(f))


natural = load('natural.csv','5615505cc7c9659860fdda66872e236dca9778b5c5bb20172ab8799bfd5abffb')
masked = load('masked.csv','c5de7eeae0a79943774a9c839bbe92fd0faa033bc86df1c92310cc12d20d76ef')
files = sorted({r['file'] for r in natural}, key=stamp)
with (HERE/'id-twoarrays.csv').open() as f:
    b = {r['first']: r['second'] for r in csv.DictReader(f)}
for f,g in zip(files,files[1:]):
    if (stamp(b[g])-stamp(f)).total_seconds() <= 540:
        raise ValueError('check recording overlap')

modes = ('prior_file','prior_date')
cuts = {}
for mode in modes:
    print(mode, 'file history_files history_calls cutoff eligible_natural eligible_masks')
    for f in files:
        prior = [g for g in files if (stamp(g)<stamp(f) if mode=='prior_file' else stamp(g).date()<stamp(f).date())]
        history = [float(r['winner']) for r in natural if r['file'] in prior and r['called']=='1']
        cuts[mode,f] = median(history) if history else None
        print(mode,f,len(prior),len(history),cuts[mode,f],
              *(sum(r['file']==f and r['called']=='1' for r in data) for data in (natural,masked)))
    ready = {f for f in files if cuts[mode,f] is not None}
    if len({stamp(f).date() for f in ready})<2 or sum(r['file'] in ready and r['called']=='1' for r in masked)<10:
        raise ValueError('insufficient dates or masks')
