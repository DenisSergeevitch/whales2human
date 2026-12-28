"""Check fourth-click cutoffs and exclusion of the test date from fitting."""

import argparse
from dataclasses import replace
from math import isclose
from pathlib import Path
from runpy import run_path

run = run_path(str(Path(__file__).with_name("run.py")))
issue, source = run["issue"], run["source"]


def boundaries():
    def call(line, start, gap=.25):
        return source["Call"](line, "", "", "", line in (1, 2, 6),
                              start, start + 3 * gap, 4, (gap,) * 3, True)

    i, p = call(1, 0), call(2, 30)
    slow, fast = call(3, 31, .5), call(4, 31.5)
    group = [i, p, slow, fast]
    assert issue(i, p, group)[0] == fast
    assert issue(i, p, group + [call(5, 31.5)])[0] == fast
    assert issue(i, p, group + [call(6, 32.25)]) == "B_already_started"
    assert issue(i, p, [i, p, call(3, 30.75)]) == "no_A"
    assert issue(i, p, [i, p, call(3, 59.25)])[1] == 60
    assert issue(i, p, [i, p, call(3, 59.26)]) == "no_A"
    assert run["span"](call(3, 31, .01499)) is None
    assert isclose(run["span"](call(3, 31, .015)), .045)
    tiny = call(5, 31, .01499)
    assert issue(i, p, group + [tiny])[0] == fast
    assert issue(i, p, group + [tiny], select_first=True) == "invalid_A"
    valid = call(5, 31, .015)
    assert issue(i, p, group + [valid], select_first=True)[0] == valid


def mask(x, t):
    gaps = x.gaps[:3]
    while gaps and x.start + sum(gaps) > t:
        gaps = gaps[:-1]
    return replace(x, gaps=gaps, n=None, end=None, complete=None)


def check(root):
    cases = run["collect"](root)
    calls, _ = source["read"](root)
    groups = run["sections"](calls)
    for x in cases:
        tag = run["DATES"][x.day][1]
        visible = [mask(c, x.t) for c in groups[tag, x.section] if c.start <= x.t]
        own = sorted((c for c in visible if c.focal), key=lambda c: (c.start, c.row))
        i, p = own[-2:]
        a, t, base, costs = issue(i, p, visible)
        assert (i.row, p.row, a.row) == x.lines[:3]
        assert (t, base, costs) == (x.t, x.base, x.costs), x.lines

    scored = [x for x in cases if x.wait is not None]
    predictions, slopes = run["predict"](scored)
    assert (len(cases), len(predictions), len(slopes)) == (209, 182, 7)
    for day in slopes:
        changed = [replace(x, wait=30 - x.wait) if x.day == day else x for x in scored]
        rerun, _ = run["predict"](changed)
        for x in scored:
            if x.day == day:
                assert predictions[x] == rerun[replace(x, wait=30 - x.wait)]
    print(len(cases), "unchanged decisions after masking,", len(predictions),
          "unchanged forecasts after altering their held-out date's waits")

    by_line = {c.row: c for c in calls}
    longer = [x for x in scored if by_line[x.lines[2]].n > 4]
    alternate = run["collect"](root, select_first=True)
    alternate_scored = [x for x in alternate if x.wait is not None]
    assert (len(longer), len(alternate), len(alternate_scored)) == (148, 207, 181)
    for sample, expected in (
        (scored, (2.4486495, 2.3893886, 2.6750291, 2.6304451)),
        (longer, (2.5815223, 2.5232995, 2.7594206, 2.7261082)),
        (alternate_scored, (2.4261235, 2.3585977, 2.6393839, 2.5920047)),
    ):
        pred, _ = run["predict"](sample, run["MODELS"][:4])
        assert len(pred) == len(sample)
        for j, target in enumerate(expected):
            errors = [[abs(row[j] - x.wait) for x, row in pred.items() if x.day == day]
                      for day in run["DATES"]]
            mae = sum(sum(day) / len(day) for day in errors) / len(errors)
            assert isclose(mae, target, abs_tol=1e-7), (len(sample), j, mae)
    print("Verified original and alternative refits on 182, 148 and 181 cases")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    boundaries()
    check(cli.parse_args().root)
