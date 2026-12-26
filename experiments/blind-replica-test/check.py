"""Score previously saved predictions. No access to the decoder or audio."""
from collections import Counter
from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path
import sys

RULES = ['filtered','magnitude','stereo','first']


def count_peaks(peaks, direct):
    found = 0
    pending = sorted(direct,reverse=True)
    for p in peaks:
        while pending and pending[-1]<p-240:
            pending.pop()
        if pending and pending[-1]<=p+240:
            pending.pop()
            found += 1
    return found


def fits(span, centers):
    return int(bool(centers) and span is not None and
               max(abs(span[0]-centers[0]),abs(span[1]-centers[-1]))<=240)


def score(row, truth, rule):
    seq = truth['direct']
    pred = row[rule]
    n = sum(map(bool,seq))
    hit = sum(map(fits,pred,seq))
    edges = max(sum(map(fits,perm,seq)) for perm in permutations(pred))
    direct = sorted(seq[0]+seq[1])
    echo = [t for t in truth['echo'] if all(abs(p-t)>480 for p in direct)]
    peaks = row['keep' if rule=='filtered' else 'raw']
    return Counter(truth=n, proposed=sum(p is not None for p in pred),
                   hit=hit, edges=edges, both=int(n==2 and hit==2),
                   false_B=int(n==1 and pred[1] is not None),
                   planted=len(direct), peaks=len(peaks),
                   matched=count_peaks(peaks,direct), copies=len(echo),
                   retained=sum(any(abs(t-p)<=240 for p in peaks) for t in echo))


def f1(c):
    return 2*c['hit']/(c['truth']+c['proposed'])


def total(rows, names):
    c = Counter()
    for k in names:
        c.update(rows[k])
    return c


def main(predfile, keyfile):
    raw = predfile.read_bytes()
    pred = json.loads(raw)
    key = json.loads(keyfile.read_bytes())
    if set(key)!=set(pred) or len(key)!=273:
        raise ValueError('Incomplete challenge')
    print('predictions SHA-256',sha256(raw).hexdigest())
    scores = {}
    for rule in RULES:
        rows = {k:score(pred[k],key[k],rule) for k in key}
        scores[rule] = rows
        for panel in ['all','clean','echo','single']:
            ids = [k for k,v in key.items() if panel in ('all',v['panel'])]
            c = total(rows,ids)
            print(rule,panel,len(ids),dict(c),'F1',round(f1(c),5))
        print('miss or extra source',rule,
              ' '.join(k for k,c in rows.items()
                       if c['hit']!=c['truth'] or c['false_B']))
    files = sorted({clip for v in key.values() for clip in v['files']})
    for clip in files:
        ids = [k for k,v in key.items() if clip not in v['files']]
        a,b,c,d = [f1(total(scores[rule],ids)) for rule in RULES]
        print('omit',clip,'F1 gains',*[round(a-t,5) for t in (b,c,d)])


if __name__ == '__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
