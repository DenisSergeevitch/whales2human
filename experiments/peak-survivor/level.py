"""Aggregate singleton outcomes by local train median contrast."""
from collections import defaultdict, Counter
from contextlib import redirect_stdout
import csv
from decimal import Decimal
import io
from pathlib import Path
import runpy
from statistics import mean
import sys

ROOT = Path(__file__).resolve().parents[1]
A = runpy.run_path(str(ROOT / "peak-restarts" / "audit.py"))


def windows():
    folder = ROOT / "who-clicks"
    export = A["Exports"](None, None)
    minutes, _ = A["load"](folder, export)
    levels = {i: Decimal(r["level"]) for i, r in enumerate(A["read"](folder, "voices"), 2)}
    for t, _, event, targets in A["opportunities"](minutes, export):
        rows = list(A["coverage"](t, "M", targets))
        if len({r[1] for r in rows}) != 2:
            continue
        d = levels[event[0]] - levels[event[1]]
        band = "tie" if not d else "small" if abs(d)<3 else "middle" if abs(d)<6 else "large"
        for receiver, arm, left, right in rows:
            single = bool(left) != bool(right)
            hit = int((d > 0) == bool(left)) if single and d else None
            yield A["evening"](t), receiver, arm, event, band, single, hit


def daily(rows):
    by_event = defaultdict(list)
    for night, _, _, event, _, _, hit in rows:
        if hit is not None:
            by_event[night, event].append(hit)
    rates = defaultdict(list)
    for (night, _), hits in by_event.items():
        rates[night].append(mean(hits))
    return {n: mean(v) for n, v in rates.items()}, len(by_event)


def main():
    with redirect_stdout(io.StringIO()):
        data = list(windows())
    assert len({r[3] for r in data}) == 230
    assert Counter(r[2] for r in data) == {"C":270, "W":301}
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow("arm scope ordinal_or_receiver band windows singletons decided correct events nights evening_mean_accuracy".split())
    for arm in "CW":
        sample = [r for r in data if r[2] == arm]
        panels = [("all", "-", sample)]
        for k, n in enumerate(sorted({r[0] for r in data}), 1):
            panels.append(("night", k, [r for r in sample if r[0] == n]))
        for receiver in A["CHANNELS"]:
            panels.append(("receiver", receiver, [r for r in sample if r[1] == receiver]))
        for scope, key, group in panels:
            rates = {}
            for band in ("all", "tie", "small", "middle", "large"):
                rows = [r for r in group if band in ("all", r[4])]
                day, events = daily(rows)
                rates[band] = day
                hits = [r[-1] for r in rows if r[-1] is not None]
                out.writerow([arm, scope, key, band, len(rows), sum(r[-2] for r in rows),
                              len(hits), sum(hits), events, len(day),
                              f"{mean(day.values()):.6f}" if day else ""])
            if scope == "all":
                common = sorted(rates["large"].keys() & rates["small"].keys())
                delta = [rates["large"][n]-rates["small"][n] for n in common]
                omit = [mean(delta[:i]+delta[i+1:]) for i in range(len(delta))] if len(delta)>1 else []
                print(arm, "common nights", len(common), "large-small", mean(delta) if delta else None,
                      "omissions", (min(omit), max(omit)) if omit else None, file=sys.stderr)


if __name__ == "__main__":
    main()
