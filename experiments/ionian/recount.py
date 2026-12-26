"""Recount from the three small tables alone, without importing the image reader."""

import csv
from collections import defaultdict
from datetime import datetime, timedelta
from decimal import Decimal
from itertools import combinations, product
from pathlib import Path


def rows(table):
    with Path(__file__).with_name(table+".csv").open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def check(actual, expected):
    if actual != expected:
        raise ValueError((actual, expected))


def options(row, chart=False):
    # Units of 0.00005 ms. Error 1001 units per delay.
    if int(row["count"]) < 50:
        return set()
    values = [int(Decimal(x)*20000) for x, hit in
              zip(row["energy"].split(), row["fig7"].split(), strict=True)
              if 2 <= Decimal(x) <= 10 and (not chart or hit == "1")]
    return {(x, y) for x, y in combinations(sorted(values), 2)
            if y-x >= 8002 and all(abs(y-q*x) > 1001*(q+1) for q in (2, 3, 4, 5))}


def agree(views, chart=False):
    return bool(views) and any(
        all(max(group)-min(group) <= 2002 for group in zip(*trial))
        for trial in product(*(options(v, chart) for v in views)))


def main():
    clocks = defaultdict(list)
    for r in rows("labels"):
        check(int(bool(options(r))), int(r["pair"]))
        clocks[datetime.fromisoformat(r["start"])].append(r)
    days = rows("days")
    for day in days:
        subset = [g for t, g in clocks.items() if t.date().isoformat() == day["date"]]
        check(sum(any(options(r) for r in g) for g in subset), int(day["any_pair"] or 0))
        check(sum(agree(g) for g in subset), int(day["all_agree"] or 0))
    for field in ("starts", "plotted", "any_energy", "any_pair", "all_agree",
                  "both_agree", "paired", "same_trace"):
        print(field, sum(int(day[field] or 0) for day in days))
    for t, group in sorted(clocks.items()):
        if {r["family"] for r in group} == {"2", "3"} and agree(group):
            print(t.isoformat(), "both delays on chart", agree(group, True))
    scenarios = rows("scenarios")
    check(len({(s["aug"], s["oct_first"], s["oct_last"], s["offset"])
               for s in scenarios}), 30)
    for s in scenarios:
        shift = timedelta(hours=int(s["offset"]))
        hours = [(8, 11, int(s["aug"])), (10, 14, int(s["oct_first"])),
                 (10, 14, int(s["oct_last"])), (10, 8, 16), (8, 9, 8),
                 (8, 9, 9), (8, 9, 10), (8, 30, 11)]
        groups = [clocks.get(datetime(2005, *h)+shift, []) for h in hours]
        for name, subset in (("two", groups[:3]), ("other", groups[3:])):
            for what, fn in (("found", bool), ("any", lambda g: any(map(options, g))),
                             ("every", lambda g: bool(g) and all(map(options, g))),
                             ("agree", agree)):
                check(sum(fn(g) for g in subset), int(s[name+"_"+what]))
        check(int(agree(groups[0])), int(s["aug_agree"]))
        check(sum(map(agree, groups[1:3])), int(s["oct_agree"]))
        if s["offset"] == "0":
            print(s["aug"], s["oct_first"], s["oct_last"], "two any/agree",
                  s["two_any"], s["two_agree"], "other", s["other_any"], s["other_agree"])
    print(len(scenarios), "clock scenarios agree")


if __name__ == "__main__":
    main()
