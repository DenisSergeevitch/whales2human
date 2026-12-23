"""Exploratory positive control: past-only buzz rate on the 2019 sonar sessions.

    python3 -I experiments/sonar-rate/rate.py Supplementary_data.Rdata [--episodes]

Plan: experiments/sonar-rate/plan.md (committed before this file). The rules
follow the rate design of the open PR #449 by @siriusfreak; this file was
written from the plan and shares no code with it. Needs rdata 1.1.0, used as a
parser only. No supplied R code is run. Seeds are fixed.
"""
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import isnan, sqrt
from pathlib import Path
import random
import sys
import warnings

SHA = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
EXPERIMENTS = {"241a": "241", "241b": "241", "243a": "243", "244a": "244-245", "245a": "244-245",
               "248b": "248", "250a": "250", "253b": "253", "253c": "253", "254a": "254",
               "255b": "255", "255c": "255", "255d": "255", "259a": "259", "259b": "259"}
FLOOR_EPISODES, FLOOR_CLUSTERS = 18, 6


@dataclass(frozen=True)
class Row:
    row: int      # 1-based row of mtab
    time: int     # whole seconds
    buzz: int
    state: str
    label: str    # SON, NS, Baseline or Other (primary reference)
    wide: bool    # inside the authors' wider baseline
    sel: float


@dataclass
class Episode:
    tag: str
    label: str
    order: int
    rows: tuple
    stratum: str = ""
    n: int = 0
    b: int = 0
    expected: Fraction = Fraction(0)
    exclusion: str = ""

    @property
    def observed(self):
        return sum(r.buzz for r in self.rows)


def load(path):
    import rdata
    path = Path(path)
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise SystemExit("Supplementary_data.Rdata: unexpected SHA-256")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")   # rdata has no POSIXct constructor; times stay numeric
        raw = rdata.read_rda(path)
    m = raw["mtab"]
    base = [bool(x) for x in raw["fitBool_baseline"]]
    expo = [bool(x) for x in raw["fitBool_exposures"]]
    cols = {c: m[c].tolist() for c in ("datetime", "ind", "BUZZ_pres", "state", "TS", "NS", "SEL_max_incr")}
    by_tag = defaultdict(list)
    for i in range(len(m)):
        by_tag[str(cols["ind"][i])].append(i)
    tags, missing = {}, 0
    for name, idx in by_tag.items():
        if not any(base[i] or expo[i] for i in idx):
            continue                      # second device on an animal already represented
        idx.sort(key=lambda i: cols["datetime"][i])
        event = [cols["SEL_max_incr"][i] > 0 or bool(cols["NS"][i]) for i in idx]
        first = event.index(True) if True in event else len(idx)
        rows = []
        for k, i in enumerate(idx):
            buzz = cols["BUZZ_pres"][i]
            if buzz is None or isnan(buzz):
                missing += 1              # a missing annotation is a missing row
                continue
            son, ns, ts = cols["SEL_max_incr"][i] > 0, bool(cols["NS"][i]), bool(cols["TS"][i])
            clean = base[i] and not ts and not son and not ns
            label = "SON" if son else "NS" if ns else "Baseline" if clean and k < first else "Other"
            rows.append(Row(i + 1, round(cols["datetime"][i]), int(buzz), str(cols["state"][i]),
                            label, clean, float(cols["SEL_max_incr"][i])))
        tags[name.replace("sw19_", "")] = rows
    return tags, missing


def activity(rows):
    k = sum(r.buzz for r in rows)
    return str(k) if k < 2 else "2+"


def complete(rows):
    return len(rows) == 6 and all(b.time - a.time == 60 for a, b in zip(rows, rows[1:]))


def reference(rows, start, stratum, mode, state):
    out = []
    for i, r in enumerate(rows):
        if r.time >= start or i < 5:
            continue
        if not (r.wide if mode == "wide" else r.label == "Baseline"):
            continue
        if mode == "local" and r.time < start - 7200:
            continue
        hist = rows[i - 5:i + 1]
        if not complete(hist) or activity(hist[:-1]) != stratum:
            continue
        if mode == "state" and hist[-2].state != state:
            continue
        out.append(r)
    return out


def build(tags, mode="primary"):
    out = []
    for tag, rows in tags.items():
        i, order = 0, defaultdict(int)
        while i < len(rows):
            j = i + 1
            while j < len(rows) and rows[j].label == rows[i].label and rows[j].time - rows[j - 1].time == 60:
                j += 1
            label = rows[i].label
            if label in ("SON", "NS"):
                while j < len(rows) and rows[j].label == label:   # same run across a gap: keep whole, exclude
                    j += 1
                block = tuple(rows[i:j])
                order[label] += 1
                ep = Episode(tag, label, order[label], block)
                if i == 0:
                    ep.exclusion = "unobservable_start"
                elif any(b.time - a.time != 60 for a, b in zip(block, block[1:])):
                    ep.exclusion = "gap_in_episode"
                elif i < 5 or not complete(rows[i - 5:i + 1]):
                    ep.exclusion = "incomplete_prior"
                else:
                    ep.stratum = activity(rows[i - 5:i])
                    ref = reference(rows[:i], block[0].time, ep.stratum, mode, rows[i - 1].state)
                    ep.n, ep.b = len(ref), sum(r.buzz for r in ref)
                    if ep.n < 20:
                        ep.exclusion = "baseline<20"
                    else:
                        ep.expected = len(block) * Fraction(ep.b + 1, ep.n + 2)
                out.append(ep)
            i = j
    return sorted(out, key=lambda e: (e.tag, e.rows[0].time))


def quantile(values, q):
    values = sorted(values)
    pos = (len(values) - 1) * q
    lo = int(pos)
    hi = min(lo + 1, len(values) - 1)
    return values[lo] + (values[hi] - values[lo]) * (pos - lo)


def score(episodes, label, cluster=lambda e: EXPERIMENTS[e.tag], bootstrap=True):
    chosen = [e for e in episodes if e.label == label and not e.exclusion]
    groups = defaultdict(list)
    for e in chosen:
        groups[cluster(e)].append(e)
    names = sorted(groups)
    totals = {g: (sum(e.observed for e in groups[g]), sum((e.expected for e in groups[g]), Fraction(0)))
              for g in names}
    obs = sum(v[0] for v in totals.values())
    exp = sum((v[1] for v in totals.values()), Fraction(0))
    z = [(o - e) / sqrt(float(e)) for o, e in totals.values()]
    sums = [sum(s * x for s, x in zip(signs, z)) for signs in product((-1, 1), repeat=len(z))]
    p = sum(t <= sum(z) + 1e-12 for t in sums) / len(sums) if z else float("nan")
    interval = (float("nan"), float("nan"))
    if bootstrap and names:
        rng = random.Random(0)
        ratios = []
        for _ in range(10000):
            draw = [rng.choice(names) for _ in names]
            ratios.append(float(sum(totals[g][0] for g in draw) / sum((totals[g][1] for g in draw), Fraction(0))))
        interval = (quantile(ratios, .025), quantile(ratios, .975))
    omit = [(g, float((obs - totals[g][0]) / (exp - totals[g][1])) if exp - totals[g][1] else float("inf"))
            for g in names]
    return dict(periods=len(chosen), clusters=names, O=obs, E=exp, p=p, interval=interval, omit=omit,
                totals=totals, ratio=float(obs / exp) if exp else float("nan"))


def meets(result):
    return (result["ratio"] <= 2 / 3 and result["p"] < .05 and result["interval"][1] < 1
            and len(result["omit"]) > 1 and all(r < 1 for _, r in result["omit"]))


def verdict(exposure, control):
    control_rule = control["periods"] > 0 and control["ratio"] <= 2 / 3 and control["p"] < .05
    if meets(exposure) and control_rule:
        return "CONFOUNDED"
    if exposure["periods"] < FLOOR_EPISODES or len(exposure["clusters"]) < FLOOR_CLUSTERS:
        return "INCONCLUSIVE_FOR_COVERAGE"
    return "PASS" if meets(exposure) else "NOT_SENSITIVE_ENOUGH"


def show(name, r, detail=True):
    print(f"{name}: episodes={r['periods']} clusters={len(r['clusters'])} O={r['O']} E={float(r['E']):.4f} "
          f"ratio={r['ratio']:.4f} p={r['p']:.5f} CI95=({r['interval'][0]:.4f},{r['interval'][1]:.4f})")
    if detail and r["omit"]:
        vals = [v for _, v in r["omit"]]
        print(f"  leave one out: {min(vals):.4f} to {max(vals):.4f}")
        for g, (o, e) in r["totals"].items():
            print(f"  {g}: O={o} E={float(e):.3f} ratio={float(o / e):.3f}")


def calibrate(episodes):
    chosen = [e for e in episodes if e.label == "SON" and not e.exclusion]
    rng = random.Random(0)
    for n in (5, 10, 15, 20):
        hits = 0
        for _ in range(2000):
            draw = [rng.choice(chosen) for _ in range(n)]
            groups = defaultdict(lambda: [0, Fraction(0)])
            for e in draw:
                groups[EXPERIMENTS[e.tag]][0] += e.observed
                groups[EXPERIMENTS[e.tag]][1] += e.expected
            names = sorted(groups)
            obs = sum(v[0] for v in groups.values())
            exp = sum((v[1] for v in groups.values()), Fraction(0))
            z = [(groups[g][0] - groups[g][1]) / sqrt(float(groups[g][1])) for g in names]
            sums = [sum(s * x for s, x in zip(signs, z)) for signs in product((-1, 1), repeat=len(z))]
            p = sum(t <= sum(z) + 1e-12 for t in sums) / len(sums)
            ratios = []
            for _ in range(200):          # a short inner bootstrap keeps the calibration quick
                d = [rng.choice(names) for _ in names]
                ratios.append(float(sum(groups[g][0] for g in d) / sum((groups[g][1] for g in d), Fraction(0))))
            omit = [float((obs - groups[g][0]) / (exp - groups[g][1])) for g in names if exp - groups[g][1]]
            hits += (float(obs / exp) <= 2 / 3 and p < .05 and quantile(ratios, .975) < 1
                     and len(names) > 1 and all(r < 1 for r in omit))
        print(f"CALIBRATION n={n}: {hits}/2000 = {hits / 2000:.3f} meet items 2-4")


def main():
    tags, missing = load(sys.argv[1])
    primary = build(tags)
    son = [e for e in primary if e.label == "SON"]
    print(f"tags={len(tags)} minutes={sum(map(len, tags.values()))} missing buzz annotations dropped={missing}")
    print(f"sonar episodes={len(son)} on {len({e.tag for e in son})} tags in "
          f"{len({EXPERIMENTS[e.tag] for e in son})} experiments; no-sonar episodes="
          f"{sum(e.label == 'NS' for e in primary)}")
    print("exclusions:", {x: sum(e.exclusion == x for e in primary) for x in sorted({e.exclusion for e in primary}) if x} or "none")
    exposure, control = score(primary, "SON"), score(primary, "NS")
    show("EXPOSURE", exposure)
    show("CONTROL", control)
    v = verdict(exposure, control)
    print("VERDICT", v)
    print("\nwithout a vote")
    for mode in ("local", "state", "wide"):
        variant = build(tags, mode)
        show(f"{mode} EXPOSURE", score(variant, "SON"), False)
        show(f"{mode} CONTROL", score(variant, "NS"), False)
    show("by tag EXPOSURE", score(primary, "SON", cluster=lambda e: e.tag))
    show("first sessions", score([e for e in primary if e.order == 1], "SON"), False)
    show("later sessions", score([e for e in primary if e.order > 1], "SON"), False)
    if v == "PASS":
        calibrate(primary)
    if "--episodes" in sys.argv:
        print("\ntag\tlabel\torder\tfirst_row\tminutes\tstratum\tn\tb\tO\tE\tmax_sel\texclusion")
        for e in primary:
            print("\t".join(map(str, [e.tag, e.label, e.order, e.rows[0].row, len(e.rows), e.stratum, e.n, e.b,
                                      e.observed, f"{float(e.expected):.4f}",
                                      f"{max(r.sel for r in e.rows):.1f}", e.exclusion])))


if __name__ == "__main__":
    main()
