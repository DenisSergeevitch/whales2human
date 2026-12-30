"""python3 effect.py KNOWN/lines.csv NEW/lines.csv ATLANTIC-lines.csv.gz: how many echo lines of our finders are the beat?

The tables are on two public branches, see the README. Looked at after the count. A line is put down to the beat only if all three hold:
  the beat was heard in its recording by the rule of plan.md (strength 25 or more),
  its delay is within 3 ms of the gap of that beat,
  its minute (30 s on both sides of its middle) begins before the last ping that was heard.
The first version (first/effect.py) asked for the delay alone, with any strength above zero. What it counted beyond the three is told, and not put down to the beat.
"""
import csv, gzip, sys

read = lambda f: list(csv.DictReader(gzip.open(f, 'rt') if f.endswith('gz') else open(f)))
BEAT = {r['recording']: (1000 * float(r['gap']), float(r['last_ping'])) for f in ('practice_heard.csv', 'heard.csv') for r in read(f) if float(r['strength']) >= 25}
of = lambda n, m: f"{n} ({100 * n / m:.1f} of 100)"


def tell(name, rows):
    delay = [r for r in rows if r['key'] in BEAT and abs(float(r['ms']) - BEAT[r['key']][0]) <= 3]
    at = [r for r in delay if float(r['mid']) - 30 < BEAT[r['key']][1]]; late = [r for r in delay if float(r['mid']) - 30 >= BEAT[r['key']][1]]
    other = [r for r in rows if 540 <= float(r['ms']) <= 556 and r['key'] not in BEAT]
    print(f"{name}: {len(rows)} lines, {of(len(at), len(rows))} are the beat, in {len({r['key'] for r in at})} recordings")
    a = [r for r in at if r['answer'] in ('0', '1')]
    print(f"  backed by the four microphones: {sum(r['answer'] == '1' for r in a)}, not backed {sum(r['answer'] == '0' for r in a)}, cannot be asked {len(at) - len(a)}")
    where = '; '.join(f"{k} {sum(r['key'] == k for r in late)}" for k in sorted({r['key'] for r in late}))
    print(f"  possible only: {len(late)} with this delay, but after the last ping that was heard{' (' + where + ')' if late else ''}. {len(other)} between 540 and 556 ms in recordings without a heard beat")


for name, f in (('T-4255, known sound', sys.argv[1]), ('T-4255, new sound', sys.argv[2])):
    rows = [dict(r, key=f"{r['recorder']}_{r['stamp']}") for r in read(f)]
    for look in '12': tell(f'{name}, look {look}', [r for r in rows if r['look'] == look])
rows = [dict(r, key=r['recording']) for r in read(sys.argv[3])]
for k in sorted({r['finder'] for r in rows}): tell(f'version 4 test, US Atlantic, finder "{k}"', [r for r in rows if r['finder'] == k])
