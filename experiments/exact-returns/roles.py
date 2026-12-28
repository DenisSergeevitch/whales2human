"""Post hoc common days, role-specific transitions and reverse parsing."""
import sys
from collections import Counter
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from contractions import strings
from trails import returns
import views


def mean(seq, classify):
    """One marked x-y-z becomes one marked x-z, including a loop when z=x."""
    g = Counter(zip(seq, seq[1:]))
    start, end = seq[0], seq[-1]
    total = strings(g, start, end)
    marked = 0
    for x, y in g:
        for u, z in g:
            if y == u and classify(x) == classify(z):
                assert classify(x) != classify(y)
                h = g.copy()
                h[x, y] -= 1
                h[y, z] -= 1
                h[x, z] += 1
                marked += h[x, z]*strings(h, start, end)
    return F(marked, total)


def compress(events, threshold, reverse):
    step = -1 if reverse else 1
    kept = []
    for pair in events[::step]:
        if not kept or abs(kept[-1][0]-pair[0]) > threshold:
            kept.append(pair)
    return tuple(kept[::step])


def report(label, panel, threshold, keep_role):
    observed = {}
    for reverse in (False, True):
        actual = triples = changed = role_changes = 0
        baseline, joint = F(0), F(0)
        for day, raw in sorted(panel.items()):
            pairs = compress(raw, threshold, reverse)
            counts = tuple(x[0] for x in pairs)
            if not reverse:
                observed[day] = counts, pairs
            changed += observed[day][0] != counts
            role_changes += observed[day][1] != pairs
            actual += returns(counts)
            triples += max(0, len(counts)-2)
            baseline += mean(counts, lambda x: x)
            if keep_role:
                joint += mean(pairs, lambda x: x[0])
        out = (f"{label:23} {'R' if reverse else 'F'} {len(panel):2} {actual:4}/{triples:4}"
               f" {float(baseline):9.3f} {float((actual-baseline)/triples):+.5f} {changed:2}")
        if keep_role:
            out += f"  {float(joint):9.3f} {float((actual-joint)/triples):+.5f} {role_changes:2}"
        print(out)


def main():
    source = views.galapagos(sys.argv[1], raw=True)
    s03 = {d: [(x, 0) for x in source[d]] for d in views.panel(source, 1)}
    pooled = views.dominica(sys.argv[2], raw=True)
    focal = {d: [r for r in v if r[1]] for d, v in pooled.items()}

    def eligible(data, threshold):
        return {d for d, rows in data.items()
                if len(rows) >= 20 and len(compress(rows, threshold, False)) >= 8}

    masks = [eligible(pooled, t) & eligible(focal, t) for t in (0, 1)]
    common = masks[0] & masks[1]
    for tag, dates in zip(("repeats", "strict", "intersection"), [*masks, common]):
        print(tag, *sorted(dates))
    print("view                   dir n    K / n3   E(count) excess  Δ   E(role)   excess  Δ")
    report("S03", s03, 1, False)
    report("all strict pooled", {d: pooled[d] for d in eligible(pooled, 1)}, 1, True)
    for threshold, tag in enumerate(("repeat", "strict")):
        for which, days in (("matched", masks[threshold]), ("common", common)):
            for name, data in (("pooled", pooled), ("focal", focal)):
                report(f"{tag} {which} {name}", {d: data[d] for d in days},
                       threshold, name == "pooled")


if __name__ == "__main__":
    main()
