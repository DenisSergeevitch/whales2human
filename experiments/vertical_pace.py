"""T-227. Can a fast opening tell us when to borrow A's earlier vertical pace?"""
import argparse
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import convergence as parent


@dataclass(frozen=True)
class Case:
    day: str
    pair: str
    lines: str
    fast: bool
    clean: bool
    u: float
    v: float
    now: float
    target: float
    history: float

    def predictions(self):
        b, u, v = self.now, self.u, self.v
        mix = b + .75*v + .25*u
        return np.maximum(0, [b, b+v, b+.75*v if self.fast else b+v, mix,
                              self.history, mix if self.fast else b+v])

    def errors(self):
        return abs(self.predictions() - self.target)


def measure(trace, end):
    """Trailing second of 10 Hz pressure, with end included."""
    return max(0., np.median(trace[end-9:end+1, 0]))


def cases(pairs, traces, starts, earlier=0):
    for a, b, clean in pairs:
        # A's pace ends a second before its own first arrival.
        k = parent.index(a) - 10*earlier - 30
        u = measure(traces[a.tag], k) - measure(traces[a.tag], k-50)

        # For the matched-state control mask all A values past decision.
        # Only the state features and current depths are needed on A.
        cut = parent.index(a) - 10*earlier + 1
        past = np.pad(traces[a.tag][:cut], ((0, 50), (0, 0)), mode="constant")
        p = parent.history(a, past, starts[a.tag], earlier, 0)
        q = parent.history(b, traces[b.tag], starts[b.tag], earlier, 0)
        state = np.column_stack((p.features, q.features, abs(p.now-q.now)/2))
        distance = abs(state[1:]-state[0]).sum(axis=1)
        nearest = 1 + np.argsort(distance, kind="stable")[:5]
        history = q.now[0] + np.median(q.future[nearest] - q.now[nearest])

        v = q.now[0] - measure(traces[b.tag], parent.index(b)-10*earlier-50)
        yield Case(parent.DAY[a.tag[:3]], f"{a.tag}>{b.tag}", f"{a.line}/{b.line}",
                   a.fast, clean, u, v, q.now[0], q.future[0], history)


def weights(rows):
    counts = Counter(r.day for r in rows)
    return np.array([1 / (len(counts)*counts[r.day]) for r in rows])


def score(name, rows):
    if not rows:
        print(name, "no cases")
        return
    errors = np.array([r.errors() for r in rows])
    mae = weights(rows) @ errors
    print(name, len(rows), sum(r.fast for r in rows),
          *(f"{m:.8f}" for m in mae), *(f"{v:.8f}" for v in mae[1:3]-mae[-1]))


def rotations(rows):
    """Keep the trajectories fixed. Rotate fast flags within each ordered pair."""
    groups = defaultdict(list)
    for i, r in enumerate(rows):
        groups[r.day, r.pair].append(i)
    gains = weights(rows) * np.array([r.errors()[1]-r.errors()[3] for r in rows])
    shifts, distinct = [], []
    for key, ii in groups.items():
        flags = np.array([rows[i].fast for i in ii])
        print(*key, "fast / total / movable positions", sum(flags), len(ii),
              len(ii) if flags.any() and not flags.all() else 0)
        # Include every shift, even when multiple shifts give the same flags.
        placements = [tuple(np.roll(flags, k)) for k in range(len(ii))]
        shifts.append([gains[ii] @ p for p in placements])
        distinct.append([gains[ii] @ p for p in dict.fromkeys(placements)])
    observed = sum(v[0] for v in shifts)
    for name, groups in [("rotated", shifts), ("distinct", distinct)]:
        null = np.array([sum(x) for x in product(*groups)])
        print(name, ">= observed (ties included)", sum(null >= observed-1e-12),
              "/", len(null), "ties", sum(abs(null-observed) <= 1e-12),
              "observed", f"{observed:.8f}")


def checks(rows, pairs, traces):
    """Post hoc checks listed in vertical-pace-checks.md."""
    print("post hoc")
    score("omit-#71", [r for r in rows if not {"2100", "2152"}.intersection(r.lines.split("/"))])
    gains = []
    for i, case in enumerate(rows):
        rest = rows[:i] + rows[i+1:]
        g = weights(rest) @ [r.errors()[1] - r.errors()[-1] for r in rest]
        gains.append((float(g), case.lines))
    print("one-pair deletion range (linear-cue, omitted rows)", min(gains), max(gains))

    def direction(x):
        end = parent.index(x)-30
        change = measure(traces[x.tag], end) - measure(traces[x.tag], end-50)
        return "down" if change > 0 else "up" if change < 0 else "level"

    directions, bins = defaultdict(Counter), defaultdict(set)
    for r, (a, b, _) in zip(rows, pairs, strict=True):
        key = (r.day, "fast" if r.fast else "slow")
        directions[key][direction(a) + "/" + direction(b)] += 1
        first = min((a, b), key=lambda x: x.tag)
        bins[key].add((first.t + 2*parent.SEC) // (300*parent.SEC))
    for key, count in sorted(directions.items()):
        print(*key, "A/B before onset", dict(count), "5-min bins", sorted(bins[key]))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    sensors, calls, labels = parent.read(args.root)
    traces, kept = parent.select(parent.links(calls), calls, labels, sensors)
    starts = {tag: sorted(x.t for x in c) for tag, c in calls.items()}
    pairs = []
    losses = Counter()
    for x, y, overlap, agree in kept:
        if not agree:
            losses["unconfirmed"] += 1
        elif (x.role == 1) == (y.role == 1):
            losses["two focal" if x.role == 1 else "neither focal"] += 1
        else:
            a, b = (x, y) if x.role == 1 else (y, x)
            pairs.append((a, b, not overlap))
    print("after spacing", len(kept), "excluded", dict(losses), "retained", len(pairs))
    rows = list(cases(pairs, traces, starts))
    print("sample N fast hold linear damp always history cue linear-cue damp-cue")
    for day in sorted({r.day for r in rows}):
        score(day, [r for r in rows if r.day == day])
        score("omit-"+day, [r for r in rows if r.day != day])
    score("all", rows)
    score("fast-only", [r for r in rows if r.fast])
    score("clean", [r for r in rows if r.clean])
    score("omit-1350/1501", [r for r in rows if set(r.lines.split("/")) != {"1350", "1501"}])
    score("10s-earlier", list(cases(pairs, traces, starts, 10)))
    fast = np.array([r.errors() for r in rows if r.fast])
    for j, name in [(1, "linear"), (2, "damp")]:
        g = fast[:, j] - fast[:, -1]
        print(name, "fast wins/ties/losses", sum(g > 1e-12), sum(abs(g) <= 1e-12), sum(g < -1e-12))
    rotations(rows)
    checks(rows, pairs, traces)
    if args.details:
        print("pair A/B fast clean u v actual hold linear damp always history cue")
        for r in rows:
            print(r.pair, r.lines, int(r.fast), int(r.clean),
                  *(f"{v:.8f}" for v in [r.u, r.v, r.target, *r.predictions()]))


if __name__ == "__main__":
    main()
