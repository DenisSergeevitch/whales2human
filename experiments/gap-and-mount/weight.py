"""After seeing the common subset, compare weights using the printed date summaries."""
from collections import defaultdict
from pathlib import Path
from statistics import mean

blocks = []
current = {}
for line in Path(__file__).with_name("before.txt").read_text().splitlines():
    if line.startswith("date "):
        _, day, n, rank, *_ = line.split()
        current[day] = int(n), float(rank)
    if " n dates groups " in line and current:
        blocks.append(current)
        current = {}
regular, shared, long_pause = blocks
same_days = {k: regular[k] for k in shared}
print("contrast min_cases n dates groups equal_groups equal_cases")
for name, data in zip(("R/O", "same_dates", "shared_O", "shared_L"),
                      (regular, same_days, shared, long_pause)):
    for minimum in (1, 5):
        groups, cases = defaultdict(list), []
        for date, (n, v) in data.items():
            if n >= minimum:
                groups[{"091": "090", "100": "097"}.get(date, date)].append(v)
                cases.extend([v]*n)
        print(name, minimum, len(cases), sum(map(len, groups.values())), len(groups),
              f"{mean(map(mean, groups.values())):.5f}", f"{mean(cases):.5f}")
