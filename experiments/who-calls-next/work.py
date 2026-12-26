#!/usr/bin/env python3
"""Puts the programs and lists together that this test runs.

    python3 work.py WORK        fills the folder WORK. Then run everything there

The reader comes from ../deep-callers. The finder of echoes, who.py, is the one of T-2975. seeds.csv: the times of the calls that copies at 10 kHz had shown (../pacific-fast-start/calls.csv) at every recorder of recorders.csv, and the calls of the practice recorder of ../deep-callers (practice.csv).
"""
import csv, pathlib, shutil, sys

HERE = pathlib.Path(__file__).resolve().parent; work = pathlib.Path(sys.argv[1]); work.mkdir(parents=True, exist_ok=True)
for p in ("deep-callers/whale.py", "deep-callers/rests.py", "gulf-fast-start/cards.py", "gulf-fast-start/score.py", "deep-callers/deployments.csv"): shutil.copy(HERE.parent / p, work / pathlib.Path(p).name)
for p, name in (("deep-callers/whole.csv", "read-before.csv"), ("deep-callers/samoa/whole.csv", "read-before-samoa.csv"), ("gulf-fast-start/calls.csv", "gulf-echoes-1.csv"), ("gulf-fast-start/whole.csv", "gulf-echoes-2.csv")): shutil.copy(HERE.parent / p, work / name)
for n in ("hawaii-codas.csv", "hawaii-codas-encounters.csv", "hawaii-codas-minutes.csv", "hawaii-codas.md5", "beat-clicks.md5", "far-groups.sha256"): shutil.copy(HERE.parent / n, work / n)
for p in [*HERE.glob("*.py"), *HERE.glob("*.csv")]: shutil.copy(p, work / p.name)
with open(work / "samoa-looks.csv", "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow(["deployment", "call", "eye"]); W.writerows(("amsam_a_01", r["call"], r["eye"]) for r in csv.DictReader(open(HERE.parent / "deep-callers" / "samoa" / "whole-looks.csv")))
name = {r["recorder"]: r["deployment"] for r in csv.DictReader(open(HERE / "recorders.csv"))}; S = [(name[r["recorder"]], r["utc"]) for r in csv.DictReader(open(HERE.parent / "pacific-fast-start" / "calls.csv")) if r["recorder"] in name] + [(r["deployment"], r["clock"]) for r in csv.DictReader(open(HERE / "practice.csv"))]
with open(work / "seeds.csv", "w", newline="") as f: W = csv.writer(f, lineterminator="\n"); W.writerow(["deployment", "clock"]); W.writerows(S)
print(len(S), "seeds,", len(list(work.glob("*.py"))), "programs in", work)
