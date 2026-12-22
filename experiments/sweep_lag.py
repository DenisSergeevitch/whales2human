"""T-777. S06 and S19A. Time in seconds, angles in radians."""
from collections import defaultdict
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import csv
import sys

import numpy as np
from scipy.io import loadmat

TAGS = '106a 114a 119a 061b 078a 085a 090a 091a 097a 100a 103a 115b'.split()
END = {'061b': 26830, '078a': 35600, '085a': 34260, '106a': 30655, '119a': 33470}


def verify(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)
    return path


def sources(root):
    path = verify(root/'S19A/retag.csv',
                  '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    tags = defaultdict(list)
    with path.open(encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            tags[r['Tag'][2:]].append((D(r['TsTo']), r))
    pins = Path(__file__).resolve().parents[1]/'experiments/translator/sensors.sha256'
    for line in pins.read_text().splitlines():
        digest, name = line.split()
        tag = name[5:9]
        if tag not in TAGS:
            continue
        x = loadmat(verify(root/'S06'/name, digest), squeeze_me=True,
                    variable_names=['fs', 'p', 'head', 'pitch', 'roll', 'Mw'])
        assert x['fs'] == 10
        end = min(min(len(x[k]) for k in ('head', 'pitch', 'roll', 'p')) / 10,
                  END.get(tag, 1e10) - 30)
        day = sorted(tags[tag], key=lambda z: z[0])
        a, b = [[s for s, r in day if r['Focal'] == role] for role in ('0.0', '1.0')]
        yield tag, x, day, a, b, end


def offset(a, b):
    return abs(np.angle(np.exp(1j*(a-b))))


def panel(x, i, h, v, mode):
    z, p, r, a = [x[k][i:i+61] for k in ('p', 'pitch', 'roll', 'head')]
    vel = np.sign(-np.diff(z[::10]))
    nose = np.sign(np.sin(p[:50:10]))
    course = np.unwrap(a)-a[0]
    side = np.sign(course[abs(course) > np.deg2rad(3)])
    travel = np.abs(np.diff(np.unwrap(r))).reshape(6, 10).sum(axis=1)
    first = nose == vel[:-1]
    later = nose == vel[1:]
    y = {'one-way': (later & ~first).mean(),
         'net': later.mean() - first.mean(),
         'unsigned': (vel[:-1] != vel[1:]).mean()}[mode]
    return [offset(a[-1], h), abs(z[-1]-z[0]-6*(z[0]-x['p'][i-10])),
            y,
            np.sum(np.diff(side) != 0), abs(p[-1]-v),
            travel.max()/travel.sum() if travel.sum() else 0]


def movement(root, mode):
    for tag, x, rows, _, b, end in sources(root):
        past = []
        for s, r in rows:
            if int(r['nClicks']) < 4 or s < 0:
                continue
            g = [D(r[f'ICI{i}'] or 0) for i in (1, 2, 3)]
            if min(g) < D('0.010'):
                continue
            q = s+sum(g)
            if r['Focal'] == '1.0':
                past.append((s, q))
                continue
            if r['Focal'] != '0.0' or s < 8 or float(q)+8.2 >= end:
                continue
            if any(s-1 <= u <= q for u in b):
                continue
            ref = next(((u, t) for u, t in reversed(past) if s-u <= 60 and t < s), None)
            if ref is None:
                continue
            u, t = ref
            j = int(q*10)
            h, v = x['head'][int(u*10)], x['pitch'][int(u*10)]
            label = panel(x, j+1, h, v, mode)
            pre = panel(x, j-60, h, v, mode)
            state = [np.log(float(t-u)), float(q-u), *pre]
            for key in ('p', 'pitch', 'roll', 'head'):
                a = x[key][j-60:j+1]
                delta = np.diff(np.unwrap(a) if key in ('roll','head') else a)
                state.extend([a[-1], delta.sum(), abs(delta).sum(), delta[-10:].sum()])
            cue = np.log(float(g[0]))-np.log(float(g[-1]))
            if np.isfinite([*state,cue,label[2]]).all():
                yield tag, q, [*state,cue], label[2]


def predict(x, y, v):
    scale = x.std(axis=0)
    scale[scale==0] = 1
    a, b = [(mat-x.mean(axis=0))/scale for mat in (x,v)]
    eye = np.eye(x.shape[1])
    beta = np.linalg.solve(a.T@a+eye, a.T@(y-y.mean()))
    other = np.linalg.lstsq(np.vstack((a,eye)), np.r_[y-y.mean(),np.zeros(len(eye))],rcond=None)[0]
    assert np.allclose(beta,other,atol=1e-9,rtol=1e-9)
    return b@beta+y.mean(), beta[-1]


def pitch_check(root):
    for tag, x, _, _, _, stop in sources(root):
        ix = np.arange(0, int(stop*10)-10, 10)
        a, b = x['pitch'][ix], x['p'][ix]-x['p'][ix+10]
        ok = np.isfinite(a+b) & (a!=0) & (b!=0)
        same = np.mean(np.sign(np.sin(a[ok])) == np.sign(b[ok]))
        print('up and down conventions',tag,int(ok.sum()),round(same,5),round(1-same,5))


def score(rows, mode, case, out):
    use = []
    last = defaultdict(lambda: D('-100'))
    for item in sorted(rows,key=lambda r:r[:2]):
        day, q = item[:2]
        if case=='spaced' and q-last[day]<12 or case=='omit119' and day=='119a':
            continue
        last[day] = q
        use.append(item)
    tag = np.array([r[0] for r in use])
    x = np.array([r[2] for r in use])
    y = np.array([r[3] for r in use])
    scores, slopes = [], []
    print(mode,case,len(tag),'zeros',sum(y==0))
    for d in sorted(set(tag)):
        test = tag==d
        z, t = x[test], y[test]
        ctrl = z.copy()
        ctrl[:,-1] = np.roll(z[:,-1], -(len(z)//2))
        hist, _ = predict(x[~test,:-1],y[~test],z[:,:-1])
        pair, beta = predict(x[~test],y[~test],np.vstack([z,ctrl]))
        alt, fake = np.split(pair,2)
        pred = np.column_stack((hist,alt,fake,np.zeros(len(t))))
        mae = abs(pred-t[:,None]).mean(0)
        print(d,len(t),*np.round(mae,7),round(beta,7))
        scores.append(mae)
        slopes.append(beta)
        for i, pos in enumerate(np.flatnonzero(test)):
            print(mode,case,d,use[pos][1],t[i],*pred[i],sep='\t',file=out)
    base,new,shift,zero = np.mean(scores,axis=0)
    delta = np.subtract(*np.array(scores).T[:2])
    omit = (delta.sum()-delta)/(len(scores)-1)
    print('score',mode,case,*np.round([base,new,shift,zero,base-new,1-new/base,
                                      np.mean(slopes),min(omit),max(omit)],9),int(sum(delta>0)))


if __name__=='__main__':
    root = Path(sys.argv[1])
    pitch_check(root)
    with open(sys.argv[2], 'x') as out:
        for mode in ('one-way','net','unsigned'):
            rows = list(movement(root,mode))
            score(rows,mode,'full',out)
            if mode=='net':
                for case in ('spaced','omit119'):
                    score(rows,mode,case,out)
