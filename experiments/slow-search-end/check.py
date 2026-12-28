"""Second count via archived GMT times and a sweep over receiver intervals."""
from collections import defaultdict, Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from archive import audit_columns


def tables(path):
    tags, _, utc, lengths, codes, _ = audit_columns(path)
    records = defaultdict(list)
    for tag, x, d, code in zip(tags, utc, lengths, codes):
        records[tag.decode()].append((round(float(x), 5), float(d), code))
    result = {}
    for tag, seq in records.items():
        seq.sort()
        edges = []
        for x, d, code in seq:
            if code == b"RC" and d > 0:
                edges.extend([(x, -1), (round(x+d, 5), 1)])
        runs = []
        count = 0
        for x, change in sorted(edges):
            if not count:
                begin = x
            count -= change
            if not count:
                runs.append((begin, x))
        result[tag] = (seq[0][0], seq[-1][0], runs,
                       [x for x, _, c in seq if c == b"SC"],
                       [x for x, _, c in seq if c == b"BUZZ"])
    return result


def count(data):
    annotations = Counter()
    rows = []
    for group in ("05_199a 05_199b 05_199c", "17_182a 17_182b", "17_186a 17_186b",
                  "19_241a 19_241b", "19_244a 19_245a", "19_255b 19_255c", "19_259a 19_259b"):
        tags = ["sw"+x for x in group.split()]
        for b in tags:
            left, right, rc, sc, buzz = data[b]
            triggers = []
            for a in set(tags)-{b}:
                lo, hi, _, clicks, _ = data[a]
                for i, t in enumerate(clicks, 1):
                    if i > 1 and t-clicks[i-2] <= 60:
                        continue
                    if max(lo, left)+60 <= t <= min(hi, right)-15:
                        triggers.append((t, a, i))
            triggers.sort()
            for j, (x, y) in enumerate(rc):
                found = [c for c in triggers if x+15 <= c[0] < y]
                if not found or len(found) > 1 and found[1][0] == found[0][0]:
                    continue
                t, a, i = found[0]
                lo, _, _, clicks, _ = data[a]
                choices = []
                for k, (u, v) in enumerate(rc[:j]):
                    c = u+(t-x)
                    if c >= max(lo, left)+60 and c < v and c+15 < t:
                        if all(z < c-60 or z > c+15 for z in sc+clicks):
                            choices.append((k, c, v))
                if not choices:
                    continue
                k, c, v = max(choices)
                rows.append((a[-4:], b[-4:], i, j+1, k+1, int(y <= t+15), int(v <= c+15)))
                for side, start, end in (("cue", t, y), ("control", c, v)):
                    if end <= start+15:
                        near = any(abs(z-end) <= 1 for z in buzz)
                        annotations[side, near] += 1
                        if group.startswith("05"):
                            annotations["199-"+side, near] += 1
    return rows, annotations


if __name__ == "__main__":
    rows, annotations = count(tables(sys.argv[1]))
    expected = []
    for line in Path(__file__).with_name("output.txt").read_text().splitlines():
        if line.startswith("case "):
            a, b, *nums = line.split()[-7:]
            expected.append((a, b, *map(int, nums)))
    print(len(rows), sum(r[-2] for r in rows), sum(r[-1] for r in rows))
    assert sorted(rows) == sorted(expected), set(rows)^set(expected)
    for name in ("cue", "control", "199-cue", "199-control"):
        print(name, "buzz within 1 s / ends", annotations[name, True], "/",
              annotations[name, True]+annotations[name, False])
    print("verified every primary case and control")
