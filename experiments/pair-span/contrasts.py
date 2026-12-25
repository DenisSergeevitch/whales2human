"""After the count check, hold all outcomes fixed and measure selection."""
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from math import prod
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from windows import HOUR, SEC, panel, parent, real, selected, write


def pick(eligible, frozen):
    if frozen:
        return tuple(e for e in eligible if e.frozen)
    # Check a different implementation of the original row-order priority.
    chosen = []
    remaining = set(eligible)
    while remaining:
        top = min(remaining, key=lambda e: (e.key[0], e.cost, e.key[1]))
        chosen.append(top)
        remaining = {e for e in remaining if set(top.key).isdisjoint(e.key)}
    return tuple(chosen)


def value(rows):
    return len(rows), sum(e.contrast for e in rows)


def distribution(entries, width, setup):
    # The live time in a window starts at phi+setup, and ends at phi+width.
    # Equivalently eligible phases form an arc [right-width, start-setup].
    points = {0, width}
    for e, end in entries:
        points.update(((e.start-setup) % width, end % width))
    tags = sorted({e.tag for e, _ in entries})
    joint, marg, kept = Counter(), {d: Counter() for d in tags}, Counter()
    ordered = sorted(points)
    for a, b in zip(ordered, ordered[1:]):
        # Sample just before the right boundary in each phase cell.
        eligible = defaultdict(list)
        for e, end in entries:
            if (e.start-setup-b) % width + end-e.start <= width-setup-1:
                eligible[e.tag].append(e)
        state = []
        for d in tags:
            old, new = [pick(eligible[d], frozen) for frozen in (True, False)]
            state.append((value(old), value(new)))
            marg[d][state[-1]] += b-a
            for e in new:
                kept[e.key] += b-a
        joint[tuple(state)] += b-a
    return joint, marg, kept


def combine(marg):
    return {tuple(r[0] for r in values): prod(r[1] for r in values)
            for values in product(*(h.items() for h in marg.values()))}


def stats(hist, index):
    dist = Counter()
    for event, weight in hist.items():
        z = [v[index] for v in event if v[index][0]]
        if len(z) >= 3 and sum(r[0] for r in z) >= 10:
            gain = sum(F(w, n) for n, w in z)/len(z)
            dist[gain] += weight
    ok, total = sum(dist.values()), sum(hist.values())
    joint = F(sum(w for gain, w in dist.items() if gain > SEC//10), total)
    gain_ms = lambda x: real(x*1000/SEC)
    return dict(p_support=real(F(ok, total)), p_support_and_above=real(joint),
                mean_ms=gain_ms(sum(v*w for v, w in dist.items())/ok) if ok else "",
                low_ms=gain_ms(min(dist)) if ok else "", high_ms=gain_ms(max(dist)) if ok else "")


def main(src, root, out):
    out.mkdir(exist_ok=True, parents=True)
    edges = panel(src, root)
    assert {e.key for e in edges if e.frozen} == {e.key for e in pick(edges, False)}
    rows, replacements = [], []
    for local, trim, proof in product((0, 1), repeat=3):
        entries = selected(edges, local, trim, proof)
        for h, minutes in product((1, 2, 4), (0, 15)):
            width, setup = h*HOUR, minutes*60*SEC
            joint, marg, kept = distribution(entries, width, setup)
            cfg = dict(local=local, trim=trim, proof=proof, hours=h, setup_min=minutes)
            for j, method in enumerate(("frozen", "rematch")):
                for label, hist in (("common", joint), ("indep", combine(marg))):
                    rows.append(dict(**cfg, rule=method, origins=label, **stats(hist, j)))
            if not (local or trim or proof or minutes):
                for e, end in entries:
                    replacements.append(dict(hours=h, tag=e.tag, alarm=e.key[0], peer=e.key[1],
                                             same_rec=int(e.local), frozen=int(e.frozen),
                                             difference_ms=e.contrast*1000/SEC,
                                             contained=real(F(max(0, width-end+e.start), width)),
                                             rematched=real(F(kept[e.key], width))))
    write(out, "contrasts.csv", rows)
    write(out, "edge-frequencies.csv", replacements)


if __name__ == "__main__":
    main(parent(Path(sys.argv[1])), Path(sys.argv[2]), Path(sys.argv[3]))
