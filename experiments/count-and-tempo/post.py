"""After scoring. Break the pairs only within the same training block."""
from bisect import bisect_left
import runpy
from pathlib import Path
import sys

import numpy as np

a = runpy.run_path(str(Path(__file__).with_name('analysis.py')))


def mix(rows):
    # Each training block contributes its original number of calls, even where
    # there is just one call. Remaining count is mixed inside block and bin.
    x,w = [],[]
    for block in sorted(set(rows[:,3])):
        sub = rows[rows[:,3]==block]
        u,v = a['distributions'](sub[:,:3])[1]
        x.extend(u)
        w.extend(v*len(sub)/len(rows))
    return np.array(x),np.array(w)


def main():
    data = a['read'](sys.argv[1])
    scores = []
    for clan in a['CLANS']:
        indexed = [(*item, i) for i,item in enumerate(data[clan])]
        training,test,_ = a['partition'](indexed)
        # Recover components by scanning all possible boundaries directly.
        day = [r[0] for r in data[clan]]
        group = [r[1] for r in data[clan]]
        spans = {}
        for d,g in zip(day,group):
            spans.setdefault(g,[]).append(d)
        ends = [d for d in sorted(set(day))
                if not any(min(v)<=d<max(v) for v in spans.values())]
        block = [bisect_left(ends,d) for d in day]
        split = 2*len(ends)//3
        assert {i for i,b in enumerate(block) if b<split} == set(training[:,3])
        for k,t in enumerate(test,split):
            assert {i for i,b in enumerate(block) if b==k} == set(t[:,3])
        training[:,3] = [block[int(i)] for i in training[:,3]]
        cuts = [sorted(training[:,0])[(len(training)*i-1)//10] for i in range(1,10)]
        banks = {}
        for row in training:
            banks.setdefault(bisect_left(cuts,row[0]),[]).append(row)
        forecast = {}
        for b,rows in banks.items():
            paired,free = a['distributions'](np.array(rows)[:,:3])
            forecast[b] = [paired, mix(np.array(rows)), free]
        losses = []
        for rows in test:
            label = []
            for r in rows:
                q = bisect_left(cuts,r[0])
                label.append(min(banks,key=lambda j:(abs(q-j),j)))
            loss = np.zeros(3)
            for k in sorted(set(label)):
                obs = rows[np.array(label)==k,2]
                loss += [sum(a['score'](model,obs)[0]) for model in forecast[k]]
            losses.append(loss/len(rows))
        avg = np.mean(losses,0)
        scores.append(avg)
        print(clan,'paired, product in block and bin, product in bin',*['%.8f'%v for v in avg])
    print('pooled',*['%.8f'%v for v in np.mean(scores,0)])


if __name__=='__main__':
    main()
