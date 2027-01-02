"""Replay both comparisons in a private working directory. See plan.md."""
import json
from pathlib import Path
import sys

import numpy as np

ROOT = Path.cwd()
from cohort import build, write_csv
from composition import audit
from model import Fit, decision, group_summary, interval, shifts


def main():
    all_pairs, primary, variants, summary = build()
    results, bydate = [], []
    for label, rows, flag, spec in variants:
        f = Fit(rows,flag,spec)
        loo = f.leave("date",flag,spec)
        results.append(dict(test=label, **f.brief(), **interval(f,loo)))
        bydate.extend(dict(test=label,**r) for r in loo)
    write_csv("estimates.csv",results)
    write_csv("by_date.csv",bydate)
    f = Fit(primary)
    loo = f.leave("date")
    if len(primary):
        write_csv("by_name.csv",f.leave("name"))
    groups = group_summary(primary,"x")
    if groups:
        write_csv("groups.csv",groups)
    control = shifts(f)
    se = interval(f,loo)
    separate = next(r["beta"] for r in results if r["test"]=="disjoint")
    verdict = decision(f,se,control["p"],loo,separate)
    exposures = []
    for val in (1,0):
        for old in (1,0):
            sub = [r for r in primary if r["x"]==val and r["old"]==old]
            exposures.append(dict(x=val,old=old,n=len(sub),overlap_B=sum(r["ov_b"] for r in sub),
                                  later_start=sum(r["late"] for r in sub)))
    write_csv("window_crosswalk.csv",exposures)
    summary.update(python=sys.version.split()[0], numpy=np.__version__, main=f.brief()|se,
                   unique_codas=len({r[k] for r in primary for k in ("a","b")}),
                   tags=len({r["tag"] for r in primary}), names=len({r["name"] for r in primary}),
                   groups=groups, shifts=control, verdict=verdict, composition=audit(all_pairs))
    output = json.dumps(summary, indent=2, allow_nan=False)
    (ROOT/"result.json").write_text(output+"\n",encoding="utf-8",newline="\n")
    return summary
