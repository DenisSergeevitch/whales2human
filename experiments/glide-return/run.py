"""Recount #76, then test for a return to repeated motion. See plan.md."""

import csv
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.signal import butter, filtfilt

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments"))
import partner_fluke as old

END = dict(
    zip(
        ("sw078a", "sw078c", "sw090a", "sw090b", "sw091a", "sw091b"),
        (35570, 36143, 36851, 32480, 31520, 29540),
        strict=True,
    )
)


def inputs(path):
    pins = {
        name: sha
        for sha, name in (
            s.split()
            for s in (ROOT / "experiments/stroke-pause.sha256").read_text().splitlines()
        )
    }
    files = {t: f"S06/sw15_{t[2:]}prh10.mat" for t in END}
    table = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
    for name in [table, *files.values()]:
        if hashlib.sha256((path / name).read_bytes()).hexdigest() != pins[name]:
            raise ValueError(name)
    rows = old.load_table(path / table)
    groups = old.collect(rows, old.PRIMARY, path / "S06")
    traces = {}
    for t, name in files.items():
        d = loadmat(path / name, variable_names=["A", "M", "fs", "p"], squeeze_me=True)
        if d["fs"] != 10:
            raise ValueError(t)
        traces[t] = np.column_stack([d["p"], d["A"], d["M"]]).astype(float)
    return rows, groups, traces


def component_map():
    adj = defaultdict(set)
    with (ROOT / "tools/coda-pairs.csv").open() as f:
        for r in csv.DictReader(f):
            if r["table"] == "S19A":
                i, j = int(r["line"]), int(r["other_line"])
                adj[i].add(j)
                adj[j].add(i)
    return adj


def clicks(r):
    return r["t"] + np.cumsum([0, *r["gaps"]])


def attribution(c, rows, adj):
    a, b = c["crow"], c["row"]
    i, j = a["line"], b["line"]
    if i not in adj[j]:
        return "unlisted"
    linked = {i, j}
    while more := set().union(*(adj[k] for k in linked)) - linked:
        linked.update(more)
    if any(r["line"] in linked - {i} and r["focal"] for r in rows):
        return "disputed"
    for r in (a, b):
        if r["n"] > 41 or min(r["gaps"]) < 0.015:
            return "gap"
        x = clicks(r)
        for q in rows:
            if q["tag"] == r["tag"] and q is not r and q["t"] <= x[-1] + 0.002:
                y = clicks(q)
                if y[-1] >= x[0] - 0.002 and np.min(abs(x[:, None] - y)) <= 0.002:
                    return "shared"
    return "ok"


def covered(t, x, left, right):
    if left <= 30 or right >= min(len(x), 10 * END[t]):
        return False
    if t == "sw078a" and left <= 40010 and right >= 39980:
        return False
    if t == "sw078c" and right >= 163460:
        return False
    if t == "sw091a" and left < 64320 <= right:
        return False
    block = x[left : right + 1]
    return (
        np.isfinite(block).all()
        and (np.linalg.norm(block[:, 1:].reshape(-1, 3), axis=1) > 0).all()
    )


def residual(x):
    y = x / np.linalg.norm(x, axis=1, keepdims=True)
    t = np.arange(len(y)) - (len(y) - 1) / 2
    return y - y.mean(0) - np.outer(t, (t @ y) / (t @ t))


def strength(y):
    return np.linalg.norm(y) / np.sqrt(len(y))


def repeats(x):
    for j in range(0, 250, 10):
        for p in range(30, 81, 10):
            if j + 2 * p > 300:
                break
            for k in (0, 3):
                a = residual(x[j : j + p, k : k + 3])
                b = residual(x[j + p : j + 2 * p, k : k + 3])
                if min(strength(a), strength(b)) < 0.02 or (
                    a * b
                ).sum() < 0.5 * np.linalg.norm(a) * np.linalg.norm(b):
                    break
            else:
                return j + 1, p
    return None


def median(x):
    y = x.copy()
    y[1:-1] = np.median([x[:-2], x[1:-1], x[2:]], axis=0)
    return y


def blocks(x, i):
    return [strength(residual(x[k - 49 : k + 1, 1:4])) for k in (i - 50, i)]


def history(x, i, starts):
    s = blocks(x, i)
    p = x[:, 0]
    v = (p[i] - p[i - 100]) / 10
    key = (p[i] >= 2, int(v > 0.3) - int(v < -0.3), max(s) >= 0.02)
    n = ((starts > (i - 300) / 10) & (starts <= (i - 50) / 10)).sum()
    return key, [
        p[i] / 20,
        v / 0.3,
        (p[i - 100] - p[i - 200]) / 3,
        s[0] / 0.02,
        s[1] / 0.02,
        n / 3,
    ]


def state(c, traces, starts, shift=0):
    a, b = c["crow"], c["row"]
    at, bt = a["tag"], b["tag"]
    u, x = traces[at], traces[bt]
    h, i = [int(10 * (r["t"] + r["dur"] + 1)) - shift for r in (a, b)]
    f = int(np.ceil(b["t"] * 10)) - 1 - shift
    if not covered(bt, x, f - 299, i + 300) or not covered(at, u, h - 300, h):
        return "coverage", None
    if shift and np.any((starts[bt] > (i - 50) / 10) & (starts[bt] <= i / 10)):
        return "listed", None
    key, values = history(x, i, starts[bt])
    if max(blocks(x, f)) >= 0.02:
        return "prior", None
    if key[-1]:
        return "moving", None
    caller, extras = history(u, h, starts[at])
    phase = (
        np.exp(-2j * np.pi * np.arange(100) / 50) @ residual(x[i - 99 : i + 1, 1:4]) / 2
    )
    vec = np.r_[values, extras, phase.real, phase.imag]
    return "ok", ((*key, caller[-1]), vec)


def match(c, traces, starts, ref):
    key, vec = ref
    options = []
    for shift in range(600, 6001, 50):
        why, item = state(c, traces, starts, shift)
        if why == "ok" and key == item[0]:
            options.append((np.sum((vec - item[1]) ** 2), shift))
    return min(options, default=None)


def challenge(threshold):
    hits = dual = 0
    b, a = butter(2, [0.1, 1.0], btype="band", fs=10)
    flat = np.zeros((300, 3))
    flat[:, 2] = 1
    for scale in (5, 10, 20, 40):
        trace = np.ones(900)
        trace[550] += scale * threshold
        z = filtfilt(b, a, trace)
        levels = np.sqrt(np.convolve(z * z, np.ones(51) / 51, "same"))
        hits += int(np.any(levels[451:751] >= threshold))
        x = flat.copy()
        x[99, 0] = scale * threshold
        dual += int(bool(repeats(np.tile(x, 2))))
    x = flat.copy()
    x[:, 0] = np.arange(300) * 0.001
    drift = int(bool(repeats(np.tile(x, 2))))
    planted = 0
    for p in (30, 50, 80):
        x = flat.copy()
        x[100 : 100 + 2 * p, 0] = 0.06 * np.sin(2 * np.pi * np.arange(2 * p) / p)
        planted += int(bool(repeats(np.tile(x, 2))))
    return np.array([hits, dual, drift, planted])


def summary(pairs):
    for name, subset in [
        ("raw", pairs),
        ("median", pairs),
        ("low-A", [p for p in pairs if not p[1]]),
    ]:
        gains = []
        for date, _, _ in old.PRIMARY:
            scored = [
                (int(bool(a)), int(bool(b)))
                for day, _, raw, med in subset
                if day == date
                for a, b in [med if name == "median" else raw]
            ]
            if scored:
                y, base = np.array(scored).T
                gain = np.mean((base - y) ** 2 - ((base + 1) / 2 - y) ** 2)
                gains.append(gain)
                print(
                    name,
                    date,
                    len(y),
                    "cue",
                    y.sum(),
                    "past",
                    base.sum(),
                    "gain",
                    round(gain, 6),
                )
            else:
                print(name, date, "no pairs")
        if gains:
            print(
                "mean",
                round(np.mean(gains), 6),
                "omit each supported day",
                [
                    round(np.mean(gains[:i] + gains[i + 1 :]), 6)
                    for i in range(len(gains))
                ]
                if len(gains) > 1
                else "none",
            )


def main(path):
    rows, groups, traces = inputs(path)
    starts = {t: np.array([r["t"] for r in rows if r["tag"] == t]) for t in END}
    adj = component_map()
    recs, abst = old.score(groups, 30)["partner"]
    replay = {r["line"]: r for r in recs}
    print(
        "#76",
        len(recs),
        sum(r["y"] for r in recs),
        round(sum(r["p"] for r in recs), 6),
        dict(abst),
    )
    total = np.zeros(4, int)
    pairs = []
    for g in groups:
        t = g["listener"]
        x = traces[t]
        cues = [c for c in g["cues"] if c["kind"] == "partner"]
        kept = old.episodes(cues)
        print(g["date"], t, "linked partner rows", len(cues), "episodes", len(kept))
        counts = Counter()
        for c in kept:
            b = c["row"]
            n = b["line"]
            i = int(10 * (b["t"] + b["dur"] + 1))
            f = int(np.ceil(b["t"] * 10)) - 1
            why, ref = state(c, traces, starts)
            label = attribution(c, rows, adj)
            print(n, c["crow"]["line"], i, label, why, end=" ")
            if why == "ok":
                print("high-A", bool(ref[0][-1]), end=" ")
            if not covered(t, x, f - 299, i + 300):
                print("B unavailable")
                counts["coverage"] += 1
                continue
            future = x[i + 1 : i + 301, 1:]
            y = repeats(future)
            m = repeats(median(future))
            prior = repeats(x[f - 299 : f + 1, 1:])
            stress = [
                repeats(x[j + 1 : j + 301, 1:])
                if covered(t, x, j + 1, j + 300)
                else "-"
                for j in (i - 5, i + 5)
            ]
            print("pre", prior, "post", y, "median", m, "stress", stress, end=" ")
            if n in replay:
                r = replay[n]
                total += challenge(g["tag"].threshold)
                on = (
                    round(10 * (b["t"] + b["dur"])) + round(10 * r["delay"]) - i
                    if r["y"]
                    else None
                )
                close = bool(on and y and abs(y[0] - on) <= y[1])
                print(
                    "old",
                    on,
                    "rate",
                    round(r["p"], 5),
                    "near",
                    close,
                    "pre/now",
                    np.round(blocks(x, f) + blocks(x, i), 4),
                    end=" ",
                )
            if label != "ok" or why != "ok":
                counts[label if label != "ok" else why] += 1
                print()
                continue
            choice = match(c, traces, starts, ref)
            if choice is None:
                counts["unmatched"] += 1
                print("no control")
                continue
            cost, shift = choice
            j = i - shift
            control = x[j + 1 : j + 301, 1:]
            v, w = repeats(control), repeats(median(control))
            high = ref[0][-1]
            pairs.append((g["date"], high, (y, v), (m, w)))
            counts["paired"] += 1
            print("past", j, v, w, "cost", round(cost, 3))
            other = state(c, traces, starts, shift)[1]
            print("scaled features cue", np.round(ref[1], 3))
            print("scaled features past", np.round(other[1], 3))
            # Check that later movements cannot change the matching features.
            shuffled = traces.copy()
            for row in (b, c["crow"]):
                tag = row["tag"]
                cutoff = int(10 * (row["t"] + row["dur"] + 1))
                shuffled[tag] = traces[tag].copy(order="K")
                shuffled[tag][cutoff + 1 :] = 1.0
            _, test = state(c, shuffled, starts)
            print("future replacement difference", max(abs(test[1] - ref[1])))
            assert test[0] == ref[0] and np.array_equal(test[1], ref[1])
            assert match(c, shuffled, starts, test) == choice

        print(dict(counts))
    print("impulse old / dual, drift, planted", total)
    summary(pairs)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
