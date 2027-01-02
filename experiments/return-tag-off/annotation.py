"""Which entries of the return correction depend on the repaired S19A rows?"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from recheck import archive, OFF

# mend.py at 63d1ada with the original row positions and later parts appended.
AMENDED = {
    'clicks': '58f7b080d641f9a0a306d9b752661a390af46ddd032c0a27537c158d257a0071',
    'split': '8351d107d0d365ebe27d778b8a428c37c540effe7d870628b4e52e71407d9de4',
    'aligned': 'd8b266bf68c2402c3f0bccd5a715a1cd89b988d7908c16ae4b46cd75ab903c5f',
}


def read(path, pin):
    if sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError('Check input version of '+path.name)
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return dict(enumerate(csv.DictReader(stream), 2))


def bouts(rows, sources, eps):
    # Only the nearest Bout enters the primary partition in #3491 and #3504.
    times = defaultdict(list)
    for r in rows.values():
        if r['Tag'] in ('sw061b', 'sw100b'):
            times[r['Tag']].append((D(r['TsTo']), int(r['Bout'])))
    result = {}
    for j, r in sources.items():
        start = D(r['TsTo'])
        gaps = [(abs(start-t), b) for t,b in times[r['REC'][:6]]]
        gap = min(g for g,b in gaps)
        tags = {b for g,b in gaps if g==gap}
        result[j] = min(tags), gap>eps, len(tags)>1
    return result


def alternative(rows, end, clock, extra=False):
    """Same eligibility as clock.alternate, or just the 103a input to the main clock."""
    tags = clock['DAYS'][-1:] if extra else clock['DAYS'][:-1]
    groups, peers = defaultdict(list), defaultdict(list)
    disputed, broken = set(), set()
    for j,r in rows.items():
        rec = r['REC']
        tag = rec[2:6]
        if extra:
            if r['Tag']!='sw103a' or tag!='103a':
                continue
        elif tag[:3] not in {d[:3] for d in tags}:
            continue
        start = D(r['TsTo'])
        if end and tag=='106a' and start>=OFF:
            continue
        gaps = tuple(D(r.get(f'ICI{k}', '0')) for k in range(1, int(D(r['nClicks']))))
        wearer = D(r['Focal'])==1
        if any(g<=0 for g in gaps):
            if extra:
                raise ValueError('Invalid gap on 103a')
            broken.add(j)
            gaps = ()
        elif wearer and gaps and not extra:
            pool = peers[tag[:3], len(gaps)]
            for view, number, prior in pool:
                if view!=tag and all(abs(a-b)<=clock['EPS'] for a,b in zip(gaps,prior)):
                    disputed.update([number,j])
            pool.append((tag,j,gaps))
        if tag in tags:
            groups[rec].append(clock['Call'](j, wearer, start, gaps))
    cases = {d:[] for d in tags}
    kept = list(clock['events'](groups, disputed, views=(), broken=broken))
    for x in kept:
        if x.lag>1:
            cases[x.rec[2:6]].append(x)
    return cases, (len(broken),len(disputed),len(kept))


def flags(x):
    return (*x.cell, x.span<D('.5'), x.lag<=3)


def sensitivity(clock, days, reference, counts):
    pred = clock['forecasts'](days)
    cases = {(x.rec, *x.rows): flags(x) for x in pred}
    if len(cases)!=len(pred):
        raise ValueError('Repeated triple')
    print('incomplete / disputed / eligible / scored', *counts, len(cases))
    if reference is not None:
        old, new = reference.keys()-cases.keys(), cases.keys()-reference.keys()
        shared = reference.keys() & cases.keys()
        changes = [sum(cases[k][i]!=reference[k][i] for k in shared) for i in range(4)]
        print('dropped / new / shared, changed young / sparse / fast / early',
              len(old), len(new), len(shared), *changes)
        for k in sorted(old | new | {z for z in shared if cases[z]!=reference[z]}):
            print(' ', *k, *(''.join(str(int(b)) for b in src[k]) if k in src else '-'
                             for src in (reference, cases)))
    scores = []
    for d,xs in days.items():
        if not xs:
            continue
        losses = [clock['loss'](x,pred[x],flags(x)[2]) for x in xs]
        a,b = map(mean, zip(*losses))
        scores.append((a,b))
        print(' ', d, len(xs), sum(x.lag<=3 for x in xs), f'{a:.8f} {b:.8f}')
    a,b = map(mean, zip(*scores))
    print('equal dates, history / tempo / gain', f'{a:.8f} {b:.8f} {a-b:+.8f}')
    return cases


def main(data, amendments):
    clock,_,study = archive()
    calls = read(data/'S01/sperm-whale-dialogues.csv', clock['HASHES'][0])
    sources = {j:r for j,r in calls.items() if r['REC'] in study['MULTIPLE']}
    original = read(data/'S19A/sw103a.csv', clock['HASHES'][1])
    initial = bouts(original, sources, clock['EPS'])
    before = {}
    print('S01 calls checked for Bout', sorted(Counter(r['REC'] for r in sources.values()).items()))
    for version in ['original', *AMENDED]:
        rows = original if version=='original' else read(amendments/(version+'.csv'), AMENDED[version])
        links = bouts(rows, sources, clock['EPS'])
        late = Counter(int(D(r['Focal'])) for r in rows.values()
                       if r['Tag']=='sw106a' and D(r['TsTo'])>=OFF)
        print(version, len(rows), 'late focal / other', late[1], late[0])
        print('changed Bout / over 2 ms / cross-Bout tie status',
              *(sum(links[j][i]!=initial[j][i] for j in sources) for i in range(3)))
        print('over 2 ms', sorted(j for j,v in links.items() if v[1]))
        print('ties', sorted(j for j,v in links.items() if v[2]))
        if any(links[j][0]!=initial[j][0] for j in sources):
            raise ValueError('Refit primary comparisons with changed Bouts')
        extra, info = alternative(rows, False, clock, True)
        print('103a eligible / scored', info[-1], len(extra['103a']))
        for end in [False, True]:
            print('cut', int(end))
            days,counts = alternative(rows, end, clock)
            primary = sensitivity(clock, days, before.get(end), counts)
            if version=='original':
                before[end] = primary


if __name__=='__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('data', type=Path)
    p.add_argument('amendments', type=Path)
    args=p.parse_args()
    main(args.data, args.amendments)
