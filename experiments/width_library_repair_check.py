"""Recreate the corrected library, local and external scores without importing T-743."""
from collections import defaultdict
from csv import DictReader
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
from scipy.spatial.distance import cdist


def extract(path, pin, table):
    if sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError(path)
    keys = set()
    with path.open(encoding='utf-8-sig') as file:
        for r in DictReader(file):
            if table == 1:
                date = datetime.strptime(r['Date'].replace('-','/'), '%d/%m/%Y').date()
                if date.year not in range(2005, 2013):
                    continue
                if int(r['nClicks']) < 5:
                    continue
            elif table == 2:
                date = r['date']
                if len(date) != 10 or date.split('-')[0] != r['year'] or int(r['year']) > 2022:
                    continue
                datetime.strptime(date, '%Y-%m-%d')
                key = date, r['grpvar'], r['coda_number']
                assert key not in keys
                keys.add(key)
                if int(r['nclicks']) < 5:
                    continue
            else:
                date = r['date']
                if datetime.strptime(date, '%Y%m%d').year != 2023:
                    continue
                key = date, r['codanum']
                assert key not in keys
                keys.add(key)
            g = [Fraction(r[f'ICI{j}'] or '0') for j in (1, 2, 3, 4)]
            if all(x >= Fraction(1, 100) for x in g):
                yield date, [*g, sum(g[:3])]


def quantile(v, p):
    x = np.sort(v)
    i, f = divmod(p*(len(v)-1), 1)
    j = int(i)
    return (1-f)*x[j]+f*x[j+1]


def wearers(path,pin,cat):
    if sha256(path.read_bytes()).hexdigest()!=pin:
        raise ValueError(path)
    with cat.open(encoding='utf-8-sig') as f:
        hist = {r['codaNUM2018']:r for r in DictReader(f)}
    blocks = defaultdict(list)
    valid = '061b 078a 085a 090a 091a 097a 100a 103a 106a 114a 115b 119a'.split()
    with path.open(encoding='utf-8-sig') as f:
        for r in DictReader(f):
            if r['Focal'] != '1.0' or not 5<=int(r['nClicks'])<=41:
                continue
            v = [Fraction(r[f'ICI{j}'] or 0) for j in range(1,int(r['nClicks']))]
            if min(v)>=Fraction(1,100):
                blocks[r['Tag'][:5],len(v)].append((r['Tag'][2:],r['Whale'],r['codaNUM2018'],v))
    count = 0
    for group in blocks.values():
        for tag,w,key,v in group:
            if tag not in valid or w!='1':
                continue
            if any(other!=tag and max(abs(a-b) for a,b in zip(v,z))<=Fraction(1,500)
                   for other,role,num,z in group):
                continue
            if key in hist:
                row = hist[key]
                assert int(row['Date'][-4:])>=2014
                if [Fraction(row[f'ICI{j}'] or 0) for j in range(1,5)]==v[:4]:
                    count += 1
            yield tag,[*v[:4],sum(v[:3])]
    assert count==933
    print('shared identifiers and four gaps in unsplit history',count)


def check(d, w):
    dates, sample = zip(*extract(d/'S01/DominicaCodas.csv',
        '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45', 1))
    X = np.log(np.array(sample, float))
    time = np.array(dates)
    stored, errors = [], []
    for i in range(0, len(time), 100):
        dist = cdist(X[i:i+100, :3], X[:, :3], 'sqeuclidean')
        dist[time[i:i+100, None] == time] = np.inf
        stored.extend(np.sqrt(dist.min(1)))
        med = np.median(X[np.argsort(dist, axis=1, kind='stable')[:, :24], 3], axis=1)
        errors.extend(abs(X[i:i+100, 3] - med))
    maximum = quantile(stored, .95)
    fixed = 2*quantile(errors, .8)
    print('historical rows, distance cutoff, full width', len(X), maximum, fixed)
    assert len(X) == 4374 and len(set(dates))==80
    np.testing.assert_allclose([maximum, fixed], [.1075467752011774, .27285514596856936], atol=1e-12)

    def report(cases, title, n, days, expect):
        by_date = defaultdict(list)
        for day, data in cases:
            by_date[day].append(data)
        assert len(cases) == n and len(by_date) == days
        summaries = []
        for group in by_date.values():
            v = np.asarray(group)
            e = v[:, :1]
            widths = v[:, 1:]
            def loss(a):
                return a+10*np.maximum(0, np.maximum(e-a/2, -e-a/2))
            shifts = [loss(np.roll(widths[:, :1], j, axis=0)).mean() for j in range(len(v))]
            summaries.append([*loss(widths).mean(axis=0), np.mean(shifts),
                              np.mean(abs(e) <= widths[:, :1]/2)])
        means = np.mean(summaries, axis=0)
        print(title, n, days, 'scores and coverage', *means)
        np.testing.assert_allclose(means, expect, atol=1e-8, rtol=0)

    for source, filename, digest, full, narrow in [
        (19, 'S19A/retag.csv','17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
         (980,10,[.381256878, .389775499, .402808114, .368929441, .553826786, .406793330, .735265329]),
         (946,10,[.361441814, .366205892, .383158988, .349332267, .546004539, .378117573, .741856782])),
        (2, 'S02/pacific_coda_data.csv', '96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf',
         (16612,233,[2.174533437, 2.424736782, 2.222152142, 2.174089238, 2.156538473, 2.230977386, .500183256]),
         (12736,231,[1.825780013, 1.954631406, 1.880007782, 1.804230382, 1.775371636, 1.863953276, .532363427])),
        (3, 'S03/codasp.galapagos.20260423.csv', '7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d',
         (385,23,[4.235003737, 4.974795802, 4.278852194, 4.264993262, 4.388050512, 4.304728861, .262790341]),
         (111,17,[3.243344805, 3.544252289, 3.277833361, 3.192385454, 3.260362447, 3.317465017, .451050420])),
    ]:
        all_cases, close = [], []
        records = wearers(d/filename,digest,d/'S01/DominicaCodas.csv') if source==19 else extract(w/filename,digest,source)
        for day,g in records:
            z = np.log(np.array(g, float))
            dist = cdist(X[:, :3], z[None, :3], 'sqeuclidean').ravel()
            y = X[np.argsort(dist, kind='stable')[:48], 3]
            t = X[np.argsort(abs(X[:, 4]-z[4]), kind='stable')[:24], 3]
            def width(a):
                return quantile(a, .9) - quantile(a, .1)
            result = [z[3]-quantile(y[:24], .5), width(y[:24]), fixed, width(y[:12]), width(y), width(t)]
            all_cases.append((day, result))
            if np.sqrt(min(dist)) <= maximum:
                close.append((day, result))
        report(all_cases, filename, *full)
        report(close, 'in range', *narrow)


if __name__ == '__main__':
    check(*map(Path, sys.argv[1:]))
