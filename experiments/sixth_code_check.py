"""Independent S03 selection, features and augmented least-squares replay."""
import csv
from collections import Counter
from hashlib import sha256
from itertools import groupby, product
from math import log
from pathlib import Path
import sys

import numpy as np


def records(path, second):
    if sha256(path.read_bytes()).hexdigest() != "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d":
        raise ValueError("S03 required")
    seen = set()
    with path.open(newline="", encoding="utf8") as stream:
        reader = csv.reader(stream)
        names = next(reader)
        assert names[1]=="autovpkcodastr" and names[12:14]==["date","ICI1"]
        for i, row in enumerate(reader, 2):
            word = row[1]
            observed = tuple(float(v) for v in row[13:] if v)
            if len(observed)<5 or len(word)!=len(observed)+1 or not set(word)<={"a","i"}:
                continue
            if not all(np.isfinite(v) and v>0 for v in observed):
                continue
            identity = word, observed
            assert identity not in seen, ("repeated label and timing record", i)
            seen.add(identity)
            letters = tuple(int(s=="a") for s in word[:5])
            is_rare = int(sum(letters)<3)
            positions = np.flatnonzero(np.array(letters[1:]) == is_rare)
            if second and len(positions)==0:
                continue
            target = (int(word[5]=="a")==is_rare) if second else word[5]!=word[4]
            gaps = np.array(observed[:4])
            transitions = np.abs(np.diff(letters))
            codes = [int(letters==p) for p in product((0,1), repeat=5)]
            run = len(list(next(groupby(reversed(letters)))[1]))
            base = [*np.log(gaps), log(gaps.sum()), *letters, *codes, *transitions, run,
                    sum(z==letters[4] for z in letters), *np.eye(4)[np.argmax(gaps)],
                    np.ptp(np.log(gaps))]
            additions = []
            for j in range(4):
                h = np.roll(gaps,-j)
                additions.append(np.mean(np.log(h[positions])) if second
                                 else transitions[np.argmax(h)])
            yield int(row[12]), word[:5], int(target), base, additions


def estimate(x, y, train, models):
    matrix = np.column_stack([np.ones(len(x)),x])
    sd = np.std(x[train],axis=0)
    # The unpenalized intercept absorbs the shift by the training mean.
    penalty = np.diag(np.r_[0, np.where(sd<1e-12,1,sd)*np.sqrt(10)])
    lhs = np.vstack((matrix[train],penalty))
    rhs = np.r_[y[train],np.zeros(len(penalty))]
    coef = np.linalg.lstsq(lhs,rhs,rcond=None)[0]
    return [np.clip(t@coef[1:]+coef[0],0,1) for t in models]


def check(path, second, earlier):
    calls = list(records(path,second))
    count = Counter(r[0] for r in calls)
    dates, prefixes, event, history, cues = map(np.array,zip(*(r for r in calls if count[r[0]]>=2)))
    totals, cases = [], 0
    for day in np.unique(dates):
        train = dates<day if earlier else dates!=day
        test = dates==day
        if earlier and (len(set(dates[train]))<5 or sum(train)<30):
            continue
        cases += int(sum(test))
        base, = estimate(history,event,train,[history[test]])
        plus = estimate(np.c_[history,cues[:,0]],event,train,
                        [np.c_[history[test],c] for c in cues[test].T])
        weights = Counter(prefixes[train])
        positive = Counter(prefixes[train & (event==1)])
        prior = [((positive[s]+5*sum(event[train])/sum(train))/(weights[s]+5))
                 for s in prefixes[test]]
        brier = lambda predicted: np.mean(np.square(event[test]-predicted))
        totals.append([brier(base), brier(plus[0]), brier(prior), np.mean(list(map(brier,plus)))])
    a = np.asarray(totals)
    diff = a[:,0]-a[:,1]
    omitted = np.array([np.mean(np.delete(diff,i)) for i in range(len(a))])
    print("minority" if second else "switch","forward" if earlier else "held",
          cases,len(a), *np.round(np.mean(a,axis=0),9), "minimum",round(min(omitted),9))


if __name__=="__main__":
    for minority in (False,True):
        for forward in (False,True):
            check(Path(sys.argv[1]),minority,forward)
