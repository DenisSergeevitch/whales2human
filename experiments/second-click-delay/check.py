"""Recount from A starts, cutting every potential B opening at its own deadline."""
import csv
import runpy
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

import xlrd

method = runpy.run_path(str(Path(__file__).with_name("score.py")))
MS = 1_000_000


def decode(root, records):
    """Separate column reads. Compare to the scorer's verified input, including line IDs."""
    raw = defaultdict(dict)
    with (root / method["CSV"]).open(newline="", encoding="utf-8") as file:
        data = csv.reader(file)
        next(data)
        for i, cells in enumerate(data, 2):
            rec = cells[0][2:], cells[14]
            if rec not in records:
                continue
            marks = [method["ns"](cells[1])]
            for s in cells[16:56]:
                if float(s) > 0 and len(marks) < int(cells[15]):
                    marks.append(marks[-1] + method["ns"](s))
            raw[rec][i] = (int(float(cells[4])), marks)
    for rec in records:
        if "_Coda_" in rec[1]:
            path = root / "S04" / (rec[1] + ".xls")
            sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
            for i in range(1, sheet.nrows):
                times = [method["ns"](c.value) for c in sheet.row(i)[4:] if c.ctype]
                raw[rec][i+1] = (int(sheet.cell_value(i, 1)), times)
        assert raw[rec] == {r.line: (int(r.focal), list(r.marks)) for r in records[rec]}
    return raw


def prefix(data, b, age, entrant):
    t = data[b][1][0]
    # The current row's second mark and any later A are unavailable here.
    visible = {i: (role, [u-t for u in times if u <= t+age])
               for i, (role, times) in data.items() if times[0] <= t+age}
    if len(visible[b][1]) != 1:
        return
    starts = {i for i, (_, v) in visible.items() if v[0] >= 0}
    if starts != ({b} if entrant is None else {b, entrant}):
        return
    if any(abs(u) <= 2*MS for i, (_, v) in visible.items() if i != b for u in v):
        return
    history = sorted((v[0], i) for i, (role, v) in visible.items()
                     if role and -30000*MS <= v[0] < 0)[-3:]
    gaps = sorted(v[1] - v[0] for _, i in history for v in [visible[i][1]]
                  if len(v) > 1 and v[1] < 0)
    if not gaps or len(gaps) != len(history):
        return
    pace = mean(gaps) if len(gaps) < 3 else gaps[1]
    near = Counter(role for role, v in visible.values() if -5000*MS <= v[0] < 0)
    return pace, near[0], near[1]


def recount(data):
    focal = {i: times[0] for i, (role, times) in data.items() if role}
    for a, (role, times) in data.items():
        if role:
            continue
        for b, t in focal.items():
            age = times[0] - t
            if not 25*MS <= age <= 500*MS:
                continue
            x = prefix(data, b, age, a)
            if not x:
                continue
            choices = []
            for j, u in focal.items():
                if j == b or abs(t-u) > 60000*MS:
                    continue
                y = prefix(data, j, age, None)
                if y and 5*x[0] <= 6*y[0] and 5*y[0] <= 6*x[0]:
                    delta = abs(x[1]-y[1]) + abs(x[2]-y[2])
                    choices.append((delta, abs(x[0]-y[0]), abs(t-u), j, y))
            j, y = sorted(choices)[0][-2:] if choices else (None, None)

            def gain(i, p):
                if i is None or len(data[i][1]) < 2:
                    return None
                # Moving the forecast by 10 ms has a clipped linear payoff.
                residual = data[i][1][1] - focal[i] - max(p[0], age)
                return min(10*MS, max(-10*MS, 2*residual - 10*MS))

            yield (b, a), (age, x, j, y, gain(b, x), gain(j, y))


def saving(opening, age):
    if opening and opening.b.gap is not None:
        old, new = method["errors"](opening, age)
        return old - new


def check(root):
    records = defaultdict(list)
    for r in method["read"](root):
        records[r.tag, r.record].append(r)
    raw = decode(root, records)
    for panel, tags in method["PANELS"].items():
        issued, complete = 0, 0
        scores = defaultdict(list)
        for rec, rows in records.items():
            tag = rec[0]
            if tag not in tags:
                continue
            expected = dict(recount(raw[rec]))
            found = {}
            for x, a, y in method["matches"](rows, Counter()):
                age = a.t - x.b.t
                found[x.b.line, a.line] = (age, x[1:], y and y.b.line, y and y[1:],
                                            saving(x, age), saving(y, age))
            assert expected == found, rec
            issued += len(expected)
            for *_, g, c in expected.values():
                if g is not None and c is not None:
                    group = {"100": "097", "134": "133", "143": "140"}.get(tag[:3], tag[:3])
                    scores[group].append((g-c)/MS)
                    complete += 1
        print(panel, "prefixes", issued, "complete", complete, "contrast",
              round(mean(map(mean, scores.values())), 6) if scores else "-")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
