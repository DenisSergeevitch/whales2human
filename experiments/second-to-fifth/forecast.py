"""Entrant continuation forecast. All timestamps used for ordering are decimal."""
import csv
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal as D
from hashlib import sha256
from itertools import accumulate, pairwise, product
from math import isfinite, log
from pathlib import Path
import sys
from typing import NamedTuple

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
TYPES = ("1+1+3", "2+3", "5R1", "5R2")
MIN = D(".015")
PINS = {
    "sperm-whale-dialogues.csv": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "DominicaCodas.csv": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
    "deployments.csv": "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee",
    "cases.csv": "30b9a4890805f8e1a09cb9d495aae01da2180a31ddb7091a89320c5cc907eb54",
    "coda-pairs.csv": "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b",
}


def rows(path):
    data = path.read_bytes()
    if sha256(data).hexdigest() != PINS[path.name]:
        raise ValueError(f"input changed: {path.name}")
    return csv.DictReader(data.decode("utf-8-sig").splitlines())


def catalogue(folder):
    samples, dates = [], set()
    for r in rows(folder / "DominicaCodas.csv"):
        if (r["Clan"] != "EC1" or r["nClicks"] != "5" or r["CodaType"] not in TYPES
                or not 2005 <= int(r["Date"][-4:]) <= 2012):
            continue
        g = [float(r[f"ICI{k}"]) for k in range(1, 10)]
        if all(isfinite(x) and x >= .015 for x in g[:4]) and not any(x > 0 for x in g[4:]):
            samples.append((r["CodaType"], g[:4]))
            dates.add(r["Date"])
    return samples, dates


class Reader:
    def __init__(self, samples):
        labels = np.array([s[0] for s in samples])
        x = np.log([s[1] for s in samples])
        self.var = x.var(axis=0)
        self.centers = np.array([x[labels == k].mean(axis=0) for k in TYPES])

    def __call__(self, gaps):
        if not gaps or min(gaps) < MIN:
            return None
        k = len(gaps)
        delta = np.log(list(map(float, gaps))) - self.centers[:, :k]
        dist = ((delta ** 2) / self.var[:k]).sum(axis=1)
        best = np.flatnonzero(dist == dist.min())
        return TYPES[best[0]] if len(best) == 1 else None


class Call(NamedTuple):
    line: int
    day: str
    file: str
    role: int
    onset: D
    gaps: tuple
    times: tuple

    def before(self, cutoff):
        return tuple(v for v, t in zip(self.gaps[:4], self.times[1:5]) if t < cutoff)


def inputs(folder):
    dates = {}
    for r in rows(ROOT / "experiments/behaviour-labels/deployments.csv"):
        tag = r["tag"]
        dates["sw"+tag[5:9]] = str(datetime.strptime(tag[2:4]+tag[5:8], "%y%j").date())
    flags = {110, 471, 556, 1085, 1408, 1671, 1672, 1685, 2641, 2744, 3219, 3514, 52, 129}
    for r in rows(ROOT / "tools/coda-pairs.csv"):
        if r["table"] == "dialogues":
            flags.add(int(r["click_twice"] or max(int(r["line"]), int(r["other_line"]))))
    calls = {}
    for i, r in enumerate(rows(folder / "sperm-whale-dialogues.csv"), 2):
        f, t = r["REC"].split("_")[0], D(r["TsTo"])
        gaps = tuple(D(r[f"ICI{j}"]) for j in range(1, int(r["nClicks"])))
        if any(g < 0 for g in gaps):
            raise ValueError(i)
        calls[i] = Call(i, dates[f[:6]], f, int(r["Whale"]), t, gaps,
                        tuple(accumulate(gaps, initial=t)))
        if f.startswith("sw106a") and t > 30625:
            flags.add(i)
    return calls, flags


def timing(calls, read):
    pairs = [r for r in rows(ROOT / "experiments/own-last-type/cases.csv")
             if r["took_or_left"] == "took"]
    for guard in (0, 25, 100):
        scores = []
        for r in pairs:
            a, y = (calls[int(r[k])] for k in ("first", "second"))
            if not (a.file == y.file and a.day == r["date"] and a.role != y.role
                    and len(a.times) == len(y.times) == 5 and a.onset < y.onset):
                raise ValueError(a.line)
            checks = [read(a.before(t-D(guard)/1000)) == r["first_type"] for t in y.times[:3]]
            scores.append([y.onset < a.times[4], *checks, read(y.gaps[:1]) == r["second_type"]])
            if guard == 25 and scores[-1][0]:
                print("overlap Y line, A readable at Y1..3 minus 25ms, Y first gap correct",
                      y.line, *map(int, scores[-1][1:]))
        m = np.array(scores, int)
        print("guard ms", guard, "all", len(m), *m[:, 1:].sum(axis=0),
              "overlap", m[:, 0].sum(), *m[m[:, 0] == 1, 1:].sum(axis=0))


def flags4(kind):
    return [int(kind == t) for t in TYPES]


def pace(g):
    return [log(x) if x >= MIN else 0 for x in g] + [0]*(4-len(g))


class Trial(NamedTuple):
    day: str
    line: int
    a: int
    history: tuple
    wearer: bool
    clean: bool
    changed: bool
    reached: bool
    features: list
    answer: float


def trials(calls, flags, read, guard):
    segments = [[]]
    for c in sorted(calls.values(), key=lambda c: (c.file, c.onset, c.line)):
        if segments[-1]:
            prev = segments[-1][-1]
            if prev.file != c.file or c.onset-prev.onset > 20:
                segments.append([])
        segments[-1].append(c)
    out = []
    flow = Counter(starts=len(calls), first=len(segments))
    for segment in segments:
        for i, (a, y) in enumerate(pairwise(segment)):
            lag = y.onset-a.onset
            if a.role == y.role or not 0 < lag <= 5:
                flow["role_or_lag"] += 1
                continue
            if not y.gaps or y.gaps[0] < MIN:
                flow["opening"] += 1
                continue
            old = a.before(y.onset)
            new = a.before(y.times[1]-D(guard)/1000)
            if len(new) <= len(old) or min(new) < MIN:
                flow["no_usable_update"] += 1
                continue
            before = [c for c in segment[:i] if c.onset < a.onset and y.onset-c.onset <= 20]
            g = float(y.gaps[0])
            x = [g, log(g), log(g)**2] + flags4(read(y.gaps[:1]))
            x += [log(lag), int(a.role == 1), int(y.role == 1),
                  len(before), sum(c.role == y.role for c in before)]
            hist = []
            for role in (a.role, y.role):
                h = next((c for c in reversed(before) if c.role == role), None)
                hist.append(h.line if h else 0)
                prefix = h.before(y.onset) if h else ()
                x += [int(bool(h)), float(y.onset-h.onset) if h else 0, len(prefix)]
                x += pace(prefix) + flags4(read(prefix))
            x += pace(old) + flags4(read(old)) + [len(old), len(new)]
            x += flags4(read(new)) + pace(new)
            reached = len(y.times) >= 5 and y.times[4]-y.times[1] <= 1
            answer = float(y.times[4]-y.times[1]) if reached else 1.
            out.append(Trial(y.day, y.line, a.line, tuple(hist), y.role == 1,
                             flags.isdisjoint([a.line, y.line, *hist]), read(old) != read(new),
                             reached, x, answer))
    flow["issued"] = len(out)
    print("guard", guard, *flow.items())
    return out


def fit(panel):
    """Regress on all other dates. Final eight columns are the two additions."""
    x = np.asarray([r.features for r in panel])
    y = np.asarray([r.answer for r in panel])
    dates = np.array([r.day for r in panel])
    preds = np.empty((len(panel), 3))
    if len(set(dates)) < 2:
        raise ValueError("abstain, not enough dates")
    for day in sorted(set(dates)):
        train = dates != day
        mean = x[train].mean(axis=0)
        scale = x[train].std(axis=0)
        z = (x - mean) / np.where(scale < 1e-10, 1, scale)
        avg = y[train].mean()
        for col, values in enumerate((z[:, :-8], z[:, :-4], np.c_[z[:, :-8], z[:, -4:]])):
            w = values[train]
            b = np.linalg.solve(w.T @ w + 20*np.eye(w.shape[1]), w.T @ (y[train]-avg))
            preds[~train, col] = np.clip(avg + values[~train] @ b, 0, 1)
    return preds


def describe(label, panel, preds, detail=False):
    days = defaultdict(list)
    for r, (base, new, raw) in zip(panel, preds, strict=True):
        a, b, c = np.abs(np.array([base, new, raw])-r.answer)
        days[r.day].append([a, b, c, a-b, a-c, abs(new-base), max(0, a-b)])
    if not days:
        print(label, "no opportunities")
        return
    byday = np.array([np.mean(days[d], axis=0)*1000 for d in sorted(days)])
    display = lambda values: " ".join(f"{z:.5f}" for z in values)
    print(label, len(panel), len(days), sum(r.reached for r in panel), display(byday.mean(axis=0)))
    if detail:
        for d, vals in zip(sorted(days), byday):
            print(d, len(days[d]), display(vals))
        gains = byday[:, 3]
        tail = sum(abs(np.dot(gains, signs)) >= abs(gains.sum())-1e-10
                   for signs in product([-1, 1], repeat=len(gains)))
        print("positive days", sum(gains > 0), "tail", tail, "/", 2**len(gains))


def run(panel):
    print("sample decisions days by_1s | ms base class raw gain_class gain_raw ceiling oracle")
    preds = fit(panel)
    describe("primary", panel, preds, True)
    for key in ("wearer", "changed", "reached"):
        mask = [getattr(t, key) for t in panel]
        describe(key, [r for r in panel if getattr(r, key)], preds[mask])
    clean = [t for t in panel if t.clean]
    describe("unflagged_refit", clean, fit(clean))
    for day in sorted({r.day for r in panel}):
        rest = [t for t in panel if t.day != day]
        describe("drop_"+day, rest, fit(rest))


if __name__ == "__main__":
    data = Path(sys.argv[1])
    samples, days = catalogue(data)
    print("training", len(samples), len(days), sorted(Counter(s[0] for s in samples).items()))
    read = Reader(samples)
    calls, flagged = inputs(data)
    timing(calls, read)
    for guard in (25, 0, 100):
        panel = trials(calls, flagged, read, guard)
        if guard == 25:
            run(panel)
        else:
            describe("sensitivity_"+str(guard), panel, fit(panel))
