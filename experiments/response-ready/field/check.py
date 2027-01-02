"""Recount decisions, recalculate nominal spans and check perturbations."""
import csv
from datetime import datetime
from pathlib import Path
import subprocess
import sys
import clocks

base=Path(__file__).resolve().parent


def read(name):
    with (base/name).open() as f:
        return list(csv.DictReader(f))


def main():
    if not __debug__:
        raise RuntimeError('Run without -O')
    rows=read('index.csv')
    review=read('review.csv')
    assert len({r['doi'] for r in rows})==len(rows)==462
    selected={r['doi'] for r in rows if '4' in r['pages'] or r['keyword']=='1'}
    assert len(review)==len(selected)==67 and selected=={r['doi'] for r in review}
    assert all(r['screening_limit'] for r in review)
    for name in ['screen','clocks']:
        output=subprocess.check_output([sys.executable,str(base/(name+'.py'))],text=True)
        reference=(base/('counts.txt' if name=='screen' else 'clocks.txt')).read_text()
        assert reference.endswith(output) if name=='screen' else reference.startswith(output)
    a,b=clocks.ROWS[:2]
    fmt='%d %H:%M'
    starts=[datetime.strptime('07 19:15',fmt),datetime.strptime('07 16:58',fmt)]
    ends=[datetime.strptime('08 08:54',fmt),datetime.strptime('09 07:43',fmt)]
    assert int((min(ends)-max(starts)).total_seconds()/60)==819
    assert (starts[0]-starts[1]).total_seconds()/60==137
    assert round(clocks.compare(b)[3]-clocks.compare(a)[3])==145
    for px in (4,8):
        first,second=[clocks.corners(r,px) for r in (a,b)]
        assert min(r[3] for r in second)-max(r[3] for r in first)>96
        assert min(r[5] for r in first)>96
        for row in clocks.ROWS[1:]:
            changes=[r[5] for r in clocks.corners(row,px)]
            assert min(changes)<0<max(changes)
    print('462 DOI identifiers, 67 decisions, two nominal starts and five plot checks OK')


if __name__=='__main__':
    main()
