"""T-156. Predict a large third-click error. Run with the S01 dialogue CSV."""
import runpy
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

parent = runpy.run_path(str(Path(__file__).with_name("third_click.py")))


def estimate(q, cases):
    weights = (1500, 600, 600, 600, 15, 6, 10_000_000)

    def distance(r):
        return (sum(w * abs(x-y) for x, y, w in
                    zip(q.features(), r.features(), weights)), r.b.row)

    peers = sorted((r for r in cases if r.day != q.day), key=distance)[:15]
    if len(peers) < 15:
        return None
    center = median(r.a.gaps[1] for r in peers)
    cut = median(abs(r.a.gaps[1] - center) for r in peers)
    target = median(r.b.gaps[1] for r in peers)

    def flag(r):
        return int(abs(r.a.gaps[1] - center) > cut)

    def miss(r):
        return int(abs(r.b.gaps[1] - target) > 30000)

    base = mean(map(miss, peers))
    risks = []
    for side in (0, 1):
        cell = [r for r in peers if flag(r) == side]
        risks.append((sum(map(miss, cell)) + 5*base) / (len(cell)+5))
    return flag(q), miss(q), base, risks


def report(label, rows):
    scores = [mean(r[i] for r in rows) for i in (0, 1, 2)]
    print(label, len(rows), *(round(x, 6) for x in scores),
          "gain", round(scores[0]-scores[1], 6),
          "misses/total by flag", *(f"{sum(r[4] for r in rows if r[3]==k)}/"
                                     f"{sum(r[3]==k for r in rows)}" for k in (0, 1)))


def main(path):
    cases = parent["opportunities"](parent["read"](path))
    groups = defaultdict(list)
    for q in cases:
        result = estimate(q, cases)
        if result is not None:
            groups[q.b.rec, q.a.role, q.b.role].append((q, result))
    days = defaultdict(list)
    movable = 0
    print("p,a,b,flag,miss,base,risk,base_loss,risk_loss,shift_loss,clear")
    for group in groups.values():
        if len(group) > 1 and len({x[0] for _, x in group}) > 1:
            movable += len(group)
        for q, (flag, miss, base, risks) in group:
            # Each other flag visits this case once across all nonzero shifts.
            shifts = [(risks[x[0]]-miss)**2 for other, x in group if other is not q]
            loss = (risks[flag]-miss)**2
            scores = ((base-miss)**2, loss, mean(shifts or [loss]))
            days[q.day].append((*scores, flag, miss, q.clear()))
            print(q.p.row, q.a.row, q.b.row, flag, miss, base, risks[flag],
                  *scores, int(q.clear()), sep=",")
    print("groups", len(groups), "mixed-group cases", movable)
    print("date N baseline conditional shifted")
    for day, rows in days.items():
        report(day, rows)
    report("pooled", sum(days.values(), []))
    for label, keep in (("all", lambda r: True), ("clear", lambda r: r[-1])):
        blocks = [list(filter(keep, rows)) for rows in days.values()]
        blocks = [b for b in blocks if b]
        scores = [[mean(r[i] for r in b) for i in range(3)] for b in blocks]
        gains = [a-b for a, b, _ in scores]
        print(label, sum(map(len, blocks)), len(blocks), "dates",
              *map(mean, zip(*scores)), "drop one",
              [round(mean(gains[:i]+gains[i+1:]), 6) for i in range(len(gains))])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
