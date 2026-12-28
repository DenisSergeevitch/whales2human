"""T-3649. Group by overlapping deployments, compare at equal elapsed RC time."""
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from archive import audit_columns, np

GROUPS = ["199a 199b 199c", "182a 182b", "186a 186b", "241a 241b",
          "244a 245a", "255b 255c", "259a 259b"]
S = 1000


def load(path):
    tags, t, u, d, label, _ = audit_columns(path)
    data = {}
    for group in GROUPS:
        for tag in group.split():
            name, = [x for x in set(tags) if x.endswith(tag.encode())]
            ix = tags == name
            delta = (u-t)[ix]
            origin = np.median(delta)
            assert np.isfinite(delta).all() and max(abs(delta-origin)) <= 1
            starts = np.rint((origin+t[ix])*S).astype(int).tolist()
            sc, rc = [], []
            for x, length, code in zip(starts, d[ix], label[ix]):
                if code == b"SC":
                    sc.append(x)
                if code == b"RC" and np.isfinite(length) and length > 0:
                    rc.append((x, x+round(length*S)))
            runs = []
            for a, b in sorted(rc):
                if runs and a <= runs[-1][1]:
                    runs[-1][1] = max(b, runs[-1][1])
                else:
                    runs.append([a, b])
            data[tag] = min(starts), max(starts), sorted(sc), runs
            print("list", tag, len(sc), len(rc), len(runs))
    return data


def sample(data, group, shift=0, screen=False, verbose=False):
    candidates, counts = defaultdict(list), Counter()
    for a, b in permutations(group.split(), 2):
        start, end, seq, _ = data[a]
        first, last, other, runs = data[b]
        lo, hi = max(start+shift, first), min(end+shift, last)
        for i, x in enumerate(seq):
            t = x+shift
            key = (a, b, i+1)
            hits = [j for j, (s, e) in enumerate(runs) if s+15*S <= t < e]
            if i and x-seq[i-1] <= 60*S:
                why = "preceding-SC"
            elif not lo+60*S <= t <= hi-15*S:
                why = "outside"
            elif not hits:
                why = "no-aged-RC"
            elif screen and any(abs(v-t) <= 2*S for v in other):
                why = "copy-risk"
            else:
                why = "eligible"
                candidates[b, hits[0]].append((t, a, i+1, lo, hi))
            counts[why] += 1
            if verbose and a == "199c" and i+1 in (14, 50, 75):
                print("illustrated", *key, why)
    results = []
    for (b, j), options in sorted(candidates.items()):
        counts["later"] += len(options)-1
        t, a, rank, lo, hi = min(options)
        if sum(q[0] == t for q in options) > 1:
            counts["tie"] += 1
            continue
        _, _, other, runs = data[b]
        age = t-runs[j][0]
        marks = other + [x+shift for x in data[a][2]]
        for k in range(j-1, -1, -1):
            s, e = runs[k]
            c = s+age
            if (lo+60*S <= c < e and c+15*S < t
                    and not any(c-60*S <= x <= c+15*S for x in marks)):
                y, z = int(runs[j][1]-t <= 15*S), int(e-c <= 15*S)
                results.append((a, b, rank, j+1, k+1, y, z))
                break
        else:
            counts["no-control"] += 1
    if verbose:
        print("flow", group, dict(counts))
        for a, b in permutations(group.split(), 2):
            sub = [r for r in results if r[:2] == (a, b)]
            print("direction", a, b, len(sub), sum(r[-2] for r in sub), sum(r[-1] for r in sub))
        for row in results:
            print("case A B SCrank run control end earlier", *row)
    return results


def report(panel, name):
    values = {key: mean(r[-2]-r[-1] for r in rows) for key, rows in panel.items() if rows}
    rows = sum(panel.values(), [])
    diffs = Counter(r[-2]-r[-1] for r in rows)
    distinct = len({(r[1], r[4]) for r in rows})
    n = sum(x != 0 for x in values.values())
    print(name, "n/end/control/win/tie/loss/reused", len(rows), sum(r[-2] for r in rows),
          sum(r[-1] for r in rows), diffs[1], diffs[0], diffs[-1], len(rows)-distinct,
          "equal", round(mean(values.values()), 6) if values else None, "best-sign", 2**(-n),
          {key: round(x, 6) for key, x in values.items()})


if __name__ == "__main__":
    data = load(sys.argv[1])
    for shift, screen in [(0, False), (-5, False), (5, False), (-15, False), (0, True)]:
        main = not shift and not screen
        panel = {g[:3]: sample(data, g, shift*S, screen, main) for g in GROUPS}
        report(panel, "screen" if screen else str(shift))
        if main:
            for key in panel:
                report({k: v for k, v in panel.items() if k != key}, "omit-"+key)
