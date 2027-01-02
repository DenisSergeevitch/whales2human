"""Independent sweep of primary cases, earlier matches and Brier errors."""
import csv
import gzip
from collections import defaultdict
from hashlib import sha256
from math import log2
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1] / "dc-blackfish-audit/extract"
CLUSTER = {"245": "244", "254": "253"}


def read(name):
    with gzip.open(ROOT / ("s2648r_audit_"+name+".csv.gz"), "rt") as source:
        return list(csv.DictReader(source))


def main():
    cues = defaultdict(set)
    for r in read("dw"):
        if r["label_orig"]=="dc":
            cues[r["ind"]].add(round(float(r["GMTtime"])*1000))
    changes = defaultdict(lambda: defaultdict(int))
    for r in read("rc_buzz"):
        if r["ind"] not in cues:
            continue
        try:
            a = round(float(r["GMTtime"])*1000)
            b = a+round(float(r["duration"])*1000)
        except (ValueError, OverflowError):
            continue
        if b>a:
            diff = changes[r["ind"], r["label"]]
            diff[a] += 1
            diff[b] -= 1
    intervals = defaultdict(list)
    for key, diff in changes.items():
        n = 0
        for pos, jump in sorted(diff.items()):
            if n==0:
                start = pos
            n += jump
            if n==0:
                intervals[key].append((start, pos))
        assert not n
    labels = []
    scores = defaultdict(list)
    for tag, marks in cues.items():
        rc = intervals[tag, "RC"]
        buzzes = intervals[tag, "BUZZ"]
        low = min(rc[0][0], buzzes[0][0])+300000
        high = max(rc[-1][1], buzzes[-1][1])-32000

        def allowed(q, original):
            if not low<=q<=high:
                return False
            if any(q-30000<=s<q+(0 if original else 2000) for s in marks):
                return False
            return not any(a<q+2000 and b>q-10000 for a, b in buzzes)

        def features(q):
            length = sum(max(0, min(q, b)-max(q-300000, a)) for a, b in rc)
            gap = q-max([q-300000]+[b for _, b in buzzes if b<=q])
            return log2(1+gap/1000), sum(q-300000<=a<q for a, _ in buzzes), length/60000

        def outcome(q):
            return int(any(2000<=a-q<32000 for a, _ in buzzes))

        for left, right in rc:
            for s in marks:
                if not left+5000<=s<=right or not allowed(s, True):
                    continue
                v = features(s)
                options = []
                for a, b in rc:
                    u = a+s-left
                    if u<=b and u<=s-300000 and allowed(u, False):
                        distance = sum(abs(x-y) for x, y in zip(v, features(u)))
                        options.append((distance, -u))
                if len(options)<5:
                    continue
                controls = [-u for _, u in sorted(options)[:10]]
                hits = sum(map(outcome, controls))
                p = (hits+1)/(len(controls)+2)
                y = outcome(s)
                code = tag[-4:]
                key = CLUSTER.get(code[:3], code[:3])
                labels.append(f"{code}/{code}/{s}/{y}/{hits}/"+",".join(map(str, controls)))
                scores[key].append([y, p, (p-y)**2, (.85*p+.15-y)**2, (.85*p-y)**2])
    print("Digest", sha256("\n".join(sorted(labels)).encode()).hexdigest())
    print(len(labels), "primary cases")
    means = []
    for key in sorted(scores):
        means.append([mean(x) for x in zip(*scores[key])])
        print(key, len(scores[key]), *[f"{v:.6f}" for v in means[-1]])
    print("Equal groups", *[f"{mean(x):.6f}" for x in zip(*means)])


if __name__ == "__main__":
    main()
