"""Descriptive audit after seeing the gains. The final length is future information."""
from decimal import Decimal as D
from pathlib import Path
import runpy
import sys

c = runpy.run_path(str(Path(__file__).with_name("challenge.py")))
early, f = c["early"], c["f"]
root = Path(sys.argv[1])
calls, flags = f["inputs"](root)
sample = f["catalogue"](root)[0]
reader = f["Reader"](sample)
for guard in [25, 100]:
    panel = early["select"](calls, flags, reader, guard)
    differ = []
    for t in panel:
        a, y = calls[t.a], calls[t.line]
        label = reader(a.gaps[:1])
        mid = reader([y.onset-a.onset+D(150-guard)/2000])
        if label == mid:
            continue
        differ.append(t)
        if guard == 100:
            pool = [g[0] for kind, g in sample if kind == label]
            print("Y line, A and Y counts, A1 to Y1, Y1 to A2 ms, class, in class range, full A Y if five",
                  t.line, len(a.times), len(y.times), float(1000*(y.onset-a.onset)),
                  float(1000*(a.times[1]-y.onset)), label,
                  min(pool) <= float(a.gaps[0]) <= max(pool),
                  reader(a.gaps) if len(a.times) == 5 else "outside",
                  reader(y.gaps) if len(y.times) == 5 else "outside")
    for group in [panel, differ]:
        print("n A5 Y5 both", len(group), sum(len(calls[t.a].times) == 5 for t in group),
              sum(len(calls[t.line].times) == 5 for t in group),
              sum(len(calls[t.a].times) == len(calls[t.line].times) == 5 for t in group))
    for five in [True, False]:
        group = [t for t in panel if (len(calls[t.a].times) == 5) == five]
        if len(set(t.day for t in group)) >= 2:
            mid = {t.line: f["flags4"](reader([calls[t.line].onset-calls[t.a].onset
                                              + D(150-guard)/2000])) for t in group}
            c["show"]("five" if five else "other", *c["errors"](group, mid))
        else:
            print("abstain", five)
offsets = [D(r["other_tag_later_s"]) for r in f["rows"](f["ROOT"] / "tools/coda-pairs.csv")
           if r["table"] == "dialogues" and r["tag"] == "sw133a"]
delta = calls[3722].onset - calls[3613].onset
print("May pairs, absolute separation range seconds", len(offsets),
      min(abs(delta-o) for o in offsets), max(abs(delta-o) for o in offsets))
