"""T-785. Can a two-caller rhythm contrast travel to a different recording?"""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, combinations, islice, permutations, product
from math import fsum, log, prod
from pathlib import Path
from random import Random
from statistics import fmean

import numpy as np
import openpyxl
from scipy.io import loadmat
from scipy.optimize import minimize, minimize_scalar
from scipy.special import expit

S = 10**9
MS = S // 1000
DEV = ("106a", "114b", "119b", "061b", "078a", "085a", "090a")
REPLAY = ("100b", "133a", "134a")
RELEASE = dict(zip(DEV, (30655, 23390, 31620, 26830, 35600, 34260, None)))
MAIN = "1+1+3"
DRAWS = 9999


def checked(root, name):
    hashes = {"Results.xlsx": "eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29"}
    for file in ("inputs.sha256", "recipient-pace.sha256"):
        for line in Path(__file__).with_name(file).read_text().splitlines():
            digest, path = line.split()
            hashes[path.removeprefix("S01/")] = digest
    path = root / name
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != hashes[name]:
            raise ValueError(f"Wrong input version: {name}")
    return path


def ns(seconds):
    return round(float(seconds) * S)


def alike(a, b, tolerance=2*MS):
    return len(a) == len(b) and all(abs(x-y) <= tolerance for x, y in zip(a, b))


def features(gaps):
    logs = [log(x/S) for x in gaps]
    return tuple(x-fmean(logs) for x in logs), (log(sum(gaps)/S),)


def sign(margin):
    return int(margin > 1e-12) - int(margin < -1e-12)


def distance(a, b):
    return fsum((x-y)**2 for x, y in zip(a, b))


def grouped(rows, key):
    result = defaultdict(list)
    for r in rows:
        result[key(r)].append(r)
    return result


def span(values):
    return (round(min(values), 6), round(max(values), 6)) if values else None


def historical(root):
    book = openpyxl.load_workbook(checked(root, "Results.xlsx"), read_only=True, data_only=True)
    rows = book["allcodas"].values
    fields = next(rows)
    units = defaultdict(set)
    marks = {}
    count = Counter()
    for key, row in enumerate(islice(rows, 4930), 1):
        r = dict(zip(fields, row))
        if key != r["codaNUM2018"]:
            raise ValueError("Unexpected catalogue order")
        who = str(r["IDN"])
        count["clicks"] += r["nClicks"]
        if not (len(who) == 4 and who.isdigit()):
            count["anonymous" if who == "0" else "unclear"] += 1
            continue
        units[who].add(r["Unit"])
        if r["nClicks"] != 5:
            count["other_length"] += 1
            continue
        gaps = tuple(ns(r[f"ICI{j}"]) for j in range(1, 5))
        if min(gaps) <= 0:
            count["invalid"] += 1
            continue
        marks[key] = (r["Date"].date(), r["Unit"], r["REC"], who, r["ELKI2name"].split()[-1], gaps)
    book.close()
    eligible = {k: m for k, m in marks.items() if len(units[m[3]]) == 1}
    print("S82R", key, dict(count), "ambiguous unit", len(marks)-len(eligible), "named fives", len(eligible))
    return eligible


@dataclass
class Session:
    day: object
    block: tuple
    keys: dict
    profiles: dict


def historical_sections(marks, kind, tolerance):
    bad = set()
    for keys in grouped(marks, lambda k: marks[k][0]).values():
        for i, j in combinations(keys, 2):
            a, b = marks[i], marks[j]
            if a[3] != b[3] and alike(a[-1], b[-1], tolerance):
                bad.update((i, j))
    seen = set()
    sections = defaultdict(lambda: defaultdict(list))
    count = Counter()
    for k, (day, unit, rec, who, label, g) in marks.items():
        if k in bad:
            count["disputed"] += 1
        elif (day, who, g) in seen:
            count["repeat"] += 1
        else:
            seen.add((day, who, g))
            if label == kind:
                sections[day, unit, rec][who].append(k)
                count["retained"] += 1
            else:
                count["other_type"] += 1
    return sections, count


def sessions(marks, kind, tolerance):
    sections, count = historical_sections(marks, kind, tolerance)
    chosen = {}
    for (day, unit, rec), keys in sections.items():
        roster = tuple(sorted(keys))
        profiles = {}
        for w in roster:
            sample = [features(marks[k][-1]) for k in keys[w]]
            profiles[w] = tuple(tuple(map(fmean, zip(*vectors))) for vectors in zip(*sample))
        section = Session(day, (day, unit, roster), keys, profiles)
        for pair in combinations(roster, 2):
            a, b = (keys[w] for w in pair)
            rank = (min(len(a), len(b)), len(a)+len(b), -min(a+b))
            if (day, pair) not in chosen or rank > chosen[day, pair][0]:
                chosen[day, pair] = rank, section
    print(kind, "veto ns", tolerance, dict(count), "REC", len(sections),
          "shared REC", sum(len(d) >= 2 for d in sections.values()), "pair-days", len(chosen))
    library, tests = {}, []
    for day, pair in sorted(chosen):
        current = chosen[day, pair][1]
        if pair in library:
            tests.append((pair, library[pair], current))
        library[pair] = current
    return library, tests


def point(pair, old, new, mode=0, rename=None):
    def profiles(s):
        return [s.profiles[rename[s.block][w] if rename else w][mode] for w in pair]
    a, b = profiles(old)
    c, d = profiles(new)
    return .5 + .5*sign(distance(a, d)+distance(b, c)-distance(a, c)-distance(b, d))


def assignment(tests, details):
    days = grouped(tests, lambda t: t[2].day)
    pairs = {t[0] for t in tests}
    print("trials, distinct pairs, target dates", len(tests), len(pairs), len(days))
    if not tests:
        return
    print("both sides: dates, REC, IDs", len({s.day for p, a, b in tests for s in (a, b)}),
          len({id(s) for p, a, b in tests for s in (a, b)}), len(set().union(*pairs)))
    for day, cases in days.items():
        print(day, len(cases), "shape, duration hits", *[sum(point(*t, m) for t in cases) for m in (0, 1)])
        if details:
            for p, old, new in cases:
                print("pair", old.day, new.day, *(s.keys[w] for s in (old, new) for w in p),
                      point(p, old, new), point(p, old, new, 1))

    def score(sample, mode=0):
        return fmean(fmean(point(*t, mode) for t in group)
                     for group in grouped(sample, lambda t: t[2].day).values())

    actual = score(tests)
    print("shape, duration", actual, score(tests, 1),
          "distinct calls", len({k for p, a, b in tests for s in (a, b) for w in p for k in s.keys[w]}))
    for name, ids in (("target", lambda t: [t[2].day]), ("ID", lambda t: t[0]),
                      ("either date", lambda t: [t[1].day, t[2].day])):
        omissions = {x: score(sub) for x in set().union(*map(ids, tests))
                     if (sub := [t for t in tests if x not in ids(t)])}
        print("omit", name, span(list(omissions.values())), "empties",
              len(set().union(*map(ids, tests)))-len(omissions))

    # Precompute each trial's hit for every pair of roster permutations.
    blocks = sorted({s.block for _, a, b in tests for s in (a, b)})
    options = [[dict(zip(r, p)) for p in permutations(r)] for _, _, r in blocks]
    grid = []
    for p, a, b in tests:
        i, j = blocks.index(a.block), blocks.index(b.block)
        table = [[point(p, a, b, rename={a.block: x, b.block: y})/len(days[b.day])
                  for y in options[j]] for x in options[i]]
        grid.append((i, j, table))

    def reaches(order):
        return fsum(v[order[i]][order[j]] for i, j, v in grid) >= actual*len(days)-1e-12

    sizes = list(map(len, options))
    rng = Random(913)
    ge = sum(reaches([rng.randrange(n) for n in sizes]) for _ in range(DRAWS))
    print("permutations >= observed", ge, DRAWS, "tail", (1+ge)/(1+DRAWS), "block sizes", sizes)
    if prod(sizes) <= 500000:
        print("exact", sum(map(reaches, product(*map(range, sizes)))), "/", prod(sizes))


def vote(gaps, who, library):
    votes = []
    for (a, b), s in library.items():
        if who in (a, b):
            other = b if who == a else a
            votes.append([sign(distance(x, z) - distance(x, y))
                          for x, y, z in zip(features(gaps), s.profiles[who], s.profiles[other])])
    return tuple(map(fmean, zip(*votes))) if votes else None


@dataclass
class Call:
    row: int
    tag: str
    rec: str
    focal: bool
    who: str
    gaps: tuple
    times: tuple
    target: bool
    valid: bool

    @property
    def start(self):
        return self.times[0]


def read_tags(root):
    sections = defaultdict(set)
    with checked(root, "sperm-whale-dialogues.csv").open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["REC"].startswith("sw061b"):
                sections[ns(r["TsTo"])].add(r["REC"])
    tags = defaultdict(list)
    fixed = Counter()
    with checked(root, "retag.csv").open(encoding="utf-8-sig") as f:
        for row, r in enumerate(csv.DictReader(f), 2):
            tag, rec = r["Tag"][2:], r["REC"]
            start = ns(r["TsTo"])
            if rec == "sw061b00":
                rec, = set().union(*(v for k, v in sections.items() if abs(k-start) <= MS//10))
                fixed[rec] += 1
            n = int(r["nClicks"])
            g = tuple(ns(r[f"ICI{j}"] or 0) for j in range(1, min(n, 41)))
            focal = r["Focal"] == "1.0"
            valid = (r["Focal"] in {"1.0", "0.0"} and focal == (r["Whale"] == "1")
                     and len(g) == n-1 and all(x > 0 for x in g))
            tags[tag].append(Call(row, tag, rec, focal, r["IDN"], g, tuple(accumulate(g, initial=start)),
                                  n == 5 and r["guy_coda_type"] == MAIN, valid))
    bad = set()
    credit = [c for calls in tags.values() for c in calls if c.focal and len(c.gaps) >= 3]
    for group in grouped(credit, lambda c: (c.tag[:3], len(c.gaps))).values():
        for a, b in combinations(group, 2):
            if a.tag != b.tag and alike(a.gaps, b.gaps):
                bad.update((a.row, b.row))
    print("S19A", row-1, "rows", len(tags), "tags, disputed credits", len(bad), "REC repair", dict(fixed))
    return tags, bad


def pressure(root, tag):
    year = 14 if tag in DEV[:3] else 16 if tag in ("133a", "134a") else 15
    suffix = 13 if tag == "134a" else 10
    file = checked(root, f"S06/sw{year}_{tag}prh{suffix}.mat")
    data = loadmat(file, variable_names=["p", "fs"], squeeze_me=True)
    rate2 = round(2*data["fs"])
    if rate2 != (25 if suffix == 13 else 20):
        raise ValueError(tag)
    return data["p"], rate2


def check(c, calls, bad, stop):
    if not c.target:
        return "other"
    if not c.valid or c.row in bad:
        return "credit"
    if c.times[-1]+400*MS >= stop:
        return "release"
    for q in calls:
        if q is c:
            continue
        if q.start <= c.times[-1]+2*MS and q.times[-1] >= c.start-2*MS:
            if any(abs(x-y) <= 2*MS for x in c.times for y in q.times):
                return "collision"
        if 0 < c.start-q.start <= S and alike(c.gaps, q.gaps):
            return "copy"
    return None


@dataclass
class Turn:
    tag: str
    who: str
    rec: str
    row: int
    nxt: int
    lead: int
    y: int
    x: list
    votes: tuple


def forecast(c, j, calls, bad, stop, trace, rate2, who, votes):
    t = c.times[-1] + 400*MS
    prior = calls[:j]
    if any(q.times[-1] >= c.start for q in prior):
        return "ongoing"
    past = [q for q in prior if c.start-q.start <= 12*S]
    if any(not q.valid or q.row in bad for q in past) or len({q.start for q in past}) < len(past):
        return "history"
    if j+1 >= len(calls):
        return "missing"
    nxt = calls[j+1]
    if nxt.start <= t:
        return "already"
    if nxt.start-t > 6*S:
        return "late"
    if not nxt.valid or nxt.row in bad:
        return "next_credit"
    if any(abs(z-nxt.start) <= 2*MS for q in calls if q is not nxt for z in q.times):
        return "next_collision"
    left, now, end = (z*rate2//(2*S) for z in (t-2*S, t, nxt.start))
    if left < 1 or end >= len(trace) or nxt.start >= stop or not np.isfinite(trace[left:end+1]).all():
        return "coverage"
    x = []
    for role in (False, True):
        starts = [q.start for q in past if q.focal == role]
        x.extend([len(starts), (c.start-starts[-1])/S if starts else 12,
                  (starts[-1]-starts[-2])/S if len(starts) > 1 else 12,
                  int(bool(past) and past[-1].focal == role)])
    x.extend(g/S for g in c.gaps)
    x.extend([trace[now], trace[now]-trace[left]])
    return Turn(c.tag, who, c.rec, c.row, nxt.row, nxt.start-t, int(nxt.focal), x, votes)


def trials(root, library, details):
    tags, bad = read_tags(root)
    turns, balanced = [], []
    for tag in DEV+REPLAY:
        stream = tags[tag]
        who, = {c.who for c in stream if c.focal}
        if details:
            for pair, session in library.items():
                if who in pair:
                    other, = (w for w in pair if w != who)
                    print("reference", tag, session.day, session.keys[who], session.keys[other])
        trace, rate2 = pressure(root, tag)
        stop = ((RELEASE[tag]-30)*S if RELEASE.get(tag) else len(trace)*2*S//rate2)
        sections = grouped(stream, lambda c: c.rec)
        flow, passed = Counter(), Counter()
        single = []
        for calls in sections.values():
            calls.sort(key=lambda c: (c.start, c.row))
            for j, c in enumerate(calls):
                reason = check(c, calls, bad, stop)
                if reason:
                    flow[reason] += 1
                    continue
                v = vote(c.gaps, who, library)
                if v is not None:
                    single.append((c.focal, *v))
                    if details:
                        print("single", tag, c.row, int(c.focal), *v)
                if c.focal:
                    flow["wearer"] += 1
                    continue
                outcome = forecast(c, j, calls, bad, stop, trace, rate2, who, v)
                if isinstance(outcome, str):
                    flow[outcome] += 1
                else:
                    turns.append(outcome)
                    flow["used"] += 1
                    passed[c.rec] += 1
        print(tag, "rows, available marks, REC, turn REC", len(stream), sum(len(c.times) for c in stream),
              len(sections), len(passed), dict(flow))
        if single:
            # Correct positive and negative decisions, half credit for a tie.
            counts, hits = [], []
            for b in (True, False):
                sample = [r for r in single if r[0] == b]
                counts.append(len(sample))
                hits.append([sum((1+sign(r[m])*(1 if b else -1))/2 for r in sample) for m in (1, 2)])
            print("single", tag, "wearer / other", counts, "shape, duration hits", hits,
                  "ties", [sum(sign(r[m]) == 0 for r in single) for m in (1, 2)])
            if min(counts):
                ba = np.mean(np.array(hits)/np.array(counts)[:, None], axis=0)
                balanced.append(ba)
                print("BA", tag, ba)
    print("single date mean", np.mean(balanced, axis=0), "omit each",
          [np.mean(balanced[:i]+balanced[i+1:], axis=0) for i in range(len(balanced))])
    return turns


def fit(train, test):
    x = np.array([r.x for r in train+test])
    y = np.array([r.y for r in train])
    n = len(train)
    sd = x[:n].std(axis=0)
    z = (x-x[:n].mean(axis=0))/np.where(sd > 1e-12, sd, 1)
    z = np.column_stack((np.ones(len(z)), z))

    def objective(beta):
        logits = z[:n] @ beta
        cost = np.logaddexp(0, logits).sum() - logits @ y + 5*(beta[1:] @ beta[1:])
        grad = z[:n].T @ (expit(logits)-y) + 10*np.r_[0, beta[1:]]
        return cost, grad

    result = minimize(objective, np.zeros(z.shape[1]), jac=True, method="BFGS")
    if np.max(np.abs(result.jac)) > 2e-5:
        raise ValueError(result.message)
    return z[n:] @ result.x


def score_turns(turns, details):
    # trials() emitted each REC in onset order. Keep that order for rotations.
    test = [r for r in turns if r.votes is not None]
    days = grouped(range(len(test)), lambda i: test[i].tag)
    odds = np.empty(len(test))
    for tag, ids in days.items():
        train = [r for r in turns if r.tag in DEV and r.tag != tag and r.who != test[ids[0]].who]
        odds[ids] = fit(train, [test[i] for i in ids])
        print("fit", tag, len(train), "training dates", sorted({r.tag for r in train}))
    y = np.array([r.y for r in test])
    v, d = np.array([r.votes for r in test]).T * log(1.5)
    probabilities = expit(odds[:, None] + np.column_stack((0*v, v, d, -v)))
    losses = (probabilities-y[:, None])**2
    weights = np.array([1/len(days)/len(days[r.tag]) for r in test])
    gains = losses[:, 0]-losses[:, 1]
    if details:
        for r, p in zip(test, probabilities):
            print("turn", r.tag, r.row, r.nxt, r.lead/S, r.y, *r.votes, *p)
    for tag, ids in days.items():
        print("B next, n, Brier (base shape duration reverse)", tag, y[ids].sum(), len(ids),
              losses[ids].mean(axis=0), "helped", np.sum(gains[ids] > 0))
    print("pooled Brier", losses.mean(axis=0))
    for name, subset in (("development", DEV), ("replay", REPLAY), ("all", DEV+REPLAY)):
        for guard in (0, 600*MS):
            keep = [[i for i in ids if test[i].lead > guard] for tag, ids in days.items() if tag in subset]
            means = [losses[k].mean(axis=0) for k in keep if k]
            if means:
                avg = np.mean(means, axis=0)
                print(name, "guard ms", 400+guard//MS, sum(map(len, keep)), "dates", len(means),
                      avg, "saving", avg[0]-avg[1])
    print("omit target", {tag: float(np.mean([gains[k].mean() for t, k in days.items() if t != tag]))
                          for tag in days})
    print("score flips", np.sum((odds >= 0) != (odds+v >= 0)), "changed",
          np.count_nonzero(v), "correct at .5", ((probabilities >= .5) == y[:, None]).sum(axis=0))
    blocks = grouped(range(len(test)), lambda i: (test[i].tag, test[i].rec))
    rng = Random(914)
    null = np.zeros(DRAWS)
    for ids in blocks.values():
        values = [weights[ids] @ (losses[ids, 0]-(expit(odds[ids]+np.roll(v[ids], k))-y[ids])**2)
                  for k in range(len(ids))]
        null += np.array([rng.choice(values) for _ in range(DRAWS)])
    ge = (null >= weights @ gains - 1e-12).sum()
    print("rotations", len(blocks), "varying", sum(len(set(v[k])) > 1 for k in blocks.values()),
          "mean", null.mean(), ">= observed", ge, DRAWS, "tail", (1+ge)/(1+DRAWS))

    def loss(scale):
        return weights @ (expit(odds+scale*v)-y)**2
    # Search to saturation. All nonzero logit shifts exceed |offset|+40 there.
    if np.any(v):
        cap = (40+max(abs(odds)))/min(abs(v[v != 0]))
        grid = np.linspace(0, cap, 2001)
        candidates = [(loss(x), x) for x in grid]
        for i in range(1, len(grid)-1):
            if candidates[i-1][0] > candidates[i][0] <= candidates[i+1][0]:
                best = minimize_scalar(loss, bounds=(grid[i-1], grid[i+1]), method="bounded")
                candidates.append((best.fun, best.x))
        value, scale = min(candidates)
        print("exploratory best scale, saving", scale, loss(0)-value)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    marks = historical(args.root)
    for tolerance in (2*MS, 0):
        for kind in (MAIN, "5R1"):
            refs, tests = sessions(marks, kind, tolerance)
            assignment(tests, args.details)
            if tolerance and kind == MAIN:
                library = refs
    score_turns(trials(args.root, library, args.details), args.details)


if __name__ == "__main__":
    main()
