"""Post hoc check using a repeated pulse-spacing measurement. See spacing-note.md."""
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path
from statistics import median

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit


def later_scan():
    """Assign fresh row indices. No ID is assumed to carry over to #2559."""
    out = {}
    for i, r in enumerate(audit.read("depth-elsewhere/size-escarpment.csv")):
        n = f"AMAR{r['deployment'][-3:]}.{r['file']}Z"
        out[n, i] = r
    return out


def same_frame(scan, later):
    new = audit.angles(later)
    return {j: {k: audit.wrap(b-a) for k, b in new[n].items()}
            for n, block in audit.angles(scan).items() for j, a in block.items()}


def report(name, group, links, repeat, far_spacing, later):
    old, new = [], []
    both = [j for j in group if j in repeat and links[j] in repeat]
    count = Counter()
    for j in both:
        a = Decimal(far_spacing[j]["spacing"])
        x, y = (abs(Decimal(later[repeat[k]]["spacing"])-a) for k in (j, links[j]))
        old.append(x)
        new.append(y)
        count[(x > y) - (x < y)] += 1
    print(f"  {name}: {len(both)} of {len(group)}, {len({j[0] for j in both})} files, "
          f"{len({audit.date(j[0]) for j in both})} dates")
    if not both:
        return
    print(f"    partner wins/ties/losses {count[1]}/{count[0]}/{count[-1]}, "
          f"median abs difference (ms) {median(old)}/{median(new)}, "
          f"within 0.08 ms {sum(x <= Decimal('0.08') for x in old)}/{sum(x <= Decimal('0.08') for x in new)}")


def main():
    far, scan, ranged, clear, depth, _ = audit.load()
    cost = audit.costs(far, scan)[1]
    literal = set(clear) & set(depth)
    links = {j: k for j, k in audit.match(cost).items()
             if j in literal and k in depth and audit.usable(ranged[k]["pace"])}
    bad = audit.conflicts(literal, links, cost, 0)
    changed = {j for j in links if j != links[j]}
    if (len(links), len(bad), len(changed)) != (261, 93, 192):
        raise ValueError("Different primary results")
    far_spacing = audit.unique("adeon/length-development.csv")
    later = later_scan()
    residual = same_frame(scan, later)
    for width in (3, 1, 6):
        mapped = audit.match(residual, width)
        repeat = {j: k for j, k in mapped.items() if audit.usable(later[k]["spacing"])}
        print(f"{width} deg, differences by number and by bearing, respectively")
        for name, group in [("large conflict", bad), ("different", changed), ("same", set(links)-changed)]:
            report(name, sorted(group), links, repeat, far_spacing, later)


if __name__ == "__main__":
    main()
