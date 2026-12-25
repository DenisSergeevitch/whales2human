"""Search the plan text given to each blind calculator for target numbers.

Usage: python3 -I experiments/plan-only/packets.py
Run from the root of a full clone. Prints every match with its context.
"""
import csv
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).parent


def rows(name):
    with open(HERE / name, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


plans = {r["rank"]: r["plan"] for r in rows("sample.csv")}
targets = rows("targets.csv")
for packet in rows("packets.csv"):
    rank, commit = packet["rank"], packet["supplied_commit"]
    text = subprocess.run(["git", "show", f"{commit}:{plans[rank]}"], check=True,
                          capture_output=True, text=True).stdout
    text = re.sub(r"\s+", " ", re.sub(r"(?<=\d),(?=\d{3})", "", text))
    print(f"{rank:>2}  {commit}  {plans[rank]}")
    for target in targets:
        if target["rank"] != rank or target["kind"] == "verdict":
            continue
        for value in set(target["published"].split()):
            digits = value.lstrip("-")
            if len(digits.replace(".", "").lstrip("0")) < 2:
                continue
            for m in re.finditer(rf"(?<![\d.])0?{re.escape(digits)}(?!\d)", text):
                print(f"      {target['quantity']} {value}: "
                      f"...{text[max(0, m.start() - 45):m.end() + 30]}...")
