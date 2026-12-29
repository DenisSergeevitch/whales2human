"""Upper bounds on distinct adjacent edges. No pulse-spacing outcomes."""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import motion
import roster
import score


def run(raw, dates, folder):
    panel = roster.build(raw, dates)
    samples = motion.samples(panel, Path(folder))
    counts = Counter()
    for day, tag, minute, a, b, _, _ in score.eligible(panel, set()):
        rows, edges = panel[day, tag]
        step = set(edges)
        best = 0
        for i,c in enumerate(rows):
            if c.time//60 != minute:
                continue
            for j in range(i+1, len(rows)):
                d = rows[j]
                if (j-1,j) not in step or d.time//60 != minute:
                    break
                ids = {x.line for x in (a,b,c,d)}
                if j == i+1 or len(ids) != 4:
                    continue
                best = max(best, 1)
                if (a.n,b.n) != (c.n,d.n):
                    continue
                best = max(best, 2)
                x, y = b.time-a.time, d.time-c.time
                if max(x,y) > 1.25*min(x,y) or abs(x-y) > 1:
                    continue
                best = max(best, 3)
                if not ids <= samples.keys() or len({samples[k][2] for k in ids}) != 1:
                    continue
                best = max(best, 4)
                pairs = [(samples[a.line], samples[c.line]), (samples[b.line], samples[d.line])]
                if any(abs(u[0]-v[0]) > 5 for u,v in pairs):
                    continue
                best = max(best, 5)
                if all(abs(u[1]-v[1]) <= 10 for u,v in pairs):
                    best = 6
        counts.update(range(best+1))
    for i, stage in enumerate("primary disjoint ordered_count elapsed sensors depth pitch".split()):
        print(stage, counts[i])


if __name__ == "__main__":
    run(*sys.argv[1:])
