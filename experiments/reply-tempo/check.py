import csv
import sys
from collections import defaultdict
from statistics import median

tags = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
records = defaultdict(list)
with open(sys.argv[1], newline="") as file:
    source = dict(enumerate(csv.reader(file), 1))
for line, row in source.items():
    if row[0][:6] in tags:
        records[row[0]].append(line)


def onset(i):
    return float(source[i][-1])


def gaps(i):
    return [float(x)*1000 for x in source[i][3:2+int(source[i][1])]]


def stop(i):
    return onset(i)+sum(gaps(i))/1000


def five(i):
    return len(gaps(i)) == 4 and max(gaps(i))/min(gaps(i)) <= 1.6


def pace(i):
    return sum(gaps(i)[1:])/3


found = {}
for lines in records.values():
    lines.sort(key=onset)
    recent = defaultdict(list)
    for j, i in enumerate(lines):
        role = source[i][-2]
        if role == "1" and j and source[lines[j-1]][-2] == "2":
            if len(recent["1"]) >= 2 and len(recent["2"]) >= 2:
                x, y = recent["1"][-2:]
                u, v = recent["2"][-2:]
                if (onset(i)-min(onset(x), onset(u)) <= 30
                        and 0.1 <= onset(i)-stop(v) <= 5
                        and max(stop(x), stop(y), stop(u)) < onset(v)
                        and all(map(five, (x, y, u, v)))):
                    found[i] = (u, x, y, v)
        recent[role].append(i)

assert found == {
    1889: (1886, 1885, 1887, 1888), 1894: (1891, 1890, 1892, 1893),
    1913: (1910, 1909, 1911, 1912)}
assert {r[0][:6] for r in source.values() if r[0][:5] == "sw085"} == {"sw085a"}
errors = []
for b, (older, first, last, a) in found.items():
    same = records[source[b][0]]
    assert five(b) and stop(b) < 34230
    for i in (older, first, last, a, b):
        for k in same:
            if i != k:
                assert onset(i) != onset(k)
                if abs(onset(k)-onset(i)) <= 1 and source[k][-2] != source[i][-2] and len(gaps(k)) == 4:
                    assert max(abs(p-q) for p, q in zip(gaps(i), gaps(k))) >= 2
    context = median(pace(k) for k in same if onset(k) >= onset(b)-30 and stop(k) < onset(b) and five(k))
    residual = pace(b) - .5*pace(last) - .2*(pace(first)+gaps(b)[0]) - .1*context
    delta = (pace(a)-pace(older))*.25
    errors.append((abs(residual), abs(residual-delta), abs(pace(b)-pace(last)), abs(residual+delta)))
averages = [round(sum(column)/3, 6) for column in zip(*errors)]
assert averages == [5.169530, 5.481786, 5.261122, 4.857274]
print(sorted(found), averages)
