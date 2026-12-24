"""Cue-side census run BEFORE the small-caller plan (no movement outcome is read).

Heard-coda (Focal 0) median IPI against each wearer's signature (median IPI of
Focal 1 codas), per tag. This is the census the plan cites; it is committed
unchanged apart from this docstring.

    python3 -I experiments/small_caller_ipi_census.py RETAG.csv
"""
import csv, sys
from collections import defaultdict
import numpy as np

TAGS = {"sw061b","sw078a","sw078b","sw078c","sw085a","sw090a","sw090b","sw091a","sw091b","sw097a",
        "sw100a","sw100b","sw103a","sw106a","sw106b","sw114a","sw114b","sw115b","sw119a","sw119b",
        "sw133a","sw133b","sw134a"}
rows = defaultdict(list)
with open(sys.argv[1], newline="", encoding="utf-8-sig") as fh:
    for r in csv.DictReader(fh):
        if r["Tag"] not in TAGS:
            continue
        ipis = [float(r[f"IPI{k}"]) for k in range(1, 41) if r[f"IPI{k}"] not in ("", "nan", "NaN") and float(r[f"IPI{k}"]) > 0]
        f = r["Focal"]
        f = int(float(f)) if f not in ("", "nan", "NaN") else -1
        rows[r["Tag"]].append((f, float(np.median(ipis)) if ipis else np.nan, r["Name"]))
for tag in sorted(rows):
    v = rows[tag]
    own = np.array([x[1] for x in v if x[0] == 1 and np.isfinite(x[1])])
    oth = np.array([x[1] for x in v if x[0] == 0 and np.isfinite(x[1])])
    nanoth = sum(1 for x in v if x[0] == 0 and not np.isfinite(x[1]))
    sig = np.median(own) if len(own) else np.nan
    if len(oth):
        d = oth - sig
        q = np.percentile(oth, [5, 25, 50, 75, 95])
        print(f"{tag} {v[0][2]:>8} sig={sig:.3f} own={len(own)} heard={len(oth)} nanIPI={nanoth} "
              f"heard q5..95={' '.join(f'{x:.2f}' for x in q)}  d<-0.3:{(d < -0.3).sum()} d<-0.6:{(d < -0.6).sum()} d>+0.3:{(d > 0.3).sum()}")
    else:
        print(f"{tag} sig={sig:.3f} own={len(own)} heard=0")
allh = np.concatenate([[x[1] for x in v if x[0] == 0 and np.isfinite(x[1])] for v in rows.values()])
print("all heard IPI histogram (0.25 ms bins):")
h, e = np.histogram(allh, bins=np.arange(1.0, 6.01, 0.25))
for a, c in zip(e[:-1], h):
    print(f"  {a:.2f} {c}")
