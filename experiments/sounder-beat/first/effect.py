"""python3 effect.py KNOWN/lines.csv NEW/lines.csv ATLANTIC-lines.csv.gz: how many echo lines of our finders are the beat?

The tables are on two public branches, see the README. Looked at after the count.
"""
import csv, gzip, sys

read = lambda f: list(csv.DictReader(gzip.open(f, 'rt') if f.endswith('gz') else open(f)))
gap = {r['recording']: 1000 * float(r['gap']) for f in ('practice_heard.csv', 'heard.csv') for r in read(f) if float(r['strength']) > 0}


def tell(name, rows):
    at = [r for r in rows if r['key'] in gap and abs(float(r['ms']) - gap[r['key']]) <= 3]
    late = [r for r in rows if 540 <= float(r['ms']) <= 556]
    print(f"{name}: {len(rows)} lines, {len(at)} at the gap of a beat that was heard in the recording ({100 * len(at) / len(rows):.1f} of 100), in {len({r['key'] for r in at})} recordings")
    print(f"  all lines between 540 and 556 ms: {len(late)}, without a heard beat {len([r for r in late if r['key'] not in gap])}")
    a = [r for r in at if r['answer'] in '01' and r['answer']]
    print(f"  backed by the four microphones: {sum(r['answer'] == '1' for r in a)}, not backed {sum(r['answer'] == '0' for r in a)}, cannot be asked {len(at) - len(a)}")


for name, f in (('T-4255, known sound', sys.argv[1]), ('T-4255, new sound', sys.argv[2])):
    rows = [dict(r, key=f"{r['recorder']}_{r['stamp']}") for r in read(f)]
    for look in '12': tell(f'{name}, look {look}', [r for r in rows if r['look'] == look])
rows = [dict(r, key=r['recording']) for r in read(sys.argv[3])]
for k in sorted({r['finder'] for r in rows}): tell(f'version 4 test, US Atlantic, finder "{k}"', [r for r in rows if r['finder'] == k])
