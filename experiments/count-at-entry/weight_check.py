"""Independent check via the original floating-clock stream and AM-GM."""
import runpy
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

audit = runpy.run_path(str(Path(__file__).with_name("audit.py")))
calls, _ = audit["parent"]["read"](Path(sys.argv[1]))
sections = defaultdict(list)
for call in calls:
    sections[call.tag, call.section].append(call)
ratios = defaultdict(list)
for (tag, section), rows in sections.items():
    own = sorted((r for r in rows if r.focal), key=lambda r: (r.start, r.row))
    stream = [mark for r in rows for mark in audit["marks"](r)]
    for bet in audit["forecast"](own, stream, 0, Counter()):
        ratio = 1 if not bet.a else (bet.a.label == bet.target)/bet.base
        ratios[audit["day"][tag]].append(ratio)
print(sum(map(len, ratios.values())), mean(map(mean, ratios.values())))
