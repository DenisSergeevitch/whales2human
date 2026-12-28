"""Recount the policy using total minus held-date cell margins."""
from collections import Counter, defaultdict
from csv import DictReader
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from statistics import mean

SOURCE = Path(__file__).resolve().parents[1]/'ble-joint-assignment/assignments.csv'
PIN = '1fc4602af88a7693f57e28d38e09bcf80319723c4998c4085f1ef04d576630c1'


def keys(row,method):
    return tuple(row[method+'_'+side] for side in ('old','new'))


def run():
    data = SOURCE.read_bytes().replace(b'\r\n',b'\n')
    assert sha256(data).hexdigest()==PIN
    rows = list(DictReader(data.decode().splitlines()))
    assert len(rows)==len({r['utc'] for r in rows})==228
    totals,dates = Counter(),defaultdict(Counter)
    cases = []
    for row in rows:
        day = row['utc'][:10]
        for m in ('first','ranked','L280','L89'):
            assert int(row[m+'_real'])==all(keys(row,m))
            assert (row[m]=='')==(row['first']=='')
            assert not int(row[m] or 0) or all(keys(row,m))
        have = [m for m in ('L280','first') if row[m+'_real']=='1']
        bits = (keys(row,'first')==keys(row,'ranked'),keys(row,'first')==keys(row,'L280'),
                row['L89_real']=='1')
        if len(have)==2 and row['first']:
            delta = int(row['first'])-int(row['L280'])
            totals[bits] += delta
            dates[day][bits] += delta
        cases.append((day,have,bits,row))

    report = defaultdict(Counter)
    for day,have,bits,row in cases:
        fallback = have[0] if have else 'hold'
        policy = 'first' if len(have)==2 and totals[bits]>dates[day][bits] else fallback
        c = report[day]
        if row['first']=='':
            c['unlabelled'] += 1
            c['u_'+policy] += 1
            c['u_changed'] += policy!=fallback
            continue
        c['n'] += 1
        c['changed'] += policy!=fallback
        c['issued'] += bool(have)
        c['union'] += max(int(row[m]) for m in ('first','L280'))
        for m in ('first','L280'):
            c[m] += int(row[m])
        base,hit = (int(row.get(choice,0)) for choice in (fallback,policy))
        c['fallback'] += base
        c['policy'] += hit
        c['miss'] += bool(have) and not hit
        c['gain'] += hit>base
        c['loss'] += hit<base
    pooled = sum(report.values(),Counter())
    assert pooled['n']==143 and pooled['unlabelled']==85 and pooled['union']==62
    fields = 'n first L280 union issued fallback policy miss changed gain loss unlabelled u_first u_L280 u_hold u_changed'.split()
    print('date',*fields)
    for date,c in [*sorted(report.items()),('pooled',pooled)]:
        print(date,*(c[k] for k in fields))
    labelled = [c for c in report.values() if c['n']]
    net = [c['gain']-c['loss'] for c in labelled]
    avg = mean(Fraction(d,c['n']) for d,c in zip(net,labelled))
    omit = [sum(net)-d for d in net]
    print('dates net mean_rate_gain min_omit max_omit',len(net),sum(net),float(avg),min(omit),max(omit))


if __name__ == '__main__':
    run()
