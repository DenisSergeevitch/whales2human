#!/usr/bin/env python3
"""Second program, written from plan.md. It does not import score.py. It compares with results.json.

python3 -I check.py --s01 DominicaCodas.csv --s02 pacific_coda_data.csv [--results results.json]
Also compares post_hoc.json. The made-up worlds of the two power tables are not redone here.
"""
import argparse, csv, hashlib, json, math, re, sys
from pathlib import Path
from statistics import mean, stdev

import numpy as np

HERE = Path(__file__).resolve().parent
PAIRS = HERE.parents[1] / "tools" / "coda-pairs.csv"
T = {1: 12.706205, 2: 4.302653, 3: 3.182446, 4: 2.776445, 5: 2.570582, 6: 2.446912, 7: 2.364624, 8: 2.306004, 9: 2.262157}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def number(text):
    try:
        v = float(text)
    except ValueError:
        return None
    return v if math.isfinite(v) else None


def coda(row, clicks_col, dur_col, cols):
    n = number(row[clicks_col])
    if n not in range(4, 11):
        return None
    n = int(n)
    cells = [row["ICI%d" % k].strip() for k in range(1, cols + 1)]
    gaps = [number(c) for c in cells[: n - 1]]
    if any(g is None or g < 0.015 for g in gaps):
        return None
    if any(c and number(c) != 0 for c in cells[n - 1 :]):
        return None
    dur = number(row[dur_col])
    if dur is None or dur <= 0 or abs(dur - sum(gaps)) > 0.005:
        return None
    return gaps


def iso(y, m, d):
    import datetime

    return datetime.date(int(y), int(m), int(d)).isoformat()


def s01(path):
    rows = {i: r for i, r in enumerate(csv.DictReader(open(path, encoding="utf-8-sig", newline="")), 2)}
    parent = {}

    def root(i):
        while parent.get(i, i) != i:
            i = parent[i]
        return i

    drop = set()
    for p in csv.DictReader(open(PAIRS, encoding="utf-8-sig", newline="")):
        if p["table"] != "DominicaCodas":
            continue
        a, b = int(p["line"]), int(p["other_line"])
        drop.add(int(p["click_twice"]) if p["click_twice"] else max(a, b))
        parent[root(a)] = root(b)
    names = {}
    for i, r in rows.items():
        idn = r["IDN"].strip()
        if re.fullmatch("[0-9]+", idn) and idn not in ("0", "9999"):
            names.setdefault(root(i), set()).add(idn)
    out, seen, contested = [], set(), 0
    for i, r in rows.items():
        kind = r["CodaType"].strip().lower()
        if i in drop or r["Clan"] not in ("EC1", "EC2") or kind in ("", "na", "#n/a", "noise") or kind.endswith("-noise"):
            continue
        gaps = coda(r, "nClicks", "Duration", 9)
        if gaps is None:
            continue
        d, m, y = re.split("[-/]", r["Date"].strip())
        date = iso(y, m, d)
        key = (date, r["Clan"], tuple(round(g, 6) for g in gaps))
        if key in seen:
            continue
        seen.add(key)
        who = names.get(root(i), set())
        contested += len(who) > 1
        out.append(dict(clan=r["Clan"], date=date, gaps=gaps, label=r["CodaType"].strip(), whale=min(who) if len(who) == 1 else None))
    return out, contested


def s02(path):
    out, seen = [], set()
    for r in csv.DictReader(open(path, encoding="utf-8-sig", newline="")):
        if r["clan_name"] not in "FP PALI PO REG RI SH SI".split():
            continue
        if not re.fullmatch(r"\d{4}-\d\d-\d\d", r["date"].strip()):
            continue
        whole = [number(r["grpvar"]), number(r["coda_type"])]
        if any(v is None or v % 1 for v in whole) or not r["coda_number"].strip():
            continue
        gaps = coda(r, "nclicks", "duration", 30)
        if gaps is None:
            continue
        date = iso(*r["date"].strip().split("-"))
        key = (date, r["clan_name"], tuple(round(g, 6) for g in gaps))
        if key not in seen:
            seen.add(key)
            out.append(dict(clan=r["clan_name"], date=date, gaps=gaps, label=None, whale=None))
    return out


def cells(codas, by):
    """(group, date) -> (w, s, click counts)"""
    raw = {}
    for c in codas:
        raw.setdefault((c[by], c["date"]), []).append((math.log(len(c["gaps"])), math.log(sum(c["gaps"])), len(c["gaps"])))
    out = {}
    for key, pts in sorted(raw.items()):
        ns = [p[2] for p in pts]
        if len(set(ns)) < 2:
            out[key] = (0.0, 0.0, ns)
            continue
        mx, my = math.fsum(p[0] for p in pts) / len(pts), math.fsum(p[1] for p in pts) / len(pts)
        out[key] = (math.fsum((p[0] - mx) ** 2 for p in pts), math.fsum((p[0] - mx) * (p[1] - my) for p in pts), ns)
    return out


def groups(cs):
    out = {}
    for g in sorted({k[0] for k in cs}):
        mine = [v for k, v in cs.items() if k[0] == g]
        eff = [v for v in mine if v[0] > 0]
        row = dict(
            codas=sum(len(v[2]) for v in mine),
            dates=len(mine),
            eff_dates=len(eff),
            eff_codas=sum(len(v[2]) for v in eff),
            off_mode=sum(len(v[2]) - max(v[2].count(n) for n in v[2]) for v in eff),
            alpha=None,
            se=None,
        )
        row["enters"] = row["eff_dates"] >= 3 and row["eff_codas"] >= 30 and row["off_mode"] >= 10
        if eff:
            total = sum(v[0] for v in eff)
            a = sum(v[1] for v in eff) / total
            row["alpha"] = a
            if len(eff) > 1:
                row["se"] = math.sqrt(len(eff) / (len(eff) - 1) * sum((v[1] - a * v[0]) ** 2 for v in eff)) / total
        out[g] = row
    return out


def random_effects(pairs):
    k = len(pairs)
    w = [1 / v for _, v in pairs]
    fixed = sum(wi * a for wi, (a, _) in zip(w, pairs)) / sum(w)
    q = sum(wi * (a - fixed) ** 2 for wi, (a, _) in zip(w, pairs))
    tau2 = max(0.0, (q - k + 1) / (sum(w) - sum(x * x for x in w) / sum(w)))
    ws = [1 / (v + tau2) for _, v in pairs]
    m = sum(wi * a for wi, (a, _) in zip(ws, pairs)) / sum(ws)
    scale = max(1.0, sum(wi * (a - m) ** 2 for wi, (a, _) in zip(ws, pairs)) / (k - 1))
    half = T[k - 1] * math.sqrt(scale / sum(ws))
    return [m, m - half, m + half], tau2


def bootstrap(cs):
    """Pooled slope and interval over effective cells, calendar dates resampled."""
    eff = {k: v for k, v in cs.items() if v[0] > 0}
    dates = sorted({k[1] for k in eff})
    if len(dates) < 3:
        return None
    w = [sum(v[0] for k, v in eff.items() if k[1] == d) for d in dates]
    s = [sum(v[1] for k, v in eff.items() if k[1] == d) for d in dates]
    pick = np.random.default_rng(20270102).integers(0, len(dates), size=(10000, len(dates)))
    draws = np.array(s)[pick].sum(1) / np.array(w)[pick].sum(1)
    return dict(pooled=[sum(s) / sum(w), *np.percentile(draws, [2.5, 97.5]).tolist()], dates=len(dates), codas=sum(len(v[2]) for v in eff.values()))


def question(cs):
    table = groups(cs)
    inside = [g for g in table if table[g]["enters"]]
    pairs = [(table[g]["alpha"], table[g]["se"] ** 2) for g in inside]
    re_, tau2 = random_effects(pairs)
    sub = {k: v for k, v in cs.items() if k[0] in inside}
    boot = bootstrap(sub)["pooled"]
    loo = {g: random_effects(pairs[:i] + pairs[i + 1 :])[0][0] for i, g in enumerate(inside)}
    alphas = [a for a, _ in pairs]
    half = T[len(alphas) - 1] * stdev(alphas) / math.sqrt(len(alphas))
    holds = re_[2] < 1 and boot[2] < 1 and max(loo.values()) < 1
    mix = re_[1] > 0.8 and boot[1] > 0.8
    return dict(
        groups=table,
        entering=inside,
        re=re_,
        tau2=tau2,
        date_boot=boot,
        loo=loo,
        plain_mean=[mean(alphas), mean(alphas) - half, mean(alphas) + half],
        dates=len({k[1] for k, v in sub.items() if v[0] > 0}),
        codas=sum(len(v[2]) for v in sub.values() if v[0] > 0),
        small=holds and re_[1] > 0.8 and boot[1] > 0.8,
        verdict="HOLDS" if holds else "MIX" if mix else "CANNOT_TELL",
    )


def compare(mine, theirs, at, bad, done):
    if isinstance(mine, dict):
        if not isinstance(theirs, dict) or set(mine) != set(theirs):
            bad.append(at + ": different keys")
            return
        for k in mine:
            compare(mine[k], theirs[k], at + "." + k, bad, done)
    elif isinstance(mine, list):
        if not isinstance(theirs, list) or len(mine) != len(theirs):
            bad.append(at + ": different length")
            return
        for i, (a, b) in enumerate(zip(mine, theirs)):
            compare(a, b, f"{at}[{i}]", bad, done)
    else:
        done.append(at)
        if isinstance(mine, float) and isinstance(theirs, (int, float)):
            same = abs(mine - theirs) <= 2e-6
        else:
            same = mine == theirs
        if not same:
            bad.append(f"{at}: check {mine} results {theirs}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--s01", required=True)
    ap.add_argument("--s02", required=True)
    ap.add_argument("--results", default=HERE / "results.json")
    ap.add_argument("--post-hoc", default=HERE / "post_hoc.json")
    args = ap.parse_args()
    assert sha(args.s01).startswith("53dd44fbfb0040da") and sha(args.s02).startswith("96bbf264286eadc9") and sha(PAIRS).startswith("61ef598949fd2ba1")
    first, contested = s01(args.s01)
    codas = first + s02(args.s02)
    flat = lambda c: max(c["gaps"]) / min(c["gaps"]) <= 1.5 + 1e-9
    named = [c for c in first if c["whale"]]
    regular = [c for c in codas if flat(c)]
    gate = {g: [v["codas"], v["alpha"]] for g, v in groups(cells(codas, "clan")).items()}
    a = question(cells(named, "whale"))
    whales = set(a["entering"])
    comparisons = {
        "A_same_codas_whale_ignored": bootstrap(cells([c for c in named if c["whale"] in whales], "clan")),
        "other_family": bootstrap(cells([c for c in codas if not flat(c)], "clan")),
        "regular_inside_whales": bootstrap(cells([c for c in regular if c["whale"] in whales], "whale")),
    }
    for fam, pattern in (("R", r"\d+R\d*"), ("i", r"\d+i"), ("D", r"\d+D\d*")):
        comparisons["label_" + fam] = bootstrap(cells([c for c in first if re.fullmatch(pattern, c["label"])], "clan"))
    mine = dict(
        gate_t5002_cohorts=gate,
        named_codas=len(named),
        contested_codas=contested,
        regular_codas=len(regular),
        all_codas=len(codas),
        A=a,
        B=question(cells(regular, "clan")),
        comparisons=comparisons,
    )
    bad, done = [], []
    compare(mine, json.loads(Path(args.results).read_text()), "results", bad, done)
    # post hoc: the entering whales without the 1+1+3 type
    own = cells(named, "whale")
    used = [c for c in named if c["whale"] in whales and own[(c["whale"], c["date"])][0] > 0]
    medians = {}
    for name, keep in (("1+1+3", lambda c: c["label"] == "1+1+3"),
                       ("other_5_clicks", lambda c: c["label"] != "1+1+3" and len(c["gaps"]) + 1 == 5),
                       ("6_or_more_clicks", lambda c: c["label"] != "1+1+3" and len(c["gaps"]) + 1 >= 6)):
        secs = sorted(sum(c["gaps"]) for c in used if keep(c))
        medians[name] = dict(codas=len(secs), median_s=(secs[(len(secs) - 1) // 2] + secs[len(secs) // 2]) / 2)
    left = cells([c for c in used if c["label"] != "1+1+3"], "whale")
    table = groups(left)
    order = sorted(whales)
    pairs = [(table[g]["alpha"], table[g]["se"] ** 2) for g in order]
    interval, tau2 = random_effects(pairs)
    pooled = bootstrap(left)
    loo = {g: random_effects(pairs[:i] + pairs[i + 1 :])[0][0] for i, g in enumerate(order)}
    alphas = [a for a, _ in pairs]
    half = T[len(alphas) - 1] * stdev(alphas) / math.sqrt(len(alphas))
    holds = interval[2] < 1 and pooled["pooled"][2] < 1 and max(loo.values()) < 1
    mix = interval[1] > 0.8 and pooled["pooled"][1] > 0.8
    ec1 = [c["label"] for c in first if c["clan"] == "EC1" and flat(c)]
    top = sorted(set(ec1), key=ec1.count, reverse=True)[:3]
    post = dict(
        whales=order, codas_used=len(used), duration_by_kind=medians,
        without_113=dict(entering=order, re=interval, tau2=tau2, date_boot=pooled["pooled"], loo=loo,
                         plain_mean=[mean(alphas), mean(alphas) - half, mean(alphas) + half],
                         dates=pooled["dates"], codas=pooled["codas"],
                         small=holds and interval[1] > 0.8 and pooled["pooled"][1] > 0.8,
                         verdict="HOLDS" if holds else "MIX" if mix else "CANNOT_TELL", groups=table),
        ec1_regular_codas=len(ec1), ec1_regular_labels={k: ec1.count(k) for k in top},
    )
    compare(post, json.loads(Path(args.post_hoc).read_text()), "post_hoc", bad, done)
    if bad:
        print("\n".join(bad[:20]))
        sys.exit(f"MISMATCH: {len(bad)} of {len(done)} values")
    print(f"match: {len(done)} values, A {mine['A']['verdict']}, B {mine['B']['verdict']}")


if __name__ == "__main__":
    main()
