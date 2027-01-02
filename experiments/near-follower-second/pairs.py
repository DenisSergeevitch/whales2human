"""The two trial files, compared once more by a few lines of other code.

By the supervisor of the run, after compare.txt was read. It does not import second.py. It reads
the published trial of T-5622 and the trial of the second program, pairs every cell line and
every verdict line by its key, and applies the band of the plan: for counts k and k2 of 400,
se = sqrt((k*(400-k) + k2*(400-k2)) / 400), and the pair agrees when |k2 - k| <= max(4, 3.3*se).
The "as scored" lines of beside.txt are not read here.

    python3 -I -B experiments/near-follower-second/pairs.py | diff experiments/near-follower-second/pairs.txt -
"""
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def cells(path):
    out, key = {}, None
    for line in path.read_text().splitlines():
        m = re.match(r"cut (\d+) layout (\d+) days (\d+) error (\S+) world (\S+) truth (\S+) cover (\d+)/400", line)
        if m:
            key = m.groups()[:5]
            out[key + ("truth",)] = m.group(6)
            out[key + ("cover",)] = int(m.group(7))
            continue
        m = re.match(r"share (\S+) still (\d+)/400 cannot (\d+)/400 hidden (\d+)/400", line)
        if m and key:
            for name, value in zip(("still", "cannot", "hidden"), m.groups()[1:]):
                out[key + (m.group(1), name)] = int(value)
    return out


first = cells(ROOT / "near-follower" / "trial.txt")
second = cells(ROOT / "near-follower-second" / "trial.txt")
assert set(first) == set(second), "the two files do not print the same cells"
truths = [k for k in first if k[-1] == "truth"]
counts = sorted(k for k in first if k[-1] != "truth")
far, differ = (0.0, None), []
for k in counts:
    a, b = first[k], second[k]
    se = math.sqrt((a * (400 - a) + b * (400 - b)) / 400)
    if abs(b - a) > max(4.0, 3.3 * se):
        differ.append(k)
    if se and abs(b - a) / se > far[0]:
        far = (abs(b - a) / se, k)
print(f"truths compared {len(truths)} not the same {sum(first[k] != second[k] for k in truths)}")
print(f"counts compared {len(counts)} outside the band {len(differ)}")
print(f"largest distance {far[0]:.2f} standard errors: {' '.join(far[1])} published {first[far[1]]} second {second[far[1]]}")
for k in differ:
    print("DIFFERS", " ".join(k), first[k], second[k])
