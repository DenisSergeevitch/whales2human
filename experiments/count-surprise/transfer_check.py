"""Rebuild both primary transfer samples from returns, then score with check.py."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import accumulate, pairwise
from math import log
from pathlib import Path

import numpy as np
import xlrd
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check import Call, T, examples, identify, predict


def later(path, key):
    pins = Path(__file__).parents[1] / "recipient-pace.sha256"
    expected = next(h for h, f in map(str.split, pins.read_text().splitlines()) if f == key)
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(key)
    return path


def triples(date, records, tag, motion=None, rate=0):
    conflicts = [c.gaps for r in records if r[2:6] != tag
                 for c in records[r] if c.role == 1 and c.gaps]

    def disputed(c):
        return any(len(c.gaps) == len(g) and all(abs(x-y) <= 20000 for x, y in zip(c.gaps, g))
                   for g in conflicts)

    for rec, calls in sorted(records.items()):
        if rec[2:6] != tag:
            continue
        calls.sort(key=lambda c: (c.marks[0], c.line))
        freq = Counter(c.marks[0] for c in calls)
        for i, (b, a, y) in enumerate(zip(calls, calls[1:], calls[2:])):
            if (b.role, a.role, y.role) != (1, 2, 1) or not a.gaps or not b.gaps:
                continue
            if any(freq[c.marks[0]] != 1 for c in (b, a, y)):
                continue
            t, issue = a.marks[:2]
            if not T//10 <= y.marks[0]-issue <= 5*T or t-b.marks[0] > 30*T:
                continue
            if b.marks[-1] >= t or disputed(b) or disputed(y):
                continue
            if any(t-20000 <= m <= issue for c in calls[:i+1] for m in c.marks):
                continue
            recent = [c for c in calls[:i] if c.marks[0] >= t-30*T]
            old = next((c for c in reversed(recent) if c.role == 1), None)
            n = len(b.marks)
            changed = old is not None and sum(m <= issue for m in old.marks) != n
            u, v = log(b.gaps[0]/T), log(a.gaps[0]/T)
            x = [log(n), n == 5, u, log((t-b.marks[0])/T), len(recent)+1, old is not None, changed]
            if motion is not None:
                j = t // (T//10)
                if j < 64 or y.marks[-1]*rate >= len(motion)*T:
                    continue
                indices = np.array([range(j-14, j-9), range(j-64, j-59)])
                bins = motion[(indices*rate/10).astype(int)]
                if not np.isfinite(bins).all():
                    continue
                now, earlier = np.median(bins, axis=1)
                x.extend([*now, *(now-earlier)])
            yield (date, rec, b.line, a.line, y.line), int(len(y.marks) == n), x+[v, abs(v-u)]


def full(s01, folder, s19):
    panels = [
        ("2015-04-01", "091a", "091b"), ("2015-04-07", "097a", None),
        ("2015-04-10", "100b", "100a"), ("2016-04-12", "103a", None),
        ("2016-04-24", "115b", None), ("2016-05-13", "134a", None),
    ]
    for date, tag, sibling in panels:
        path = (later(s19, "S14/dswp-2014-2016-retagged-maor-2025.csv") if tag == "103a"
                else identify(s01, "S01/sperm-whale-dialogues.csv"))
        records = defaultdict(list)
        with path.open(newline="", encoding="utf-8-sig") as src:
            for i, r in enumerate(csv.DictReader(src), 2):
                if r["REC"][2:6] in (tag, sibling):
                    gaps = tuple(round(T*Decimal(r[f"ICI{k}"])) for k in range(1, int(r["nClicks"])))
                    marks = tuple(accumulate(gaps, initial=round(T*Decimal(r["TsTo"]))))
                    records[r["REC"]].append(Call(i, int(r["Whale"]), marks, gaps))
        name = f"sw{date[2:4]}_{tag}prh{13 if tag == '134a' else 10}.mat"
        m = loadmat(later(folder / name, "S06/"+name), squeeze_me=True,
                    variable_names=["p", "pitch", "fs"])
        assert m["fs"] == (12.5 if tag == "134a" else 10)
        trace = np.column_stack([m["p"], m["pitch"]]).astype(float)
        yield from triples(date, records, tag, trace, m["fs"])


def sound(folder):
    for date, tag, clips in [("2018-05-20", "140b", [11, 12, 13, 14, 25]),
                             ("2018-05-23", "143a", [1, 2, 3, 4, 5, 6, 7, 9])]:
        files = [(tag, i) for i in clips]
        if tag == "140b":
            files.extend(("140a", i) for i in [2, 3, 15, 16])
        records = {}
        for view, number in files:
            rec = f"sw{view}_Coda_{number}"
            path = identify(folder / (rec+".xls"), "S04/"+rec+".xls")
            sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
            calls = []
            for i in range(1, sheet.nrows):
                row = sheet.row_values(i)
                marks = tuple(round(t*T) for t in row[4:] if t != "")
                gaps = tuple(t-s for s, t in pairwise(marks))
                if not gaps or min(gaps) <= 0 or len(marks) != row[0] or row[1] not in (0, 1):
                    continue
                calls.append(Call(i+1, 2-int(row[1]), marks, gaps))
            if view != tag or len(calls) == sheet.nrows-1:
                records[rec] = calls
        yield from triples(date, records, tag)


def report(cases, train, truth):
    if not cases:
        print("No eligible returns")
        return
    ids, repeats, features = zip(*cases)
    test = np.array(features, dtype=float)
    probs = np.column_stack([predict(train[:, :-1], truth, test[:, :-1]),
                             predict(train, truth, test)])
    losses = defaultdict(list)
    for key, y, p in zip(ids, repeats, probs):
        print("case", *key, y, *(f"{v:.9f}" for v in p))
        losses[key[0]].append((y-p)**2)
    means = []
    for date, values in losses.items():
        means.append(np.mean(values, axis=0))
        print("date", date, len(values), *means[-1])
    a, b = np.mean(means, axis=0)
    print("sample", len(ids), "repeats", sum(repeats), "equal-date gain", a-b)


if __name__ == "__main__":
    s01, folder, s19, s04 = map(Path, sys.argv[1:])
    _, _, changed, features = zip(*examples(s01, folder))
    train, truth = np.array(features, dtype=float), 1-np.array(changed)
    assert len(truth) == 116 and truth.sum() == 100
    report(list(full(s01, folder, s19)), train, truth)
    report(list(sound(s04)), np.delete(train, np.s_[7:11], axis=1), truth)
