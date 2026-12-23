"""Independent recount for T-785. Pass the text from duet.py --details as argument 2."""
import ast
import csv
import re
import argparse
import zipfile
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import combinations, permutations
from math import lcm, log, prod
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
from scipy.io import loadmat
from scipy.special import expit


def workbook(file):
    # Read the sheet XML directly. Excel day numbers suffice for ordering.
    with zipfile.ZipFile(file) as z:
        strings = ["".join(t.itertext()) for t in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        with z.open("xl/worksheets/sheet1.xml") as f:
            for _, row in ET.iterparse(f):
                if not row.tag.endswith("}row"):
                    continue
                cells = {}
                for c in row:
                    x = c.findtext("{*}v")
                    if x is not None:
                        cells[c.attrib["r"].rstrip("0123456789")] = strings[int(x)] if c.get("t") == "s" else x
                if row.get("r") == "1":
                    fields = cells
                else:
                    yield {fields[k]: v for k, v in cells.items() if k in fields}
                    if int(row.get("r")) == 4931:
                        break
                row.clear()


def gaps(r):
    return [Decimal(r["ICI"+str(i)] or "0") for i in range(1, min(41, int(r["nClicks"])))]


def close(g, h):
    return len(g) == len(h) and max(abs(x-y) for x, y in zip(g, h)) <= Decimal(".002")


def vector(g):
    # All six log ratios have four times the squared distance of centered log gaps.
    return np.array([log(x/y)/2 for x, y in combinations(g, 2)] + [log(sum(g))])


def catalogue(root):
    marks = {}
    units = defaultdict(set)
    for r in workbook(root/"Results.xlsx"):
        w = r.get("IDN", "")
        if re.fullmatch("[0-9]{4}", w):
            units[w].add(r["Unit"])
            if r["nClicks"] == "5" and min(gaps(r)) > 0:
                marks[int(r["codaNUM2018"])] = (int(r["Date"]), r["REC"], w, r["ELKI2name"].split()[-1], gaps(r))
    assert len(marks) == 1044 and all(len(u) == 1 for u in units.values())
    conflict = set()
    for i, j in combinations(marks, 2):
        a, b = marks[i], marks[j]
        if a[0] == b[0] and a[2] != b[2] and close(a[-1], b[-1]):
            conflict.update((i, j))
    unique = {}
    for i in sorted(marks, reverse=True):
        d, rec, w, label, g = marks[i]
        if i not in conflict:
            unique[d, w, tuple(g)] = i
    return {i: marks[i] for i in sorted(unique.values())}


def paired(marks, label, report):
    groups = defaultdict(lambda: defaultdict(list))
    for i, (d, rec, w, kind, g) in marks.items():
        if kind == label:
            groups[d, rec][w].append(i)
    profile = {s: {w: np.mean([vector(marks[i][-1]) for i in ids], axis=0)
                   for w, ids in roster.items()} for s, roster in groups.items()}
    records = defaultdict(dict)
    for s, roster in groups.items():
        for pair in combinations(sorted(roster), 2):
            a, b = map(roster.get, pair)
            records[pair].setdefault(s[0], []).append((-min(len(a), len(b)), -len(a+b), min(a+b), s))

    refs, trials = defaultdict(list), []
    for (a, b), dates in records.items():
        chain = [min(dates[d])[-1] for d in sorted(dates)]
        last = profile[chain[-1]]
        refs[a].append((last[a], last[b]))
        refs[b].append((last[b], last[a]))
        trials.extend((x, y, a, b) for x, y in zip(chain, chain[1:]))
    trials.sort(key=lambda t: (t[1][0], t[2:]))
    block = {s: (s[0], tuple(sorted(r))) for s, r in groups.items()}
    counts = Counter(y[0] for _, y, _, _ in trials)
    common = lcm(*counts.values())
    sizes, tables, strong = {}, [], []
    assert len(trials) == (14 if label == "1+1+3" else 3)
    for x, y, a, b in trials:
        def contrasts(s):
            roster = block[s][1]
            diffs = [profile[s][p[roster.index(a)]]-profile[s][p[roster.index(b)]]
                     for p in permutations(roster)]
            return np.array(diffs)
        u, v = contrasts(x), contrasts(y)
        # Swapped minus true squared cost = twice the inner product.
        dot = np.stack([u[:, :-1] @ v[:, :-1].T, np.outer(u[:, -1], v[:, -1])])
        hits = (dot > 5e-13).astype(int)*2 + (abs(dot) <= 5e-13)
        keys = [groups[s][w] for s in (x, y) for w in (a, b)]
        line = report.pop(0)
        assert [ast.literal_eval(k) for k in re.findall(r"\[.*?\]", line)] == keys
        assert list(hits[:, 0, 0]/2) == list(map(float, line.split()[-2:]))
        if min(map(len, keys)) >= 3:
            strong.append((y[0], hits[:, 0, 0]/2))
        sizes[block[x]], sizes[block[y]] = len(u), len(v)
        tables.append((block[x], block[y], hits*(common//counts[y[0]])))
        print(label, line.split()[1:3], "first keys", *map(min, keys), "sizes", *map(len, keys),
              "swapped minus true", 2*dot[:, 0, 0])
    # Enumerate all assignments jointly, sharing blocks between consecutive tests.
    n = prod(sizes.values())
    observed = sum(table[:, 0, 0] for _, _, table in tables)
    tail = np.zeros(2, dtype=int)
    for start in range(0, n, 50000):
        idx = dict(zip(sizes, np.unravel_index(np.arange(start, min(n, start+50000)), tuple(sizes.values()))))
        scores = sum(table[:, idx[x], idx[y]] for x, y, table in tables)
        tail += (scores >= observed[:, None]).sum(axis=1)
    print(label, "exact tails", tail, "/", n, "min 3 calls hits", sum(h for _, h in strong),
          "/", len(strong), "dates", len({day for day, _ in strong}))
    return refs


def read(root, name):
    with (root/name).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def verify_fives(root, marks, report, data, who, tag, g, start, blocked, limits):
    # No import from either scorer. Rebuild the two radii from the XML.
    units = {r["IDN"]: r["Unit"] for r in workbook(root/"Results.xlsx") if "IDN" in r}
    groups, lib, calibration = defaultdict(lambda: defaultdict(list)), {}, []
    for d, rec, w, kind, gaps_ in marks.values():
        if kind == "5R1":
            groups[w][d].append(vector(gaps_))

    def differences(x, y):
        return np.array([np.linalg.norm(x[:-1]-y[:-1]), abs(x[-1]-y[-1])])

    for w, days in groups.items():
        if sum(map(len, days.values())) >= 3:
            xs = [np.mean(v, axis=0) for v in days.values()]
            lib[w] = np.mean(xs, axis=0)
            n = len(xs)
            if n > 1:
                calibration.extend(differences(x, lib[w])*n/(n-1) for x in xs)
    assert (len(lib), len(calibration)) == (12, 31)
    cut = np.quantile(calibration, .75, method="inverted_cdf", axis=0)
    meta, kept = defaultdict(list), defaultdict(list)
    for m in read(root, "codamd.csv"):
        meta[m["codanum"]].append(m)
    for i, r in data.items():
        t = tag[i]
        if i in blocked or r["Whale"] != "1" or r["guy_coda_type"] != "5R1":
            continue
        assert len(g[i]) == 4 and who[t] == r["IDN"] and who[t] not in ("", "0", "9999")
        if start[i]+sum(g[i]) >= limits.get(t, Decimal("Infinity")):
            continue
        rows = meta[r["codaNUM2018"]]
        if len(rows) == 1:
            m = rows[0]
            if (m["whale"] == r["Name"] and m["focal"] == "True" and m["codatype"] == "5R1"
                    and abs(Decimal(m["Duration"])-sum(g[i])) <= Decimal(".001")):
                kept[t].append(i)
    assert len(kept) == 11 and sum(map(len, kept.values())) == 186 and min(map(len, kept.values())) >= 3
    lines = report.read_text(encoding="utf-8-sig").splitlines()
    tests = {(int(l[1]), l[3]): l for l in map(str.split, lines) if l and l[0] == "test"}
    singles = [dict(map(ast.literal_eval, re.findall(r"\(\d+, '[^']+'\)", line)))
               for line in lines if line.startswith("calls ")]
    selected, count = set(), 0
    for t, keys in kept.items():
        unit, = {data[i]["Unit"] for i in keys}
        refs = [w for w in lib if units[w] == unit]
        if len(refs) < 2:
            continue
        selected.add(t[:3])
        count += len(keys)
        for j in (0, 1):
            def closest(x, candidates):
                ds = sorted((differences(x, lib[w])[j], w) for w in candidates)
                assert len(ds) == 1 or ds[1][0]-ds[0][0] > 1e-12
                return ds[0][1], ds[0][1] if ds[0][0] <= cut[j] else "unknown"

            x = np.mean([vector(g[i]) for i in keys], axis=0)
            nearest, name = closest(x, refs)
            absent = closest(x, [w for w in refs if w != who[t]])[1]
            line = tests.pop((j, t))
            assert (who[t], nearest, name, absent) == (line[4], line[6], line[8], line[11])
            singles.remove({i: closest(vector(g[i]), refs)[1] for i in keys})
    assert len(selected) == 5 and count == 61 and not tests and not singles
    print("5R1 verified", cut, "5 dates, 61 calls, both rules and missing-name tests")


def recount(root, refs, lines, marks, fives):
    data = dict(enumerate(read(root, "retag.csv"), 2))
    segments = read(root, "sperm-whale-dialogues.csv")
    tag = {i: r["Tag"][2:] for i, r in data.items()}
    start = {i: Decimal(r["TsTo"]) for i, r in data.items()}
    who = {tag[i]: r["IDN"] for i, r in data.items() if r["Focal"] == "1.0"}
    role = {i: int(r["Whale"] == "1") for i, r in data.items()}
    g = {i: gaps(r) for i, r in data.items()}
    ticks = {i: [start[i]+sum(x[:j]) for j in range(len(x)+1)] for i, x in g.items()}
    recs = defaultdict(list)
    invalid, disputed = set(), set()
    for i, r in data.items():
        rec = r["REC"]
        if rec == "sw061b00":
            rec, = {q["REC"] for q in segments if q["REC"].startswith("sw061b")
                    and abs(Decimal(q["TsTo"])-start[i]) <= Decimal(".0001")}
        recs[tag[i], rec].append(i)
        if (r["Focal"] != f"{role[i]}.0" or len(ticks[i]) != int(r["nClicks"]) or min(g[i]) <= 0):
            invalid.add(i)
        if r["Focal"] == "1.0" and len(g[i]) >= 3:
            if any(role[j] and data[j]["Focal"] == "1.0" and tag[j][:3] == tag[i][:3]
                   and tag[i] != tag[j] and close(g[i], g[j]) for j in data):
                disputed.add(i)
    assert len(disputed) == 109
    blocked = invalid | disputed
    limits = {"106a": 30625, "114b": 23360, "119b": 31590, "061b": 26800, "078a": 35570, "085a": 34230}
    if fives:
        verify_fives(root, marks, fives, data, who, tag, g, start, blocked, {**limits, "106b": 32145})
    dev = set(limits) | {"090a"}
    votes, cases = {}, {}
    for t in sorted(dev | {"100b", "133a", "134a"}):
        path, = (root/"S06").glob(f"sw??_{t}prh??.mat")
        sensor = loadmat(path, variable_names=["fs", "p"], squeeze_me=True)
        p, fs = sensor["p"], Decimal(str(sensor["fs"]))
        end = limits.get(t, Decimal(len(p))/fs)
        for (u, rec), ids in recs.items():
            if u != t:
                continue
            for i in ids:
                if i in blocked or data[i]["guy_coda_type"] != "1+1+3" or len(g[i]) != 4:
                    continue
                a, b = start[i], ticks[i][-1]+Decimal(".4")
                other = set(ids)-{i}
                def near(v):
                    events = ticks[i] if v == i else [start[v]]
                    return any(abs(x-y) <= Decimal(".002") for j in ids if j != v
                               for x in ticks[j] for y in events)
                if b >= end or near(i) or any(0 < a-start[j] <= 1 and close(g[i], g[j]) for j in other):
                    continue
                if who[t] in refs:
                    e = vector(g[i])
                    diff = np.array([(e-q)**2-(e-r)**2 for r, q in refs[who[t]]])
                    votes[i] = np.sign(np.c_[diff[:, :-1].sum(axis=1), diff[:, -1]]).mean(axis=0)
                if role[i] or any(start[j] <= b and ticks[j][-1] >= a for j in other):
                    continue
                past = sorted((j for j in other if a-12 <= start[j] < a), key=start.get)
                if blocked.intersection(past) or len({start[j] for j in past}) != len(past):
                    continue
                k = min((j for j in other if b < start[j] <= b+6), key=start.get, default=None)
                if not k or k in blocked or start[k] >= end or near(k):
                    continue
                z = int(b*fs)
                if z <= 2*fs or not np.isfinite(p[z-int(2*fs):int(start[k]*fs)+1]).all():
                    continue
                x = [*map(float, g[i]), p[z], p[z]-p[z-int(2*fs)]]
                for r in (1, 0):
                    times = [start[j] for j in reversed(past) if role[j] == r]
                    x += [len(times), float(a-times[0]) if times else 12,
                          float(times[0]-times[1]) if len(times) > 1 else 12, int(bool(past) and role[past[-1]] == r)]
                cases[i] = (x, k, float(start[k]-b))

    single = {int(r[2]): r for r in lines if r[0] == "single" and r[2].isdigit()}
    turns = {int(r[2]): r for r in lines if r[0] == "turn"}
    if not __debug__:
        raise RuntimeError("Run without -O so all checks are executed")
    assert votes.keys() == single.keys() and votes.keys() & cases.keys() == turns.keys()
    for i, r in single.items():
        assert role[i] == int(r[3]) and np.allclose(votes[i], list(map(float, r[4:])))
    assert (len(single), len(cases), len(turns)) == (366, 348, 79)
    errors = []
    for t in sorted({tag[i] for i in turns}):
        train = [i for i in cases if tag[i] in dev and who[tag[i]] != who[t]]
        test = [i for i in turns if tag[i] == t]
        # Independent ridge fit by Newton's method, in a different column order.
        x = np.array([cases[i][0] for i in train+test])
        y = np.array([role[cases[i][1]] for i in train])
        n = len(train)
        sd = x[:n].std(axis=0)
        u = np.c_[(x-x[:n].mean(axis=0))/np.where(sd < 1e-12, 1, sd), np.ones(len(x))]
        a = u[:n]
        penalty = np.diag([10]*x.shape[1]+[0])
        coef = np.zeros(u.shape[1])
        for _ in range(20):
            mu = expit(a @ coef)
            h = (a.T*(mu*(1-mu))) @ a + penalty
            coef += np.linalg.solve(h, a.T @ (y-mu)-penalty @ coef)
        for i, eta in zip(test, u[n:] @ coef):
            r = turns[i]
            _, k, delay = cases[i]
            assert np.allclose(votes[i], list(map(float, r[6:8])))
            assert (int(r[3]), float(r[4]), int(r[5])) == (k, delay, role[k])
            s, d = votes[i]
            probs = expit(eta+log(1.5)*np.array([0, s, d, -s]))
            errors.extend(abs(probs-np.array(r[8:], dtype=float)))
    print("single, all eligible, tested, max probability discrepancy", len(single), len(cases), len(turns), max(errors))
    assert max(errors) < 1e-6
    return turns, data, g, start, tag


def challenges(turns, data, gaps_by_id, start, tag):
    ids = list(turns)
    n = Counter(tag[i] for i in ids)
    w = np.array([1/len(n)/n[tag[i]] for i in ids])
    y, shape, duration, p = np.array([turns[i][5:9] for i in ids], dtype=float).T
    blocks = defaultdict(list)
    for j, i in enumerate(ids):
        blocks[data[i]["REC"]].append(j)
    print("B next / cues by date for positive vs remaining votes")
    for t in n:
        k = np.array([tag[i] == t for i in ids])
        print(t, [(int(y[z].sum()), int(z.sum())) for z in (k & (shape > 0), k & (shape <= 0))])
    # Post hoc bound for *all* common nonnegative strengths, including [20, infinity).
    # Each binary loss is monotone in the strength. Let each turn in an interval
    # choose its better endpoint. Even this optimistic loss cannot reach the goal.
    eta = np.log(p/(1-p))
    scale = np.arange(2001)[:, None]/100
    predicted = expit(eta + scale*log(1.5)*shape)
    limit = np.where(shape == 0, p, (shape > 0).astype(float))
    costs = (np.vstack((predicted, limit))-y)**2
    bound = costs[0] @ w - (np.minimum(costs[:-1], costs[1:]) @ w).min()
    print("upper bound on Brier saving", bound)
    assert bound < .00176
    for col, v in ((9, shape), (10, duration)):
        gain = (p-y)**2 - (np.array([float(turns[i][col]) for i in ids])-y)**2
        null = np.zeros(1)
        constant = 0
        varying = 0
        for k in blocks.values():
            assert [start[ids[j]] for j in k] == sorted(start[ids[j]] for j in k)
            logits = np.log(p[k]/(1-p[k]))
            def saving(votes):
                return w[k] @ ((p[k]-y[k])**2 - (expit(logits+log(1.5)*votes)-y[k])**2)
            constant += saving(v[k].mean())
            if len(set(v[k])) == 1:
                null += saving(v[k])
            else:
                varying += 1
                vals = [saving(np.roll(v[k], j)) for j in range(len(k))]
                null = np.add.outer(null, vals).ravel()
        leave = {}
        for j, i in enumerate(ids):
            k = [a for a, b in enumerate(ids) if tag[b] == tag[i]]
            leave[i] = w @ gain + (gain[k].mean()-gain[j])/((len(k)-1)*len(n))
        print("shape" if col == 9 else "duration", "observed, fixed REC vote, rotation mean",
              w @ gain, constant, null.mean(), "varying", varying, "tail",
              sum(null >= w @ gain-1e-12), "/", len(null))
        print("omit one", min(leave.values()), max(leave.values()), "reversals",
              [i for i in ids if leave[i] < 0])

    # A necessary (not sufficient) condition for support on another tag.
    pairs = Counter()
    for i in data:
        t = tag[i]
        if t not in n or data[i]["Focal"] != "0.0" or len(gaps_by_id[i]) != 4:
            continue
        for j in data:
            if (tag[j] != t and tag[j][:3] == t[:3] and data[j]["Focal"] == "1.0"
                    and close(gaps_by_id[i], gaps_by_id[j])):
                pairs[t, data[i]["guy_coda_type"], i in turns] += 1
    print("other focal view within 2 ms by tag, type, scored", dict(pairs))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("details", type=Path)
    parser.add_argument("--fives", type=Path, help="additional output of duet_5r1.py --details")
    args = parser.parse_args()
    lines = args.details.read_text(encoding="utf-8-sig").splitlines()
    pairs = [l for l in lines if l.startswith("pair ")]
    marks = catalogue(args.root)
    refs = paired(marks, "1+1+3", pairs)
    paired(marks, "5R1", pairs)
    challenges(*recount(args.root, refs, [s.split() for s in lines if s], marks, args.fives))
