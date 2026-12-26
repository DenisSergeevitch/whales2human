"""Hide the bearing from both acoustic voters."""
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

E = Path(__file__).absolute().parents[1]
W = E / 'who-clicks'
sys.path.insert(0, str(W))
import codas
import codas_after as ca

files = {
    'hawaii-codas-encounters.csv': '5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66',
    'hawaii-codas-minutes.csv': 'f99bafc2a8d71b2bba0a93c9436eb7cd1e423d7e06c8159ae1d3ecbb8f7532e8',
    'hawaii-codas.csv': '04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0',
    'who-clicks/codas-voices.csv': '879389406673e17bd6e079bd2721025f433a3f36cd6bd66ad8345a7f4e9d59dc',
}
names = ['spacing','spectrum','level','tempo','recent','three','five']


def features(c):
    return {k:c[k] for k in ('v','bands','db','tempo','t')}


def vote(x, y, m):
    def distances(a):
        return [abs(a['v']-m['v']), float(np.linalg.norm(a['bands']-m['bands'])),
                abs(a['db']-m['db']), abs(a['tempo']-m['tempo']), m['t']-a['t']]
    v = [int(np.sign(round(b-a,6))) for a,b in zip(distances(x),distances(y))]
    return np.array(v+[np.sign(sum(v[:3])), np.sign(sum(v))], int)


def score(cases, label):
    out = []
    for own, other, target in cases:
        x,y = sorted((own,other), key=lambda c:c['row'])
        pred = vote(features(x), features(y), features(target))
        out.append(pred if x is own else -pred)
    s = np.array(out).reshape(-1,7)
    win = s > 0

    def line(name, z):
        print(name, len(z), 'hits', (z>0).sum(0).tolist(), 'ties', (z==0).sum(0).tolist())

    print(label, names)
    line('all',s)
    for i, lab in [(1,'stay'),(-1,'switch'),(0,'time tie')]:
        line(lab,s[s[:,4]==i])
    for i in (0,4):
        print('three vs', names[i], 'gain loss', int(sum(win[:,5]&~win[:,i])),
              int(sum(~win[:,5]&win[:,i])))
    for field in codas.TEST:
        idx = np.array([m['field']==field for _,_,m in cases],bool)
        line(field,s[idx])
        print('omit delta vs spacing and recent',
              [int(sum(win[~idx,5])-sum(win[~idx,j])) for j in [0,4]])
    for (_,_,m), v in zip(cases,s):
        if min(v) <= 0:
            print('row', m['row'], m['enc'], v.tolist())


def main():
    for p, digest in files.items():
        if sha256((E/p).read_bytes()).hexdigest() != digest:
            raise ValueError(p)
    some = codas.runs(E,codas.TEST)
    pool = [m for m in some if m['coda'] and all(codas.before(some,m))]
    clear = ca.clear_runs(E,W,codas.TEST)
    cases = ca.cases_of(clear)
    print('before quality, clear runs, selected',len(pool),len(clear),len(cases))
    print('scored fields', sorted({(m['field'],m['enc']) for _,_,m in cases}))
    score([c for c in cases if all(c[2]['t']-p['t']<=60 for p in c[:2])], 'both <=60 s')
    score(cases, 'parent')


if __name__ == '__main__':
    main()
