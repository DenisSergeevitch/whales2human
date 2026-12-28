#!/usr/bin/env python3
"""Puts the programs together that this test runs.

    python3 work.py WORK            fills the folder WORK. Then run everything there
    python3 work.py WORK samoa      the same with the tables of round two (samoa/) in place of those of round one
    python3 work.py WORK mended     the same with the tables of the second reading (mended/), for which a fault of the call finder was mended

The programs of ../gulf-fast-start come first, with 200,000 samples a second where 197,368 is written out. The programs and tables of this folder win over them.
"""
import pathlib, shutil, sys

HERE = pathlib.Path(__file__).resolve().parent
work = pathlib.Path(sys.argv[1]); work.mkdir(parents=True, exist_ok=True)
GONE = 'and r["back_rise"] >= RISE and r["back_db"]', 'and r["top"] is not None and r["back_rise"] >= RISE and r["back_db"]'      # score.py: where the recorder wrote noise at full scale (American Samoa) nothing can be read after the clicks
for p in (HERE.parent / "gulf-fast-start").glob("*.py"): (work / p.name).write_text(p.read_text().replace("197368", "200000").replace(*GONE))
for p in [*HERE.glob("*.py"), *HERE.glob("*.csv")]: shutil.copy(p, work / p.name)
for name in ("calls.csv", "recount.csv", "deep.csv"):               # second.py and recount_second.py want the tables of a first round here. There is one round only, so all calls are "new" to them: whole.csv
    (work / name).write_text((HERE.parent / "gulf-fast-start" / name).read_text().split("\n")[0] + "\n")
if sys.argv[2:]:
    for p in work.glob("*.csv"):                                      # nothing of round one may stay, but the list of recorders and the empty tables
        if p.name not in ("deployments.csv", "calls.csv", "recount.csv", "deep.csv"): p.unlink()
    for p in (HERE / sys.argv[2]).glob("*.csv"): shutil.copy(p, work / p.name)
print(len(list(work.glob("*.py"))), "programs in", work)
