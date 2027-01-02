"""Line membership only. No raw samples or click catalogues."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import math
from pathlib import Path
import sys


def read(raw, digest):
    assert sha256(raw).hexdigest() == digest
    return list(csv.DictReader(raw.decode('utf-8-sig').splitlines()))


rows = read(Path(sys.argv[1]).read_bytes(),
            '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
dep = read((Path(__file__).parent/'behaviour-labels'/'deployments.csv').read_bytes(),
           'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee')
assert sum(r['Tag']=='sw061b' for r in rows)==1270
assert not any(r['Tag']=='sw061c' for r in rows)
assert all(r['Tag']=='sw061b' for r in rows[:218])
bounds = {r['tag'][-4:]: (float(r['on_whale_s'])+60, float(r['off_whale_s'])-60)
          for r in dep if r['tag'] in ('sw15_061b','sw15_061c')}


def select(pad):
    left = max(bounds['061b'][0],bounds['061c'][0]+3832+pad)
    right = min(bounds['061b'][1],bounds['061c'][1]+3832-pad)
    groups = defaultdict(Counter)
    for line,r in enumerate(rows,2):
        if r['Tag']!='sw061b' or float(r['nClicks'])<4:
            continue
        start,duration = float(r['TsTo']),float(r['Duration'])
        gaps = [float(r['ICI'+str(i)]) for i in range(1,4)]
        if not all(map(math.isfinite,[start,duration,*gaps])) or duration<0 or min(gaps)<=0:
            continue
        if left<=start and start+max(duration,sum(gaps))<=right:
            c = groups[r['REC']]
            role = int(float(r['Focal']))
            c['safe',role]+=1
            if line<=219:
                c['joined',role]+=1
    return groups


panels = {pad: select(pad) for pad in (0, 5, 305)}
groups = panels[5]
assert len(groups)==17 and sum(c['safe',i] for c in groups.values() for i in (0,1))==1148
assert sum(min(c['safe',0],c['safe',1])>0 for c in groups.values())==9
with Path(__file__).with_name('id-bandnull-wearer.csv').open('w',newline='') as f:
    w = csv.writer(f,lineterminator='\n')
    w.writerow(['REC','safe0','safe1','joined0','joined1'])
    for rec,c in sorted(groups.items()):
        w.writerow([rec,c['safe',0],c['safe',1],c['joined',0],c['joined',1]])


def mixed(c):
    return min(c['safe',i] for i in (0,1)) > 0


def both(c):
    return min(c['joined',i] for i in (0,1)) > 0


common = set.intersection(*({rec for rec,c in block.items() if both(c)}
                            for block in panels.values()))
with Path(__file__).with_name('id-bandnull-wearer-margins.csv').open('w',newline='') as f:
    w = csv.writer(f,lineterminator='\n')
    w.writerow(['margin_s','openings','mixed_groups','mixed_openings','joined0_mixed',
                'joined1_mixed','both_joined','both_at_every_margin'])
    for pad,block in panels.items():
        subset = [c for c in block.values() if mixed(c)]
        w.writerow([pad,sum(c['safe',i] for c in block.values() for i in (0,1)),
                    len(subset),sum(c['safe',i] for c in subset for i in (0,1)),
                    *(sum(c['joined',i] for c in subset) for i in (0,1)),
                    sum(map(both,subset)),len(common)])
