"""Count feasible legal partitions after freezing the selected peer."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent
PIN = 'a1fe937813656cc2ba82c924be41a08dc0772e482706bc8717ea3bd0f9ff6694'


def recount(path, helper):
    if sha256(helper.read_bytes()).hexdigest() != PIN:
        raise ValueError('Check peer.py version')
    m = run_path(str(helper))
    rows, offsets = m['load'](path)
    fits = m['fits']
    for src in rows:
        if 'gap' not in src['issued']:
            continue
        t = src['t']
        proposal = src['offers']['gap'][1]
        hits = []
        for dst in rows:
            delta = offsets.get((src['tag'],dst['tag']))
            if delta is not None and len(dst['t']) == len(t) and fits(t,dst['t'],proposal,delta):
                hits.append((dst,delta))
        if len(hits) != 1:
            continue
        peer, offset = hits[0]
        agree = 'gap' in peer['issued'] and peer['offers']['gap'][1] == proposal
        pooled = fits(t,peer['t'],[range(len(t))],offset)
        sizes = sorted(map(len,proposal))
        totals = Counter()
        for split in m['B']['S']['parts'](len(t)):
            ok = fits(t,peer['t'],split,offset)
            assert not pooled or ok
            totals['legal'] += 1
            totals['pass'] += ok
            if sorted(map(len,split)) == sizes:
                totals['same'] += 1
                totals['same_pass'] += ok
        assert totals['same_pass'] >= 1
        yield agree,'gap' in src['right'],pooled,totals


if __name__ == '__main__':
    data = list(recount(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else HERE/'peer.py'))
    print('scope views pooled alternatives all_pass histogram (passing, legal): views')
    for label,flag in [('all',None),('agree',0),('exact',1),('wrong',1),('disagree',0)]:
        subset = [r for r in data if flag is None or r[flag]==(label in ('agree','exact'))]
        for num,den in [('pass','legal'),('same_pass','same')]:
            counts = [(r[3][num],r[3][den]) for r in subset]
            print(label,den,len(subset),sum(r[2] for r in subset),
                  sum(x>1 for x,y in counts),sum(x==y for x,y in counts),
                  dict(sorted(Counter(counts).items())))
