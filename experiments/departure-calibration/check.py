"""Recount by direct row selection, float arithmetic and all local pairings."""
import csv
import runpy
from collections import Counter
from math import isclose
from pathlib import Path

here = Path(__file__).resolve().parent
score = runpy.run_path(str(here / "score.py"))
with (here.parent / "t01-listener-events.csv").open() as f:
    rows = []
    for day, tag, line, rec, role, fast, overlap, dup, y, down, _, speed in list(csv.reader(f))[1:]:
        if int(overlap) or int(dup):
            continue
        state = "down" if down == "1" else ("+" if float(speed) > 0 else "-")
        rows.append((day, int(line), state, fast, int(y), (tag, rec, role, state)))
assert len(rows) == 319
assert {r[1] for r in rows if r[4]} == {223, 932, 935, 938, 940}
original = score["read"]()


def close(a, b):
    assert isclose(a, float(b), abs_tol=1e-13), (a, b)


def check(skip, smooth):
    data = [r for r in rows if r[1] not in skip]
    for date in sorted({r[0] for r in data}):
        test = [r for r in data if r[0] == date]
        train = [r for r in data if r[0] != date]
        sample = [r for r in original if int(r["dialogue_row"]) not in skip]
        held = [r for r in sample if r["date"] == date]
        fit = [r for r in sample if r["date"] != date]
        predict = score["forecast"]
        actual = list(predict(fit, held, smooth))
        flipped = list(predict(fit, [dict(r, y=1-r["y"], departed=str(1-r["y"]))
                                     for r in held], smooth))
        probs = []
        for i, (_, line, state, fast, y, _) in enumerate(test):
            rates = []
            for block in (train, [r for r in train if r[2] == state],
                          [r for r in train if r[2:4] == (state, fast)]):
                if block:
                    rates.append((sum(r[4] for r in block)+smooth/2)/(len(block)+smooth))
                else:
                    rates.append(rates[-1])
            q, h, a = rates
            for key, value in zip(("Q", "H", "A", "half", "blend", "zero"),
                                  (q, h, a, h/2, (h+q)/2, 0)):
                close(value, actual[i][key])
                close(value, flipped[i][key])
            probs.append(a)
        n = len(test)
        loss = sum((p-r[4])**2 for p, r in zip(probs, test))/n
        close(loss, score["measures"](actual, "A")[0])
        counts = Counter(r[2:4] for r in test)
        hits = Counter(r[2:4] for r in test if r[4])
        conditional = sum((p-hits[r[2:4]]/counts[r[2:4]])**2 for p, r in zip(probs, test))/n
        close(conditional, score["measures"](actual, "A")[2])
        for keys in [(), ("tag", "rec", "whale", "state")]:
            expected = 0
            for row in test:
                pool = [p for p, r in zip(probs, test) if not keys or r[5] == row[5]]
                expected += sum((p-row[4])**2 for p in pool)/len(pool)
            close(expected/n-loss, score["shuffle"](actual, *keys)[0])


for skip in [set(), {932, 935, 938, 940}, {935, 938, 940}]:
    for prior in (0, 1):
        check(skip, prior)
toy = [{"A": 1, "y": 1}, {"A": 0, "y": 0}]
close(0.5, score["shuffle"](toy)[0])
print("36 date folds agree, held labels inverted, toy shuffle gain 0.5")
