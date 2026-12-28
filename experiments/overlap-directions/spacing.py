"""Post-score cross-check of the strict triples and the cleaner pairs."""
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from runpy import run_path

here = Path(__file__).absolute().parent
folder = here.parent
test = run_path(str(here/'check.py'))
data = test['prepare']()
path = folder/'who-clicks'/'codas-voices.csv'
if sha256(path.read_bytes()).hexdigest()!='879389406673e17bd6e079bd2721025f433a3f36cd6bd66ad8345a7f4e9d59dc':
    raise ValueError(path)
with path.open() as f:
    # Voice indices start at zero, whereas our first data line is 2.
    voice = {int(v['row'])+2:v for v in csv.DictReader(f)}


def clear(v):
    return (Decimal(v['quality']) >= Decimal('1.2') and
            abs(Decimal(v['front_ms'])-Decimal(v['rear_ms']))<=Decimal('.1'))


for solo in [False,True]:
    ids = [i for i,r in data.items() if r[5] and (not solo or r[6])]
    for d,t in sorted({data[i][:2] for i in ids}):
        active = [i for i in ids if data[i][0]==d and data[i][1]<=t<data[i][2]]
        chosen = test['largest'](data,active,1000,True)
        if len(chosen)!=(2 if solo else 3):
            continue
        print('lines',chosen,'no co-detection',solo)
        for i in chosen:
            if i not in voice:
                print(i,'missing')
                continue
            v = voice[i]
            print(i,'delay_us',data[i][3],'spacing_ms',v['spacing_ms'],'clear',clear(v),
                  'upright',v['upright'],'third',v['third'])
        for i,j in combinations(chosen,2):
            if all(k in voice and clear(voice[k]) for k in (i,j)):
                gap = abs(Decimal(voice[i]['spacing_ms'])-Decimal(voice[j]['spacing_ms']))
                print(i,j,'difference_ms',gap,'separated',gap>=Decimal('.1'))
