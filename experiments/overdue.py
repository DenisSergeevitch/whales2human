"""W03 exploratory timing audit. Times in milliseconds, CSV header is line 1."""
import csv
import hashlib
import sys
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"


def start(row):
    return Decimal(row["TsTo"]) * 1000


def gaps(row):
    return [Decimal(row[f"ICI{i}"]) * 1000 for i in range(1, 5)]


def split(row):
    a, b, c, d = gaps(row)
    return (int(row["nClicks"]) == 5 and 200 <= a <= 320 and 200 <= b <= 320
            and 100 <= c <= 200 and 100 <= d <= 200 and 5*(a+b) >= 7*(c+d))


def repeats(rows, order, pos):
    """Post hoc necessary-condition check, separate from the original score."""
    first = rows[order[pos]]
    roles = {first["Whale"], rows[order[pos+1]]["Whale"]}

    def timer(role, before):
        k = next(k for k in reversed(order[:before]) if rows[k]["Whale"] == role)
        return max(gaps(rows[k]))

    end = start(first) + 16000
    window = [k for k in order if start(rows[k]) <= end]
    n, used = pos + 2, 0
    while n < len(window) and used < 3:
        i = window[n]
        if n + 1 < len(window):
            j = window[n+1]
            x, y = rows[i], rows[j]
            lag = start(y) - start(x)
            if ({x["Whale"], y["Whale"]} == roles and 0 < lag <= 1500
                    and split(x) and split(y)):
                print("  repeat", i, j, "roles", x["Whale"], y["Whale"], "lag", lag)
                for name, before in [("updated", n), ("fixed", pos)]:
                    limit = timer(x["Whale"], before)
                    print("   ", name, "B1 slack", lag-limit, "A2 slack", gaps(x)[0]-limit)
                n += 2
                used += 1
                continue
        print("  unpaired", i)
        n += 1


def audit(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the S01 dialogues CSV listed in SOURCES.md")
    with path.open(newline="") as f:
        rows = dict(enumerate(csv.DictReader(f), 2))
    with Path(__file__).with_name("paired-starts.csv").open() as f:
        pairs = [p for p in csv.DictReader(f) if p["date"].startswith("2015-")]
    assert len(pairs) == 13
    print("A B prevA lag A2 Bsplit | deadline, slack, alarm (max, first, whole)")
    for p in pairs:
        i, j = int(p["earlier"]), int(p["later"])
        a, b = rows[i], rows[j]
        rec = p["recording"]
        assert a["REC"] == b["REC"] == rec and a["Whale"] != b["Whale"]
        order = sorted((k for k in rows if rows[k]["REC"] == rec),
                       key=lambda k: start(rows[k]))
        pos = order.index(i)
        assert order[pos+1] == j
        prev = next(k for k in reversed(order[:pos]) if rows[k]["Whale"] == a["Whale"])
        old = rows[prev]
        g = gaps(old)
        assert int(old["nClicks"]) >= 5 and 360 <= sum(g) <= 600 and 2*max(g) <= 3*min(g)
        assert Decimal(old["Duration"])*1000 < start(a)-start(old) <= 16000
        lag, second = start(b)-start(a), gaps(a)[0]
        assert 0 < lag <= 1500 and lag == Decimal(p["lag_ms"])
        assert lag-second == Decimal(p["margin_ms"])
        assert (split(a) and split(b)) == bool(int(p["both_split"]))
        print(i, j, prev, lag, second, int(split(b)), end="")
        whole = max(Decimal(old[f"ICI{k}"])*1000 for k in range(1, int(old["nClicks"])))
        for rule, limit in [("max", max(g)), ("first", g[0]), ("whole", whole)]:
            alarm = limit < min(second, lag)
            print(f" | {limit} {lag-limit:+} {int(alarm)}", end="")
            yield rule, p["date"], rec, alarm, split(b)
        print()
        if split(a) and split(b):
            repeats(rows, order, pos)
            print("  max slack less 0/10/25/50 ms:", *(lag-max(g)-x for x in (0, 10, 25, 50)))


def summarize(events):
    blocks = defaultdict(list)
    for _, _, rec, alarm, target in events:
        blocks[rec].append((alarm, target))
    # Each alarm sees each label once over all offsets in its recording.
    expected = sum(sum(a for a, _ in v)*sum(t for _, t in v)/len(v)
                   for v in blocks.values())
    print(f"{sum(a*t for *_, a, t in events)}/{sum(a for *_, a, t in events)} alarms,"
          f" {sum(t for *_, t in events)}/{len(events)} splits, {expected:.3f} expected hits")


if __name__ == "__main__":
    data = list(audit(Path(sys.argv[1])))
    for rule in ("max", "first", "whole"):
        sample = [e for e in data if e[0] == rule]
        for day in sorted({e[1] for e in sample}) + ["all", "without-26"]:
            print(rule, day, end=" ")
            summarize([e for e in sample if day in ("all", e[1])
                       or (day == "without-26" and e[1] != "2015-03-26")])
