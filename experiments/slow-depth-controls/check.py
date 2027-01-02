"""Cross-check assignment by consuming control runs in sequence, one tag at a time."""
from collections import defaultdict
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit


def exact(edges):
    size = low = high = 0
    for tag in {k[1] for k in edges}:
        by_control = defaultdict(list)
        keys = [k for k, row in edges.items() if k[1] == tag and row]
        for i, key in enumerate(keys):
            for control, outcome, *_ in edges[key]:
                by_control[control].append((1 << i, key[-1]-outcome))
        states = {0: (0, 0)}
        for options in by_control.values():
            updated = states.copy()
            for bit, gain in options:
                for prior, (l, h) in states.items():
                    if not bit & prior:
                        mask = prior | bit
                        a, b = updated.get(mask, (999, -999))
                        updated[mask] = min(a, l+gain), max(b, h+gain)
            states = updated
        n = max(mask.bit_count() for mask in states)
        size += n
        low += min(v[0] for mask, v in states.items() if mask.bit_count() == n)
        high += max(v[1] for mask, v in states.items() if mask.bit_count() == n)
    return size, low, high


def verify(edges):
    target = exact(edges)
    assert target == (*audit.solve(edges, -1)[:2], audit.solve(edges, 1)[1])
    return target


def main(path):
    data, motion = audit.read(path)
    n = 0
    for group in audit.GROUPS:
        edges = audit.graph(data, motion, group)
        for name, sub in audit.panels(group, edges):
            v = verify(sub)
            n += 1
            if name == "both":
                print(group, *v)
        if group.startswith("199"):
            levels = {max(r[2:]) for row in edges.values() for r in row if max(r[2:]) <= 2}
            strict = []
            for value in sorted(levels):
                g = {k: [r for r in row if max(r[2:]) <= value] for k, row in edges.items()}
                size, low, _ = verify(g)
                strict.append((value, size >= 9 and low > 0))
            print("trio changes", len(levels))
            print("first eligible and next failure",
                  *(round(x, 8) for i, (x, y) in enumerate(strict) if i and y != strict[i-1][1]))
    names, time, _, duration, label, _ = audit.audit_columns(path)
    for t in (7246, 32614, 39814):
        c = (names == b"sw05_199c") & (t <= time) & (time < t+1730)
        print("199c candidate gap", t, "any starts", int(c.sum()),
              "RC", int((c & (label == b"RC")).sum()),
              "crossing left edge", int(((names == b"sw05_199c") & (time < t)
                                         & (time+duration > t)).sum()))
    print("verified", n, "panels")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
