"""Independent recount using row masks, integer microseconds and raw pressure."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from datetime import datetime
from itertools import combinations, product
from pathlib import Path

from openpyxl import load_workbook
from scipy.io import loadmat

root = Path(sys.argv[1])
links = Path("tools/coda-pairs.csv")
photos = root / "photos.xlsx"
audio = root / "retagged.csv"
mats = [root / "S06" / f"sw15_078{k}prh10.mat" for k in "abc"]
for file in [photos, audio, links, *mats]:
    if hashlib.sha256(file.read_bytes()).hexdigest() not in Path(__file__).with_name("plan.md").read_text():
        raise ValueError(file.name)


def attendance():
    roster = defaultdict(set)
    book = load_workbook(photos, read_only=True, data_only=True)
    for r in book["Pix"].iter_rows(min_row=2, values_only=True):
        if r[20] not in (5151, 5133, 6070) or not isinstance(r[1], int) or r[1] <= 0:
            continue
        d = datetime(*r[10:13]).strftime("%Y%m%d")
        if "20050101" <= d < "20150319" and d != "20100305":
            for filt in ["all", "DAL"] if r[19] == "DAL" else ["all"]:
                key = d, r[19], r[1]
                roster[filt, "attendance", r[20]].add(key)
                if isinstance(r[2], int) and r[2] > 0:
                    roster[filt, "meet", r[20]].add(key)
                    roster[filt, "cluster", r[20]].add((*key, r[2]))
    book.close()
    for filt in ["DAL", "all"]:
        members = [5151, 5133, 6070]
        tri = set.intersection(*(roster[filt, "meet", i] for i in members))
        print(filt, "trios", len(tri), "without cluster requirement",
              len(set.intersection(*(roster[filt, "attendance", i] for i in members))))
        for x, y in combinations(members, 2):
            common = {kind: roster[filt, kind, x] & roster[filt, kind, y]
                      for kind in ("cluster", "meet", "attendance")}
            together = {k[:3] for k in common["cluster"]}
            print(x, y, "shared clusters, meetings, attendance", len(together),
                  len(common["meet"]), len(common["attendance"]), "in trio", len(together & tri))


attendance()
U = 1_000_000
offset = [0, 1224220_000, 2466840_000]
tag, ticks, own = {}, {}, set()
with audio.open(encoding="utf-8-sig") as src:
    for n, r in enumerate(csv.DictReader(src), 2):
        if r["Tag"] not in ["sw078a", "sw078b", "sw078c"]:
            continue
        k = tag[n] = ord(r["Tag"][-1])-97
        if float(r["Focal"]):
            own.add(n)
        ticks[n] = [round(float(r["TsTo"])*U) + offset[k]]
        for j in range(1, int(float(r["nClicks"]))):
            ticks[n].append(ticks[n][-1] + round(float(r[f"ICI{j}"])*U))
adj = defaultdict(set)
with links.open() as src:
    for r in csv.DictReader(src):
        a, b = int(r["line"]), int(r["other_line"])
        if r["table"] == "S19A" and a in tag:
            adj[a].add(b)
            adj[b].add(a)
seen, groups = set(), []
for n in tag:
    if n in seen:
        continue
    part, stack = set(), [n]
    while stack:
        node = stack.pop()
        part.add(node)
        stack.extend(adj[node]-part)
    seen.update(part)
    t = [ticks[i][0] for i in part]
    if min(t) < 2498*U or max(t) >= 18800*U or max(t)-min(t) > 200000:
        continue
    if len({tag[i] for i in part}) != len(part):
        continue
    if any(len(ticks[i]) < 3 or min(b-a for a, b in zip(ticks[i], ticks[i][1:])) < 15000
           for i in part):
        continue
    groups.append({tag[i]: i for i in part})
print("components by tag mask a=1 b=2 c=4", sorted(Counter(
    sum(1 << k for k in g) for g in groups).items()))

# Raw p here only. Check that the isolated onsets avoid every repair interval.
data = [loadmat(f, variable_names=["p", "fs"], squeeze_me=True) for f in mats]
assert all(d["fs"] == 10 for d in data)


def pressure(k, t, radius=0):
    local = t - offset[k]
    j = local // 100000
    low = j + (local % 100000 != 0) - 10*radius if radius else j
    high = j + 10*radius
    assert low > 22 and high < (355380, 189300, 163460)[k]
    if k < 2:
        assert high < (39980, 35230)[k] or low > (40001, 35286)[k]
    return data[k]["p"][low:high+1]


def lower_bound(t, radius):
    lo = min(pressure(k, t, radius).min() for k in [0, 2])
    gap = lo - pressure(1, t, radius).max()
    return float(gap), float((gap-20)/1550 - 10/1450 - .010)


for k in range(3):
    lone = [g[k] for g in groups if set(g) == {k}]
    others = [x for i in ticks if tag[i] != k for x in ticks[i]]
    wet = [i for i in lone if all(pressure(j, ticks[i][0])[0] >= 2
                                   for j in range(3) if k != j)]
    for subset in [lone, wet]:
        print("single", k, len(subset), "clear", [
            sum(min(abs(x-y+s) for x in ticks[i] for y in others) > tol for i in subset)
            for s, tol in [(0, 200000), (0, 500000), (-30*U, 200000), (30*U, 200000)]])
    if k == 1:
        for i in lone:
            t = ticks[i][0]
            print("line", i, "nearest other click s", round(min(abs(x-t) for x in others)/U, 1),
                  "lower bounds (m, s) at 2 then 30 s",
                  *[(round(d, 1), round(lag, 4)) for d, lag in
                    [lower_bound(t, 2), lower_bound(t, 30)]])


def options(b, a):
    for g in groups:
        if set(g.values()) & own != ({g[a]} if a in g else set()):
            continue
        line = g[b] if b in g else g.get(a, g[min(g)])
        cost = (a not in g) * 2 + (b not in g)
        yield min(g.values()), line, cost


def history(first, starts):
    previous = [x for x in starts if x[0] < first]
    if previous:
        x = max(previous, key=lambda row: row[0])
        if U <= first-x[0] <= 30*U and x[-1] < first-2000:
            return x[0]


for b in range(3):
    x, y = sorted({0, 1, 2}-{b})
    left, right = list(options(b, x)), list(options(b, y))
    starts = [ticks[i] for i in sorted(own) if tag[i] == b]
    actual = [line for _, line, cost in left+right if not cost]
    print("B", b, "observed", actual)
    for line in actual:
        t, _, issue = ticks[line][:3]
        if any(t-2000 <= q <= issue for i in ticks if tag[i] == b and i != line for q in ticks[i]):
            continue
        past = history(t, starts)
        if past is not None:
            moved = [[s if s < issue else s+500*U for s in v] for v in starts]
            assert history(t, moved) == history(t, moved+[[issue]]) == past
            print("only history-qualified line", line, "age", (t-past)/U,
                  "marked target", any(issue < v[0] <= issue+5*U for v in starts))
    for stage in range(4):
        pairs = set()
        close = {}
        for (i, l, u), (j, r, v) in product(left, right):
            if i == j or max(u, v) > stage:
                continue
            key = tuple(sorted((i, j)))
            pairs.add(key)
            a1, a2, a3 = ticks[l][:3]
            c1, c2, c3 = ticks[r][:3]
            if (5*U < abs(a3-c3) <= 180*U and abs(a2-a1-c2+c1) <= 50000
                    and abs(a3-a2-c3+c2) <= 50000):
                rank = u.bit_count()+v.bit_count(), i > j, l, r
                close[key] = min(rank, close.get(key, rank))
        print("stage", stage, "pairs", len(pairs), "rhythm", len(close),
              "by cost", sorted(Counter(v[0] for v in close.values()).items()))
        if stage == 2:
            # Both openings must actually appear on B. Recount all possible
            # senders before assigning any labels to a surviving graph.
            credited = {line for _, line, cost in left+right if not cost}
            usable = {}
            for _, line, cost in left+right:
                if cost & 1:
                    continue
                t, _, issue = ticks[line][:3]
                prior = history(t, starts)
                if prior is None or any(t-2000 <= q <= issue for i in ticks
                                         if tag[i] == b and i != line for q in ticks[i]):
                    continue
                d = pressure(b, t)[0]
                before = pressure(b, t-5*U)[0]
                usable[line] = t-prior, d, (d>before, d<before)
            graph = defaultdict(set)
            for _, _, l, r in close.values():
                if l not in usable or r not in usable:
                    continue
                age, h, direction = usable[l]
                age2, h2, direction2 = usable[r]
                if abs(age-age2) <= 2*U and abs(h-h2) <= 5 and direction == direction2:
                    assert l not in credited and r not in credited
                    graph[l].add(r)
                    graph[r].add(l)
            if graph:
                assert b == 0 and all(not adj[i] for i in graph)
                colors = {}
                extent = 0
                pieces = 0
                for seed in graph:
                    if seed in colors:
                        continue
                    pieces += 1
                    colors[seed] = 1
                    stack = [seed]
                    delta = 0
                    while stack:
                        i = stack.pop()
                        cutoff = ticks[i][2]
                        if any(cutoff < v[0] <= cutoff+5*U for v in starts):
                            delta += colors[i] * len(graph[i])
                        for j in graph[i]:
                            if j not in colors:
                                colors[j] = -colors[i]
                                stack.append(j)
                            assert colors[i] != colors[j]
                    extent += abs(delta)
                print("full graph nodes, edges, labelings and +/- numerator",
                      len(graph), sum(map(len, graph.values()))//2, 2**pieces, extent)
        if stage == 1 and close:
            firsts = {ticks[v[j]][0] for v in close.values() for j in (2, 3)}
            print("distinct projected starts", len(firsts), "first own minus latest projected s",
                  (min(t[0] for t in starts)-max(firsts))/U)
            for shift in (-500000, 0, 500000):
                print("shift", shift/U, "both histories", sum(
                    all(history(ticks[i][0]+shift, starts) is not None for i in (l, r))
                    for _, _, l, r in close.values()))
