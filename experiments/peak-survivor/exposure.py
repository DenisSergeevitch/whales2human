"""Aggregate overlap of close-only opportunities with earlier matched panels."""
from collections import Counter, defaultdict, namedtuple
from contextlib import redirect_stdout
import csv
import io
from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
audit = runpy.run_path(str(HERE.parent / "peak-restarts" / "audit.py"))
choose = runpy.run_path(str(HERE / "history.py"))["choose"]
Case = namedtuple("Case", "event site_minute minute block evening")


def collect():
    export = audit["Exports"](None, None)
    minutes, _ = audit["load"](HERE.parent / "who-clicks", export)
    panels = defaultdict(set)
    test = {}
    for t, site, key, targets in audit["opportunities"](minutes, export):
        case = Case(key, (site, t//60), t//60, t//600, audit["evening"](t))
        for mode in "MBSNF":
            rows = list(audit["coverage"](t, mode, targets))
            arms = {r[1] for r in rows}
            if arms == {"C", "W"}:
                panels[mode].add(case)
            if mode != "M" or arms != {"C"}:
                continue
            assert case not in test
            singles = decisions = 0
            for receiver, _, h, k in rows:
                if bool(h) != bool(k):
                    singles += 1
                    query = dict(event=key, trains=minutes[t, site], receiver=receiver,
                                 projections=targets[receiver])
                    decisions += choose(query, -1) is not None
            test[case] = len(rows), singles, decisions
    assert [len(panels[m]) for m in "MBSNF"] == [230,181,172,67,130]
    panels["union"] = set.union(*panels.values())
    return test, panels


def overlap(cases, bank):
    yield "total", cases
    trains = {line for r in bank for line in r.event[:2]}
    yield "train", {q for q in cases if trains.intersection(q.event[:2])}
    for key in Case._fields:
        used = {getattr(r, key) for r in bank}
        yield key, {q for q in cases if getattr(q, key) in used}


def main():
    with redirect_stdout(io.StringIO()):
        test, panels = collect()
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow("panel reference matched_events shared events blocks evenings windows singletons singleton_events decisions decided_events decided_evenings evenings_ge10".split())
    for name, mode, field in [("all","M",None), ("newblock","M","block"),
                              ("newevening","M","evening"), ("unionclean","union","block")]:
        cases = set(test)
        if field:
            cases -= dict(overlap(cases, panels[mode]))[field]
        for label, bank in panels.items():
            for kind, group in overlap(cases, bank):
                single = [q for q in group if test[q][1]]
                decided = [q for q in group if test[q][2]]
                nights = Counter(q.evening for q in decided)
                out.writerow([name, label, len(bank), kind, len(group),
                              len({q.block for q in group}), len({q.evening for q in group}),
                              sum(test[q][0] for q in group), sum(test[q][1] for q in group),
                              len(single), sum(test[q][2] for q in group), len(decided),
                              len(nights), sum(n >= 10 for n in nights.values())])


if __name__ == "__main__":
    main()
