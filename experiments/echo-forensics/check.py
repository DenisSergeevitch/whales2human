"""Recount the published tables of T-3791. Standard library only.

    python3 -I experiments/echo-forensics/check.py"""
import csv
import random
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
calls = [r for r in csv.DictReader(open(HERE / "calls-with-echo.csv")) if r["delay_ms"]]
sums = list(csv.DictReader(open(HERE / "collections.csv")))
fair = [r for r in sums if int(r["controls"]) >= 50 and float(r["control_share"]) <= .02]
print("collections that pass the control:", len(fair), "calls:", sum(int(r["tested"]) for r in fair), "| no verdict:", sum(int(r["tested"]) for r in sums if r not in fair))
kinds = {k: sum(r["standing"].startswith(k) for r in calls) for k in ("fixed", "second", "collection failed")}
print("calls tested:", sum(int(r["tested"]) for r in sums), "with an echo by the plan's rule:", kinds["fixed"], "| second rule:", kinds["second"], "| in a collection that failed its control:", kinds["collection failed"])
clips = sorted((int(r["file"][4:]), float(r["delay_ms"])) for r in calls if r["file"].startswith("s07_") and r["collection"] == "Dominica clips")
near = [i for i in range(len(clips) - 1) if clips[i + 1][0] - clips[i][0] <= 3]


def change(d):
    return statistics.median(abs(d[i + 1] - d[i]) for i in near)


delays = [d for _, d in clips]
seen, dice = change(delays), random.Random(0)
lot = [change(dice.sample(delays, len(delays))) for _ in range(20000)]
print(f"neighbouring clips: {len(near)} pairs, change {seen} ms, shuffled {statistics.median(lot)} ms, p {(1 + sum(v <= seen for v in lot)) / 20001:.5f}")
