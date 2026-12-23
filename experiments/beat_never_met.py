"""Usage: python3 -I experiments/beat_never_met.py [--sets N] [--check N] [--data DATA_DIR]

Does the comparison of beat_pace.py find a push between whales that could not have heard each other? Uses only what #1171
already scored. beat-never-met.csv holds, for whale A moved by so many bins of 10 s against whale B, the sums of the beat:
"within" one encounter (A moved by up to half of it), "across" encounters (A's encounter laid end to end) and "mixed" (whales
of the two halves of #1171's added recordings, tracks with at most 30% or 10% of their clicks from the other half).

By default this counts false alarms from the table. --check N works out N random rows of the first two kinds again, with the
scorer of #1171 and with a second one written from its plan. --data also checks N rows of the third from DATA_DIR/S08K.
"""

import argparse
import csv
import sys
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import beat_never_met_check as second
import beat_pace as bp
import beat_trains as bt

TABLE = Path(__file__).with_name("beat-never-met.csv")
FAR = STRETCH = 120  # bins: least move within an encounter, and the stretch of moves that limits resample
SEED, REAL = 1171, {"as published": 0.010, "track ends left out": 0.093}
LATER, SCORES = (13, 17, 21, 25), tuple(REAL)


def read():
    """Sums by kind, encounter of A, encounter of B: moves in order, then (excess, information) of each score."""
    rows = {}
    for r in csv.DictReader(TABLE.open()):
        key = r["kind"], r["a"], r["b"]
        rows.setdefault(key, []).append(
            [
                float(r[k] or 0)
                for k in ("move", "excess", "info", "ends_excess", "ends_info", "copies_excess", "copies_info")
            ]
        )
    return {k: np.array(sorted(v)) for k, v in rows.items()}


def beat(x):
    return 2 * x[..., 0] / x[..., 1]


def p_value(seen, null):
    return (1 + (null >= seen).sum(0)) / (1 + len(null))


def draws(n, seed=bp.SEED):
    """The moves of 2 to 10 minutes that #1171 drew."""
    out = []
    for i in range(bp.SHIFTS):
        rng = np.random.default_rng(seed + i)
        out.append([int(rng.integers(bp.MOVES[0], bp.MOVES[1] + 1) * rng.choice([-1, 1])) for _ in range(n)])
    return np.array(out)


def compare(tables, starts, moves):
    """p by score of pairs moved by starts, against further moves of 2 to 10 minutes. Copies are left out as in #1171."""
    seen, null = np.zeros((2, 2)), np.zeros((len(moves), 2, 2))
    for i, (t, start) in enumerate(zip(tables, starts, strict=True)):
        first = int(t[0, 0])
        at = (start - first) % len(t), (start + moves[:, i] - first) % len(t)  # only "across" ever wraps
        seen += t[at[0], 1:5].reshape(2, 2) - [t[at[0], 5:7], (0, 0)]
        null += t[at[1], 1:5].reshape(-1, 2, 2)
    return p_value(beat(seen), beat(null)), beat(seen), beat(null)


def limits(hit, parts, rng):
    """95% limits of a share when sets have parts in common: every part gets a random weight."""
    index = np.unique(parts, return_inverse=True)[1].reshape(parts.shape)
    got = []
    for _ in range(2000):
        w = rng.exponential(size=index.max() + 1)[index].prod(1)
        got.append(w @ hit / w.sum())
    return np.percentile(got, (2.5, 97.5), axis=0)


def count(table, sets):
    days, moves = bp.HELD_OUT, draws(3)
    p, seen, null = compare([table["within", d, d] for d in days], (0, 0, 0), moves)
    for i, s in enumerate(SCORES):
        print(
            f"real pairs, {s}: beat {seen[i]:+.4f} against {null[:, i].mean():+.4f} ({null[:, i].std():.4f}), p {p[i]:.3f}"
        )
    for kind in ("within", "across"):
        rng, got, parts = np.random.default_rng(SEED), [], []
        for _ in range(sets):
            turn = 0 if kind == "within" else rng.integers(1, 3)
            keys = [(kind, days[(i + turn) % 3], d) for i, d in enumerate(days)]
            tables = [table[k] for k in keys]
            half = [int(-t[0, 0]) - bp.MOVES[1] for t in tables]
            starts = [
                int(rng.integers(FAR, h + 1) * rng.choice([-1, 1])) if h > 0 else int(rng.integers(len(t)))
                for h, t in zip(half, tables, strict=True)
            ]
            got.append(compare(tables, starts, moves)[0])
            parts.append([f"{k[1:]} {s // STRETCH}" for k, s in zip(keys, starts, strict=True)])
        got, parts = np.array(got), np.array(parts)
        print(f"{kind}: {sets} sets of whales that never met, {len(np.unique(parts))} stretches of 20 minutes")
        for i, s in enumerate(SCORES):
            for level in (0.05, 0.10, REAL[s]):
                hit = got[:, i] <= level + 1e-9
                low, high = limits(hit, parts, np.random.default_rng(SEED))
                print(f"  {s}, p <= {level:.3f}: {hit.mean():.3f} ({low:.3f} to {high:.3f})")
    for share in ("30%", "10%"):
        parts = [table[f"mixed {share}", f"{d}+{m}", d] for d in days for m in LATER]
        moves12 = draws(12)
        rows = [{int(m): x for m, *x in t[:, :3]} for t in parts]
        real = [np.array(r[0]) for r in rows]
        null = [np.array([r[m] for m in moves12[:, k]]) for k, r in enumerate(rows)]
        x, y = beat(sum(real)), beat(sum(null))
        p = [
            p_value(
                beat(sum(real[4 * i + j] for i, j in enumerate(c))), beat(sum(null[4 * i + j] for i, j in enumerate(c)))
            )
            for c in product(range(4), repeat=3)
        ]
        alone = [
            p_value(beat(r), beat(np.array([v for m, v in q.items() if m]))) for r, q in zip(real, rows, strict=True)
        ]
        print(
            f"mixed, at most {share} from the other half: all twelve {x:+.4f} against {y.mean():+.4f} ({y.std():.4f}), p {p_value(x, y):.3f}"
        )
        print(
            f"  64 sets of one mixture per encounter: lowest p {min(p):.3f}; each of the twelve alone: lowest p {min(alone):.3f}"
        )


def again(table, n, data):
    """Work out random rows from the tracks and compare them with the table."""
    days = bt.read()
    length = {d: int(max(x.t[-1] for x in t) // bp.BIN) + 1 for d, t in days.items()}
    rng, keys, worst = np.random.default_rng(SEED), [k for k in table if not k[0].startswith("mixed")], 0.0
    for _ in range(n):
        kind, a, b = keys[rng.integers(len(keys))]
        row = table[kind, a, b][rng.integers(len(table[kind, a, b]))]
        m, mem, got = int(row[0]), bp.memory(days[b]), np.zeros(6)
        where = [m] if kind == "within" else [m + k * length[a] for k in range(-1, length[b] // length[a] + 1)]
        for move in where:
            for A in days[a]:
                for B in days[b]:
                    if A is not B and A.t[0] + move * bp.BIN < B.t[-1] and A.t[-1] + move * bp.BIN > B.t[0]:
                        terms = np.array(bp.beat_terms(A, B, mem, move)).reshape(-1, 7)
                        x = (terms[:, 0] - terms[:, 1]).sum(), terms[:, 2].sum()
                        got[:2] += x
                        got[4:] += x if len(terms) and bp.copy(A, B) else (0, 0)
            got[2:4] += second.sums(days[a], days[b], move, True)
        own = sum(second.sums(days[a], days[b], move, False) for move in where)
        worst = max(worst, np.abs(got - row[1:]).max(), np.abs(own - row[1:3]).max())
    print(f"{n} rows again with both scorers: largest difference from the table {worst:.1e}")
    if data:
        import beat_pace_posthoc as post

        worst, made = 0.0, {}
        for _ in range(n):
            day, later, i, s = rng.choice(bp.HELD_OUT), int(rng.choice(LATER)), rng.integers(99), rng.integers(2)
            row = table[f"mixed {('30%', '10%')[s]}", f"{day}+{later}", day][i]
            if (day, later) not in made:
                made[day, later] = post.halves(data, day, later)
            trains, got = made[day, later], np.zeros(2)
            for x in trains:
                x.half = post.side(x.shares, post.ALIEN[1 - s])
            mem = bp.memory(trains)
            for A, B in post.across(trains, int(row[0])):
                terms = np.array(bp.beat_terms(A, B, mem, int(row[0]))).reshape(-1, 7)
                if len(terms) and (row[0] or not bp.copy(A, B)):
                    got += (terms[:, 0] - terms[:, 1]).sum(), terms[:, 2].sum()
            worst = max(worst, np.abs(got - row[1:3]).max())
        print(f"{n} rows of the mixtures again: largest difference from the table {worst:.1e}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sets", type=int, default=5000)
    ap.add_argument("--check", type=int, metavar="N")
    ap.add_argument("--data", type=Path)
    args = ap.parse_args()
    if args.check:
        return again(read(), args.check, args.data)
    count(read(), args.sets)


if __name__ == "__main__":
    main()
