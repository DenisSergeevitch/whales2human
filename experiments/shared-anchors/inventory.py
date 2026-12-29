"""Independent reconstruction using raw pair positions, then direct comparison."""

from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal as D
from itertools import combinations
from pathlib import Path
import csv
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import anchors
from frontier import Run


def table(path):
    with path.open(encoding="utf-8-sig", newline="") as src:
        head, *values = csv.reader(src)
    return {i: dict(zip(head, line, strict=True)) for i, line in enumerate(values, 2)}


def initialize(path):
    marks = table(path)
    logs = defaultdict(list)
    for i, x in marks.items():
        s = x["Date"].strip().replace("/", "-").replace("מרץ", "3").replace("מאי", "5")
        x["date"] = datetime.strptime(s, "%d-%m-%Y").date()
        x["start"] = D(x["TsTo"])
        x["claim"] = D(x["Focal"].strip() or -1)
        n = D(x["nClicks"] or 0)
        duration = D(x["Duration"] or 0)
        ok = duration > 0 and n%1 == 0 and 3 <= n <= 41
        if ok:
            intervals = [D(x["ICI"+str(j)] or 0) for j in range(1, int(n))]
            ok = min(intervals) >= D(".015")
            x["finish"] = x["start"]+max(duration, sum(intervals))
        x["quality"] = ok and x["claim"] in (0, 1)
        logs[x["date"], x["Tag"].strip()].append(i)
    for lines in logs.values():
        lines.sort(key=lambda i: (marks[i]["start"], i))
        t = Counter(marks[i]["start"] for i in lines)
        for i in lines:
            x = marks[i]
            x["quality"] &= t[x["start"]] == 1
            x["block"] = x["REC"].strip(), x["Bout"].strip()
            x["quality"] &= all(x["block"])
    tags = {x["Tag"].strip() for x in marks.values()}
    late = []
    for tag in tags:
        all_tag = [i for i, x in marks.items() if x["Tag"].strip() == tag]
        later = [i for i in all_tag if marks[i]["start"] >= 30625]
        if (sum(marks[i]["claim"] == 1 for i in all_tag) == 50 and
                sum(marks[i]["claim"] == 1 for i in later) == 25 and
                sum(marks[i]["claim"] == 0 for i in later) == 34):
            late.extend(i for i in later if marks[i]["claim"] == 1)
    assert len(late) == 25
    links = defaultdict(list)
    for x in table(HERE.parents[1]/"tools"/"coda-pairs.csv").values():
        if x["table"] != "S19A":
            continue
        i, j = sorted((int(x["line"]), int(x["other_line"])), key=lambda a: marks[a]["Tag"])
        key = marks[i]["date"], marks[i]["Tag"].strip(), marks[j]["Tag"].strip()
        links[key].append((i, j, int(x["usual_rule"]), int(x["part"]), x["click_twice"].strip()))
    return marks, logs, links, set(late)


def recover(data, mode):
    m, logs, registry, late = data

    def valid(i):
        d = m[i]["date"]
        exclude = ([] if mode == "clock_days" else [78, 91])+([61] if mode == "omit_day" else [])
        return (m[i]["quality"] and (mode == "restore" or i not in late)
                and (d.year != 2015 or int(d.strftime("%j")) not in exclude))

    days = defaultdict(list)
    for (d, a, b), links in registry.items():
        endpoints = Counter(i for link in links for i in link[:2])
        good = [(i, j) for i, j, usual, part, twice in links
                if not part and not twice and (mode != "usual" or usual)
                and valid(i) and valid(j) and endpoints[i] == endpoints[j] == 1]
        days[d].append((-len(good), a, b, good, set(endpoints)))
    answer = {}
    audit = Counter()
    for d, options in days.items():
        _, a, b, good, paired = min(options)
        sides = logs[d, a], logs[d, b]
        positions = {i: k for side in sides for k, i in enumerate(side)}
        ordered = sorted(good, key=lambda g: positions[g[0]])
        kept = []
        for x, y in combinations(ordered, 2):
            if positions[x[1]] >= positions[y[1]]:
                continue
            segments = [v[positions[p]:positions[q]+1] for v, p, q in zip(sides, x, y)]
            if any(set(g[1:-1]) & paired for g in segments):
                continue
            audit["neighbors"] += 1
            mixed = sum(map(len, segments)) > 4
            audit["with_interior"] += mixed
            if any(any(not valid(i) for i in g) or len({m[i]["block"] for i in g}) != 1
                   for g in segments):
                continue
            audit["same_block_with_interior"] += mixed
            if mode != "start_order" and any(
                    m[i]["finish"]+D(".001") >= m[j]["start"]
                    for g in segments for i, j in combinations(g, 2) if i == g[0] or j == g[-1]):
                continue
            if mode == "no_conflict" and any(sum(m[i]["claim"] for i in v) == 2 for v in (x, y)):
                continue
            if mode == "no_overlap" and any(m[i]["finish"] >= m[j]["start"] for g in segments
                    for i, j in combinations(g, 2) if m[i]["claim"] == m[j]["claim"] == 1):
                continue
            gap = tuple(tuple((s+1)*int(m[i]["claim"]) for i in g[1:-1])
                        for s, g in enumerate(segments))
            kept.append((x, y, gap))
        runs = []
        previous = None
        for x, y, gap in kept:
            if x != previous:
                runs.append(([x], []))
            runs[-1][0].append(y)
            runs[-1][1].append(gap)
            previous = y
        answer[d] = [Run(tuple(int(m[i]["claim"]+2*m[j]["claim"]) for i, j in chain),
                         tuple(gaps)) for chain, gaps in runs]
    return answer, audit


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    source = Path(sys.argv[1])
    panel = anchors.Sample(source)
    raw = initialize(source)
    for name in anchors.VARIANTS:
        direct, status = recover(raw, name)
        expected = panel.runs(name)[0]
        assert direct == expected
        print(name, "same runs and interior claims", *sorted(status.items()))
