"""Conservative rounding intervals for the printed pulses, in microseconds."""
import csv
from decimal import Decimal
from pathlib import Path
from runpy import run_path
import sys

HERE = Path(__file__).resolve().parent


def classify(company, lone):
    if all(abs(x-lone)+10 < 100 for x in company):
        return "guaranteed"
    # Each company permits an open range of lone values. The lone interval
    # itself has positive length, so equality of final bounds cannot pass.
    lower = max(lone-5, max(company)-105)
    upper = min(lone+5, min(company)+105)
    return "ambiguous" if lower < upper else "impossible"


def assess(m, data, roster, item):
    stage, _ = m["assess"](item, data, roster)
    if stage < 6:
        return stage, "unmeasured"
    values = []
    for track in item:
        pool = data[track.recording][0][2]
        linked = m["crosswalk"](roster[track.recording],pool)
        value = Decimal(linked[track.whale]["pulses"])*1000
        assert value % 10 == 0
        values.append(int(value))
    *company, lone = values
    assert (stage==7) == all(abs(x-lone)<100 for x in company)
    result = classify(company,lone)
    assert result=="ambiguous" or (result=="guaranteed")==(stage==7)
    return stage,result


def report(m):
    groups, data = m["collect"]()
    test = set(groups)-{"2022"}
    panels = {g:{g} for g in groups}
    panels["spent"] = test
    for g in sorted(test):
        panels["omit-"+g] = test-{g}
    for idx, unit in enumerate(("edge","case")):
        scores = {g:[assess(m,data,inputs[2],item) for item in inputs[idx]]
                  for g,inputs in groups.items()}
        for panel, keep in panels.items():
            items = [row for g in keep for row in scores[g]]
            yield dict(unit=unit,panel=panel,total=len(items),
                       measured=sum(s>=6 for s,_ in items),
                       printed=sum(s==7 for s,_ in items),
                       guaranteed=sum(r=="guaranteed" for _,r in items),
                       ambiguous_pass=sum(r=="ambiguous" and s==7 for s,r in items),
                       ambiguous_fail=sum(r=="ambiguous" and s==6 for s,r in items),
                       impossible=sum(r=="impossible" for _,r in items),
                       possible=sum(r in ("guaranteed","ambiguous") for _,r in items))


if __name__ == "__main__":
    assert classify([80],0)=="guaranteed"
    assert classify([90],0)==classify([100],0)=="ambiguous"
    assert classify([110],0)==classify([105,-105],0)=="impossible"
    assert classify([100,-100],0)=="ambiguous"
    helper = Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"transfer.py"
    rows = list(report(run_path(str(helper))))
    with (HERE/"round.csv").open("w",newline="") as out:
        writer = csv.DictWriter(out,rows[0].keys(),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
