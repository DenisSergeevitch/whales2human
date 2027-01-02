"""One bit from the original narrow cutoff. Same coefficients as the wide test."""
from pathlib import Path
import runpy
import sys
import numpy as np

s = runpy.run_path(str(Path(__file__).with_name("score.py")))
m, D, reader = s["m"], s["D"], s["READER"]


def audit(row, calls, root):
    a, y, lag, x, g = row
    cuts = [hi for lo, hi, c in s["regions"]()[:-1]]
    print(a.file, a.line, y.line, "roles", a.role, y.role, "A gaps", x[-3],
          "after onset ms", float(1000*(g-lag)), "100 ms before Y2", y.t[1]-a.t[1] >= D(".1"))
    for name, dt in [("measured", g-lag), ("middle", D(".0625")),
                     ("early", D(".025")), ("late", D(".0875"))]:
        v = float(lag+dt)
        boundary = min(cuts, key=lambda b: abs(b-v))
        valid = v >= .015 and (x[-3] < 2 or a.t[2]-y.t[0]-dt >= D(".015"))
        print(name, "gap minus nearest boundary ms", f"{1000*(v-boundary):.4f}", "feasible", valid)
    if a.file.startswith("sw103a"):
        r = list(m["table"](root/"retag.csv"))
        aa, yy = [r[c.line-2] for c in (a, y)]
        print("Focal", aa["Focal"], yy["Focal"], "same Bout", aa["Bout"] == yy["Bout"])
        for c in (a, y):
            other = [t for h in calls if h.file == c.file and h.line != c.line for t in h.t]
            print(c.line, "within 2 ms", *[min(abs(v-t) for t in other) <= D(".002") for v in c.t[:2]])


def show(tag, vals):
    print(tag, *(f"{v:.5f}" for v in vals))


def main(root):
    print("errors and ceiling ms: measured class, two bins, shift, measured log, two bins, shift")
    means = {}
    for tag, calls in s["panels"](root).items():
        rows, _ = m["select"](calls, 125, reader)
        scores, changed, late = [], 0, 0
        for row in rows:
            a, y, lag, x, g = row
            measured, possible, actual, _ = s["predict"](row, 125)
            early = g-lag < D(".050")
            late += not early
            mid = lag + (D(".025") if early else D(".0875"))
            coarse, _, proxy, _ = s["predict"]((a, y, lag, x, mid), 125)
            if actual != proxy:
                print("class switch", a.file, a.line, y.line)
                changed += 1
            if len(possible) > 1:
                audit(row, calls, root)
            z = m["answer"](y)
            scores.append([1000*v for j in (2, 4)
                           for v in [abs(measured[j]-z), abs(coarse[j]-z), abs(measured[j]-coarse[j])]])
        print(tag, "n", len(rows), "late", late, "changed", changed)
        if scores:
            means[tag] = np.mean(scores, axis=0)
            show(tag, means[tag])
    for tag in ("140b", "140a"):
        show("with "+tag, np.mean([means[k] for k in ("103a", tag, "143a") if k in means], axis=0))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
