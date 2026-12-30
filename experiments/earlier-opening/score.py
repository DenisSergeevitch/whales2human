"""T02. Audit the preceding-repeat control in #1498 on its own dated folds."""
import argparse
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from math import log1p
from pathlib import Path
import sys

import numpy as np

# Keep the original extraction, cutoff assertions and estimator fixed.
parent = Path(__file__).resolve().parents[1]
digest = "609ed93ef87585e2f5b5b3731d66195aeda0ca96d050c4bd63f1131054d993c7"
if sha256((parent / "bout_opening_repeat.py").read_bytes()).hexdigest() != digest:
    raise ValueError("Expected the #1498 extractor and model specified in plan.md")
sys.path.insert(0, str(parent))
import bout_opening_repeat as original


def link(issued):
    """Previous means previous issue, whether its own outcome was known or not."""
    groups = defaultdict(list)
    for r in issued:
        group = groups[r["key"]]
        if group and group[-1]["at"] >= r["at"]:
            raise ValueError("Ambiguous order")
        r["prev"] = group[-1] if group else None
        group.append(r)

    # Only the replay and offline diagnostics consult group endings.
    for group in groups.values():
        varies = len({r["repeat"] for r in group}) > 1
        for i, r in enumerate(group):
            prefix = [q for q in group if q["at"] < r["at"]]
            assert r["prev"] is (prefix[-1] if prefix else None)
            r["varies"] = varies
            r["wrapped"] = group[i - 1]["repeat"]
            r["following"] = group[(i + 1) % len(group)]["repeat"]
            r["interior"] = 0 < i < len(group) - 1


def features(r, balanced):
    if not balanced:
        return r["x"]
    earlier = r["prev"]
    return r["x"] + earlier["x"][:4] + [log1p(r["at"] - earlier["at"])]


def compare(rows, *, balanced=False, wrap=False, following=False, replay=False):
    """Hold out entire dates. Each training date weighs one."""
    dates = np.array([r["day"] for r in rows])
    y = np.array([r["target"] for r in rows])
    history = np.array([features(r, balanced) for r in rows])
    current = [r["repeat"] for r in rows]
    models = dict(history=history, current=np.column_stack((history, current)))
    if not replay:
        prior = [r["wrapped"] if wrap else r["prev"]["repeat"] for r in rows]
        models["earlier"] = np.column_stack((history, prior))
        if balanced:
            models["both"] = np.column_stack((history, current, prior))
    if following:
        models["following"] = np.column_stack((history, [r["following"] for r in rows]))
    if len(set(dates)) < 2:
        raise ValueError("Unsupported comparison")
    pred = {k: np.empty(len(rows)) for k in models}
    losses = {}
    for day in sorted(set(dates)):
        test = dates == day
        if len(set(y[~test])) != 2:
            raise ValueError(f"Unsupported training split for {day}")
        losses[day] = {}
        for name, x in models.items():
            p, _ = original.predict(x[~test], y[~test], dates[~test], x[test])
            pred[name][test] = p
            losses[day][name] = np.mean((p - y[test]) ** 2)
    mean = {k: np.mean([v[k] for v in losses.values()]) for k in models}
    return mean, losses, pred


def support(rows):
    by_day = defaultdict(list)
    for r in rows:
        by_day[r["day"]].append(r)
    return sum(len({r["prev"]["repeat"] for r in group}) == 2
               and len({r["target"] for r in group}) == 2 for group in by_day.values())


def report(title, rows, **kwargs):
    mean, losses, pred = compare(rows, **kwargs)
    print(title, "n", len(rows), "dates", len(losses),
          "groups", len({r["key"] for r in rows}))
    print("  Brier", " ".join(f"{k}={v:.8f}" for k, v in mean.items()))
    print("  gains", " ".join(f"{k}={mean['history'] - v:+.8f}"
                              for k, v in mean.items() if k != "history"))
    if kwargs.get("balanced"):
        y = [r["target"] for r in rows]
        print("  mixed dates", support(rows), "misses",
              {k: int(sum((p >= .5) != y)) for k, p in pred.items()})
    return mean, losses, pred


def decompose(rows, pred):
    """Sum contributions to the same contrast, no reweighting or refitting."""
    counts = Counter(r["day"] for r in rows)
    pieces = defaultdict(list)
    for i, r in enumerate(rows):
        y = r["target"]
        delta = (pred["current"][i] - y)**2 - (pred["earlier"][i] - y)**2
        key = ("first" if r["prev"] is None else "later",
               "same" if r["repeat"] == r["wrapped"] else "changed")
        pieces[key].append(delta / counts[r["day"]] / len(counts))
    for k, values in sorted(pieces.items()):
        print(" ", *k, len(values), f"{sum(values):+.8f}")


def influence(rows, losses):
    print("date n Brier(history current earlier both) | gains after deleting date"
          " (earlier vs history, earlier vs current)")
    for day, values in losses.items():
        rest = [r for r in rows if r["day"] != day]
        m, _, _ = compare(rest, balanced=True)
        print(day, len(rows) - len(rest), *(f"{v:.7f}" for v in values.values()),
              "|", *(f"{m[k] - m['earlier']:+.7f}" for k in ("history", "current")))
    for other in ("history", "current"):
        delta = [v[other] - v["earlier"] for v in losses.values()]
        draws = np.random.default_rng(1498).choice(delta, (10000, len(delta))).mean(axis=1)
        print("earlier vs", other, "mean, positive dates, fixed-fold 95% interval",
              f"{np.mean(delta):+.8f}", sum(d > 0 for d in delta),
              *(f"{v:+.8f}" for v in np.quantile(draws, [.025, .975])))


def catalogue_checks(rows):
    attached = [r for r in rows if r["key"][0] != "sw106a" or r["at"] + 4 < 30625]
    report("release screen", attached, balanced=True)
    path = parent.parent / "tools" / "coda-pairs.csv"
    digest = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Unexpected #3074 links")
    with path.open(encoding="utf8", newline="") as f:
        linked = {int(r[k]) for r in csv.DictReader(f) if r["table"] == "S19A"
                  for k in ("line", "other_line")}

    def clean(r):
        prior = r["prev"]
        lines = {r["cue"], r["next"], *r["history"], prior["cue"], *prior["history"]}
        return linked.isdisjoint(lines)

    report("release and duplicate screens", [r for r in attached if clean(r)], balanced=True)


def detail(issued, rows, pred):
    print("cue next prior repeat prior_repeat B | probabilities and squared errors",
          "(history current earlier both) or exclusions")
    positions = {r["cue"]: i for i, r in enumerate(rows)}
    for r in issued:
        prev, y = r["prev"], r["target"]
        fields = [r["cue"], r["next"], prev and prev["cue"], r["repeat"],
                  prev and prev["repeat"], y]
        if r["cue"] in positions:
            ps = [v[positions[r["cue"]]] for v in pred.values()]
            print(*fields, "|", *(f"{p:.6f}" for p in ps),
                  *(f"{(p - y)**2:.6f}" for p in ps))
        else:
            print(*fields, "|", r["unknown"], "" if prev else "first issue")


def accounting(rows, selected, expanded, primary):
    """Post hoc: hold step 3 fits fixed as the evaluation mix changes."""
    print("After scoring: earlier advantage with step 3 fits")
    errors = defaultdict(list)
    for i, r in enumerate(rows):
        y = r["target"]
        gap = (expanded["current"][i] - y)**2 - (expanded["earlier"][i] - y)**2
        errors[r["day"]].append((r["varies"], gap))
    print("  shared date, varying n, all n, change from refitting / shared dates")
    for day, v in selected.items():
        old_rows = [g for varies, g in errors[day] if varies]
        change = np.mean(old_rows) - (v["current"] - v["earlier"])
        print(" ", day, len(old_rows), len(errors[day]), f"{change / len(selected):+.8f}")
    for days, restricted in ((selected, True), (selected, False), (errors, False)):
        by_day = [[g for varies, g in errors[d] if varies or not restricted] for d in days]
        print("  dates", len(days), "n", sum(map(len, by_day)),
              f"{np.mean([np.mean(v) for v in by_day]):+.8f}")
    print("primary row-weighted Brier", end="")
    for k, p in primary.items():
        loss = np.mean((p - [r["target"] for r in rows])**2)
        print(f" {k}={loss:.8f}", end="")
    print()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--rows", action="store_true")
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    names = ("retag.csv", "DominicaCodas.csv", "sperm-whale-dialogues.csv")
    issued, tally, views, total, disputed = original.extract([args.data / n for n in names])
    print("source rows, disputed, tag/REC views", total, disputed, len(views))
    print("issue decisions", dict(sorted(tally.items())))
    print("unknown", dict(sorted(Counter(r["unknown"] for r in issued if r["unknown"]).items())))
    assert len(issued) == 486
    link(issued)
    scored = [r for r in issued if r["target"] is not None]
    movable = [r for r in scored if r["varies"]]
    assert len(scored) == 349 and len(movable) == 188
    full, _, _ = report("replay", scored, replay=True)
    assert abs(full["history"] - full["current"] - .000417) < .000001
    m, _, p = report("circular comparison", movable, wrap=True, following=True)
    for k, gain in dict(current=.007332, earlier=.011735, following=.000634).items():
        assert abs(m["history"] - m[k] - gain) < .000001
    decompose(movable, p)

    paired = [r for r in issued if r["prev"] is not None]
    rows = [r for r in paired if r["target"] is not None]
    print("issues with prior", len(paired), "scored after unknown",
          sum(r["prev"]["target"] is None for r in rows))
    print("prior repeat x B next (None = unknown)",
          dict(Counter((r["prev"]["repeat"], r["target"]) for r in paired)))
    print("primary tags, episode views", len({r["key"][0] for r in rows}),
          len({r["key"][:3] for r in rows}))
    print("current repeat x B among scored pairs",
          dict(Counter((r["repeat"], r["target"]) for r in rows)))
    _, selected, _ = report("no wrap, varying groups", [r for r in rows if r["varies"]])
    _, _, expanded = report("no wrap, all groups", rows)
    mean, losses, pred = report("primary, both histories", rows, balanced=True)
    if support(rows) < 3:
        verdict = "inconclusive"
    elif mean["earlier"] < min(mean["history"], mean["current"]):
        verdict = "earlier ranks first among the three"
    else:
        verdict = "earlier ranking fails"
    print("primary:", verdict)
    influence(rows, losses)
    report("pulse screen", [r for r in rows if r["far"] and r["prev"]["far"]], balanced=True)
    report("interior issues", [r for r in rows if r["interior"]], following=True)
    catalogue_checks(rows)
    accounting(rows, selected, expanded, pred)
    if args.rows:
        detail(issued, rows, pred)


if __name__ == "__main__":
    main()
