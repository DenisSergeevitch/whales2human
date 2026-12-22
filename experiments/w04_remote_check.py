"""Independent recount for w04_remote.py, written from w04-remote-plan.md.

Usage: python3 -I experiments/w04_remote_check.py REMOTE_DIR
Different structure on purpose: integer milliseconds, explicit tables, its own
duplicate pass and peer search. Prints O, E, n, keys and the frozen verdict.
"""
import hashlib
import sys
from math import log
from pathlib import Path

import xlrd

folder = Path(sys.argv[1])
digests = {}
for line in (Path(__file__).resolve().parent / "paired-opening.sha256").read_text().splitlines():
    d, n = line.split()
    if n.endswith(".xls"):
        digests[n.split("/")[-1]] = d

table = []  # (file, row, times_ms as ints)
for name in sorted(digests):
    raw = (folder / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == digests[name], name
    sh = xlrd.open_workbook(file_contents=raw).sheet_by_index(0)
    for r in range(sh.nrows):
        vals = [v for v in sh.row_values(r) if v != ""]
        table.append((name.replace(".xls", ""), r, [round(v * 1000) for v in vals]))

# duplicates: same click count, all gaps within 2 ms of an earlier kept row
kept, ndup = [], 0
for f, r, t in table:
    g = [b - a for a, b in zip(t, t[1:])]
    same = [kg for _, _, kg in kept if len(kg) == len(g)]
    if any(all(abs(p - q) < 2 for p, q in zip(g, kg)) for kg in same):
        ndup += 1
        continue
    kept.append((f, r, g))
# span of each kept row in ms (added after self-review, for the overlap counts)
span = {}
for f, r, t in table:
    span[f, r] = (t[0], t[-1])
overl = {}
for f, r, g in kept:
    a0, a1 = span[f, r]
    overl[f, r] = any(of == f and (orow != r) and span[of, orow][0] < a1 and a0 < span[of, orow][1]
                      for of, orow, _ in kept)


def key(f):
    return f[:-1] if f[-1].isalpha() else f


def classify(keep):
    sharp, mild = [], []
    for f, r, g in kept:
        if not keep(f, r):
            continue
        if len(g) >= 3 and g[0] >= 220 and g[1] >= 220 and 15 <= g[2] < 160:
            (sharp if 3 * g[2] < (g[0] + g[1]) / 2 else mild).append((f, r, g))
    return sharp, mild


def verdict(keyf, keep):
    sharp, mild = classify(keep)
    O = 0
    E = 0.0
    per = {}
    n = 0
    for f, r, g in sharp:
        cands = []
        for idx, (mf, mr, mg) in enumerate(mild):
            if keyf(mf) != keyf(f):
                continue
            ok = all(max(a, b) / min(a, b) <= 1.15 for a, b in zip(g[:2], mg[:2]))
            if ok:
                cands.append((log(g[0] / mg[0]) ** 2 + log(g[1] / mg[1]) ** 2, idx, len(mg) + 1))
        cands.sort()
        if not cands:
            continue
        near = cands[:3]
        o = int(len(g) + 1 >= 7)
        e = sum(c[2] >= 7 for c in near) / len(near)
        O += o; E += e; n += 1
        p = per.setdefault(keyf(f), [0, 0.0, 0])
        p[0] += o; p[1] += e; p[2] += 1
    up = sum(1 for v in per.values() if v[0] > v[1])
    down = sum(1 for v in per.values() if v[0] < v[1])
    best = max(per, key=lambda k: per[k][0] - per[k][1]) if per else None
    Od = O - per[best][0] if best else 0
    Ed = E - per[best][1] if best else 0
    if O - E <= 1 or O <= 1.25 * E:
        v = "FAILS"
    elif n >= 10 and len(per) >= 4 and O >= 2 * E and O - E >= 3 and Od > Ed and up > down:
        v = "HOLDS"
    else:
        v = "INCONCLUSIVE"
    return sharp, mild, O, n, E, per, up, down, v


everything = lambda f, r: True  # noqa: E731
sharp, mild, O, n, E, per, up, down, v = verdict(key, everything)
print(f"rows {len(table)}, duplicates {ndup}, kept {len(kept)}")
print(f"sharp {len(sharp)} (seven {sum(len(g) + 1 >= 7 for _, _, g in sharp)}), "
      f"mild {len(mild)} (seven {sum(len(g) + 1 >= 7 for _, _, g in mild)})")
print(f"matched {O}/{n} vs {E:.2f} on {len(per)} keys {sorted(per)}; up {up} down {down}; verdict {v}")
# Added after self-review (post hoc): sensitivities S1-S3 and the overlap counts.
for label, kf, keep in (("S1 file keys", lambda f: f, everything),
                        ("S2 no overlap", key, lambda f, r: not overl[f, r]),
                        ("S3 CETI23", key, lambda f, r: f.startswith("CETI23"))):
    _, _, O, n, E, per, up, down, v = verdict(kf, keep)
    print(f"{label}: matched {O}/{n} vs {E:.2f} on {len(per)} keys; verdict {v}")
for cls, rowsx in (("sharp", sharp), ("mild", mild)):
    for ov in (False, True):
        sel = [g for f, r, g in rowsx if overl[f, r] == ov]
        print(f"{cls} overlap={ov}: {sum(len(g) + 1 >= 7 for g in sel)}/{len(sel)} reach seven")
