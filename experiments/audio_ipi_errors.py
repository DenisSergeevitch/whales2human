"""Measured error profile of non-wearer table IPIs, and its self-test.

Post-review correction (2026-12-22, maintainer review of #748). Before it,
the bound scripts corrupted a random 22.5 % of all non-wearer values and
doubled half of them. The sw061b census measured something else: wrong
values sit at low table values, are almost all too low, and about a
quarter are halves. This module derives the model from the census itself
and checks that the model reproduces it.

    python -I experiments/audio_ipi_errors.py "$Q/views.csv" "$O/adjudication" "$Q/census" \
        --out "$Q/error-model.json" [--reach "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"]

Inputs are the outputs of audio_ipi.py --s07-map sequence and audio_ipi_audit.py
census-sample, plus the two readings files (committed S07 readings work).
It prints aggregates only. The JSON model holds the measured ratios
(table / reading) and stays outside the checkout.

Model (all quantities from the 99 sw061b non-wearer views with both values):
  * bands by table value t: "half" t <= largest table value of a half error,
    "partial" up to the largest table value of any too-low error, "above".
  * P(wrong | band) = stratum-weighted census rate in the band (agreement
    stratum right, small stratum at its sampled rate, large stratum
    censused, ambiguous readings left out of the denominator).
  * a wrong value takes one of the measured ratios r = table / reading of
    its band, drawn with equal weight; the plausible truth is t / r.
The bound scripts (audio_ipi_bound_t176/t297/t403.py) load the JSON with
load_model(). `--model uniform` there keeps the pre-review model as an
unrealistic worst case.
"""
import argparse
import csv
import json
import math
import random
import statistics as st
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audio_ipi_audit as audit  # noqa: E402  (frozen reading rules: parse_reading, right, kind)

HALF = 0.06          # |r - 0.5| <= 0.06 is a half, as in audio_ipi_audit.kind
SELF_TEST_DRAWS = 4000
TOL_SHARE = 0.03     # self-test tolerance for shares (absolute)
TOL_RATE = 0.01      # and for the overall rate


def census_views(views, first, census_dir):
    """All sw061b non-wearer views with both values: table t, stratum, status, reading midpoint."""
    pop = {}
    for v in csv.DictReader(open(views, newline="")):
        if v["source"] == "S07" and v["focal"] == "0" and v["ipi"] and v["table_ipi"]:
            t, a = float(v["table_ipi"]), float(v["ipi"])
            d = abs(a - t)
            pop[v["key"]] = dict(t=t, size="agree" if d <= 0.10 else "small" if d <= 0.25 else "large")
    read = {}
    for folder in (Path(first), Path(census_dir)):
        reads = {r["case"]: r["reading"] for r in csv.DictReader(open(folder / "readings.csv", newline=""))}
        for k in csv.DictReader(open(folder / "key.csv", newline="")):
            if k["source"] == "S07" and k["focal"] == "0" and k["key"] in pop:
                read[k["key"]] = (reads[k["case"]], float(k["table"]))
    out = []
    for key, x in sorted(pop.items()):
        x = dict(x, key=key, status="right", truth=None)
        if x["size"] != "agree":
            if key not in read:
                if x["size"] == "large":
                    raise SystemExit("census does not cover the large stratum")
                x["status"] = "unread"
            else:
                text, t4 = read[key]
                rng = audit.parse_reading(text)
                if rng is None:
                    x["status"] = "ambiguous"
                else:
                    # same table value (4 decimals) and rule as audio_ipi_audit.census
                    x["status"] = "right" if audit.right(t4, rng) else "wrong"
                    x["truth"] = (rng[0] + rng[1]) / 2
                    x["kind"] = audit.kind(x["truth"], t4)
        out.append(x)
    return out


def stratum_rates(cases):
    """Census rate per stratum: agree 0, small and large wrong / decided."""
    rate = {"agree": 0.0}
    for z in ("small", "large"):
        g = [c for c in cases if c["size"] == z and c["status"] in ("right", "wrong")]
        rate[z] = sum(c["status"] == "wrong" for c in g) / len(g) if g else 0.0
    return rate


def derive(cases):
    wrong = [c for c in cases if c["status"] == "wrong"]
    low = [c for c in wrong if c["t"] < c["truth"]]
    halves = [c for c in low if abs(c["t"] / c["truth"] - 0.5) <= HALF]
    e_half = max(c["t"] for c in halves)
    e_low = max(c["t"] for c in low)
    bands = [("half", 0.0, e_half), ("partial", e_half, e_low), ("above", e_low, math.inf)]
    srate = stratum_rates(cases)
    model = []
    for name, lo, hi in bands:
        inb = [c for c in cases if lo < c["t"] <= hi]
        exp = 0.0
        for z in ("agree", "small", "large"):
            g = [c for c in inb if c["size"] == z]
            if z == "large":
                dec = [c for c in g if c["status"] in ("right", "wrong")]
                r = sum(c["status"] == "wrong" for c in dec) / len(dec) if dec else srate[z]
            else:
                r = srate[z]
            exp += len(g) * r
        model.append(dict(band=name, lo=lo, hi=hi, n=len(inb), p=exp / len(inb) if inb else 0.0,
                          ratios=sorted(c["t"] / c["truth"] for c in wrong if lo < c["t"] <= hi)))
    return model


class Model:
    """Measured (banded) model, or the pre-review uniform one. draw() returns table/truth or None."""

    def __init__(self, bands=None, rate=None, half_share=0.5, ceiling=False, label=""):
        self.bands, self.rate, self.half_share, self.label = bands, rate, half_share, label
        if bands is not None and ceiling:
            self.bands = [dict(b, p=1.0) if b["band"] != "above" else b for b in bands]

    def band(self, t):
        for b in self.bands:
            if b["lo"] < t <= b["hi"]:
                return b
        return self.bands[0]

    def p(self, t):
        return self.rate if self.bands is None else self.band(t)["p"]

    def draw(self, t, rng):
        if self.bands is None:
            # pre-review model, same random-number order as the old bound scripts
            if rng.random() < self.rate:
                return 0.5 if rng.random() < self.half_share else rng.uniform(0.64, 0.91)
            return None
        b = self.band(t)
        if b["ratios"] and rng.random() < b["p"]:
            return rng.choice(b["ratios"])
        return None

    def describe(self):
        if self.bands is None:
            return (f"{self.label}: every non-wearer value wrong with probability {self.rate}, "
                    f"doubled in {self.half_share:.0%} of errors, else divided by U(0.64, 0.91)")
        parts = [f"{b['band']} {b['lo']:.3f}-{b['hi']:.3f} ms p {b['p']:.3f} "
                 f"(ratios {len(b['ratios'])}, {min(b['ratios']):.2f}-{max(b['ratios']):.2f})"
                 if b["ratios"] else f"{b['band']} p {b['p']:.3f}" for b in self.bands]
        return f"{self.label}: " + "; ".join(parts)


def load_model(spec, rate=0.225, half_share=0.5, ceiling=False):
    """'uniform' -> pre-review model; otherwise the JSON written by this script."""
    if spec == "uniform":
        return Model(rate=rate, half_share=half_share, label="uniform (pre-review, unrealistic worst case)")
    bands = json.loads(Path(spec).read_text())["bands"]
    for b in bands:
        b["hi"] = math.inf if b["hi"] is None else b["hi"]
    return Model(bands=bands, ceiling=ceiling,
                 label="ceiling (every value at or below the edge wrong)" if ceiling
                 else "measured (sw061b census, post-review 2026-12-22)")


def profile(errs, edge):
    """errs: list of (t, r): share too low, share halves, too-low t range, share above the edge."""
    n = len(errs)
    low = [t for t, r in errs if r < 1]
    return dict(n=n, low=len(low) / n if n else float("nan"),
                half=sum(abs(r - 0.5) <= HALF for _, r in errs) / n if n else float("nan"),
                low_tmin=min(low, default=float("nan")), low_tmax=max(low, default=float("nan")),
                above=sum(t > edge for t, _ in errs) / n if n else float("nan"))


def simulate(model, ts, draws, edge, seed=20261222):
    rng = random.Random(seed)
    errs, per = [], []
    for _ in range(draws):
        k = 0
        for t in ts:
            r = model.draw(t, rng)
            if r is not None:
                errs.append((t, r))
                k += 1
        per.append(k / len(ts))
    return st.mean(per), profile(errs, edge)


def fmt(xs, f="{:.2f}"):
    return ", ".join(f.format(x) for x in xs) or "-"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("views", help="views.csv of audio_ipi.py --s07-map sequence")
    ap.add_argument("first", help="first-sample adjudication folder (key.csv, readings.csv)")
    ap.add_argument("census", help="census folder (key.csv, readings.csv)")
    ap.add_argument("--out", type=Path, help="write the model as JSON (outside the checkout)")
    ap.add_argument("--reach", type=Path, help="S19A table: how far the model reaches on the 2015 pair tags")
    a = ap.parse_args()

    cases = census_views(a.views, a.first, a.census)
    n = len(cases)
    c = Counter((x["size"], x["status"]) for x in cases)
    wrong = [x for x in cases if x["status"] == "wrong"]
    low = [x for x in wrong if x["t"] < x["truth"]]
    high = [x for x in wrong if x["t"] > x["truth"]]
    halves = [x for x in wrong if abs(x["t"] / x["truth"] - 0.5) <= HALF]
    decided = [x for x in cases if x["size"] != "agree" and x["status"] in ("right", "wrong")]
    srate = stratum_rates(cases)
    w_rate = sum(srate[x["size"]] for x in cases) / n
    nl = sum(x["size"] == "large" for x in cases)
    dec_l = sum(x["size"] == "large" and x["status"] in ("right", "wrong") for x in cases)
    hw = len(halves) / dec_l * nl / n
    hlo, hhi = (b * nl / n for b in audit.wilson(len(halves), dec_l))
    print(f"## Measured on the sw061b census: {n} non-wearer views with both values ("
          + ", ".join(f"{z} {s_} {k}" for (z, s_), k in sorted(c.items())) + ")")
    print(f"  table wrong {len(wrong)} of {len(decided)} decided disagreements; stratum-weighted rate "
          f"{w_rate:.1%} (as printed by audio_ipi_audit.py census)")
    print(f"  direction: too low {len(low)}/{len(wrong)}, too high {len(high)}/{len(wrong)}")
    print(f"  halves (table/reading within 0.5 +- {HALF}): {len(halves)}/{len(wrong)} of errors; share of all "
          f"{n} views {hw:.1%} weighted (Wilson {hlo:.1%}-{hhi:.1%}; raw {len(halves)}/{n} = {len(halves) / n:.1%})")
    print(f"  too-low errors at table values {min(x['t'] for x in low):.3f}-{max(x['t'] for x in low):.3f} ms, "
          f"halves at {min(x['t'] for x in halves):.3f}-{max(x['t'] for x in halves):.3f} ms, "
          f"too-high errors at {fmt([x['t'] for x in high])} ms")
    print(f"  ratio table/reading: too low {min(x['t'] / x['truth'] for x in low):.3f}-"
          f"{max(x['t'] / x['truth'] for x in low):.3f}, too high {fmt([x['t'] / x['truth'] for x in high], '{:.3f}')}")
    bands = derive(cases)
    edge = bands[1]["hi"]
    print(f"  views at or below {edge:.3f} ms: {sum(x['t'] <= edge for x in cases)} of {n}")

    model = Model(bands=bands, label="measured model")
    print("\n## Model (derived above)")
    print("  " + model.describe())
    for b in bands:
        k = sum(1 for x in wrong if b["lo"] < x["t"] <= b["hi"])
        print(f"  {b['band']:8s} {b['n']:3d} views, wrong decided {k}, expected wrong {b['p'] * b['n']:.2f}")

    exp_err = sum(b["p"] * b["n"] for b in bands)
    meas = dict(rate=w_rate, low=sum(b["p"] * b["n"] for b in bands if b["band"] != "above") / exp_err,
                half=sum(b["p"] * b["n"] * sum(abs(r - 0.5) <= HALF for r in b["ratios"]) / len(b["ratios"])
                         for b in bands if b["ratios"]) / exp_err)
    raw = dict(low=len(low) / len(wrong), half=len(halves) / len(wrong))
    print(f"\n## Self-test: simulate on the same {n} table values ({SELF_TEST_DRAWS} draws, seed 20261222)")
    print(f"  measured: rate {meas['rate']:.1%}; too low {meas['low']:.1%} weighted, {raw['low']:.1%} raw; "
          f"halves {meas['half']:.1%} weighted, {raw['half']:.1%} raw; too-low errors at "
          f"{min(x['t'] for x in low):.3f}-{edge:.3f} ms")
    ok_all = True
    for m in (model, load_model("uniform")):
        rate, p = simulate(m, [x["t"] for x in cases], SELF_TEST_DRAWS, edge)
        checks = {"rate": abs(rate - meas["rate"]) <= TOL_RATE,
                  "too low": all(abs(p["low"] - v) <= TOL_SHARE for v in (meas["low"], raw["low"])),
                  "halves": all(abs(p["half"] - v) <= TOL_SHARE for v in (meas["half"], raw["half"])),
                  "value range": (p["low_tmax"] <= edge + 1e-9 and p["low_tmin"] >= min(x["t"] for x in low) - 1e-9
                                  and abs(p["above"] - (1 - meas["low"])) <= TOL_SHARE)}
        res = "PASS" if all(checks.values()) else "FAIL (" + ", ".join(k for k, v in checks.items() if not v) + ")"
        print(f"  {m.label}: rate {rate:.1%}, too low {p['low']:.1%}, halves {p['half']:.1%}, too-low errors at "
              f"{p['low_tmin']:.3f}-{p['low_tmax']:.3f} ms, errors above {edge:.3f} ms {p['above']:.1%} -> {res}")
        if m is model:
            ok_all = all(checks.values())
    print(f"  self-test {'passed' if ok_all else 'FAILED'} (tolerance {TOL_RATE:.0%} on the rate, {TOL_SHARE:.0%} "
          f"on shares; the pre-review model is run through the same checks)")

    if a.reach:
        tags = ("sw090a", "sw090b", "sw091a", "sw091b")
        ts = []
        with open(a.reach, newline="", encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if r["Tag"] not in tags or r["Focal"] != "0.0":
                    continue
                v = []
                for k in range(1, min(int(r["nClicks"]), 40) + 1):
                    try:
                        x = float(r[f"IPI{k}"])
                    except ValueError:
                        continue
                    if 0 < x < 100:
                        v.append(x)
                if v:
                    ts.append(st.median(v))
        ceil = Model(bands=bands, ceiling=True)
        e_low = sum(model.p(t) for t in ts if t <= edge)
        e_hi = sum(model.p(t) for t in ts if t > edge)
        e_ceil = sum(ceil.p(t) for t in ts)
        print(f"\n## Reach on {', '.join(tags)}: {len(ts)} non-wearer S19A values with an IPI")
        print(f"  at or below {bands[0]['hi']:.3f} ms {sum(t <= bands[0]['hi'] for t in ts)}, at or below "
              f"{edge:.3f} ms {sum(t <= edge for t in ts)}, above {sum(t > edge for t in ts)}")
        print(f"  expected wrong values: measured model {e_low + e_hi:.1f} ({(e_low + e_hi) / len(ts):.1%}; "
              f"too low {e_low:.1f}, too high {e_hi:.1f}); ceiling {e_ceil:.1f} ({e_ceil / len(ts):.1%}); "
              f"the census rate 22.5 % would mean {0.225 * len(ts):.1f}")

    if a.out:
        a.out.write_text(json.dumps(dict(
            note="measured non-wearer table-IPI error model, sw061b census (#748, post-review 2026-12-22); "
                 "holds measured ratios, keep outside the repository",
            bands=[dict(b, hi=None if math.isinf(b["hi"]) else b["hi"]) for b in bands]), indent=1))
        print(f"\nwrote {a.out.name}")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
