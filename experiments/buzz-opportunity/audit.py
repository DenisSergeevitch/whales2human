"""Audit T-4291 and predict a listed B start on all eligible half minutes."""

import csv
import sys
from pathlib import Path
from statistics import mean
from typing import NamedTuple

# Reuse T-4291 verbatim for the original matches, clocks and input checks.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "buzz-wait"))
from score import GROUPS, Track, match, read, risk

WINDOW = 30_000  # ms


class Pair(NamedTuple):
    issue: int
    control: int  # both in seconds since the first B minute
    exposed: int
    earlier: int  # both waits in ms, 30000 means no marked start
    age: int
    quiet: int
    limit: int


def paired(a, b, lag=0, minimum=WINDOW):
    counts, matches = match(a, b, lag, minimum)
    pairs = []
    for t, u, x, y in matches:
        age = risk(a, b, b.first + u * 1000, lag)[2][3]
        gap = (t - u) * 1000
        quiet = min(WINDOW, gap - 10_000)
        # A start h ms into the control must end no later than t-10 s.
        # The age at t must also be >= age at u minus the matching tolerance.
        limit = max(0, min(quiet, gap - (age - 60_000)))
        if limit <= y < WINDOW:
            raise ValueError(f"Control start outside bound: {t}, {u}, {y}")
        pairs.append(Pair(t, u, x, y, age, quiet, limit))
    return counts, pairs


def excess(pairs):
    return sum((p.exposed < p.limit) - (p.earlier < p.limit) for p in pairs)


def show_pairs(label, pairs):
    n = len(pairs)
    empty = sum(p.limit == 0 for p in pairs)
    full = sum(p.limit == WINDOW for p in pairs)
    print(label, n, empty, n - full - empty, full,
          f"{sum(p.limit for p in pairs) / 1000:.3f}",
          sum(p.exposed < WINDOW for p in pairs),
          sum(p.exposed < p.quiet for p in pairs),
          sum(p.exposed < p.limit for p in pairs),
          sum(p.earlier < WINDOW for p in pairs), f"{excess(pairs):+d}")


class Issue(NamedTuple):
    t: int
    cues: tuple[bool, bool]
    phase: int
    state: tuple
    wait: int | None


def eligible(a, b):
    for t in range(b.first, b.m[-1][0] + 60_000, WINDOW):
        info = risk(a, b, t, 0)
        if info is not None:
            recent, phase, state = info
            stale = risk(a, b, t, 120_000)[0]
            wait = b.wait(t) if a.covered(t) and b.covered(t) else None
            yield Issue(t, (recent, stale), phase, state, wait)


def forecast(now, history):
    # The same past issues for all rules. Never condition inclusion on cue.
    limits = (100, 100, 30_000, 60_000)
    prior = [
        r for r in history
        if WINDOW <= now.t - r.t <= 900_000 and r.wait is not None
        and r.phase == now.phase
        and all(abs(x - y) <= d for x, y, d in zip(now.state, r.state, limits))
    ]
    n = len(prior)
    k = sum(r.wait < WINDOW for r in prior)
    pooled = (k + 2) / (n + 4)
    predictions = [pooled]
    for j, cue in enumerate(now.cues):
        n1 = sum(r.cues[j] for r in prior)
        k1 = sum(r.cues[j] and r.wait < WINDOW for r in prior)
        q1 = (k1 + 1) / (n1 + 2)
        q0 = (k - k1 + 1) / (n - n1 + 2)
        update = 0 < n1 < n and q1 > q0
        predictions.append((q1 if cue else q0) if update else pooled)
    return n, k, predictions


def forward(a, b, name_a, name_b, pairs, out):
    by_time = {p.issue: p for p in pairs}
    history = []
    for r in eligible(a, b):
        n, k, pred = forecast(r._replace(wait=None), history)
        if forecast(r._replace(wait=0), history) != (n, k, pred):
            raise ValueError("Current start leaked into the forecast")
        history.append(r)
        t = (r.t - b.first) // 1000
        p = by_time.get(t)
        fields = (p.control, p.earlier, p.age, p.limit) if p else (None,) * 4
        out.writerow([name_a, name_b, t, *map(int, r.cues), r.wait, n, k, *pred, *fields])
        yield r, pred, n


def show_forward(name, records):
    complete = [(r, ps) for r, ps, _ in records if r.wait is not None]
    if not complete:
        return
    lost = [sum(r.wait is None and r.cues[0] == c for r, _, _ in records)
            for c in (False, True)]
    errors = [mean((ps[j] - (r.wait < WINDOW)) ** 2 for r, ps in complete)
              for j in range(3)]
    counts = []
    for j in (1, 2):
        changed = [(r, ps) for r, ps in complete if ps[j] != ps[0]]
        helped = sum(abs(ps[j] - (r.wait < WINDOW)) < abs(ps[0] - (r.wait < WINDOW))
                     for r, ps in changed)
        counts.extend((len(changed), helped))
    print(name, len(complete), sum(r.wait < WINDOW for r, _ in complete),
          *lost, *counts, *(f"{v:.8f}" for v in errors))
    return errors


def cue_counts(predictions):
    print("recent scored starts no_prior changed changed_starts")
    for cue in (0, 1):
        complete = [
            (r.wait < WINDOW, n, ps[0] != ps[1])
            for rows in predictions.values() for r, ps, n in rows
            if r.wait is not None and r.cues[0] == cue
        ]
        print(cue, len(complete), sum(h for h, n, c in complete),
              sum(n == 0 for h, n, c in complete), sum(c for h, n, c in complete),
              sum(h and c for h, n, c in complete))


def clock_sweep(m, e, others):
    b = Track(m["259b"], e["259b"])
    sweep = []
    for sec in range(151):
        a = Track(m["259a"], e["259a"], sec * 1000)
        sample = paired(a, b)[1] + paired(b, a)[1]
        sweep.append((len(sample), excess(sample), excess(sample) + others))
    print("259a clock sweep: 259 pairs, 259 net, all net (min/max)")
    print(*(f"{min(col)}/{max(col)}" for col in zip(*sweep)))
    print("all net <0, =0, >0 across 151 clocks:",
          *(sum((x > 0) - (x < 0) == s for _, _, x in sweep) for s in (-1, 0, 1)))


def main(source, destination):
    m, e = read(source)
    shortest = min(v - u for events in e.values() for u, v, label in events if label == "BUZZ")
    if shortest <= 0:
        raise ValueError("Nonpositive rounded buzz duration")
    print("minimum BUZZ duration (ms)", shortest)
    modes = {"recent": (0, WINDOW), "gap60": (0, 60_000), "stale": (120_000, WINDOW)}
    results = {mode: {} for mode in modes}
    predictions = {}
    print("group grid eligible cue matched lost_exposed lost_control scored")
    with open(destination, "w", newline="", encoding="utf-8") as file:
        out = csv.writer(file, lineterminator="\n")
        out.writerow("A B issue_s recent stale wait_ms n k pooled now old "
                     "control_s control_ms age_ms limit_ms".split())
        for group in GROUPS:
            tags = group.split()
            name = tags[0][:3]
            counts = []
            predictions[name] = []
            for i, j in zip(tags, tags[1:] + tags[:1]):
                a, b = Track(m[i], e[i]), Track(m[j], e[j])
                for mode, args in modes.items():
                    c, pairs = paired(a, b, *args)
                    results[mode].setdefault(name, []).extend(pairs)
                    if mode == "recent":
                        counts.append(c)
                        predictions[name].extend(forward(a, b, i, j, pairs, out))
            print(name, *(sum(c[k] for c in counts)
                          for k in ("grid", "risk", "cue", "matched", "lost_exp", "lost_ctl")),
                  len(results["recent"][name]))

    print("mode/date pairs empty partial full seconds raw quiet retained controls net")
    for mode, groups in results.items():
        for name, pairs in groups.items():
            if pairs:
                show_pairs(mode + "/" + name, pairs)
        show_pairs(mode + "/all", [p for pairs in groups.values() for p in pairs])
    print("date scored starts lost_no_cue lost_cue recent_changed better "
          "stale_changed better Brier_pooled recent stale")
    scores = {g: show_forward(g, rows) for g, rows in predictions.items() if rows}
    cue_counts(predictions)
    groups = results["recent"]
    print("omitted recent_net Brier_pooled recent stale")
    for skip in ("none", *scores):
        net = sum(excess(rows) for g, rows in groups.items() if g != skip)
        cols = zip(*(v for g, v in scores.items() if g != skip and v))
        print(skip, f"{net:+d}", *(f"{mean(col):.8f}" for col in cols))
    clock_sweep(m, e, sum(excess(rows) for g, rows in groups.items() if g != "259"))


if __name__ == "__main__":
    main(*sys.argv[1:])
