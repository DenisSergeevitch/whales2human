"""Replicate the reply-direction split on the 2018 S04 tag worksheets. See reply-direction-2018-plan.md.

    .venv/bin/python -I experiments/reply_direction_2018.py "$D/S04"

Needs xlrd==2.0.2. Pair, bout and null definitions are imported from reply_direction.py (#124).
"""
import hashlib
import math
import random
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

import xlrd

sys.path.insert(0, str(Path(__file__).parent))
from reply_direction import DRAWS, bouts, classify, shuffle_bout  # noqa: E402

FILES = ([f"sw140a_Coda_{n}" for n in (2, 3, 15, 16)]
         + [f"sw140b_Coda_{n}" for n in (7, 8, 11, 12, 13, 14, 25, 27, 28, 30, 31, 33, 36, 38)]
         + [f"sw143a_Coda_{n}" for n in range(1, 10)])
BOOT = 2000
BLANK = defaultdict(int)


def checksums():
    out = {}
    for line in (Path(__file__).with_name("inputs.sha256")).read_text().splitlines():
        h, name = line.split()
        out[name] = h
    return out


def read(folder, voice=True):
    sums = checksums()
    raw = {}
    for name in FILES:
        path = Path(folder) / f"{name}.xls"
        if hashlib.sha256(path.read_bytes()).hexdigest() != sums[f"S04/{name}.xls"]:
            raise SystemExit(f"Checksum mismatch: {path}")
        sh = xlrd.open_workbook(path).sheet_by_index(0)
        rows = []
        for r in range(1, sh.nrows):
            toa = [float(sh.cell_value(r, c)) for c in range(4, sh.ncols) if sh.cell_value(r, c) != ""]
            if len(toa) < 2:
                continue
            foc, ipi = sh.cell_value(r, 1), sh.cell_value(r, 3)
            if foc == "":
                BLANK[name[:6]] += 1  # unknown speaker: dropped and counted
                continue
            rows.append({"focal": int(float(foc)) == 1, "ipi": float(ipi) if ipi != "" else None,
                         "s": toa[0], "d": toa[-1] - toa[0]})
        raw[name] = rows
    dep_ipi = defaultdict(list)
    for name, rows in raw.items():
        dep_ipi[name[:6]] += [r["ipi"] for r in rows if r["focal"] and r["ipi"] is not None]
    sig = {k: st.median(v) for k, v in dep_ipi.items() if len(v) >= 10}
    recs, counts = {}, defaultdict(lambda: defaultdict(int))
    for name, rows in raw.items():
        dep = name[:6]
        codas = []
        for r in rows:
            if r["focal"]:
                if voice and dep in sig:
                    if r["ipi"] is None or abs(r["ipi"] - sig[dep]) > 0.10:
                        counts[dep]["W off-voice, dropped"] += 1
                        continue
                    counts[dep]["W checked"] += 1
                else:
                    counts[dep]["W unchecked"] += 1
                spk = "W"
            else:
                counts[dep]["O"] += 1
                spk = "O"
            codas.append({"s": r["s"], "d": r["d"], "spk": spk, "date": dep})
        codas.sort(key=lambda c: c["s"])
        recs[name] = codas
    return recs, counts, sig


def per_recording(recs, seed=0):
    rng = random.Random(seed)
    obs, exp = {}, {}
    for name in FILES:
        codas = recs[name]
        o = classify(codas)
        tot = {"W": [0.0, 0.0], "N": [0.0, 0.0]}
        bs = bouts(codas)
        for _ in range(DRAWS):
            for b in bs:
                c = classify(shuffle_bout(b, rng))
                for d in "WN":
                    tot[d][0] += c[d][0]
                    tot[d][1] += c[d][1]
        obs[name] = o
        exp[name] = {d: [tot[d][0] / DRAWS, tot[d][1] / DRAWS] for d in "WN"}
    return obs, exp


def ratio(obs, exp, names, d, k=0):
    O = sum(obs[n][d][k] for n in names)
    E = sum(exp[n][d][k] for n in names)
    return O, E, (O / E if E else math.nan)


def gaps(recs):
    bins = [(-1e9, 0, "overlap"), (0, .25, "0-0.25"), (.25, .5, "0.25-0.5"), (.5, 1, "0.5-1"), (1, 2, "1-2"), (2, 3, "2-3")]
    out = {"W": defaultdict(int), "N": defaultdict(int)}
    for codas in recs.values():
        for a, b in zip(codas, codas[1:]):
            if a["spk"] == b["spk"]:
                continue
            g = b["s"] - (a["s"] + a["d"])
            if g > 10:
                continue
            d = "W" if a["spk"] == "O" else "N"
            lab = "overlap" if b["s"] < a["s"] + a["d"] else next((l for lo, hi, l in bins[1:] if lo <= g < hi or (l == "1-2" and g == 2)), ">3")
            out[d][lab] += 1
    return out


def analyse(recs, label, boot=True):
    obs, exp = per_recording(recs)
    print(f"\n{label}")
    for dep in ("sw140a", "sw140b", "sw143a"):
        names = [n for n in FILES if n.startswith(dep)]
        w, nn = ratio(obs, exp, names, "W"), ratio(obs, exp, names, "N")
        pw = sum(sum(obs[n]["W"]) for n in names)
        pn = sum(sum(obs[n]["N"]) for n in names)
        print(f"  {dep}: W pairs {pw}, turns {w[0]} vs {w[1]:.1f} (O/E {w[2]:.2f}); N pairs {pn}, turns {nn[0]} vs {nn[1]:.1f} (O/E {nn[2]:.2f})")
    res = {}
    for d, name in (("W", "W (wearer replies)"), ("N", "N (other replies)")):
        O, E, q = ratio(obs, exp, FILES, d)
        Ov, Ev, qv = ratio(obs, exp, FILES, d, 1)
        pairs = sum(sum(obs[n][d]) for n in FILES)
        res[d] = (q, pairs)
        print(f"  {name}: {pairs} pairs; turns {O} vs {E:.1f} (O/E {q:.3f}); overlaps {Ov} vs {Ev:.1f} (O/E {qv:.3f})")
    if not boot:
        return
    rng = random.Random(1)
    bw, bn = [], []
    for _ in range(BOOT):
        pick = [rng.choice(FILES) for _ in FILES]
        bw.append(ratio(obs, exp, pick, "W")[2])
        bn.append(ratio(obs, exp, pick, "N")[2])
    ci = lambda v: (sorted(v)[int(0.025 * len(v))], sorted(v)[int(0.975 * len(v)) - 1])
    cw, cn = ci([x for x in bw if not math.isnan(x)]), ci([x for x in bn if not math.isnan(x)])
    print(f"  95% recording bootstrap: O/E_W {cw[0]:.3f}-{cw[1]:.3f}, O/E_N {cn[0]:.3f}-{cn[1]:.3f}")
    (qw, pw), (qn, pn) = res["W"], res["N"]
    if pw < 30 or pn < 30:
        v = "INCONCLUSIVE (fewer than 30 pairs in a direction)"
    elif qw < 0.8 and qn < 0.8 and cw[1] < 1 and cn[1] < 1:
        v = "REPLICATES T-124 (depletion in both directions)"
    elif cw[1] >= 1:
        v = "FAILS TO REPLICATE (wearer replies not depleted)"
    else:
        v = "INCONCLUSIVE"
    print(f"  Verdict: {v}")


def main(folder):
    recs, counts, sig = read(folder)
    print("Rows with blank Focal (dropped):", dict(BLANK))
    print("Deployment signatures (median focal IPI, ms):", {k: round(v, 3) for k, v in sig.items()})
    for dep in sorted(counts):
        print(f"  {dep}: {dict(counts[dep])}")
    analyse(recs, "Primary (voice-checked wearer codas)")
    g = gaps(recs)
    print("  Gap bins (W):", dict(g["W"]), "\n  Gap bins (N):", dict(g["N"]))
    recs2, _, _ = read(folder, voice=False)
    analyse(recs2, "Sensitivity: all focal rows")


if __name__ == "__main__":
    main(sys.argv[1])
