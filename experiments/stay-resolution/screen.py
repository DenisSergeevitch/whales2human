"""Assess the original #325 decision conditions without reading outcomes."""
import csv
import sys
from datetime import date
from itertools import chain
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from resolution import capacity, guard


def read(stream):
    reader = csv.DictReader(stream)
    if reader.fieldnames != ["date", "recipient_tag", "descending", "cases", "fast"]:
        raise ValueError("Expected date,recipient_tag,descending,cases,fast")
    rows, labels, seen = {}, {}, set()
    for r in reader:
        day = date.fromisoformat(r["date"])
        tag = r["recipient_tag"].strip()
        d, n, f = [int(r[k]) for k in ("descending", "cases", "fast")]
        if not tag or d not in (0, 1) or not 0 <= f <= n or n < 1:
            raise ValueError("Invalid cell counts or labels")
        if labels.setdefault(tag, day) != day:
            raise ValueError("Recipient tag must be deployment-specific and nested in one date")
        if (tag, d) in seen:
            raise ValueError("Duplicate tag and descent cell")
        seen.add((tag, d))
        rows.setdefault(day, []).append((n, f, d))
    if len(rows) < 2:
        raise ValueError("Fewer than two dates, no support")
    return [rows[d] for d in sorted(rows)]


def screen(dates):
    sizes = [sum(n for n, _, _ in d) for d in dates]
    i = sizes.index(max(sizes))
    print("total", sum(sizes), "dates", len(dates), "dominant index (1-based)", i+1)
    for err in (0, 1):
        for name, rows in (("full", dates), ("delete", dates[:i]+dates[i+1:])):
            p, margin = capacity(list(chain.from_iterable(rows)), err)
            print("errors up to", err, name, "worst p", p, "minimum score margin", margin)
        print("passes design screen", guard(dates, err), "all omissions", guard(dates, err, True))
    print("Arithmetic feasibility only. Check eligibility, shared excursions and exchangeability separately.")


if __name__ == "__main__":
    screen(read(sys.stdin))
