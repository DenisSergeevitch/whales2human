"""T-822 after review. Compare forward transitions with the training marginal."""
from collections import Counter, defaultdict
from pathlib import Path
from runpy import run_path
from statistics import fmean
import sys

import numpy as np


def score(p):
    # Sum identity for the sorted training split. Return high-band Brier scores.
    v = sorted(map(float, p[:64]))
    candidates = []
    for j in range(12, 53):
        if v[j-1] < v[j]:
            ss = sum(sum(x*x for x in u)-sum(u)**2/len(u) for u in (v[:j], v[j:]))
            candidates.append((round(ss, 10), j))
    if not candidates:
        return
    cut = min(candidates)[1]
    low, high = fmean(v[:cut]), fmean(v[cut:])
    if high-low < .4-1e-13:
        return
    labels = [int(float(x) > (low+high)/2+1e-13) for x in p]
    training = labels[:64]
    freq = Counter(zip(training[:-1], training[1:]))
    assert freq[0, 1]-freq[1, 0] == training[-1]-training[0]
    actual = np.zeros((2, 2), int)
    reverse = np.zeros((2, 2), int)
    for (a, b), n in freq.items():
        actual[a, b] += n
        reverse[b, a] += n
    f, r = [(table[:, 1]+1)/(table.sum(axis=1)+2) for table in (actual, reverse)]
    constant = (sum(training)+1)/66
    previous = np.array(labels[63:-1])
    y = np.array(labels[64:])
    losses = []
    for q in (f[previous], constant, r[previous]):
        binary = (q-y)**2
        both = binary+((1-q)-(1-y))**2
        np.testing.assert_allclose(2*binary, both)
        losses.append(binary.mean())
    return losses, float(max(abs(f-r)))


def audit(path):
    here = Path(__file__).resolve()
    source = here.with_name("coda_822.py" if here.name.startswith("coda") else "main.py")
    reader = run_path(str(source))["read"]
    counts, days, maxdiff = defaultdict(Counter), defaultdict(lambda: defaultdict(list)), Counter()
    for date, name, data, _ in reader(path):
        era = "early" if date.year < 2022 else "late"
        filescores = []
        for i in range(0, len(data)-127, 128):
            counts[era]["all"] += 1
            result = score(data[i:i+128, 1])
            if result:
                losses, gap = result
                counts[era].update(selected=1, marks=64, identical=int(gap == 0))
                maxdiff[era] = max(maxdiff[era], gap)
                filescores.append(losses)
        if filescores:
            days[era][date].append(np.mean(filescores, axis=0))
            counts[era]["files"] += 1
    for era in sorted(days):
        date_scores = np.array([np.mean(v, axis=0) for v in days[era].values()])
        m = date_scores.mean(axis=0)
        diff = date_scores[:, 1]-date_scores[:, 0]
        omit = np.array([np.delete(diff, j).mean() for j in range(len(diff))])
        print(era, dict(counts[era]), len(date_scores), "dates, max difference", maxdiff[era])
        print("forward marginal reversed", *m, "gain", diff.mean(), "both classes", 2*diff.mean())
        print("omit date", omit.min(), omit.max(), "margin and positive omissions",
              bool(diff.mean() >= .01 and omit.min() > 0))


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
