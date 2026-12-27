"""Apply the frozen lag audit to the C links absent from both choice directions."""
import csv
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import verify
from audit import measure, parent


def omitted(trains):
    choices, funnel = parent.roster(trains)
    used = {(q, t) if trains[q].site == "A" else (t, q) for q, _, t in choices}
    sides = defaultdict(lambda: {"A": [], "B": []})
    for line, t in trains.items():
        if t.middle and not t.echo:
            sides[t.minute][t.site].append(line)
    edges = {(i, j): len(trains[i].middle & trains[j].middle)
             for group in sides.values() for i, j in product(group["A"], group["B"])}
    degree = Counter(v for e, n in edges.items() if n >= 3 for v in e)
    linked = {(i, j) for (i, j), n in edges.items()
              if n >= 8 and degree[i] == degree[j] == 1
              and 2*n >= max(len(trains[i].middle), len(trains[j].middle))}
    parent.require(len(linked) == funnel["C linked"] and used <= linked, "C roster")
    parent.require(used == {(q, t) if trains[q].site == "A" else (t, q)
                            for q, _, t in verify.prior.choices_for_panel(trains)}, "Choice roster")
    return sorted(linked - used)


def main():
    delays = {i: parent.number(r["C"]) for i, r in enumerate(parent.read("who-clicks/delays.csv.gz"), 2)}
    rows = []
    for name, trains in parent.load().items():
        nights = defaultdict(Counter)
        for i, j in omitted(trains):
            x, y = trains[i].local, trains[j].local
            minute = trains[i].minute
            night = datetime.fromtimestamp(minute - 43200, timezone.utc).date().isoformat()
            group = nights[night]
            group["links"] += 1
            row = dict(panel=name, night=night, minute=minute, A=i, B=j, nA=len(x), nB=len(y))
            rows.append(row)
            if min(len(x), len(y)) < 2:
                group["missing"] += 1
                continue
            bridge = None
            if name == "2942" and None not in (delays[i], delays[j]):
                bridge = 10 * (delays[j] - delays[i])
            row.update(measure(x, y, bridge))
            verify.check_pair(x, y, (name, i, j))
            if row["flag"]:
                # Show every winning band after the specific witnessed deletion.
                idx = row["index"]
                side = row["removed"]
                _, fits = verify.sweep(x, y)
                n, spans = fits[side, idx]
                print(name, i, j, "drop", side, idx, "at", (x if side == "A" else y)[idx],
                      "best", n, "intervals", spans, "ticks")
            group["flag"] += row["flag"]
            group["certified"] += row["certified"]
            group["deletions"] += len(x) + len(y)
            group[row["direct"] if name == "2942" else "no delay table"] += 1
        for date, counts in sorted(nights.items()):
            print(name, date, dict(counts))
    writer = csv.DictWriter(sys.stdout, fieldnames=list(dict.fromkeys(k for r in rows for k in r)),
                            lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


if __name__ == "__main__":
    main()
