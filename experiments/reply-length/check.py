import csv
import sys
from collections import defaultdict
from statistics import mean


def ticks(x):
    return round(float(x)*10**9)


limits = dict(sw061b=26800, sw078a=35570, sw085a=34230, sw090b=32455,
              sw106a=30625, sw106b=32145, sw114b=23360, sw119a=33440, sw119b=31590)
selected = 'sw106a sw114b sw119a sw061b sw078a sw085a sw090a'.split()
names, starts, ends, roles, gaps = {}, {}, {}, {}, {}
records = defaultdict(list)
with open(sys.argv[1], newline='') as f:
    for i, row in enumerate(csv.reader(f), 1):
        if row[0][:5] not in [tag[:5] for tag in selected]:
            continue
        t = ticks(row[-1])
        intervals = list(map(ticks, row[3:int(row[1])+2]))
        if t+sum(intervals) >= ticks(limits.get(row[0][:6], 1000000)):
            continue
        names[i], starts[i], ends[i], roles[i], gaps[i] = row[0], t, t+sum(intervals), int(row[-2]), intervals
        records[row[0]].append(i)


def ambiguous(b):
    return any(names[j][:5] == names[b][:5] and names[j][:6] != names[b][:6]
               and roles[j] == 1 and len(gaps[j]) == len(gaps[b])
               and max(map(lambda p: abs(p[0]-p[1]), zip(gaps[j], gaps[b])), default=0) < ticks(.002)
               for j in names)


found = set()
for b in names:
    if names[b][:6] not in selected or roles[b] != 1:
        continue
    group = records[names[b]]
    earlier = [j for j in group if starts[j] < starts[b]]
    if not earlier or any(starts[b] <= starts[j] <= ends[b] for j in group if j != b):
        continue
    a = max(earlier, key=starts.get)
    if roles[a] == 1 or len(gaps[a]) < 2 or ends[a] >= starts[b]:
        continue
    delay = starts[b]-starts[a]-sum(gaps[a][:2])
    if not ticks(.1) < delay <= ticks(5):
        continue
    if any(ends[j]+ticks(.01) >= starts[a] for j in earlier if j != a):
        continue
    previous = [j for j in earlier if roles[j] == 1 and starts[j] >= starts[a]-ticks(10)]
    if previous:
        p = max(previous, key=starts.get)
        if sum(starts[j] == starts[p] for j in group) == 1 and not ambiguous(p) and not ambiguous(b):
            found.add((p, a, b))

reported = []
with open(sys.argv[2]) as f:
    for line in f:
        if line.startswith('turn '):
            reported.append(tuple(map(int, line.split()[1:4])))
assert len(reported) == len(found) == 67 and set(reported) == found
errors = defaultdict(list)
for p, a, b in found:
    errors[names[b][:6]].append((len(gaps[p])-len(gaps[b]))**2)
print(len(found), 'verified, repeat MSE', mean(mean(e) for e in errors.values()))
print('cross-REC competing marks', sum(any(names[j][:6] == names[a][:6] and names[j] != names[a]
      and starts[j] <= ends[b] and ends[j] >= starts[p] for j in names) for p, a, b in found))
