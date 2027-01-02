"""Score the susceptibility of T-429's fixed comparison sets to paired twists."""

from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compare
import panels


def bounds(values, groups):
    omitted = np.array([values[groups != g].mean(0) for g in np.unique(groups)])
    return omitted.min(0), omitted.max(0)


def numbers(vals):
    return " ".join(f"{u:.6f}" for u in vals)


def counts(records):
    print(f"tags={len(records)} dates={len(set(r.day for r in records))}"
          f" linked={len(set(r.linked for r in records))}")
    for p in (1, 3):
        chosen = [(r.label, e) for r in records for e in r.events if e.panel == p]
        at = [(tag, k) for tag, e in chosen for k in e.at[1:]]
        print(f"P{p} retained={len(chosen)} controls={len(at)} distinct={len(set(at))}")


def run(label, records):
    print("\n", label, sep="")
    counts(records)
    events = [event for rec in records for event in rec.events]
    panel = np.array([e.panel for e in events])
    day = np.array([rec.day for rec in records for _ in rec.events])
    linked = np.array([rec.linked for rec in records for _ in rec.events])
    nominal = np.array([e.published for e in events])
    print("A panel n +signs baseline", *compare.POLICIES)
    print("  omit_date/omit_linked columns give lower and upper scores for high then reverse")
    for amplitude in (0, 0.05, 0.10, 0.20):
        check = [compare.compare(record, amplitude) for record in records]
        if amplitude == 0:
            continue  # Equality to baseline already checked within compare.
        signs = np.concatenate([s for s, _ in check])
        results = np.concatenate([v for _, v in check])
        for p in (1, 3, "both"):
            use = panel == p if p != "both" else np.ones(len(events), bool)
            observed = results[use]
            print(f"{amplitude:.2f} {p} {sum(use)} {sum(signs[use] > 0)}"
                  f" {nominal[use].mean():.6f} {numbers(observed.mean(0))}")
            for name, units in (("date", day), ("linked", linked)):
                low, high = bounds(observed[:, :2], units[use])
                print(f"  omit_{name}", numbers([low[0], high[0], low[1], high[1]]))
                if amplitude == 0.20 and p == 3 and name == "date" and label == "acc":
                    passed = (low[0] > 0.5 > high[1] and
                              observed[:, 0].mean() > 0.5 > observed[:, 1].mean())
                    print("  primary", "passes" if passed else "fails")
        if amplitude == 0.20 and label == "acc":
            print("date P n baseline high reverse")
            for d in sorted(set(day)):
                for p in (1, 3):
                    use = (day == d) & (panel == p)
                    if use.any():
                        print(d, p, sum(use), f"{nominal[use].mean():.6f}",
                              numbers(results[use, :2].mean(0)))
            k = int(np.argmax((results[:, 0] - results[:, 1]) * (panel == 3)))
            print(f"Example P3 with largest high-reverse difference. S19A line {events[k].row},"
                  f" controls={len(events[k].at)-1}, baseline={nominal[k]:.6f}",
                  numbers(results[k]))


def main(root):
    panels.original(root)
    acc = panels.records(root, "acc")
    run("acc", acc)
    run("without three disputed tags", [r for r in acc if r.label not in panels.MIRROR])
    run("mag", panels.records(root, "mag"))


if __name__ == "__main__":
    if len(sys.argv) != 2 or not __debug__:
        raise SystemExit("Usage with assertions enabled: score.py INPUT_ROOT")
    main(Path(sys.argv[1]))
