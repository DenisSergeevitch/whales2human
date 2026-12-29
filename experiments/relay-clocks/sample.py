"""Anonymous aggregate triple panel. Performed by: @weals-theater with OpenAI Codex."""
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import csv
import io
import struct
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import direct

NAV = {
    '950a6348cab0af74e117443d32bb5422ec3a0be277cf73293b1f54c9e481b9ea',
    'fbd38b56d9587022f0976fa65a6e40e67361cd5ab0aeb723a9dfa2f4185123af',
    '2dad46043da161e7ca2d76a38a968fdb2ebcc236c6213161142ace69b483980d',
    '4db2fb44f9c436c489a9457890a0e7178589313009a4c0beafca5c124ec11b3d',
    '71583bbe186b9085e0658c490379927eda4d20c49e6657d62bced378922180e1',
    'd7a7b90e3295e07d74d4146934344a7eecfac9f81a5911b5c0be966a673f7cb9',
    '403058329075f5789fc6203a1370e55d5db23ab8b22eac96429aa50089736a46',
}
PINS = {
    "clicks": "3e87f2f5e5309a4ba319fc3d878bd9c79dab26c3e2634011b8ef4179eba60119",
    "buoys": "e2c1b58334afd401fc720371ef51886ce9b990c8e4654dc770160618f015d457",
    "zero-clicks": "3a1b2df43c5f2f114fba742eca14a5a0e1799d1d61278271ad363f2974c4567b",
    "zero-buoys": "e3bd0020a869ead181b955e63267806770b7065d613dc63f7ef9c7f1af516711",
}

ROW = struct.Struct('<12d')


def rows(folder, part):
    blob = (folder/('s09-3of4-pace-'+part+'.tsv')).read_bytes().replace(b'\r\n',b'\n')
    assert sha256(blob).hexdigest()==PINS[part]
    return csv.DictReader(io.StringIO(blob.decode('utf-8')), delimiter='\t')


def point(data, sec):
    assert 0 <= sec < len(data)//ROW.size
    v = ROW.unpack_from(data,sec*ROW.size)
    return [(x,y,abs(z)) for x,y,z in zip(v[::3],v[1::3],v[2::3])]


def load(inputs, tracks, probe=direct.fit):
    by_group = defaultdict(list)
    nav = {}
    counts = Counter()
    for prefix in ('','zero-'):
        for line, row in enumerate(rows(inputs, prefix+'clicks'), 2):
            counts['rows'] += 1
            if row['is_3of4'] != '0' or not all(row['tau_'+i+'_ms'] for i in 'ABCD'):
                counts['incomplete'] += 1
                continue
            file = row['file']
            if file not in nav:
                p = tracks/(file+'.f64')
                nav[file] = p.read_bytes() if p.exists() else None
            group = (prefix,row['wave'],row['date'],file,int(row['seg_start']),row['ref'])
            arr = tuple(round(Decimal(row['t_rel_s'])*1000000+Decimal(row['tau_'+i+'_ms'])*1000)
                        for i in 'ABCD')
            by_group[group].append((arr['ABCD'.index(group[-1])],line,arr))
    assert {sha256(v).hexdigest() for v in nav.values() if v is not None} == NAV
    for part in ('buoys','zero-buoys'):
        for row in rows(inputs, part):
            data = nav.get(row['file'])
            if data is not None:
                sec = int(row['seg_start']) + int(Decimal(row['t0_rel']))
                assert point(data,sec) == [(float(row[i+'_x']),float(row[i+'_y']),
                                            abs(float(row[i+'_z']))) for i in 'ABCD']
                counts['snapshots'] += 1
    dates = set()
    eligible = []
    for group, marks in by_group.items():
        marks.sort()
        _,_,day,file,start,phone = group
        data = nav[file]
        covered = data is not None
        if covered:
            counts['groups'] += 1
            counts['covered'] += len(marks)
            dates.add(day)
        triples = [k for k in range(len(marks)-2)
                   if marks[k][0]<marks[k+1][0]<marks[k+2][0]<=marks[k][0]+1000000]
        if not covered:
            counts['skipped triples'] += len(triples)
            continue
        counts['candidates'] += len(triples)
        ready = {}
        for k in sorted({i for j in triples for i in range(j,j+3)}):
            arr = marks[k][2]
            coords = []
            for i, t in enumerate(arr):
                s = start + round(Fraction(t,1000000))
                coords.append(tuple(round(v*1000) for v in point(data,s)[i]))
            counts['tested rows'] += 1
            if probe(arr,coords,'ABCD'.index(phone)):
                ready[k] = (arr,tuple(coords))
                counts['direct rows'] += 1
        for j in triples:
            if all(i in ready for i in range(j,j+3)):
                eligible.append((day, group, j, tuple(ready[i] for i in range(j,j+3))))
    assert (counts['rows'],counts['incomplete'],len(by_group),len(dates),
            counts['covered'],counts['groups']) == (15301,1786,12,6,13137,10)
    counts['eligible'] = len(eligible)
    return eligible, sorted(dates), counts


def summarize(eligible, dates, keep):
    tally = Counter()
    disjoint = Counter()
    after = defaultdict(int)
    for (day,group,j,_),ok in zip(eligible, keep, strict=True):
        if ok:
            tally[day] += 1
            if j >= after[group]:
                disjoint[day] += 1
                after[group] = j+3
    total = sum(tally.values())
    sizes = sorted(tally[d] for d in dates)
    return (total, len(tally), sizes, (total-max(sizes),total-min(sizes)),
            sum(disjoint.values()),len(disjoint))


if __name__ == '__main__':
    items, days, profile = load(*map(Path,sys.argv[1:]))
    for key, n in profile.items():
        print(key,n)
    print('eligible summary',summarize(items,days,[True]*len(items)))
