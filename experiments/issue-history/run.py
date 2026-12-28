"""Audit past issue decisions on the #2884 clock. See plan.md."""
import csv
import hashlib
import sys
from bisect import bisect_left as left, bisect_right as right
from collections import Counter
from itertools import product
from pathlib import Path
from statistics import median

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
S, STEP = 1_000_000, 200_000
TRAIN = "106a 114b 119a 061b 078a 085a 090b".split()
TEST = "091a 097a 100a 103a 115b 133a 134a".split()


def read(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path.name)
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def us(x):
    return round(float(x) * S)


def inputs():
    rows = read(Path(sys.argv[1]), "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    bounds = read(ROOT / "experiments/behaviour-labels/deployments.csv",
                  "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
    pairs = read(ROOT / "tools/coda-pairs.csv",
                 "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    bad = set()
    for p in pairs:
        if p["table"] == "S19A":
            lines = int(p["line"]), int(p["other_line"])
            if all(rows[i-2]["Focal"] == "1.0" for i in lines):
                bad.update(lines)
    return rows, {r["tag"][-4:]: (us(r["on_whale_s"]), us(r["off_whale_s"]))
                  for r in bounds}, bad


def events(rows, tag, on, off, omit, flow):
    calls, pulses = [], []
    for line, r in enumerate(rows, 2):
        if r["Tag"][2:] != tag:
            continue
        u = us(r["TsTo"])
        if r["Focal"] not in ("0.0", "1.0") or not on <= u < off or line in omit:
            flow["excluded"] += 1
            continue
        role = r["Focal"] == "1.0"
        for j in range(1, min(40, int(float(r["nClicks"]))) + 1):
            if j > 1:
                gap = r[f"ICI{j-1}"]
                if not gap or float(gap) <= 0:
                    break
                u += us(gap)
            x = r[f"IPI{j}"]
            v = us(x) if x and 0 < float(x) < 20 else None
            if j == 1:
                calls.append((u, line, role, v))
            pulses.append((u, v))
    flow.update(calls=len(calls), clicks=len(pulses), W=sum(r[2] for r in calls))
    return sorted(calls), sorted(pulses, key=lambda x: x[0])


def pooled(pulses):
    gap, previous = False, None
    for u, v in pulses:
        if u != previous:
            gap = previous is None or u-previous >= 608928
            previous = u
        yield u, v, gap


def features(t, history, clicks):
    # history is released, clicks are unsegmented. Neither argument has future marks.
    own = [r for r in history if r[2]]
    if not own or own[-1][0] < t-8*S:
        return None
    age = t-own[-1][0]
    gap = own[-1][0]-own[-2][0] if len(own) > 1 else None
    recent = [r[2] for r in history if r[0] >= t-8*S]
    bins = [sum(a <= t-u < b for u, _, _ in clicks)
            for a, b in ((0, STEP), (STEP, 4*STEP), (4*STEP, S))]
    h = [1, *(k == min(13, (age-S)//500000) for k in range(14)),
         1 if gap is None else min(1, gap/(10*S)),
         gap is not None and abs(age-gap) <= S//2,
         *(min(5, x) for x in (sum(recent), recent.count(False), *bins)), bins[1] > 0]
    valid = [r[3] for r in own if r[3] is not None]
    flags = [False]*4
    if len(valid) >= 3:
        ref = median(valid)
        for u, v, candidate in clicks:
            if not candidate or v is None:
                continue
            a = t-u
            if abs(v-ref) <= 100000:
                flags[0] |= STEP <= a < 4*STEP
                flags[1] |= 4*STEP <= a < S
            else:
                flags[2] |= STEP <= a < 4*STEP
                flags[3] |= 6*STEP <= a < 9*STEP
    return h + flags


def resolve(t, recent, active, veto, counts, seen, known, examples):
    cue = [i for i, r in enumerate(recent) if STEP <= t-r[0] < 4*STEP]
    if not cue:
        return
    counts["cue"] += 1
    actual = tuple(r[2] for r in recent)
    truth = any(actual[i] for i in cue)
    counts["bandW"] += truth
    # For each earlier anchor, W already released at t can itself block issue.
    # Otherwise, only the newly assigned starts can supply the veto.
    allowed = list(product((False, True), repeat=len(recent)))
    past, now = [], []
    for roles in allowed:
        match = []
        for j in range(5):
            u = t-j*STEP
            anchor, blocked = active[j]
            cancel = anchor and (blocked or any(a and r[0] <= u for r, a in zip(recent, roles)))
            match.append(cancel == veto[j])
        if all(match[1:]):
            past.append(roles)
        if match[0]:
            now.append(roles)
    assert actual in past and actual in now
    for key, assignments in (("past", past), ("now", now), ("delay", allowed)):
        answers = {any(x[i] for i in cue) for x in assignments}
        if len(answers) == 1:
            assert answers == {truth} and key != "delay"
            counts[key] += 1
            counts[key+"W"] += truth
    for i in cue:
        line = recent[i][1]
        seen.add(line)
        if len({x[i] for x in past}) == 1:
            known.add(line)
    if len({any(x[i] for i in cue) for x in past}) == 1:
        if len({any(x[i] for i in cue) for x in now}) > 1:
            counts["extra"] += 1
            examples.setdefault("extra", (t, [r[1] for r in recent], truth))
    else:
        examples.setdefault("ambiguous", (t, [r[1] for r in recent], truth))


def target(w, t):
    return right(w, t+STEP) > right(w, t)


def boundaries():
    t = 10*S
    assert not target([t, t+STEP+1], t)
    assert target([t+1], t) and target([t+STEP], t)
    # A click precisely at issue contributes to the youngest count.
    # Its role is hidden, and its pulse and the future click cannot be cues.
    marks = [(t-j*S, 0, True, 4000000) for j in (3, 2, 1)]
    for role in (False, True):
        edited = marks + [(t, 1, role, 5000000), (t+1, 2, True, 4000000)]
        x = features(t, [r for r in edited if r[0] <= t-S],
                     list(pooled([(r[0], r[3]) for r in edited if r[0] <= t])))
        assert x[-8:] == [1, 0, 0, False, False, False, False, False]


def panel(rows, bounds, tags, omit=(), offset=0, audit=False):
    out, flow = [], Counter()
    trace = hashlib.sha256()
    totals = Counter()
    for tag in tags:
        on, off = bounds[tag]
        calls, pulses = events(rows, tag, on, off, omit, flow)
        ts = [r[0] for r in calls]
        w = [r[0] for r in calls if r[2]]
        clicks = list(pooled(pulses))
        ct = [r[0] for r in clicks]
        ticks = set()
        for u in w:
            start = u+S+(offset-u-S) % STEP
            ticks.update(range(start, min(u+8*S, off-STEP)+1, STEP))
        c, seen, known, examples = Counter(), set(), set(), {}
        for t in sorted(ticks):
            cut = t-S
            history = calls[:right(ts, cut)]
            recent = calls[len(history):right(ts, t)]
            pts = clicks[right(ct, t-9*STEP):right(ct, t)]
            f = features(t, history, pts)
            assert f is not None
            active, veto = [], []
            for j in range(10):
                u = t-j*STEP
                k = right(w, u-S)
                anchor = k > left(w, u-8*S)
                active.append((anchor, right(w, min(u, cut)) > k))
                veto.append(anchor and right(w, u) > k)
            y = target(w, t)
            if audit:
                # Commit to every delayed issue time, old decision, past
                # decisions in chronological order and target for check.py.
                bits = ''.join(str(int(a and not v)) for (a, _), v in
                               zip(active[4::-1], veto[4::-1]))
                trace.update(f"{tag} {t} {bits} {int(y)}\n".encode())
                altered = history + [(u, i, not b, v) for u, i, b, v in recent]
                altered.append((t+1, 0, True, None))
                assert f == features(t, [r for r in altered if r[0] <= cut],
                                     list(pooled(pulses[:right(ct, t)]))[-len(pts):] if pts else [])
                assert all(any(r[2] and t-j*STEP-8*S <= r[0] <= t-j*STEP-S
                               for r in altered) == active[j][0] for j in range(5))
                resolve(t, recent, active, veto, c, seen, known, examples)
            truth = any(r[2] and STEP <= t-r[0] < 4*STEP for r in recent)
            leak = any(veto[1:5])
            released = any(a and b for a, b in active[1:5])
            assert not released or leak
            old_w = right(w, t-STEP) > right(w, cut)
            c.update(ticks=1, y=y, restored=veto[0], hit=y and veto[0],
                     K=released, Ky=released and y, residual=leak and not released,
                     residual_y=leak and not released and y,
                     tp=f[-4] and truth, fp=f[-4] and not truth, L=leak, Ly=leak and y)
            out.append((tag, t, y, *f, leak, any(veto[6:10]), old_w, released))
        if audit:
            print(tag, dict(c), "rows", len(known), len(seen), examples)
            totals.update(c)
    if audit:
        print("trace", trace.hexdigest(), dict(totals))
    print("flow", tags[0], dict(flow), len(out), sum(r[2] for r in out))
    return np.array([tags.index(r[0]) for r in out]), np.array([r[1:] for r in out], float)


def fit(x, y):
    b = np.zeros(x.shape[1])
    ridge = np.eye(len(b))
    ridge[0, 0] = 0
    for _ in range(80):
        p = 1/(1+np.exp(-x @ b))
        step = np.linalg.solve((x.T*(p*(1-p))) @ x + ridge, x.T @ (p-y) + ridge @ b)
        b -= step
        if max(abs(step)) < 1e-10:
            return b
    raise ArithmeticError("no convergence")


def forecast(train, test):
    idx, data = test
    x, z = train[1][:, 2:], data[:, 2:]
    h = list(range(x.shape[1]-8))
    own1, own2, other, stale_n, leak, stale_l, wearer, released = range(-8, 0)
    d = h+[own1, own2]
    models = dict(H=h, D=d, N=d+[other], L=d+[leak], LN=d+[leak, other],
                  W=d+[wearer], K=d+[released], KL=d+[released, leak])
    loss = {}
    for name, cols in models.items():
        b = fit(x[:, cols], train[1][:, 1])
        variants = {name: cols}
        if name in ("N", "L"):
            variants[name+"s"] = cols[:-1]+[stale_n if name == "N" else stale_l]
        for key, sub in variants.items():
            score = z[:, sub] @ b
            loss[key] = 1000*(np.logaddexp(0, score)-data[:, 1]*score)
    print("gain by date | mean | deletion range")
    for a, b in ("HD", "DN", "DL", ("D", "Ns"), ("D", "Ls"), ("L", "LN"),
                 "DW", "DK", ("K", "KL")):
        g = loss[a]-loss[b]
        by = np.array([g[idx == k].mean() for k in range(7)])
        drop = (sum(by)-by)/6
        print(a, b, by.round(4), "| %.5f | %.4f %.4f" % (by.mean(), min(drop), max(drop)))
        if b in ("L", "N"):
            i = g.argmin()
            print("worst", TEST[idx[i]], data[i, 0]/S, int(data[i, 1]), round(float(g[i]), 4))


if __name__ == "__main__":
    boundaries()
    rows, bounds, bad = inputs()
    train = panel(rows, bounds, TRAIN)
    forecast(train, panel(rows, bounds, TEST, audit=True))
    forecast(train, panel(rows, bounds, TEST, offset=STEP//2))
    forecast(panel(rows, bounds, TRAIN, bad), panel(rows, bounds, TEST, bad))
