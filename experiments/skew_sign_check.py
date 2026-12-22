"""Rebuild T-881 with CSV indices, scalar math, a heap and explicit call weights."""
import csv
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from hashlib import sha256
from heapq import nsmallest
from math import log
from pathlib import Path
from statistics import median
import sys


def check(file, med):
    expected = ("67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71" if med else
                "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf")
    assert sha256(file.read_bytes()).hexdigest() == expected
    groups = defaultdict(list)
    with file.open(encoding="utf-8-sig") as f:
        table = csv.reader(f)
        next(table)
        for i, r in enumerate(table, 2):
            if r[4 if med else 10] != "4":
                continue
            if med:
                kind, area, day, unit = r[22], r[3], r[18], r[1]
                a, b, c = map(Decimal, r[6:9])
                day = datetime.strptime(day, "%m/%d/%Y").date()
            else:
                kind, unit, area = r[2:5]
                a, b, c = map(Decimal, r[12:15])
                try:
                    day = datetime.strptime(r[6], "%Y-%m-%d").date()
                except ValueError:
                    continue
            if min(a, b, c) > 0 and a != b and all(s not in ("", "NA", "#N/A")
                                                    for s in (kind, unit, area)):
                groups[day.year, area].append(((day.year, area, day, unit), i, int(kind),
                                               log(a+b), log(c), int(b > a)))

    def vote(rows):
        twice = 2*sum(v[-1] for v in rows)
        return (twice > len(rows)) + .5*(twice == len(rows))

    def tally(scores):
        files = Counter(k for k, _ in scores)
        visits = Counter(k[:3] for k in files)
        years = Counter(k[0] for k in visits)
        result = [0.] * len(scores[0][1])
        for k, values in scores:
            weight = 1/(len(years)*years[k[0]]*visits[k[:3]]*files[k])
            for j, v in enumerate(values):
                result[j] += weight*v
        print(len(scores), len(years), [round(x, 8) for x in result])

    cases, label, past = [], [], []
    for (year, area), tests in groups.items():
        train, prior = [], []
        for (y, loc), rows in groups.items():
            if y != year and loc != area:
                train.extend(rows)
            if loc == area and y < year:
                prior.extend(rows)
        counts = Counter(v[2] for v in train)
        pool = [v for v in train if counts[v[2]] >= 5]
        types = defaultdict(list)
        for v in pool:
            types[v[2]].append(v)
        if len(types) < 2 or len(pool) < 25:
            continue
        centers = [(median(v[3] for v in s), median(v[4] for v in s), t) for t, s in types.items()]
        guesses = {t: vote(s) for t, s in types.items()}
        shared, local = vote(train), vote(prior)
        for key, i, t, x, y, sign in tests:
            closest = min(((x-a)**2+(y-b)**2, j) for a, b, j in centers)[1]
            nearby = nsmallest(25, pool, key=lambda v: ((v[3]-x)**2+(v[4]-y)**2, v[1]))
            scores = [1-abs(pred-sign) for pred in (guesses[closest], vote(nearby), shared)]
            cases.append((key, scores))
            if t in guesses:
                label.append((key, [1-abs(sign-guesses[t]), *scores]))
            if len(prior) >= 25:
                past.append((key, [scores[0], 1-abs(sign-local)]))
    for sample in (cases, label, past):
        tally(sample)


if __name__ == "__main__":
    for path, med in zip(sys.argv[1:], (True, False), strict=True):
        check(Path(path), med)
