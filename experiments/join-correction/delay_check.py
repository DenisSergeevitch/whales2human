"""Independent all-click and one-second-delayed replay from S19A and S01."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal
from hashlib import file_digest
from math import log1p
from pathlib import Path
import sys

import numpy as np
from scipy.sparse import csr_matrix

S = 10**22
EXPECTED = {
    "2014-04-16":"106ab", "2014-04-24":"114ab", "2014-04-29":"119ab",
    "2015-03-02":"061b", "2015-03-19":"078abc", "2015-03-26":"085a",
    "2015-03-31":"090ab", "2015-04-01":"091ab", "2015-04-07":"097a",
    "2015-04-10":"100ab", "2016-04-12":"103a", "2016-04-24":"115b",
    "2016-05-12":"133ab", "2016-05-13":"134a",
}
JOINT = {"2015-04-01": "2015-03-31", "2016-05-13": "2016-05-12"}


def tick(s):
    n, d = Decimal(s).as_integer_ratio()
    v, rem = divmod(n*S, d)
    assert rem == 0
    return v


def load(root):
    paths = {}
    manifest = Path(__file__).resolve().parents[1] / "wearer-join.sha256"
    for line in manifest.read_text().splitlines():
        sha, name = line.split()
        with (root/name).open("rb") as f:
            assert file_digest(f, "sha256").hexdigest() == sha
        paths[name.split("/")[0]] = root/name
    with paths["S01"].open(encoding="utf-8-sig") as f:
        dates = {r["codaNUM2018"]: datetime.strptime(r["Date"].replace("/", "-"),
                 "%d-%m-%Y").date().isoformat() for r in csv.DictReader(f)}
    votes, calls = defaultdict(Counter), defaultdict(list)
    with paths["S19A"].open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            tag = r["Tag"]
            if r["codaNUM2018"] in dates:
                votes[tag][dates[r["codaNUM2018"]]] += 1
            if not r["Focal"]:
                assert tag == "sw133b"
                continue
            assert r["Focal"] in ("0.0", "1.0")
            clicks = [tick(r["TsTo"])]
            for k in range(1, min(41, int(r["nClicks"]))):
                dt = tick(r[f"ICI{k}"])
                if dt <= 0:
                    break
                clicks.append(clicks[-1]+dt)
            calls[tag].append((r["Focal"] == "1.0", clicks))
    days = {tag: counts.most_common(1)[0][0] for tag, counts in votes.items()}
    assert days == {"sw"+spec[:3]+letter: date for date, spec in EXPECTED.items()
                    for letter in spec[3:]}
    return calls, days


def interval(times, left, right):
    return bisect_left(times, right) - bisect_left(times, left)


def restarts(clicks):
    return [v for i, v in enumerate(clicks) if not i or v-clicks[i-1] > S]


class Stream:
    def __init__(self, calls, drop):
        self.b = sorted({x for role, row in calls if role for x in row})
        self.starts = sorted({row[0] for role, row in calls if role})
        a, self.removed = set(), 0
        for role, row in calls:
            if role:
                continue
            if drop and any(bisect_right(self.b, x+S//1000) > bisect_left(self.b, x-S//1000)
                            for x in row):
                self.removed += 1
            else:
                a.update(row)
        self.a, self.u = sorted(a), sorted(a.union(self.b))
        self.ra, self.rb, self.ru = map(restarts, (self.a, self.b, self.u))
        # Completed runs before the current one, indexed by the next restart.
        self.end = [v for v, w in zip(self.a, self.a[1:]) if w-v > S]

    def row(self, v, t, delay):
        c, left = t-S, t-60*S
        deadline = t-delay
        nb = interval(self.rb, left, deadline)
        na = interval(self.ra, left, c)
        # Use complete ends only up to the last visible restart. Test the
        # current run's last known click separately, without a future label.
        seen = bisect_left(self.ra, deadline)
        older = recent = 0
        if seen:
            prev = seen-1
            k = bisect_left(self.end, t-2*S, 0, prev)
            older = k-bisect_left(self.end, left, 0, prev)
            recent = int(k < prev)
            last = self.a[bisect_left(self.a, deadline)-1]
            if deadline-last > S//4:
                older += int(left <= last < t-2*S)
                recent |= int(last >= t-2*S)
        h = (log1p(nb), log1p(na), log1p(older), recent)
        p = int(interval(self.ru, c, t) > 0)
        if not delay:
            r = int(interval(self.ra, c, t) > 0)
            assert t-v <= 2*S or p == r
            shift = int(interval(self.ra, c-10*S, t-10*S) > 0)
            return (*h, r, shift, int(interval(self.a, c, t) > 0), p), 0
        u = self.u[bisect_left(self.u, c):bisect_left(self.u, t)]
        counts = [0]*5
        for mark in u:
            counts[(mark-c)*5//S] += 1
        first, last = ((t-u[0])/S, (t-u[-1])/S) if u else (0, 0)
        prior = bisect_left(self.a, c)
        q = bool(u) and (not prior or u[0]-self.a[prior-1] > S)
        assert p == int(q and u[0]-v > S)
        d = int(interval(self.ru, c-10*S, t-10*S) > 0)
        kind = 0
        if interval(self.b, c, t):
            kind = 1 if interval(self.starts, c, t) else 2
        return (*h, *map(log1p, counts), int(bool(u)), first, last, p, d), kind


def panel(calls, days, delay=0, drop=False):
    rows, kind, starts, labels, removed, keys = [], [], [], [], 0, {}
    for tag, all_calls in sorted(calls.items()):
        s = Stream(all_calls, drop)
        removed += s.removed
        for event in s.starts:
            i = bisect_left(s.b, event-delay)-1
            if i < 0 or event-s.b[i] > 60*S:
                continue
            age = event-s.b[i]
            starts.append(len(rows))
            day = days[tag]
            labels.append(JOINT.get(day, day) if delay else day)
            # Put the observed anchor first, then every other risk-set member.
            eligible = [s.b[i]] + [v for j, v in enumerate(s.b)
                        if j != i and (j+1 == len(s.b) or s.b[j+1]-v >= age-delay)]
            survivors = []
            for v in eligible:
                x, status = s.row(v, v+age, delay)
                rows.append(x)
                kind.append(status)
                if not status:
                    survivors.append(v)
            if age > S and not kind[starts[-1]]:
                keys[tag, event] = (age, survivors)
    starts, kind = np.array(starts), np.array(kind)
    print("delay", delay//S, "removed A rows", removed, "events", len(labels),
          "entries", len(rows), "groups", len(set(labels)),
          "classes", np.bincount(kind), "event classes", np.bincount(kind[starts]), flush=True)
    return np.asarray(rows), starts, np.asarray(labels), kind, keys


def model(panel, columns, restore=False):
    x, observed, groups, kind, _ = panel
    # Collapse identical feature vectors. Each sparse row is one choice set.
    raw = np.ascontiguousarray(x[:, columns])
    code = raw.view(np.dtype((np.void, raw.strides[0]))).ravel()
    _, index, category = np.unique(code, return_index=True, return_inverse=True)
    a = raw[index]
    event = np.repeat(np.arange(len(observed)), np.diff(np.r_[observed, len(raw)]))
    actual = category[observed]
    keep = (kind[observed] == 0) if restore else np.ones(len(observed), bool)
    masks = (0, 1, 2, 3) if restore else (3,)
    choices = {}
    for m in masks:
        idx = keep[event] & ((kind & m) == kind)
        choices[m] = csr_matrix((np.ones(idx.sum()), (event[idx], category[idx])),
                                shape=(len(keep), len(a)))
    train = choices[masks[0]]
    coef, scores = [], np.zeros((len(keep), len(masks)))
    for group in sorted(set(groups[keep])):
        fit = keep & (groups != group)
        test = keep & (groups == group)
        b = np.zeros(a.shape[1])
        total = a[actual[fit]].sum(0)
        for _ in range(100):
            weights = np.exp(a @ b)
            prob_scale = np.divide(fit, train @ weights, out=np.zeros(len(fit)), where=fit)
            ct = weights*(train.T @ prob_scale)
            mean = (train @ (weights[:, None]*a))*prob_scale[:, None]
            score = a.T @ ct - total + b
            info = a.T @ (ct[:, None]*a) - mean.T @ mean + np.eye(len(b))
            change = np.linalg.solve(info, score)
            b -= change
            if np.max(np.abs(change)) < 1e-10:
                break
        else:
            raise RuntimeError("Newton failed")
        coef.append(b[-1])
        z = a @ b
        for k, mat in enumerate(choices.values()):
            scores[test, k] = z[actual[test]] - np.log((mat @ np.exp(z))[test])
    print("columns", columns, "coef range", min(coef), max(coef),
          "positive folds", sum(float(x) > 0 for x in coef), "of", len(coef),
          "mean log p", scores[keep].mean(0), flush=True)
    return scores[keep]


def run(root):
    np.set_printoptions(precision=10)
    calls, days = load(root)
    immediate = panel(calls, days)
    h = [0, 1, 2, 3]
    base = model(immediate, h)
    for j, name in enumerate(("R", "shift", "any", "pooled"), 4):
        print("immediate", name, (model(immediate, h+[j])-base).mean(), flush=True)
    clean = panel(calls, days, drop=True)
    assert clean[-1] == immediate[-1]
    base = model(clean, h)
    for j, name in enumerate(("R", "shift", "any"), 4):
        print("no shared", name, (model(clean, h+[j])-base).mean(), flush=True)
    delayed = panel(calls, days, S)
    assert delayed[-1] == immediate[-1]
    k = list(range(12))
    delayed_h = model(delayed, h)
    print("delayed P versus H", (model(delayed, h+[12])-delayed_h).mean())
    base = model(delayed, k)
    print("delayed K versus H", (base-delayed_h).mean())
    for j, name in ((12, "P"), (13, "D")):
        print("delayed versus K", name, (model(delayed, k+[j])-base).mean(), flush=True)
    _, obs, groups, kind, _ = delayed
    survived = kind[obs] == 0
    print("restored rivals", np.bincount(kind[np.repeat(survived,
          np.diff(np.r_[obs, len(kind)]))]), flush=True)
    gains = model(delayed, k+[12], True) - model(delayed, k, True)
    print("fixed none, starts, continuations, both", len(gains), gains.mean(0))
    print("omit March 2 scores", gains[groups[survived] != "2015-03-02"].mean(0))


if __name__ == "__main__":
    run(Path(sys.argv[1]))
