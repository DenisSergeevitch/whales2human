"""Pair agreement of real and reflected coda schedules on the same tag."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal, ROUND_HALF_UP
from hashlib import file_digest
from itertools import pairwise, product
from math import fsum, pi
from pathlib import Path
from statistics import mean
import sys

import numpy as np
from scipy.io import loadmat
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT/"experiments/coda-in-progress/inputs.tsv"
LINK = ROOT/"tools/coda-pairs.csv"
# tools/s06.py on a1183fef, used only to stop before release.
END = {"106a":30625, "114b":23360, "119a":33440, "061b":26800, "078a":35570,
       "085a":34230, "090a":36851, "091a":31520, "097a":23060, "100b":33920,
       "103a":22118, "115b":3220, "133a":22280, "134a":13510}
AMBIG = {j for a, b in [(7284, 7288), (7452, 7454), (7564, 7569), (8533, 8544),
                       (8566, 8573), (8610, 8626)] for j in range(a, b+1)}


def check(f, digest):
    with f.open("rb") as src:
        assert file_digest(src, "sha256").hexdigest() == digest, f.name


def inputs(coda, sensors):
    check(INPUT, "c559d4ed351e44113eeec224151ce094d343eeed1f76212f44299ddd1042bce0")
    check(LINK, "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    files = {}
    with INPUT.open() as src:
        for r in csv.DictReader(src, delimiter="\t"):
            if r["path"].startswith("S19A/"):
                check(coda, r["sha256"])
            if r["path"].startswith("S06/"):
                path = sensors/Path(r["path"]).name
                check(path, r["sha256"])
                files[path.name[5:9]] = path
    assert files.keys() == END.keys()
    return files


def schedules(coda):
    with coda.open(newline="") as src:
        rows = dict(enumerate(csv.DictReader(src), 2))
    dual, short, shared = set(), set(), set()
    with LINK.open() as src:
        for link in csv.DictReader(src):
            if link["table"] == "S19A":
                i, j = int(link["line"]), int(link["other_line"])
                assert rows[i]["Tag"] == link["tag"] and rows[j]["Tag"] == link["other_tag"]
                if rows[i]["Focal"] == rows[j]["Focal"] == "1.0":
                    dual.update([i, j])
    events = defaultdict(list)
    onsets = []
    for i, r in rows.items():
        tag = r["Tag"][2:]
        if tag not in END:
            continue
        if int(r["codaNUM2018"]) in AMBIG:
            dual.add(i)
        t = Decimal(r["TsTo"])
        onsets.append((tag, r["REC"], r["Bout"], int(float(r["Focal"])), t, i))
        n = int(r["nClicks"])
        if not 2 <= n <= 41:
            short.add(i)
        seq = events[tag, r["REC"]]
        seq.append((t, i))
        for k in range(1, min(41, n)):
            v = Decimal(r[f"ICI{k}"] or 0)
            if v < Decimal(".015"):
                short.add(i)
            if v <= 0:
                break
            t += v
            seq.append((t, i))
    for seq in events.values():
        q = sorted(seq)
        for j, (t, i) in enumerate(q):
            k = j-1
            while k >= 0 and t-q[k][0] <= Decimal(".002"):
                if q[k][1] != i:
                    shared.update([i, q[k][1]])
                k -= 1
    selected = {r[-1] for r in onsets}
    print("Rows, dual, short or incomplete, shared, any", len(onsets), len(dual&selected),
          len(short), len(shared), len(selected & (dual|short|shared)))
    def groups(drop):
        bins = defaultdict(list)
        for tag, rec, bout, role, t, i in onsets:
            if i not in drop:
                bins[tag, rec, bout, role].append(t)
        result = defaultdict(list)
        for (tag, rec, bout, role), ts in sorted(bins.items()):
            seq = []
            for t in sorted(ts):
                if not seq or t-seq[-1][-1] > 15:
                    seq.append([])
                seq[-1].append(t)
            for part in seq:
                if len(part) >= 4 and part[-1]-part[0] >= 5:
                    result[tag, role].append(part)
        return result
    return groups(dual|short|shared), groups(short)


def nearest(t, fs):
    return int((t*Decimal(str(fs))).to_integral_value(rounding=ROUND_HALF_UP))


def reverse(t):
    return t[0]+t[-1]-t[::-1]


def window(fs):
    m = int(10*fs)
    k = np.arange(-m, m+1)
    return k, np.hanning(2*m+1)*np.exp(-2j*pi*.2*k/fs)/m


def measure(V, t, fs):
    k, f = window(fs)
    z = np.einsum("k,nkj->nj", f, V[t[:, None]+k])
    d = np.linalg.norm(z, axis=1, keepdims=True)
    u = np.divide(z, d, out=np.zeros_like(z), where=d >= 1e-12)
    total = u.sum(axis=0)
    # Identical to the average real inner product over unordered pairs.
    return float((np.vdot(total, total).real-np.vdot(u, u).real)/(len(t)*(len(t)-1)))


def difference(V, t, fs):
    return measure(V, t, fs)-measure(V, reverse(t), fs)


def artificial():
    fs = 10
    t = np.arange(-100, 601)/fs
    for name, phase in [("steady", lambda x:.2*x),
                       ("linear", lambda x:.15*x+.001*x*x),
                       ("symmetric", lambda x:.2*x+(.04*50/(2*pi))*np.sin(2*pi*x/50))]:
        roots = [0]+[brentq(lambda x:phase(x)-i, 0, 50) for i in range(1, 10)]+[50]
        starts = np.array([nearest(Decimal(str(x)), fs)+100 for x in roots])
        v = np.cos(2*pi*phase(t))[:, None]
        actual, reflected = measure(v, starts, fs), measure(v, reverse(starts), fs)
        delta = actual-reflected
        print("Plant", name, f"{actual:.6f} {reflected:.6f} {delta:.6f}")
        assert (delta > .03 if name == "linear" else abs(delta) < 1e-9)


def valid(tag, t, fs, x):
    if np.min(np.diff(t)) <= 0:
        return False
    a, b = t[0]-x, t[-1]+x
    return a >= 0 and b < END[tag]*fs and not (tag == "091a" and a < 6432*fs <= b)


def evaluate(tag, path, panels):
    d = loadmat(path, variable_names=("fs", "A", "M"), squeeze_me=True)
    A, M = d["A"], d["M"]
    fs = float(d["fs"])
    assert fs == (12.5 if tag == "134a" else 10) and len(A) == len(M)
    shift = nearest(Decimal(17), fs)
    margin = shift+int(10*fs)
    for level, panel in enumerate(panels):
        for role in (0, 1):
            for ts in panel[tag, role]:
                t = np.array([nearest(x, fs) for x in ts])
                if not valid(tag, t, fs, margin) or t[-1]+margin >= len(A):
                    continue
                span = slice(t[0]-margin, t[-1]+margin+1)
                assert np.isfinite(A[span]).all() and np.isfinite(M[span]).all()
                f = measure(A, t, fs)
                r = measure(A, reverse(t), fs)
                local = t-t[0]+int(10*fs)
                imp = np.zeros((local[-1]+int(10*fs)+1, 1))
                imp[local] = 1
                z = A[span]*np.array([-1, 1, 1])
                assert abs(difference(z, t-t[0]+margin, fs)-(f-r)) < 1e-11
                yield level, role, len(t), np.array([f, r, f-r, difference(M, t, fs),
                    difference(A, t-shift, fs), difference(A, t+shift, fs),
                    difference(A, t-1, fs), difference(A, t+1, fs), difference(imp, local, fs)])


def show(summary):
    actual = fsum(r[2] for r in summary)
    n = len(summary)
    flips = sum(fsum(s*r[2] for s, r in zip(signs, summary)) >= actual-1e-12
              for signs in product((1, -1), repeat=n))
    loo = [(actual-r[2])/(n-1) for r in summary]
    print("Dates signs omit-low omit-high", n, f"{flips}/{2**n}", f"{min(loo):.6f}", f"{max(loo):.6f}")
    return flips/(2**n), min(loo)


def fmt(v):
    return " ".join(f"{x:.6f}" for x in v)


def summarize(level, counts, scores):
    panel = {}
    print("Screen", level, "own retained/possible other retained/possible then own D other D M D")
    for t in END:
        a, b = (scores[level, t, k] for k in (1, 0))
        if min(len(a), len(b)) >= 2:
            panel[t] = np.mean(a, axis=0), np.mean(b, axis=0)
        print(t, f"{len(a)}/{counts[level, t, 1]}", f"{len(b)}/{counts[level, t, 0]}",
              fmt([panel[t][0][2], panel[t][1][2], panel[t][0][3]]) if t in panel else "excluded")
    assert len(panel) >= 2
    x, y = np.array(list(panel.values())).mean(axis=0)
    print("Columns real reflected D M-D minus17 plus17 minus1sample plus1sample impulse")
    print("Focal", fmt(x))
    print("Other", fmt(y))
    p, lo = show([v[0] for v in panel.values()])
    if level == 0:
        print("All criteria", len(panel) >= 8 and x[2] >= .03 and lo > 0 and p <= .05 and
              x[3] > 0 and x[2] > y[2] and x[2] > (x[4]+x[5])/2)
        for pairs in [[("090a", "091a")], [("133a", "134a")], [("090a", "091a"), ("133a", "134a")]]:
            merged = dict((t, q[0]) for t, q in panel.items())
            for a, b in pairs:
                if a in merged and b in merged:
                    merged[a] = (merged[a]+merged.pop(b))/2
            print("Group", pairs, "D", f"{mean(v[2] for v in merged.values()):.6f}")
            show(list(merged.values()))
    return panel


def main(file, folder):
    artificial()
    files = inputs(file, folder)
    panels = schedules(file)
    counts = {(j, t, r):len(p[t, r]) for j, p in enumerate(panels) for t in END for r in (0, 1)}
    scores, marks = defaultdict(list), Counter()
    for tag in END:
        for j, role, n, v in evaluate(tag, files[tag], panels):
            scores[j, tag, role].append(v)
            marks[j, tag, role] += n
    for level in [0, 1]:
        panel = summarize(level, counts, scores)
        for role in (1, 0):
            print("Role", role, "bouts", sum(len(scores[level, t, role]) for t in panel),
                  "starts", sum(marks[level, t, role] for t in panel))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
