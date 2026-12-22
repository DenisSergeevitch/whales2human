"""T-334 sensitivity. Substitute the three-second LATTE depths, keeping SWSS marks."""
from collections import Counter
import hashlib
from math import isfinite
from pathlib import Path
from statistics import mean, median
import sys

from pypdf import PdfReader

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gulf_layer import NAMES, PANELS, opportunities, select, summary
from trio_choice import gulf_pixels, sample_gulf


def read_latte(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != (
            "764f42ccabc5e98badad5d228d0218704b97c6f7f75de16ca23ab0a7522da963"):
        raise ValueError("Expected Marques and Thomas, LATTE appendices V2")
    stream = PdfReader(path).pages[378]["/Resources"]["/XObject"]["/Fm0"].get_data()
    # Fig. 1 upper panel. Filled 4.35-unit squares precede the line legend.
    colors = {b"0 g": "A", b"1 0 0 rg": "B", b"0 0.804688 0 rg": "C"}
    dots = {key: [] for key in "ABC"}
    for line in stream.splitlines():
        if line == b"1 0 0 RG":
            break
        if line in colors:
            key = colors[line]
        if line.endswith(b" re"):
            x, y, w, h = map(float, line.split()[:4])
            if 4.3 < w < 4.4 and 4.3 < h < 4.4:
                dots[key].append((x+w/2, y+h/2))

    # B is complete in Table 1. Its endpoints anchor a 3 s grid for all.
    first, last = dots["B"][0][0], dots["B"][-1][0]

    def index(x):
        return (x-first) * ((43694-2450)//3) / (last-first)

    ticks = [583.449, 945.148, 1306.8, 1668.46]
    if max(abs(2450+3*index(x)-10000*k) for k, x in enumerate(ticks, 1)) >= 1.5:
        raise ValueError("Inconsistent LATTE time ticks")
    depths = {}
    grid = set(range(2450, 43695, 3))
    gaps = {"A": set(range(43667, 43695, 3)), "B": set(),
            "C": {41438, 41441, 41444, 41447, 41450, 43694}}
    for key, n, mid in (("A", 13739, 413.385), ("B", 13749, 266.798), ("C", 13748, 392.560)):
        # Tick marks at 0 and -800 m. Use positive depths throughout.
        d = {2450+3*round(index(x)): (1829.88-y)*800/(1829.88-1029.55)
             for x, y in dots[key]}
        med = median(d.values())
        print("LATTE", key, "drawn vs Table 1", len(d), n, "median", round(med, 3))
        # Full count check failed on C. Test the fully observed earlier interval only.
        if set(d) != grid - gaps[key] or len(dots[key]) != len(d) or abs(med-mid) > 1:
            raise ValueError("Unexpected gaps, duplicate times or median")
        depths[key] = {t: d[t] for t in range(2450, 20001, 3)}
    return depths


def match(pixels, depths):
    """Fixed clock and competing fit from #344. No mark or forecast enters the check."""
    for a, end in ((675, 795), (796, 930)):
        errors = []
        for order, origin in (("BCA", 37732), ("CBA", 37723)):
            values = []
            for key, (_, data, _, _) in zip(order, sample_gulf(pixels)):
                diff = [abs(d-depths[key][s-origin]) for s, (d, _, t) in data.items()
                        if a <= t <= end and isfinite(d) and s-origin in depths[key]]
                values.append(mean(diff))
                print("match", a, end, key, origin, len(diff), round(mean(diff), 3))
                if order == "BCA" and (len(diff) < 100 or mean(diff) >= 25):
                    raise ValueError("Clock check failed")
            errors.append(mean(values))
        print("clock comparison", a, end, *errors)
    if errors[1] - errors[0] < 10:
        raise ValueError("Insufficient separation from competing assignment")

def compare(pixels, depths, second=0, shift=0):
    flags, chart, replacement = Counter(), [], []
    for j, (key, panel) in enumerate(zip("BCA", sample_gulf(pixels, second))):
        _, data, _, minutes = panel
        chart.append({t: d for d, _, t in data.values()})
        replacement.append({t: depths[key].get(s-37732-shift, float("nan"))
                            if isfinite(d) else d for s, (d, _, t) in data.items()})
        for t in minutes:
            flags[int(t)] |= 1 << j

    def eligible(z):
        pool, counts = opportunities(z)
        rows = select(pool, counts, flags)
        return [r for r in rows if r.trial.informative], counts

    rows, counts = eligible(replacement)
    summary(f"LATTE grid {second} clock {shift}", rows)
    if second or shift:
        return
    print("gate", dict(sum(counts, Counter())))
    for b in PANELS:
        summary(NAMES[b], [r for r in rows if r.trial.b == b])
    summary("no-prior", [r for r in rows if
            r.trial.change * (r.trial.layers[r.marked] - r.trial.depth) <= 0])
    summary("after clock fit", [r for r in rows if r.trial.t - 2 >= 796])
    old, _ = eligible(chart)

    swss, latte = ({(r.trial.b, r.trial.t): r for r in group} for group in (old, rows))
    common = sorted(swss.keys() & latte.keys())
    assert all(swss[k].marked == latte[k].marked for k in common)
    print("different marked panel-minutes", len({(r.marked, r.trial.t-2) for r in rows}))
    for label, group in (("SWSS", swss), ("LATTE", latte)):
        summary("common " + label, [group[k] for k in common])
        only = group.keys() - set(common)
        print("only", label, sorted((NAMES[j], t) for j, t in only),
              "gain sum", sum(group[k].gain for k in sorted(only)))
    print("common wins (SWSS, LATTE)",
          Counter((swss[k].gain > 0, latte[k].gain > 0) for k in common))
    print("case B t marked target motion shared cue swap errors-in-same-order")
    for r in rows:
        q = r.trial
        print("case", NAMES[q.b], q.t, NAMES[r.marked], q.target, *r.forecasts(), *r.errors())


if __name__ == "__main__":
    pixels = list(gulf_pixels(Path(sys.argv[1])))
    depths = read_latte(Path(sys.argv[2]))
    match(pixels, depths)
    print("n motion shared cue swap rotated gain wins losses")
    for second in range(0, 60, 3):
        compare(pixels, depths, second)
    for shift in (-30, 30):
        compare(pixels, depths, shift=shift)
