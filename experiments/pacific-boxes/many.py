"""made.py twelve times for each depth of the four places: whales found, errors, trains that belong to nobody.

    python3 many.py [CLOCK ERROR us] [NOISE]"""
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

late, noise = (sys.argv[1:] + ["300", "1"][len(sys.argv) - 1:])[:2]
print(f"clock errors up to {late} us, noise {noise}")
for depth in ("641", "1314", "2195", "2657"):
    with ThreadPoolExecutor(4) as pool:
        out = list(pool.map(lambda s: subprocess.run([sys.executable, "made.py", str(s), depth, late, noise], capture_output=True, text=True, check=True).stdout, range(1, 13)))
    course, ratio, speed, clock, lost, extra = [], [], [], [], 0, 0
    for o in out:
        for line in o.splitlines():
            if line.startswith("late"):
                a, b = (np.array([float(x) for x in q.split()]) for q in re.findall(r"\[([^\]]*)\]", line)[:2])
                clock += list(abs(a - b))
            elif line.startswith("made"):
                m = re.search(r"([\d.]+) m/s to\s+(\d+)\s+found: \d+ clicks, off by \d+ m, range x([\d.]+), depth \d+, ([\d.]+) m/s to (\d+)", line)
                if m:
                    v0, c0, r, v1, c1 = map(float, m.groups())
                    course.append(abs((c1 - c0 + 180) % 360 - 180)), ratio.append(abs(r - 1)), speed.append(abs(v1 - v0))
                else:
                    lost += 1
            elif "nobody" in line:
                extra += int(line.split()[0])
    f = lambda x: "%.3g, largest %.3g" % (np.median(x), max(x)) if x else "none"
    print(f"{depth} m: {len(course)} of {len(course) + lost} whales found, {extra} trains of nobody | course error {f(course)} deg | range error {f(ratio)} | speed error {f(speed)} m/s | clocks {f(clock)} us", flush=True)
