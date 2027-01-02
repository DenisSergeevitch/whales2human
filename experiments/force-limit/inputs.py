"""Jacobs et al., S06 v2. File times are local, in 0.1 s ticks."""
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path
import csv
import json

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
TAGS = [f'sw{y}_{s}' for y, group in {
    14: '106a 106b 114a 114b 119a 119b',
    15: '061b 078a 078b 078c 085a 090a 090b 091a 091b 097a 100a 100b',
    16: '103a 115b 133a'
}.items() for s in group.split()]
MIRROR = {'sw14_106b', 'sw14_114b', 'sw14_119b'}
TARGET = {'sw15_090a': {'2092': (123899, 125283), '2173': (290703, 291851)},
          'sw15_090b': {'2092': (109401, 110785), '2173': (276206, 277354)}}
SKIP = {'sw15_091a': 64320, 'sw15_078c': 163460}
FAULT = {'sw14_114a': [(119733, 119754)], 'sw14_119b': [(10212, 10213), (28198, 28198)],
         'sw15_078a': [(39991, 39991)], 'sw15_078b': [(35240, 35276)],
         'sw16_115b': [(70383, 70416), (70925, 70954)], 'sw16_133a': [(293990, 293991)]}
TRACKS = {'2092': '9083c4d41ad8ac155f2da7e7fd310e153625ecc1b2592f907b93f5638db2b7ad',
          '2173': 'acb220e08ceba15d80cbebd5ae3d068d90d49d24f3b4695321843d4d361544a0',
          '2173-third': 'ef7ba927e40669dd40304c1229c498b327a30183054d05328d56a9730d6f0645'}


def check(path, pin):
    if sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError(f'input changed: {path}')


def windows():
    path = HERE.parent/'behaviour-labels'/'deployments.csv'
    check(path, 'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee')
    with path.open() as f:
        return {r['tag']: (10*int(r['on_whale_s'])+300, 10*int(r['off_whale_s'])-300)
                for r in csv.DictReader(f)}


def tag_data(root, tag):
    pins = {f: digest for digest, f, *_ in
            (line.split() for line in (HERE.parent/'inputs.sha256').read_text().splitlines()
             if line and not line.startswith('#'))}
    digests = ''.join(pins[f'S06/{key}prh10.mat'] for key in TAGS)
    assert sha256(digests.encode()).hexdigest() == 'c3657a32a327da3e26de9d2592721f3272955b6845756a8e1ca8cf5aeea88bbc'
    name = f'S06/{tag}prh10.mat'
    path = Path(root) / name
    check(path, pins[name])
    raw = loadmat(path, variable_names=['A', 'M', 'fs', 'p'], squeeze_me=True)
    a, m, p = (np.asarray(raw[k], dtype=float) for k in ('A', 'M', 'p'))
    assert raw['fs'] == 10 and a.shape == m.shape == (len(p), 3)
    if tag in MIRROR:
        m[:, 0] *= -1
    return a, m, p


def track_data(root, key):
    path = Path(root) / (key+'.json')
    check(path, TRACKS[key])
    return json.loads(path.read_text())


def day(tag):
    d = datetime(int('20'+tag[2:4]), 1, 1) + timedelta(days=int(tag[5:8])-1)
    return d.date().isoformat()


def group(d):
    return {'2015-04-01': '2015-03-31', '2015-04-10': '2015-04-07'}.get(d, d)


def valid(a, m, p):
    return (np.isfinite(p).all() and all(np.isfinite(v).all() and np.all(v.any(axis=1))
                                        for v in (a, m)))


def exclusion(tag, first, last, attachment):
    if first < attachment[0] or last >= attachment[1]:
        return 'limits'
    if any(first <= j+300 and last >= i-300 for i, j in TARGET.get(tag, {}).values()):
        return 'primary'
    if tag in SKIP and first-300 <= SKIP[tag] <= last+300:
        return 'skip'
    if any(first <= j+10 and last >= i-10 for i, j in FAULT.get(tag, [])):
        return 'fault'
    return None
