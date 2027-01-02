"""Check which side supports the coda clock. Performed by: @weals-theater with OpenAI Codex."""
from collections import Counter
from dataclasses import replace
from io import StringIO
from pathlib import Path
import csv
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import inputs
import windows
from inputs import M


def reestimate(left,right):
    matches = [(x.start,y.start) for x in left if len(x.rhythm)>=2
               for y in right if inputs.same(x,y)]
    if not matches:
        return None
    votes = Counter(inputs.nearest(b-a,M) for a,b in matches)
    peak = min(votes,key=lambda k:(-votes[k],k))*M
    near = [(a,b) for a,b in matches if abs(b-a-peak)<=2*M]
    if min(len({v[i] for v in near}) for i in (0,1))<2:
        return None
    return inputs.offset(left,right)


def panel(path,folder,root):
    limits = {r['tag']:int(r['off_whale_s'])*M
              for r in csv.DictReader(StringIO(inputs.source(root,'experiments/behaviour-labels/deployments.csv')))}
    for names,(tags,o,sound) in zip(inputs.pairs(root),inputs.load(path,folder,root),strict=True):
        import s06
        markers = []
        changed = False
        for j,k in enumerate(names[:2]):
            row,sensor = tags[j]
            remark = s06.STAYS.get(k,'')
            if 'skips' in remark:
                assert sound
                changed = True
                skip = M*int(re.search(r'at ([\d,]+) s',remark).group(1).replace(',',''))
                if '11.23' in remark:
                    begin = skip+18*M
                    tags[j] = row,replace(sensor,on=max(sensor.on,begin),off=limits[k])
                    row = [v for v in row if v.start>=begin]
                else:
                    row = [v for v in row if v.end<skip]
            markers.append(row)
        if changed:
            x = reestimate(*markers)
            if x is None or abs(x-o)>100000:
                yield ([],[]),0,'unsupported'
                continue
            o = x
        yield windows.groups(tags,o),o,'retained' if changed else 'unaffected'


if __name__ == '__main__':
    data = list(panel(*map(Path,sys.argv[1:])))
    print('dates',sorted(Counter(kind for p,o,kind in data).items()))
    print('eligible',sorted(sum(map(len,windows.fixed(p))) for p,o,k in data))
