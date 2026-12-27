"""Reviewer's recount for T-2843, written from plan.md and the plan of T-2637. Shares no code with marmosets.py,
tables.py, check.py or T-2637's score.py. Python 3.11+, NumPy, SciPy (only to read the .mat file).

    python3 -I experiments/marmoset-call-again/review_check.py DATA [DRAWS]    # DRAWS random shifts, default 1000
"""
import datetime
import re
import sys
import zipfile
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from io import BytesIO
from math import log, log1p

import numpy as np
from scipy.io import loadmat
from scipy.stats import t as student

CODE = {c: n for n, c in (x.split(":") for x in (
    "Male_2:BLA Male_5:PIR Female_8:OLI Female_3:GRA Female_6:LIN Female_5:LEI Male_9:VER Female_9:SPO Male_6:REY "
    "Female_2:EST Male_3:HAN Female_10:NAL Male_7:SCA Male_8:SIM Male_1:ANA Male_4:LUK Female_7:MON").split())}


def date(name):
    """Dates in file names come in several orders. Take the reading that falls in the study, July 2022 to March 2023."""
    d = re.search(r"_(\d{5,8})_", name)[1]
    ways = {8: ["%d%m%Y", "%Y%m%d"], 6: ["%y%m%d", "%d%m%y"], 5: ["%d%m%y"]}[len(d)]
    ok = set()
    for w in ways:
        for text in ([d] if len(d) > 5 else [d[:2] + "0" + d[2:]]):
            try:
                x = datetime.datetime.strptime(text, w).date()
            except ValueError:
                continue
            if datetime.date(2022, 7, 1) <= x <= datetime.date(2023, 3, 31):
                ok.add(x)
    return min(ok).isoformat(), len(ok)


def wild(root):
    z = zipfile.ZipFile(root + "/marmoset-hallmarks-2026/Data_Hallmarks.xlsx")
    text = lambda n: z.read(n).decode("utf-8")
    shared = [re.sub("<[^>]+>", "", "".join(re.findall(r"<t[ >].*?</t>|<t>.*?</t>", s, re.S)))
              for s in re.findall(r"<si>.*?</si>", text("xl/sharedStrings.xml"), re.S)]
    lines = re.findall(r"<row [^>]*>.*?</row>", text("xl/worksheets/sheet1.xml"), re.S)
    cells = lambda line: {m[1]: shared[int(m[3])] if 't="s"' in m[2] else m[3]
                          for m in re.finditer(r'<c r="([A-Z]+)\d+"([^>]*)>.*?<v>(.*?)</v>', line)}
    head = {v: k for k, v in cells(lines[0]).items()}
    files = defaultdict(list)
    for line in lines[1:]:
        c = cells(line)
        files[c[head["File"]]].append((float(c[head["Begin_Time"]]) / 1000, float(c[head["End_Time"]]) / 1000,
                                       c[head["ID"]].strip(), c[head["Vocalization"]]))
    unclear = Counter()
    for f in sorted(files):
        who = {CODE[x] for x in re.findall(r"(?<![A-Za-z])[A-Z]{3}(?![A-Za-z])", f) if x in CODE}
        if len(who) != 1:
            continue
        me = who.pop()
        if not any(c[2] == me for c in files[f]):
            continue
        day, n = date(f)
        unclear[n] += 1
        yield day, day, f, [(a, b, i == me, k, i == "Unk") for a, b, i, k in files[f]]
    print("wild: file names whose date can be read in more than one way inside the study:", sum(v for k, v in unclear.items() if k > 1))


def cage(root):
    m = loadmat(BytesIO(zipfile.ZipFile(root + "/marmoset-pairs-osf-pswqd/annotations.zip").read("annotations.mat")))["dataset"]
    for p in range(10):
        for s in range(3):
            r = m[p, s]
            both = {}
            for k in (1, 2):
                kind = [str(x[0]) if len(x) else "" for x in r[f"animal{k}_type"].ravel()]
                both[k] = list(zip(r[f"animal{k}_ts"].ravel().tolist(), r[f"animal{k}_tstp"].ravel().tolist(), kind))
            for k in (1, 2):
                yield f"pair{p + 1}", f"pair{p + 1}/{s}", f"{p}/{s}/{k}", [(a, b, True, t, False) for a, b, t in both[k]] + \
                    [(a, b, False, t, False) for a, b, t in both[3 - k]]


class Table:
    def __init__(self, records):
        self.rows, self.sess, self.left = [], [], Counter()
        for unit, block, name, calls in records:
            run, end = [], None
            for c in sorted(calls, key=lambda c: c[0]):
                if run and c[0] - end > 60:
                    self.add(unit, block, name, run)
                    run, end = [], None
                run.append(c)
                end = c[1] if end is None else max(end, c[1])
            if run:
                self.add(unit, block, name, run)
        self.unit = np.array([r["unit"] for r in self.rows])
        self.y = np.array([r["a"][3] == r["b"][3] for r in self.rows], float)
        n = Counter(r["a"][3] for r in self.rows)
        self.kinds = sorted(k for k in n if n[k] >= 25)
        blocks = sorted({r["block"] for r in self.rows})
        self.Z = np.array([[r["p"] is None, r["c"] is None, r["p"] is not None and r["p"][3] == r["a"][3],
                            log(r["gap"]), log(r["gap"]) ** 2, log1p(r["mine"]), log1p(r["since"])]
                           + [r["a"][3] == k for k in self.kinds] + [r["block"] == b for b in blocks] for r in self.rows], float)

    def add(self, unit, block, name, run):
        k = len(self.sess)
        self.sess.append(([(c[0], c[1]) for c in run if not c[2]], run[0][0], max(c[1] for c in run)))
        own = [c for c in run if c[2]]
        near = lambda x, y: x is not None and y is not None and 0 < y[0] - x[1] <= 30
        for i in range(len(own) - 1):
            a, b = own[i], own[i + 1]
            if b[0] <= a[1]:
                self.left["overlap"] += 1
            elif b[0] - a[1] > 30:
                self.left["more than 30 s"] += 1
            elif not a[3] or not b[3]:
                self.left["no kind"] += 1
            else:
                p = own[i - 1] if i and near(own[i - 1], a) else None
                c = own[i + 2] if i + 2 < len(own) and near(b, own[i + 2]) else None
                self.rows.append(dict(unit=unit, block=block, name=name, k=k, p=p, a=a, b=b, c=c, gap=b[0] - a[1], since=a[0] - run[0][0],
                                      mine=sum(a[0] - 60 <= q[0] < a[0] for q in own),
                                      unk=any(q[4] and a[0] + .15 < q[0] < b[0] - .15 for q in run),
                                      named=any(not q[2] and not q[4] and a[0] + .15 < q[0] < b[0] - .15 for q in run)))

    def others(self, rng=None):
        """The six columns that depend on the others' calls. With rng: moved round their session by 5 to 95% of its length."""
        S, E = [], []
        for o, lo, hi in self.sess:
            s, d = [x[0] for x in o], [x[1] - x[0] for x in o]
            if rng is not None and o:
                w = rng.uniform(.05, .95) * (hi - lo)
                s = [lo + (x - lo + w) % (hi - lo) for x in s]
            S.append(sorted(s))
            E.append(sorted(x + y for x, y in zip(s, d)))
        out = np.empty((len(self.rows), 6))
        for i, r in enumerate(self.rows):
            s, e = S[r["k"]], E[r["k"]]
            quiet = lambda x, y: bisect_left(s, y[0] - .15) <= bisect_right(s, x[0] + .15)
            hit = lambda x: bisect_left(s, x[1]) > bisect_right(e, x[0])      # started before x ends, not ended when x starts
            a, b, p, c = r["a"], r["b"], r["p"], r["c"]
            out[i] = (quiet(a, b), p is not None and quiet(p, a), c is not None and quiet(b, c), hit(a), hit(b),
                      log1p(bisect_left(s, a[0]) - bisect_left(s, a[0] - 60)))
        return out

    def fit(self, X, keep=None, y=None):
        keep = slice(None) if keep is None else keep
        A = np.hstack([X, self.Z])[keep]
        A = A[:, np.abs(A).sum(0) > 0]
        return np.linalg.lstsq(A, (self.y if y is None else y)[keep], rcond=1e-10)[0][:3]


def study(name, T, draws, rng):
    X = T.others()
    y, q = T.y, X[:, 0] == 1
    print(f"\n{name}: {len(y)} pairs, {q.sum()} unanswered, {(~q).sum()} answered, {len(set(T.unit))} units, "
          f"{len({r['k'] for r in T.rows})} sessions, left out {dict(T.left)}")
    print(f"  same kind again: unanswered {int(y[q].sum())}/{q.sum()}, answered {int(y[~q].sum())}/{(~q).sum()}")
    e = T.fit(X)
    Q = lambda v: v[0] - (v[1] + v[2]) / 2
    null, count = [], []
    for _ in range(draws):
        M = T.others(rng)
        null.append(T.fit(M))
        count.append((M[:, 0] == 0).sum())
    null = np.array(null)
    far = lambda z, v: (1 + np.sum(abs(z - np.median(z)) >= abs(v - np.median(z)))) / (1 + len(z))
    nq = null[:, 0] - null[:, 1:].mean(1)
    us = sorted(set(T.unit))
    j = np.array([T.fit(X, T.unit != u)[0] for u in us])
    m = len(us)
    half = student.ppf(.975, m - 1) * np.sqrt((m - 1) / m * ((j - j.mean()) ** 2).sum())
    big = Counter(T.unit).most_common(1)[0][0]
    e2, pe, pq, wide = j[us.index(big)], far(null[:, 0], e[0]), far(nq, Q(e)), 1.96 * null[:, 0].std()
    if pe <= .05:
        v = "yes" if pq <= .05 and e[0] * Q(e) > 0 and e[0] * e2 > 0 else "not told from shared phases"
    else:
        v = "no" if abs(e[0]) + wide < .10 else "undecided"
    print(f"  effect {100 * e[0]:+.2f} ({100 * (e[0] - half):+.1f} to {100 * (e[0] + half):+.1f}), earlier {100 * e[1]:+.2f}, later {100 * e[2]:+.2f}, beyond both {100 * Q(e):+.2f}")
    print(f"  {draws} shifts: chance {100 * np.median(null[:, 0]):+.1f} +- {100 * wide:.1f}, p {pe:.3f}; beyond both p {pq:.3f}; without {big} {100 * e2:+.1f}")
    print(f"  verdict of T-2637's rule: {v}; interval over units inside 5 points: {abs(e[0]) + half < .05}")
    print(f"  answered pairs {(~q).sum()}, with the others moved {np.mean(count):.0f}")
    return X


if __name__ == "__main__":
    root, draws = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 1000
    rng = np.random.default_rng(2843)
    W = Table(wild(root))
    study("WILD, followed animal, unknown voices count as another", W, draws, rng)
    a = [r for r in W.rows if r["unk"] or r["named"]]
    print(f"  answered by an unknown voice only {sum(not r['named'] for r in a)}, by a named one only {sum(not r['unk'] for r in a)}, by both {sum(r['unk'] and r['named'] for r in a)}")
    study("CAGE, all three settings", Table(cage(root)), draws, rng)
