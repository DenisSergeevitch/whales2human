"""Second implementation of the decisive audio-IPI numbers (standard library only).

Written separately from audio_ipi_audit.py and does not import it. Reads the
per-view table (views.csv), the adjudication key, the blind readings, the
synthetic run and recomputes: confident coverage, table agreement, the
adjudication confusion, stratum-weighted table and waveform error rates and
the frozen decision rules of audio-ipi-plan.md.

    python3 -I experiments/audio_ipi_check.py "$O"     # folder with views.csv, synthetic.csv, adjudication/
    python3 -I experiments/audio_ipi_check.py "$O" "$Q"  # also the census on the sequence join ($Q: views.csv, census/)
"""
import csv
import sys
from fractions import Fraction
from math import sqrt
from pathlib import Path
from statistics import median


def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def wilson_low(k, n, z=1.96):
    if n == 0:
        return 0.0
    p = k / n
    return (p + z * z / (2 * n) - z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)


def within(value, reading):
    """Reading is 'x', 'lo-hi' or 'ambiguous'. Tolerance max(0.08, 3 %) for a point, 0.03 ms beyond a range."""
    if reading == "ambiguous":
        return None
    if "-" in reading:
        lo, hi = map(float, reading.split("-"))
        return lo - 0.03 <= value <= hi + 0.03
    x = float(reading)
    return abs(value - x) <= max(0.08, 0.03 * x)


def main(folder):
    folder = Path(folder)
    views = [v for v in rows(folder / "views.csv") if v["focal"] in ("0", "1")]
    print("## Coverage (labelled views)")
    for src in ("S04", "S07"):
        g = [v for v in views if v["source"] == src]
        conf = sum(v["conf"] == "confident" for v in g)
        print(f"  {src}: {len(g)} views, confident {conf} ({conf / len(g):.1%}), "
              f"abstain {sum(v['conf'] == 'abstain' for v in g)}")
        for f in ("1", "0"):
            h = [v for v in g if v["focal"] == f]
            c = sum(v["conf"] == "confident" for v in h)
            print(f"    focal={f}: {len(h)} views, confident {c} ({c / len(h):.1%})")

    both = [v for v in views if v["ipi"] and v["table_ipi"]]
    print("\n## Agreement with the table within 0.10 ms (views with both values)")
    for src in ("S07", "S04"):
        for f in ("1", "0"):
            for conf in ("confident", None):
                g = [v for v in both if v["source"] == src and v["focal"] == f and (conf is None or v["conf"] == conf)]
                k = sum(abs(float(v["ipi"]) - float(v["table_ipi"])) <= 0.10 for v in g)
                print(f"  {src} focal={f} {'confident' if conf else 'all':9s}: {k}/{len(g)} = {k / len(g):.1%}")

    key = {r["case"]: r for r in rows(folder / "adjudication" / "key.csv")}
    rd = {r["case"]: r["reading"].strip() for r in rows(folder / "adjudication" / "readings.csv")}
    assert set(key) == set(rd), "readings and key do not cover the same cases"
    cases = []
    for c, k in key.items():
        t_ok, a_ok = within(float(k["table"]), rd[c]), within(float(k["audio"]), rd[c])
        cases.append(dict(k, reading=rd[c], t_ok=t_ok, a_ok=a_ok))
    print("\n## Adjudication confusion (disagreement strata only)")
    for f in ("1", "0"):
        g = [c for c in cases if c["focal"] == f and c["size"] in ("small", "large")]
        amb = [c for c in g if c["t_ok"] is None]
        dec = [c for c in g if c["t_ok"] is not None]
        tw = sum(c["a_ok"] and not c["t_ok"] for c in dec)
        aw = sum(c["t_ok"] and not c["a_ok"] for c in dec)
        bw = sum(not c["t_ok"] and not c["a_ok"] for c in dec)
        br = sum(c["t_ok"] and c["a_ok"] for c in dec)
        print(f"  focal={f}: {len(g)} cases; table wrong {tw}, audio wrong {aw}, both wrong {bw}, both right {br}, "
              f"ambiguous {len(amb)}")
    ctrl = [c for c in cases if c["size"] == "control"]
    print(f"  controls: {sum(bool(c['t_ok'] and c['a_ok']) for c in ctrl)}/{len(ctrl)} both right")
    conf_dec = [c for c in cases if c["conf"] == "confident" and c["t_ok"] is not None and c["t_ok"] != c["a_ok"]]
    k = sum(bool(c["a_ok"]) for c in conf_dec)
    print(f"  confident audio right among decisive disagreements: {k}/{len(conf_dec)}")
    conf_all = [c for c in cases if c["conf"] == "confident" and c["a_ok"] is not None]
    print(f"  confident audio right among all readable cases: {sum(bool(c['a_ok']) for c in conf_all)}/{len(conf_all)}")

    pop = {}
    for v in both:
        d = abs(float(v["ipi"]) - float(v["table_ipi"]))
        size = "agree" if d <= 0.10 else "small" if d <= 0.25 else "large"
        pop[(v["source"], v["focal"], size)] = pop.get((v["source"], v["focal"], size), 0) + 1
    print("\n## Stratum-weighted error rates (agreeing views counted right; exact fractions)")
    verdicts = {}
    for side, okkey in (("table", "t_ok"), ("audio", "a_ok")):
        for src in ("S07", "S04"):
            for f in ("1", "0"):
                total = sum(n for (s, ff, z), n in pop.items() if s == src and ff == f)
                est, low = Fraction(0), 0.0
                for z in ("small", "large"):
                    n = pop.get((src, f, z), 0)
                    g = [c for c in cases if (c["source"], c["focal"], c["size"]) == (src, f, z) and c[okkey] is not None]
                    if n and g:
                        bad = sum(not c[okkey] for c in g)
                        est += Fraction(n * bad, len(g))
                        low += n * wilson_low(bad, len(g))
                rate = float(est / total)
                print(f"  {side} {src} focal={f}: {rate:.1%} of {total} (Wilson-floor {low / total:.1%})")
                if side == "table" and f == "0":
                    verdicts[src] = (rate, low / total)
    trust = ("not trustworthy" if any(r >= .20 and lo > .10 for r, lo in verdicts.values())
             else "trustworthy" if all(r <= .10 for r, _ in verdicts.values()) else "inconclusive")
    print(f"  frozen rule, non-focal table IPIs: {trust}")

    syn = rows(folder / "synthetic.csv")
    clean = [r for r in syn if r["kind"] == "clean" and int(r["snr"]) >= 15 and r["conf"] == "confident"]
    err = [abs(float(r["est"]) - float(r["ipi"])) for r in clean]
    gross = sum(abs(float(r["est"]) / float(r["ipi"]) - 1) > .05 for r in clean)
    print(f"\n## Synthetic, clean, SNR >= 15 dB, confident: {len(clean)} codas, median |error| "
          f"{median(err):.4f} ms, gross {gross} ({gross / len(clean):.2%})")
    cov = {src: sum(v["conf"] == "confident" for v in views if v["source"] == src) /
           sum(v["source"] == src for v in views) for src in ("S04", "S07")}
    a = median(err) <= 0.010 and gross / len(clean) <= 0.02
    b = len(conf_dec) > 0 and k / len(conf_dec) >= 0.90
    c = all(x >= 0.70 for x in cov.values())
    print(f"  replacement rule: (a) synthetic {a}, (b) confident right {k}/{len(conf_dec)} {b}, "
          f"(c) coverage {', '.join(f'{s} {x:.1%}' for s, x in cov.items())} {c} -> "
          + ("replacement" if a and b and c else "screen only" if b else "neither replacement nor validated screen"))
    return verdicts


def census(folder, seq):
    """Recount the S07 non-focal census on the sequence join and redo the frozen trust rule with it."""
    folder, seq = Path(folder), Path(seq)
    sv = [v for v in rows(seq / "views.csv") if v["source"] == "S07" and v["focal"] == "0" and v["ipi"] and v["table_ipi"]]
    gap = {v["key"]: abs(float(v["ipi"]) - float(v["table_ipi"])) for v in sv}
    n_large = sum(d > 0.25 for d in gap.values())
    n_small = sum(0.10 < d <= 0.25 for d in gap.values())
    judged = []
    for sub in (folder / "adjudication", seq / "census"):
        rd = {r["case"]: r["reading"].strip() for r in rows(sub / "readings.csv")}
        for k in rows(sub / "key.csv"):
            if k["source"] == "S07" and k["focal"] == "0":
                judged.append((k, rd[k["case"]]))
    large = [(k, r) for k, r in judged if k["key"] in gap and gap[k["key"]] > 0.25]
    small = [(k, r) for k, r in judged if k["size"] == "small" and not (k["key"] in gap and gap[k["key"]] > 0.25)]
    assert len({k["key"] for k, _ in large}) == n_large, "census incomplete"
    print(f"\n## Census recount: S07 non-focal on the sequence join, {len(sv)} views with both values, "
          f"{n_large} with |d| > 0.25 ms (all judged), {n_small} with 0.10-0.25 ms")
    out = {}
    for side, idx in (("table", "table"), ("audio", "audio")):
        est = Fraction(0)
        low = 0.0
        for group, n in ((large, n_large), (small, n_small)):
            ok = [within(float(k[idx]), r) for k, r in group]
            ok = [x for x in ok if x is not None]
            bad = sum(not x for x in ok)
            est += Fraction(n * bad, len(ok))
            low += n * wilson_low(bad, len(ok))
        out[side] = (float(est / len(sv)), low / len(sv))
        print(f"  {side}: {float(est / len(sv)):.1%} (Wilson-floor {low / len(sv):.1%})")
    dec = [(k, r) for k, r in large if k["conf"] == "confident" and within(float(k["table"]), r) is not None
           and within(float(k["table"]), r) != within(float(k["audio"]), r)]
    print(f"  confident audio right among decisive census cases: "
          f"{sum(bool(within(float(k['audio']), r)) for k, r in dec)}/{len(dec)}")
    return out["table"]


if __name__ == "__main__":
    v = main(sys.argv[1])
    if len(sys.argv) > 2:
        v["S07"] = census(sys.argv[1], sys.argv[2])
        trust = ("not trustworthy" if any(r >= .20 and lo > .10 for r, lo in v.values())
                 else "trustworthy" if all(r <= .10 for r, _ in v.values()) else "inconclusive")
        print(f"  frozen rule with the census for S07 and the sample for S04: {trust}")
