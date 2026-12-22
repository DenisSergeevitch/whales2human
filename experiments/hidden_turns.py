"""T-248. Sharp bounds for fixed T-117 bets under hidden changes of caller."""
import argparse
import csv
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import azores_turn as parent


@dataclass(frozen=True)
class Bet:
    i: int                 # index of anchor in chronological call list
    day: str
    rec: str
    p: F                   # probability of a role switch from history
    q: F                   # same, with alternation multiplier
    change: int
    pooled: bool           # both marks are non-wearers


def bets(calls, cases):
    for i, prior in cases:
        c, nxt = calls[i:i+2]
        # After B, complement both probabilities. The switch odds
        # multiplier is then 3/2 regardless of the anchor.
        p = F(1 + sum(calls[j].b != c.b for j in prior), 2 + len(prior))
        q = 3*p/(2+p)
        assert c.end < nxt.t and (c.day, c.rec) == (nxt.day, nxt.rec)
        yield Bet(i, c.day, c.rec, p, q, int(c.b != nxt.b), not (c.b or nxt.b))


def losses(rows, hidden):
    """Score directly against the changed target, with equal day weights."""
    n = Counter(r.day for r in rows)
    s = [F(0), F(0)]
    for r in rows:
        y = r.change + (r.i in hidden)
        for j, pred in enumerate((r.p, r.q)):
            s[j] += (pred-y)**2 / (len(n)*n[r.day])
    return s


def bounds(name, rows):
    n = Counter(r.day for r in rows)
    h, a = losses(rows, set())
    w = {r.i: 2*(r.q-r.p)/(len(n)*n[r.day]) for r in rows if r.pooled}
    order = sorted(w, key=w.get, reverse=True)  # stable by record, then onset
    curve = [h-a]
    for i in order:
        curve.append(curve[-1]+w[i])
    k = next((j for j, v in enumerate(curve) if v > 0), None)
    k5 = next((j for j, v in enumerate(curve) if v >= F(5, 1000)), None)
    print(name, len(rows), len(n), sum(r.change for r in rows), len(order),
          *(f"{float(x):.8f}" for x in [h, a, curve[0], curve[-1]]), k, k5)
    return w, order, k, k5


def occupancy(calls, groups):
    # Only unblocked marks enter the track constraint, scored or not.
    peaks, conflicts = {}, set()
    for group in groups:
        active = []
        end_b = -1
        for i in group:
            c = calls[i]
            key = (c.day, c.rec)
            if c.b:
                if c.t <= end_b:
                    conflicts.add(key)
                end_b = max(end_b, c.end)
            else:
                active = [t for t in active if t >= c.t] + [c.end]
                peaks[key] = max(peaks.get(key, 0), len(active))
    return peaks, conflicts


def assign(calls, groups, peaks, pooled, hidden, two=False):
    """Allocate all non-wearer marks. The wearer keeps track zero."""
    tracks, failed = {}, set()
    for group in groups:
        busy = {}
        for i in group:
            c = calls[i]
            if c.b:
                tracks[i] = 0
                continue
            key = (c.day, c.rec)
            limit = 2 if two else peaks[key]+1
            free = [x for x in range(1, limit+1) if busy.get(x, -1) < c.t]
            if i-1 in pooled:
                old = tracks[i-1]
                free = [x for x in free if (x != old) == (i-1 in hidden)]
            if not free:
                failed.add(key)
                break
            tracks[i] = free[0]
            busy[free[0]] = c.end
    return tracks, failed


def verify(name, rows, calls, groups, peaks, hidden, two=False):
    pooled = {r.i for r in rows if r.pooled}
    assert hidden <= pooled
    tracks, failed = assign(calls, groups, peaks, pooled, hidden, two)
    assert two or not failed
    # Re-read the assignment without consulting the allocator's free lists.
    last = {}
    for i, x in tracks.items():
        c = calls[i]
        if x:
            key = (c.day, c.rec, x)
            assert last.get(key, -1) < c.t
            last[key] = c.end
    usable = [r for r in rows if (r.day, r.rec) not in failed]
    changed = {r.i for r in usable if tracks[r.i] != tracks[r.i+1]}
    assert changed == {r.i for r in usable if r.change or r.i in hidden}
    h, a = losses(usable, changed & pooled)
    print(name, "scored", len(usable), "hidden", len(changed & pooled),
          "history/alt/gain", *(f"{float(v):.8f}" for v in [h, a, h-a]),
          "failed recordings", sorted(failed))
    return tracks


def local(rows, calls, root, groups, peaks, weights):
    with parent.checked(root, "S01/sperm-whale-dialogues.csv").open(newline="") as f:
        labels = {i: int(v["Whale"]) for i, v in enumerate(csv.DictReader(f), 2)}
    def role(i):
        return labels[calls[i].row]

    slots = defaultdict(list)
    observed = set()
    for r in rows:
        if r.pooled:
            slots[r.day, r.rec].append(r.i)
            if role(r.i) != role(r.i+1):
                observed.add(r.i)
    low, high = set(), set()
    h, a = losses(rows, set())
    center = h-a
    for ids in slots.values():
        ids.sort(key=weights.get)
        count = len(observed.intersection(ids))
        low.update(ids[:count])
        high.update(ids[len(ids)-count:])
        center += F(count, len(ids))*sum(weights[i] for i in ids)
    print("recordings with AA", len(slots), "with local changes",
          sum(bool(observed.intersection(v)) for v in slots.values()))
    print("uniform placement mean gain at local counts", f"{float(center):.8f}")
    for label, chosen in [("local", observed), ("local min", low), ("local max", high)]:
        verify(label, rows, calls, groups, peaks, chosen)
    return observed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    calls, cases, groups = parent.windows(parent.tagged(args.root))
    rows = list(bets(calls, cases))
    peaks, conflicts = occupancy(calls, groups)
    print("recordings", len(groups), "all blocked", sum(not g for g in groups),
          "peak A tracks among those with A", sorted(Counter(peaks.values()).items()),
          "B overlaps", sorted(conflicts))
    print("sample n dates switches AA history alternate low high k>0 k>=.005")
    w, order, k, k5 = bounds("all", rows)
    for d in sorted({r.day for r in rows}):
        bounds(d, [r for r in rows if r.day == d])
        bounds("omit-"+d, [r for r in rows if r.day != d])
    bounds("no B conflict", [r for r in rows if (r.day, r.rec) not in conflicts])
    used, disjoint = set(), []
    for r in rows:
        if r.i not in used:
            disjoint.append(r)
            used.add(r.i+1)
    bounds("disjoint", disjoint)
    s01 = [r for r in rows if r.day in parent.DEV.values()]
    sw = bounds("S01", s01)[0]

    choices = {"lower": set(), "upper": set(order)}
    for label, size in [("positive", k), ("margin", k5)]:
        if size is not None:
            print(label, "selected by day", sorted(Counter(calls[i].day for i in order[:size]).items()))
            if size:
                h, a = losses(rows, set(order[:size-1]))
                print(label, "one fewer", f"{float(h-a):+.8f}")
            choices[label] = set(order[:size])
            choices[label+" worst"] = set(order[len(order)-size:])
    witness = {key: verify(key, rows, calls, groups, peaks, value)
               for key, value in choices.items()}
    for key in ("lower", "upper"):
        verify(key+" two", rows, calls, groups, peaks, choices[key], two=True)
    observed = local(s01, calls, args.root, groups, peaks, sw)
    if args.details:
        by_index = {r.i: r for r in rows}
        print("day rec row role", *[key.replace(" ", "_") for key in witness],
              "next_scored_row p q local_hidden")
        for i, c in enumerate(calls):
            if c.blocked:
                continue
            r = by_index.get(i)
            origin = int(i in observed) if r and r.pooled and r.day in parent.DEV.values() else "-"
            print(c.day, c.rec, c.row, "B" if c.b else "A",
                  *(v[i] for v in witness.values()), calls[i+1].row if r else "-",
                  r.p if r else "-", r.q if r else "-", origin)


if __name__ == "__main__":
    main()
