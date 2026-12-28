"""Audit the upstream Pacific table, detector repair and original selection ledger."""
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import csv

HERE = Path(__file__).resolve().parent
OLD, NEW = 'distil-echoes/', 'who-calls-next/'


def read(name, digest):
    data = (HERE/(name+'.csv')).read_bytes()
    assert sha256(data).hexdigest() == digest
    return list(csv.DictReader(data.decode().splitlines()))


def stamp(name):
    return '20'+'_'.join(Path(name).name.split('.')[0].split('_')[-2:])


def common(old, raw):
    previous = {Path(r['file']).stem: (r['sha256'], r['md5']) for r in read(OLD+'recordings',
                '82e74fec1ba25b5905f733122373ab6d13ea934a9c521c357cd776d7603350ef')
                if r['sea'] == 'Pacific islands'}
    files = defaultdict(set)
    for name, digest in [('deep-callers/recordings','84e5ecd72ecb15b318768d9ef5a221ecef1b418ec4c79bae313695b29e4a95c0'),
                         (NEW+'recordings','510502e300b8ce95e945e9b624b06260904c63ab99c4ba5886a18e8bb8cee98d')]:
        for r in read(name, digest):
            files[r['deployment'], stamp(r['file'])].add((r['sha256'], r['md5']))
    shared = set()
    for r in old:
        key = r['deployment'], stamp(r['file'])
        if files[key] == {previous[r['file']]}:
            shared.add(key)
        r['file'] = key[1]
    return shared & {filekey(r) for r in raw}


def filekey(r):
    return r['deployment'], r['file']


def events(rows):
    groups, copies = defaultdict(list), Counter()
    for line, r in enumerate(rows):
        t = D(r['start'])
        gaps = tuple(map(D, r['gaps'].split()))
        key = filekey(r), t, gaps
        copies[key] += 1
        groups[filekey(r)].append((t, line, (key, copies[key]), gaps))
    out = {'near': defaultdict(set), 'control': defaultdict(set)}
    for group in groups.values():
        for (s, _, a, x), (t, _, b, y) in combinations(sorted(group), 2):
            if t-s < D('.5'):
                band = 'near'
            elif 1 <= t-s < 3:
                band = 'control'
            else:
                continue
            d = out[band]
            d['pairs'].add((a,b))
            if min(len(x), len(y)) < 2:
                continue
            diff = sum(y[:2])-sum(x[:2])
            lo, mid, hi = sorted((D(0), y[0]-x[0], diff))
            if max(mid-lo, hi-mid) <= D('.75'):
                d['prefix'].add((a,b))
                if min(len(x), len(y)) >= 3 and abs(diff+y[2]-x[2]-mid) <= D('.75'):
                    d['fourth'].add((a,b))
    ids = {(key, i+1) for key, n in copies.items() for i in range(n)}
    for d in out.values():
        d['calls'] = ids
    return out


def audit():
    old = read(OLD+'pacific_calls','358acdbbbbc770c446aaf3022154d958dcfecf1871a34082934a74e55448c2a8')
    raw = read(NEW+'calls','264fa5e337be54bb1bc4ebf029538adb3d685436a1f326aa075805020932e45f')
    reasons = read(NEW+'every-call','71565447d05ff52ebfbf1dbe18d5052e3c37fe0affff038ef14d78e5a4f4a62a')
    shared = common(old, raw)
    assert len(raw) == len(reasons)
    for r, reason in zip(raw, reasons):
        assert filekey(r) == filekey(reason) and r['start'] == reason['start']
        r['reason'] = reason['counts']
    def subset(rows):
        return [r for r in rows if filekey(r) in shared]
    stages = {'raw':subset(raw), 'previous':subset(old)}
    prev = 'raw'
    for key, veto in [('voters','no: recorder'),('voiced','no: main pulse'),('deecho','no: echo')]:
        stages[key] = [r for r in stages[prev] if not r['reason'].startswith(veto)]
        prev = key
    stages['yes'] = [r for r in stages[prev] if r['reason'].startswith('yes:')]
    stretches = {(filekey(r), int(r['stretch'])) for r in read(NEW+'mended-stretches',
        '2def8b2099239dff639fbe78bdf6acaed74d2d2a1a1b32ead0d88d6cd1407712')}
    def reread(rows):
        return [r for r in rows if (filekey(r), int(D(r['start'])//240)) in stretches]
    delta = reread(subset(read(NEW+'mended-calls',
        '9975a0c5265fa09069a949ba946d76d8ab0c1dbc27efb6d20cdc4291d0879397')))
    stages['reread'] = reread(stages['raw'])
    stages['mended'] = [r for r in stages['reread'] if not any(d['what']=='out' and filekey(d)==filekey(r)
                         and abs(D(d['start'])-D(r['start'])) < D('.003') for d in delta)]
    stages['mended'].extend(d for d in delta if d['what']=='in')
    ref = dict(previous='raw', voters='raw', voiced='voters', deecho='voiced',
               yes='deecho', reread='raw', mended='reread', raw='raw')
    panels = {k: events(v) for k,v in stages.items()}
    for stage, rows in stages.items():
        for band, current in panels[stage].items():
            result = dict(stage=stage,comparison=ref[stage],band=band,files=len({filekey(r) for r in rows}),
                          deployments=len({r['deployment'] for r in rows}))
            for key in ('calls','pairs','prefix','fourth'):
                a,b = panels[ref[stage]][band][key], current[key]
                result[key] = len(b)
                result[key+'_kept'] = len(a & b)
                result[key+'_lost'] = len(a-b)
                result[key+'_added'] = len(b-a)
            yield result


if __name__ == '__main__':
    rows = list(audit())
    with (HERE/'id-echoselect.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
