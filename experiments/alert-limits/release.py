"""Retrospective W02 stop sensitivity. No 090a flag is available."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel import SEC, forecasts, load, panel, score
from steps import certify_reduced

# Reuse only flags from experiments/dive.py on the matching tags.
FLAGS = {"106a": 30655, "114b": 23390, "119a": 33470,
         "061b": 26830, "078a": 35600, "085a": 34260}


def report(path):
    recs = load(path)
    rows, *_ = panel(recs)
    calls = {c.row: c for block in recs.values() for c in block}
    keep = [r for r in rows if r.day not in FLAGS or
            max(calls[i].end for i in r.ids) < (FLAGS[r.day]-30)*SEC]
    print("removed", [r.ids for r in rows if r not in keep])
    for test in (keep, [r for r in keep if r.day != "061b"]):
        print("n, days, flags, scores", len(test), len({r.day for r in test}),
              sum(r.flag for r in test), score(list(forecasts(test))))
    certify_reduced(keep, primary=False)


if __name__ == "__main__":
    report(Path(sys.argv[1]))
