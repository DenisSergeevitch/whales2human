"""Two conditional forecasts of the sixth automatic a/i code in S03."""
import csv
from collections import Counter
from datetime import datetime
from hashlib import sha256
from math import isfinite, log
from pathlib import Path
from statistics import fmean
import sys

import numpy as np


def features(letters, gaps, mode):
    code = letters[:5]
    raw = gaps[:4]
    x = list(map(log, raw))
    longest = raw.index(max(raw))
    transitions = [a != b for a, b in zip(code, code[1:])]
    simple = x + [log(sum(raw))] + [s == "a" for s in code]
    word = int(code.replace("a", "1").replace("i", "0"), 2)
    tail = len(code)-len(code.rstrip(code[-1]))
    extra = ([j == word for j in range(32)] + transitions +
             [tail, code.count(code[-1])] + [j == longest for j in range(4)] +
             [max(x)-min(x)])
    rare = "a" if code.count("a") < 3 else "i"
    arrivals = [j for j in range(4) if code[j+1] == rare]
    if mode == "minority" and not arrivals:
        return None
    values = []
    for shift in range(4):
        moved = x[shift:] + x[:shift]
        if mode == "switch":
            values.append(float(transitions[moved.index(max(moved))]))
        else:
            values.append(fmean(moved[j] for j in arrivals))
    return simple, simple+extra, values


def read(path, mode):
    if sha256(path.read_bytes()).hexdigest() != "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d":
        raise ValueError("Check S03 version")
    data = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            s = r["autovpkcodastr"]
            all_gaps = [r[f"ICI{i}"] for i in range(1, 26)]
            if len(s)<6 or set(s)-set("ai") or any(all_gaps[len(s)-1:]):
                continue
            g = [float(v) for v in all_gaps[:len(s)-1] if v]
            if len(g)+1 != len(s) or not all(isfinite(v) and v>0 for v in g):
                continue
            day = datetime.strptime(r["date"], "%Y%m%d").date().isoformat()
            design = features(s,g,mode)
            # Replace all hidden labels and all unseen gaps, keeping support fixed.
            alt = s[:5]+s[5:].translate(str.maketrans("ai","ia"))
            assert design == features(alt,g[:4]+[2*v for v in g[4:]],mode)
            if design is None:
                continue
            event = s[4]!=s[5] if mode=="switch" else s[:5].count(s[5])<3
            data.append((line, day, s[:5], float(event), *design))
    count = Counter(r[1] for r in data)
    print(mode,"eligible before date filter",len(data),len(count))
    return [r for r in data if count[r[1]]>=2]


def fit(x, y, mask):
    center = x[mask].mean(axis=0)
    scale = x[mask].std(axis=0)
    scale[scale < 1e-12] = 1.
    z = (x[mask]-center)/scale
    m = y[mask].mean()
    w = np.linalg.solve(z.T @ z + 10*np.eye(x.shape[1]), z.T @ (y[mask]-m))

    def predict(test):
        return np.clip(m + ((test-center)/scale) @ w, 0, 1)
    return predict, w[-1]


def score(data, forward):
    lines, days, codes, y, simple, strong, cues = map(np.asarray,zip(*data))
    print("rows, dates, positives",len(y),len(set(days)),int(sum(y)))
    print("date n positives initial-base initial-added stronger added prefix rotated coefficient")
    scores, losses, test_days, sizes = [], [], [], []
    for d in sorted(set(days)):
        test = days == d
        train = days < d if forward else ~test
        if forward and (train.sum()<30 or len(set(days[train]))<5):
            continue
        def brier(p):
            return (y[test]-p)**2
        pooled = y[train].mean()
        prior = []
        for code in codes[test]:
            same = train & (codes == code)
            prior.append((y[same].sum()+5*pooled)/(same.sum()+5))
        results = []
        for base in (simple, strong):
            augmented = np.column_stack((base,cues[:,0]))
            history,_ = fit(base,y,train)
            plus,slope = fit(augmented,y,train)
            results.extend((brier(history(base[test])), brier(plus(augmented[test]))))
        # Only the additional feature moves at each alignment.
        placebo = [brier(plus(np.c_[strong[test], cues[test,k]])) for k in range(4)]
        results.extend((brier(prior), np.mean(placebo,axis=0)))
        means = [np.mean(r) for r in results] + [slope]
        print(d,test.sum(),int(sum(y[test])), *np.round(means,8))
        scores.append(means)
        test_days.append(d)
        sizes.append(int(test.sum()))
        for line,real,proposed,control in zip(lines[test],y[test],results[3],results[2]):
            losses.append((proposed-control,int(line),int(real),control,proposed))
    print("forward" if forward else "held",len(scores),*np.round(np.mean(scores,axis=0),9))
    tab = np.array(scores)
    gain = tab[:,[2,4,5]] - tab[:,3:4]
    print("wins and minimum leave-one-date gains over history, prefix and placebo",
          (gain>0).sum(axis=0),np.round(((gain.sum(axis=0)-gain)/(len(gain)-1)).min(axis=0),9))
    left = (sum(gain[:,0])-gain[:,0])/(len(gain)-1)
    print("minimum date omitted",test_days[int(np.argmin(left))],
          "maximum gain",round(float(max(left)),9))
    largest = sizes.index(max(sizes))
    print("omit largest date (first on ties)",test_days[largest],
          sizes[largest],round(float(left[largest]),9))
    print("largest loss increase, CSV line, outcome, strong loss and added loss",*max(losses))


if __name__=="__main__":
    for endpoint in ("switch","minority"):
        dataset = read(Path(sys.argv[1]),endpoint)
        score(dataset,False)
        score(dataset,True)
