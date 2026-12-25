"""Do incoming pulse matches improve a next-mark forecast? Retrospective."""
import argparse
import runpy
from collections import Counter, defaultdict
from dataclasses import replace
from datetime import date
from decimal import Decimal
from hashlib import file_digest
from itertools import accumulate, combinations, product
from math import log, prod
from pathlib import Path
from random import Random
from statistics import fmean, median
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize
from scipy.special import expit

HERE = Path(__file__).parent
R = runpy.run_path(str(HERE/"remote_voice.py"))
RELEASE = runpy.run_path(str(HERE/"recipient_pace.py"))["RELEASE"]
S = 10**9
TOL = S//500


class Mark(NamedTuple):
    row: int
    rec: str
    focal: bool
    times: tuple
    valid: bool

    @property
    def start(self):
        return self.times[0]


def pressure(root, tag):
    year = 14 if tag == "119a" else 15
    name = f"S06/sw{year}_{tag}prh10.mat"
    hashes = {}
    for f in ("inputs.sha256", "recipient-pace.sha256"):
        for line in (HERE/f).read_text().splitlines():
            digest, path = line.split()
            hashes[path] = digest
    with (root/name).open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != hashes[name]:
            raise ValueError(name)
    series = loadmat(root/name, variable_names=["p", "fs"], squeeze_me=True)
    assert series["fs"] == 10
    trace = series["p"]
    return trace[:10*(RELEASE[tag]-30)] if tag in RELEASE else trace


def marks(rows, tag, disputed):
    data = []
    for i, r in rows.items():
        if r["Tag"][2:] != tag:
            continue
        start = round(float(r["TsTo"])*S)
        gaps = [round(float(r[f"ICI{v}"] or 0)*S) for v in range(1, int(r["nClicks"]))]
        wear = r["Focal"] == "1.0"
        valid = (i not in disputed and min(gaps) > 0 and r["Focal"] in ("0.0", "1.0")
                 and wear == (r["Whale"] == "1"))
        data.append(Mark(i, r["REC"], wear, tuple(accumulate(gaps, initial=start)), valid))
    return sorted(data, key=lambda c: c.start)


def opportunity(j, seq, trace):
    c = seq[j]
    end = c.times[-1]
    instant = end+4*S//10
    if not c.valid or len(c.times) < 4:
        return "invalid"
    if any(q.times[-1] >= c.start-TOL for q in seq[:j]):
        return "overlap"
    past = [q for q in seq[:j] if c.start-q.start <= 12*S]
    if len({q.start for q in past}) != len(past) or any(not q.valid or q.rec != c.rec for q in past):
        return "history"
    if any(c.start-q.start <= S and len(q.times) == len(c.times) and
           all(abs(x-y) <= TOL for x, y in zip(np.diff(c.times), np.diff(q.times))) for q in past):
        return "copy"
    if j+1 == len(seq) or seq[j+1].rec != c.rec:
        return "edge"
    nxt = seq[j+1]
    if nxt.start <= instant:
        return "underway"
    if nxt.start-instant > 6*S:
        return "late"
    if not nxt.valid or any(q.start-nxt.start <= TOL for q in seq[j+2:]):
        return "uncertain"
    left, now, last = [u//(S//10) for u in (instant-2*S, instant, nxt.start)]
    if left < 1 or last >= len(trace) or not np.isfinite(trace[left:last+1]).all():
        return "coverage"
    x = []
    for role in (True, False):
        t = [q.start for q in past if q.focal == role]
        x.extend([len(t), (c.start-t[-1])/S if t else 12, (t[-1]-t[-2])/S if len(t)>1 else 12,
                  int(bool(past) and past[-1].focal == role)])
    x.extend([len(c.times), (end-c.start)/S, (c.times[1]-c.start)/S,
              (end-c.times[-2])/S, trace[now], trace[now]-trace[left]])
    return x, int(nxt.focal), nxt.row, nxt.start-instant


def baseline(train, test):
    x = np.array([o[0] for o in train+test])
    y = np.array([o[1] for o in train])
    n = len(y)
    sd = x[:n].std(axis=0)
    z = (x-x[:n].mean(axis=0))/np.where(sd > 1e-12, sd, 1)
    z = np.column_stack((np.ones(len(x)), z))

    def objective(beta):
        logits = z[:n] @ beta
        return (np.logaddexp(0, logits).sum()-y @ logits+5*(beta[1:] @ beta[1:]),
                z[:n].T @ (expit(logits)-y)+10*np.r_[0, beta[1:]])

    result = minimize(objective, np.zeros(z.shape[1]), jac=True, method="BFGS")
    if np.max(np.abs(result.jac)) > 2e-5:
        raise ValueError(result.message)
    return z[n:] @ result.x


class Forecast(NamedTuple):
    day: str
    tag: str
    block: tuple
    row: int
    twin: int
    outcome: int
    logit: float
    delay: int
    y: int
    vote: int
    strict: int
    tight: bool
    match: str
    removed: int


def rounding_check(credit, paired, raw, turns):
    def pulse(c):
        if c.three is None:
            return None
        return median(Decimal(raw[c.row][f"IPI{j}"])*1000000 for j in (1, 2, 3))

    exact = {d: [replace(c, three=pulse(c)) for c in rows] for d, rows in credit.items()}
    for label, refs, bound in (("printed", exact, 50000), ("minus ns", credit, 49999),
                               ("plus ns", credit, 50001)):
        changed = []
        for t in turns:
            q, f, _ = paired[t.row]
            day = date.fromisoformat(t.day)
            prior = R["enroll"](refs, [d for d in refs if 1 <= (day-d).days <= 30])
            prior.pop(raw[t.row]["Name"], None)
            value = pulse(q) if refs is exact else q.three
            dist = sorted((abs(value-v), name) for name, v in prior.items())
            best, name = dist[0]
            vote = 1 if best <= bound else -1
            strict = 1 if vote == 1 and (len(dist) == 1 or dist[1][0] >= 100000) else -1
            if vote != t.vote or strict != t.strict:
                print("changed", label, t.row, best, "vote, strict", vote, strict)
            match = "none" if vote < 0 else ("correct" if name == f.name else "wrong")
            removed = 1 if any(z <= bound and w != f.name for z, w in dist) else -1
            changed.append(t._replace(vote=vote, strict=strict, match=match, removed=removed))
        yield label, changed


def forecasts(root):
    raw = dict(R["read"](root, R["CALLS"]))
    calls, flow = R["load"](root, True)
    credit, paired, all_turns, testing = {}, {}, defaultdict(list), defaultdict(list)
    for d, rows in sorted(calls.items()):
        credit[d], pairs = R["pairs"](rows, flow[d])
        paired.update({c.row: (c, f, t) for c, f, t in pairs})
        library = R["enroll"](credit, [q for q in credit if 1 <= (d-q).days <= 30])
        for tag in sorted({c.tag for c, f, t in pairs}):
            disputed = set()
            for a, b in combinations([c for c in rows if c.focal], 2):
                if a.tag != b.tag and len(a.gaps) == len(b.gaps) and R["distance"](a, b) <= TOL:
                    disputed.update([a.row, b.row])
            trace = pressure(root, tag)
            seq = marks(raw, tag, disputed)
            reasons = Counter()
            for j, c in enumerate(seq):
                if c.focal:
                    continue
                turn = opportunity(j, seq, trace)
                if not isinstance(turn, str):
                    all_turns[d].append(turn)
                if c.row not in paired:
                    continue
                if isinstance(turn, str):
                    reasons[turn] += 1
                    continue
                q, f, tight = paired[c.row]
                wearer = raw[c.row]["Name"]
                pool = {k: v for k, v in library.items() if k != wearer}
                assert q.three is not None and pool and f.name != wearer
                vote = 1 if min(abs(q.three-v) for v in pool.values()) <= 50000 else -1
                strict = 1 if R["identify"](q.three, pool) != "-" else -1
                nearest = R["identify"](q.three, pool, True)
                match = "none" if vote < 0 else ("correct" if nearest == f.name else "wrong")
                decoy = min((abs(q.three-v) for w, v in pool.items() if w != f.name), default=float("inf"))
                testing[d].append((turn, c, q, f, tight, vote, strict, match, 1 if decoy <= 50000 else -1))
                reasons["tested"] += 1
            print("linked flow", d, tag, dict(reasons))
    turns = []
    for d, batch in sorted(testing.items()):
        train = [x for date, g in all_turns.items() if date != d and date.isoformat() < "2015-04-01" for x in g]
        print("held", d, "train", len(train), "eligible", len(all_turns[d]), "linked", len(batch))
        for info, logit in zip(batch, baseline(train, [r[0] for r in batch])):
            (_, y, nxt, dt), c, q, f, tight, vote, strict, match, removed = info
            turns.append(Forecast(str(d), q.tag, (q.tag, f.name, c.rec), c.row, f.row, nxt, logit,
                                  dt, y, vote, strict, tight, match, removed))
    md = {r["codanum"]: r for i, r in R["read"](root, "codamd.csv")}
    events = {x.row: c.row for c, f, _ in paired.values() for x in (c, f)}
    assert len(events) == 2*len(paired)
    outcomes = {events.get(t.outcome, t.outcome) for t in turns}
    assert len(outcomes) == len(turns)
    print("next starts also serving as cues", len(outcomes & {t.row for t in turns}))
    focal = [md[raw[t.outcome]["codaNUM2018"]] for t in turns if t.y]
    assert all(r["focal"] == "True" for r in focal)
    print("focal endpoints, missing names", len(focal), sum(not r["whale"] for r in focal))
    return turns, [t for t in turns if t.outcome in events], rounding_check(credit, paired, raw, turns)


def loss(t, shift):
    return (expit(t.logit+shift*log(1.5))-t.y)**2


def score(tests, label):
    print(label, len(tests))
    if not tests:
        return
    print("match status, wearer next", dict(Counter((t.match, t.y) for t in tests)))
    days = defaultdict(list)
    blocks = defaultdict(list)
    for t in tests:
        days[t.day].append(t)
        blocks[t.block].append(t)

    def errors(g):
        return np.mean([[loss(t, s) for s in (0, t.vote, -t.vote, t.strict)] for t in g], axis=0)

    daily = []
    for d, batch in days.items():
        for tag in sorted({t.tag for t in batch}):
            print(tag, "vote, wearer next", dict(Counter((t.vote, t.y) for t in batch if t.tag == tag)))
        daily.append(errors(batch))
        print(d, len(batch), "Brier base, pulse, reversed, strict", *np.round(daily[-1], 7))
    print("equal days", *np.round(np.mean(daily, axis=0), 7))
    print("true caller removed, equal days",
          round(fmean(fmean(loss(t, t.removed) for t in g) for g in days.values()), 7))
    gain = [a-b for a, b, _, _ in daily]
    if len(gain)>1:
        print("saving", fmean(gain), "omit days", *[fmean(gain[:i]+gain[i+1:]) for i in range(len(gain))])

    # One rotation per exchange. Suppress repeated copies of constant votes.
    choices = []
    for g in blocks.values():
        shifts = range(len(g)) if len({t.vote for t in g}) > 1 else [0]
        choices.append([sum(loss(t, g[i-j].vote) for i, t in enumerate(g))/len(days[g[0].day])
                        for j in shifts])
    n = prod(map(len, choices))
    target = sum(c[0] for c in choices)
    rng = Random(785)
    if n <= 1000000:
        tail = sum(sum(a) <= target+1e-12 for a in product(*choices))/n
    else:
        tail = (1+sum(sum(rng.choice(c) for c in choices) <= target+1e-12 for _ in range(9999)))/10000
    print("blocks, varying, shift combinations, tail", len(choices), sum(len(c)>1 for c in choices), n, tail)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--details", action="store_true")
    args = p.parse_args()
    turns, paired_next, precision = forecasts(args.root)
    if args.details:
        for t in turns:
            print("turn", t.day, t.tag, t.row, t.twin, t.outcome, t.delay, t.y, t.vote, t.strict, t.tight,
                  *[round(expit(t.logit+s*log(1.5)), 8) for s in (0, t.vote, -t.vote, t.strict)],
                  t.match, t.removed)
    score(turns, "all")
    score([t for t in turns if t.tight], "tight")
    score([t for t in turns if t.delay >= S], "one-second lead")
    score(paired_next, "paired next")
    for name, sample in precision:
        score(sample, name)
