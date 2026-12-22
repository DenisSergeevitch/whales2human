"""T-642 follow-up. Score observed coda triplets, not unmarked slots."""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import events
from inputs import BLOCK, DEV, LATER

STEP = .10


def report(*args):
    print(*args, file=sys.stderr)


@dataclass
class Row:
    tag: str
    rec: str
    role: int
    lines: tuple
    beat: bool
    screens: dict
    versions: dict


def collect(root, tags):
    data = events.read(root, tags)
    original = events.original_roles(root)
    for tag in tags:
        track = events.load_track(root, tag)
        calls = data[tag]
        flow = Counter()
        disputed, pulse, links = events.audit(tag, data)
        own = Counter(pulse.get(c.line, "unknown") for c in calls if c.role == 1)
        report(tag, "calls", len(calls), "REC", len({c.rec for c in calls}),
               "listed clicks", sum(len(c.marks) for c in calls),
               "wearer pulse", dict(own), "disputed wearer rows", len(disputed))
        used, confirmed = set(), set()
        for item in events.issue(calls, track, flow):
            u, v, w = item.triple
            t = w.time
            y = track.target(t+2)
            if y is None:
                flow["missing-on" if item.beat else "missing-off"] += 1
                continue
            flow["on" if item.beat else "off"] += 1
            lines = (u.line, v.line, w.line)
            used.update(lines)
            confirmed.update(c.line for c in item.triple if original[tag, c.time] == [c.role])
            screens = dict(disjoint=item.disjoint, clean20=not item.close,
                           clean_history=disputed.isdisjoint(item.own),
                           pulse=pulse.get(w.line, "unknown"), original=set(lines) <= confirmed,
                           link=links.get((w.line, 0), "none"),
                           minus10=links.get((w.line, -10), "none"),
                           plus10=links.get((w.line, 10), "none"),
                           all_linked=all(links.get((i, 0)) == "wearer" for i in lines))
            versions = {"main": (item.x, y)}
            for key, end, start in (("earlier", -5, -4), ("prehistory", -1, 2),
                                    ("clock-", D(".8"), D("1.8")), ("clock+", D("1.2"), D("2.2"))):
                x = track.motion(t+end)
                value = track.target(t+start)
                if x is not None and value is not None:
                    versions[key] = ((*x, *item.x[9:]), value)
            yield Row(tag, w.rec, w.role, lines, item.beat, screens, versions)
        report(tag, "flow", dict(flow), "distinct lines", len(used), "same S01 role", len(confirmed))


def weights(tags):
    counts = Counter(tags)
    return np.array([1/(len(counts)*counts[t]) for t in tags])


def ridge(x, y, tags, train, test):
    """Equal training dates. No statistics from the evaluation group."""
    a, b = x[train], y[train]
    wt = weights(tags[train])
    mean, center = wt @ b, wt @ a
    sd = np.sqrt(wt @ ((a-center)**2))
    vary = np.ptp(a, axis=0) > 0
    z = ((a-center)[:, vary] / sd[vary])
    lhs = z.T @ (wt[:, None]*z) + .05*np.eye(z.shape[1])
    coef = np.linalg.solve(lhs, z.T @ (wt*(b-mean)))
    return mean + (x[test]-center)[:, vary] @ (coef/sd[vary])


def predict(rows, later=False, key="main", plant=0):
    """Return held-out rows and columns y, persistence, motion, context, updated."""
    rows = [r for r in rows if key in r.versions]
    tags = np.array([r.tag for r in rows])
    blocks = np.array([BLOCK[t] for t in tags])
    x = np.array([r.versions[key][0] for r in rows])
    c = np.array([r.beat for r in rows])
    y = np.array([r.versions[key][1] for r in rows]) - plant*c
    dev = np.isin(tags, DEV)
    take = ~dev if later else dev
    p = np.full((len(y), 5), np.nan)
    p[:, 0], p[:, 1] = y, x[:, 4]
    for group in np.unique(blocks[take]):
        train, test = dev & (blocks != group), take & (blocks == group)
        if not train.any():
            raise ValueError(f"No training data outside {group}")
        p[test, 2] = ridge(x[:, :9], y, tags, train, test)
        p[test, 3] = ridge(x, y, tags, train, test)
    p[:, 4] = p[:, 3] - STEP*c
    return [r for r, keep in zip(rows, take) if keep], p[take]


def loss(p):
    return (p[:, 1:] - p[:, :1])**2


def gain(rows, p, name=None):
    if not rows:
        if name:
            report(name, "no cases")
        return np.nan
    mse = weights([r.tag for r in rows]) @ loss(p)
    g = mse[2]-mse[3]
    if name:
        report(name, "n", len(rows), "on", sum(r.beat for r in rows),
               "dates", len({r.tag for r in rows}), "repeat/motion/context/cue",
               *(f"{v:.9f}" for v in mse), f"G {g:+.9f} ({100*g/mse[2]:+.3f}%)")
    return g


def rotations(rows, p):
    """Compare fixed residuals to cyclic reassignments and their exact mean."""
    rng = np.random.default_rng(642)
    flags = np.array([r.beat for r in rows], dtype=float)
    residual = p[:, 0]-p[:, 3]
    wt = weights([r.tag for r in rows])
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        groups[r.tag, r.rec, r.role].append(i)
    shifted = np.tile(flags, (999, 1))
    mean = flags.copy()
    mixed = movable = 0
    for _, ix in sorted(groups.items()):
        c = flags[ix]
        if np.ptp(c):
            mixed += 1
            movable += len(ix)
            mean[ix] = c.mean()
            offsets = rng.integers(len(c), size=(999, 1))
            shifted[:, ix] = c[np.arange(len(c))-offsets]
    per_case = wt*(-2*STEP*residual - STEP**2)
    observed = flags @ per_case
    draws = shifted @ per_case
    as_good = np.count_nonzero(draws >= observed-1e-12)
    report("rotations", len(groups), "blocks", mixed, "mixed", movable, "movable",
           f"mean {mean @ per_case:+.9f} p95 {np.quantile(draws, .95):+.9f}",
           f"as good {as_good}/999 tail {(as_good+1)/1000:.3f}")
    # G(d) = linear*d - mass*d^2, d >= 0. Rotation leaves mass fixed.
    linear, mass = -2*(wt*flags) @ residual, wt @ flags
    best = max(0, linear)/(2*mass) if mass else 0
    report(f"oracle linear {linear:+.9f} mass {mass:.9f} step {best:.9f}",
           f"max {best*(linear-best*mass):.9f} excess slope {-2*(wt*(flags-mean)) @ residual:+.9f}")
    return (as_good+1)/1000, observed - mean @ per_case


def summary(all_rows, later):
    rows, p = predict(all_rows, later)
    tags = np.array([r.tag for r in rows])
    on = np.array([r.beat for r in rows])
    costs = loss(p)
    savings = costs[:, 2]-costs[:, 3]
    g = gain(rows, p, "later" if later else "development")
    means = weights(tags) @ costs
    scores = []
    mixed = 0
    for tag in (LATER if later else DEV):
        ix = tags == tag
        if not ix.any():
            report(tag, "no scored cases")
            continue
        mixed += int(on[ix].any() and not on[ix].all())
        scores.append(savings[ix].mean())
        report(tag, "n/on/win", ix.sum(), on[ix].sum(), (savings[ix] > 0).sum(),
               "MSE", *(f"{v:.9f}" for v in costs[ix].mean(axis=0)), f"G {scores[-1]:+.9f}")
    boot = np.random.default_rng(642).choice(scores, (20000, len(scores))).mean(axis=1)
    report("wins/losses/ties", (savings > 0).sum(), (savings < 0).sum(), (savings == 0).sum(),
           "mixed dates", mixed, "distinct REC", len({r.rec for r in rows}),
           "triplet lines", len({i for r in rows for i in r.lines}),
           "pooled G", f"{savings.mean():+.9f}", "date interval",
           *(f"{v:+.9f}" for v in np.quantile(boot, [.025, .975])))
    for label in ("pulse", "original", "link", "minus10", "plus10"):
        report(label, dict(Counter(r.screens[label] for r in rows)))
    tail, advantage = rotations(rows, p)
    omits = []
    for tag in sorted({r.tag for r in all_rows}):
        h = gain(*predict([r for r in all_rows if r.tag != tag], later))
        omits.append(h)
        report("omit date", tag, f"{h:+.9f}")
    for block in sorted({BLOCK[r.tag] for r in all_rows}):
        h = gain(*predict([r for r in all_rows if BLOCK[r.tag] != block], later))
        report("omit block", block, f"{h:+.9f}")
    before = gain(*predict(all_rows, later, "earlier"), "earlier")
    for key in ("prehistory", "clock-", "clock+"):
        gain(*predict(all_rows, later, key), key)
    for key in ("disjoint", "clean20", "clean_history", "original", "pulse", "link", "all_linked"):
        value = {"pulse": "far", "link": "wearer"}.get(key, True)
        ix = [i for i, r in enumerate(rows) if r.screens[key] == value]
        gain([rows[i] for i in ix], p[ix], key)
    # Diagnostic added after development. No changes to the primary forecasts.
    for key in ("main", "earlier"):
        sub, q = predict(all_rows, later, key)
        q[:, 3] = q[:, 2]
        q[:, 4] = q[:, 3] - STEP*np.array([r.beat for r in sub])
        gain(sub, q, f"motion step {key}")
        if key == "main":
            rotations(sub, q)
    for delta in (.10, .25):
        gain(*predict(all_rows, later, plant=delta), f"plant {delta}")
    if len(rows) < (30 if later else 100) or mixed < (2 if later else 4):
        verdict = "insufficient support"
    elif g < .01*means[2] or means[3] >= min(means[:2]):
        verdict = "retire"
    elif min(omits) <= 0 or advantage <= 0 or tail > .05 or g <= before:
        verdict = "inconclusive"
    else:
        verdict = "passed panel checks only"
    report("panel verdict", verdict)
    return rows, p


def details(rows, p):
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["tag", "u", "v", "w", "beat", "y", "repeat", "motion", "context",
                  "updated", "context_mse", "updated_mse", "gain", *rows[0].screens])
    for r, a in zip(rows, p):
        h, m = (a[3:]-a[0])**2
        out.writerow([r.tag, *r.lines, int(r.beat), *(f"{k:.12f}" for k in (*a, h, m, h-m)),
                      *r.screens.values()])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--later", action="store_true", help="evaluate later dates only")
    parser.add_argument("--details", action="store_true", help="case CSV to stdout, report to stderr")
    args = parser.parse_args()
    sample = list(collect(args.root, DEV + LATER if args.later else DEV))
    results = summary(sample, args.later)
    if args.details:
        details(*results)
