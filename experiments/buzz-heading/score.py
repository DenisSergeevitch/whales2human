"""Replay T-3943 on two verified local inputs. See plan.md and plot.md."""

import argparse
import csv
from dataclasses import replace
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from forecast import DEG, MODELS, collect, forecast
from read_tags import MAIN, CLOSE, MIN, archive, close_pair, wrap


def take(f, mask):
    return {k: v[mask] for k, v in f.items()}


def graded(rows):
    f = forecast(rows)
    return take(f, np.isfinite(f["y"]))


def weights(g):
    _, index, n = np.unique(g, return_inverse=True, return_counts=True)
    return 1 / (len(n) * n[index])


def losses(f):
    return 1 - np.cos(f["y"][:, None] - f["pred"])


def show(label, f, absolute=False):
    """Report equally weighted groups even for post-issue diagnostics."""
    if not len(f["g"]):
        print(label, "no cases")
        return
    w = weights(f["g"])
    scores = w @ losses(f)
    print(label, len(w), f["r"].sum(), *np.round(scores, 8),
          "gain_pct", round(float(100 * (scores[2] - scores[3]) / scores[2]), 6))
    if absolute:
        error = abs(wrap(f["y"][:, None] - f["pred"])) / DEG
        print(label, "degrees", *np.round(w @ error, 6))


def gain(f):
    l = losses(f)
    return weights(f["g"]) @ (l[:, 2] - l[:, 3])


def ceiling(f):
    """Maximise the fixed-step gain on these forecasts, using all the answers."""
    e = f["y"] - f["pred"][:, 2]
    w = weights(f["g"]) * f["r"] * f["gate"]
    c = w @ np.cos(e)
    s = w @ (np.sin(e) * np.sign(f["arc"]))
    d = np.array([0, 20 * DEG, np.clip(np.arctan2(s, c), 0, 20 * DEG)])
    gains = c * (np.cos(d) - 1) + s * np.sin(d)
    k = gains.argmax()
    print("ceiling C S step_deg gain", *np.round([c, s, d[k] / DEG, gains[k]], 10))
    return c, s, gains[k]


def rotations(f):
    """Rotate the label in local runs with identical direction and held-out fit."""
    cases = f["case"]
    keys = [(c.group, c.a, c.b, c.t) for c in cases]
    assert keys == sorted(keys)
    cuts = [i for i, (x, y) in enumerate(zip(keys, keys[1:]), 1)
            if x[:3] != y[:3] or y[3] - x[3] > 5 * MIN]
    pieces = np.split(np.arange(len(keys)), cuts)
    r = f["r"]
    mixed = [v for v in pieces if r[v].any() and not r[v].all()]
    active = [v for v in mixed if f["gate"][v].any()]
    print("runs total nontrivial mixed movable positions gated", len(pieces),
          sum(len(v) > 1 for v in pieces), len(mixed), len(active),
          sum(map(len, mixed)), sum(f["gate"][v].sum() for v in mixed),
          "gated_recent", sum((f["gate"][v] & r[v]).sum() for v in mixed))
    l = losses(f)
    value = weights(f["g"]) * (l[:, 2] - l[:, 5])
    rng = np.random.default_rng(20261227)
    null = []
    moved = r.copy()
    for _ in range(999):
        for v in pieces:
            if len(v) > 1:
                moved[v] = np.roll(r[v], rng.integers(len(v)))
        null.append(value @ moved)
    count = int(np.sum(np.array(null) >= value @ r))
    print("rotations observed median ties_or_better", round(float(value @ r), 9),
          round(float(np.median(null)), 9), count, "of", len(null))
    return count


def timing(f):
    r, gate, cases = f["r"], f["gate"], f["case"]
    sign = np.sign(f["arc"])
    underway = sign * [c.last_turn for c in cases] > 0
    before = sign * np.array([c.before for c in cases], float)
    overlap = np.array([len(c.overlap) for c in cases])
    print("B overlapping ends, distinct", len({e for c in cases for e in c.overlap}))
    show("target_pitch", take(f, abs(f["pitch"]) <= 60 * DEG))
    show("no_prior_turn", take(f, ~underway))
    show("single_in_5", take(f, [c.total == 1 for c in cases]))
    show("no_overlap", take(f, overlap == 0))
    delta = losses(f)[:, 2] - losses(f)[:, 5]
    for name, flag in (("recent", r), ("older", ~r)):
        v = flag & gate
        w = weights(f["g"])[v]
        print(name, "updated better gain_per_update weighted", v.sum(),
              (delta[v] > 0).sum(), round(float(delta[v].mean()), 8),
              round(float(np.average(delta[v], weights=w)), 8))
        print(name, "overlap_rows marks", (overlap[flag] > 0).sum(), overlap[flag].sum(),
              "underway pre_start_known positive mean_deg (gated)",
              underway[v].sum(), np.isfinite(before[v]).sum(), (before[v] > 0).sum(),
              round(float(np.nanmean(before[v]) / DEG), 4))

    # The same single end, once in each positive window. Other minutes unrestricted.
    paired = []
    for direction in sorted({(c.a, c.b) for c in cases}):
        ix = [i for i, c in enumerate(cases) if (c.a, c.b) == direction]
        ids = [{e for i in ix if r[i] == flag for e in cases[i].events}
               for flag in (True, False)]
        singles = {(cases[i].t, cases[i].events): i for i in ix if len(cases[i].events) == 1}
        pairs = [(i, singles[t + 3 * MIN, e]) for (t, e), i in singles.items()
                 if r[i] and (t + 3 * MIN, e) in singles and not r[singles[t + 3 * MIN, e]]]
        paired.extend(pairs)
        print("marks", *direction, "unique reused paired", len(set.union(*ids)),
              len(set.intersection(*ids)), len(pairs))
        show(" ".join(direction), take(f, ix))
    if paired:
        early, late = np.array(paired).T
        w = weights(f["g"][early])
        print("paired", len(paired), "groups", len(set(f["g"][early])),
              "recent older gains", *np.round([w @ delta[early], w @ delta[late]], 8),
              "recent_better ties", (delta[early] > delta[late]).sum(),
              (delta[early] == delta[late]).sum())


def save(path, f):
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["a", "b", "t", "recent", "y", *MODELS, "status", "gated",
                         "events", "last_end_age_ms", "a_heading", "turn", "pre_turn",
                         "overlap", "n5", "target_pitch", "gain"])
        improvement = losses(f)[:, 2] - losses(f)[:, 3]
        for i, c in enumerate(f["case"]):
            writer.writerow([c.a, c.b, c.t, int(c.recent), f["y"][i] / DEG,
                             *list(f["pred"][i] / DEG), f["status"][i], int(f["gate"][i]),
                             " ".join(map(str, c.events)), c.age, c.h_a / DEG, c.last_turn / DEG,
                             None if c.before is None else c.before / DEG, len(c.overlap), c.total,
                             f["pitch"][i] / DEG, improvement[i]])


def variants(tracks, elapsed):
    """Replace one clock or compass assumption at a time, then rebuild and refit."""
    for ms in (-15000, 15000):
        yield f"A{ms // 1000:+d}", collect(tracks, shift=ms)
    yield "no199", collect(tracks, [g for g in MAIN if not g.startswith("199")])
    corrected = tracks.copy()
    for k, angle in (("182a", 5.4), ("182b", 5.7)):
        corrected[k] = replace(tracks[k], h=wrap(tracks[k].h - angle * DEG))
    yield "north182", collect(corrected)
    for ms in (-150000, 150000):
        moved = tracks.copy()
        moved["259a"] = moved["259a"].shifted(ms)
        yield f"259a{ms // 1000:+d}", collect(moved)
    yield "elapsed", collect(elapsed)


def changed(f, other):
    def lookup(data):
        return {(c.a, c.b, c.t): c for c in data["case"]}
    x, y = lookup(f), lookup(other)
    common = x.keys() & y.keys()
    print("lost new changed_class changed_marks", len(x) - len(common), len(y) - len(common),
          sum(x[k].recent != y[k].recent for k in common),
          sum(x[k].events != y[k].events for k in common))


def audit(f, close):
    """Sensitivity checks on existing forecasts. See audit.md."""
    print("after scoring")
    bounds = [ceiling(take(f, f["g"] == g))[2] for g in np.unique(f["g"])]
    base = weights(f["g"]) @ losses(f)[:, 2]
    print("group ceiling gain and percent", *np.round([np.mean(bounds),
                                                        100 * np.mean(bounds) / base], 8))
    t = np.array([c.t for c in close["case"]])
    left = [gain(take(close, t != u)) for u in np.unique(t)]
    print("241 times first last omit_min omit_max", len(set(t)), t.min(), t.max(),
          *np.round([min(left), max(left)], 8))
    sign = np.sign(f["arc"])
    still = sign * [c.last_turn for c in f["case"]] <= 0
    prior = sign * np.array([c.before for c in f["case"]], float)
    for name, mask in (("no_turn", still), ("include_ungated", still | ~f["gate"]),
                       ("before_start", prior <= 0)):
        sub = take(f, mask)
        show(name, sub)
        g = sub["g"]
        wins = sum(gain(take(sub, g == x)) > 0 for x in np.unique(g))
        left = [gain(take(sub, g != x)) for x in np.unique(g)]
        print("wins omit_min omit_max", wins, *np.round([min(left), max(left)], 8))


def main(data, path):
    tracks, elapsed, marks = archive(data / "experiment_clean.RData")
    plots, passed = close_pair(data / "appendix-b.pdf", tracks, marks)
    rows = collect(tracks, report=True)
    full = forecast(rows + collect(plots[0], CLOSE, report=True))
    if path:
        save(path, full)
    f = take(full, np.isfinite(full["y"]) & (full["g"] != "241"))
    close = take(full, np.isfinite(full["y"]) & (full["g"] == "241"))
    print("scores n recent", *MODELS)
    show("primary", f, True)
    groups = [s[:3] for s in MAIN]
    counts, wins, omissions = [], [], []
    for group in groups:
        held = take(f, f["g"] == group)
        show(group, held, True)
        counts.append([held["r"].sum(), (~held["r"]).sum()])
        wins.append(gain(held) > 0)
        omitted = take(f, f["g"] != group)
        show("omit_" + group, omitted)
        omissions.append(gain(omitted) > 0)
    ceiling(f)
    ties = rotations(f)
    timing(f)
    shifts = []
    for name, version in variants(tracks, elapsed):
        new = graded(version)
        show(name, new)
        if name.startswith("A"):
            shifts.append(gain(new) > 0)
        if name.startswith("A") or name == "elapsed":
            changed(f, new)

    show("241", close, True)
    ceiling(close)
    timing(close)
    for key in (-3, 3, "both"):
        new = graded(rows + collect(plots[key], CLOSE))
        show(f"plot_{key}", take(new, new["g"] == "241"))

    l = weights(f["g"]) @ losses(f)
    enough = np.min(counts) > 0 and sum(min(n) >= 10 for n in counts) >= 4
    useful = (l[3] <= .99 * l[2] and all(l[3] < l[k] for k in (0, 1, 4, 5))
              and sum(wins) >= 4 and all(omissions))
    checks = (ties <= 49 and all(shifts) and passed and gain(close) > 0 and
              min(close["r"].sum(), (~close["r"]).sum()) >= 10)
    if enough and not useful:
        print("retire the fixed forecast")
    elif enough and useful and checks:
        print("exploratory lead")
    else:
        print("inconclusive")
    audit(f, close)
    # Field notes in audit.md. Repeat with new fits, distinct from fixed omissions.
    for group in groups:
        if group != "199":  # no199 was a planned sensitivity above
            show("no" + group, graded([row for row in rows if row[0].group != group]))
    trimmed = [row for row in rows if 3301 not in row[0].events]
    assert len(trimmed) == len(rows) - 1
    show("nominal_199c", graded(trimmed))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--rows", type=Path, help="new local CSV, keep outside the repository")
    args = parser.parse_args()
    main(args.data, args.rows)
