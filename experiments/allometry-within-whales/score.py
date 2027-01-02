#!/usr/bin/env python3
"""Scorer for experiments/allometry-within-whales. The method is plan.md in this folder.

python3 -I score.py --s01 DominicaCodas.csv --s02 pacific_coda_data.csv --out DIR [--power]
"""
import argparse, collections, csv, datetime, hashlib, json, math, re, sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))
import coda_pairs  # noqa: E402

SHA = {"s01": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
       "s02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
       "pairs": "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"}
CLANS = ("FP", "PALI", "PO", "REG", "RI", "SH", "SI")
GATE = {"EC1": (6749, -0.1619), "EC2": (849, 0.3014), "FP": (2182, 0.9788), "PALI": (1946, 0.0596),
        "PO": (1973, 0.3178), "REG": (8037, 1.0481), "RI": (1484, 0.6159), "SH": (2449, 0.6358),
        "SI": (735, 0.6072)}
T975 = (12.706205, 4.302653, 3.182446, 2.776445, 2.570582, 2.446912, 2.364624, 2.306004,
        2.262157, 2.228139, 2.200985, 2.178813, 2.160369, 2.144787, 2.131450, 2.119905)
SEED, BOOT, WORLDS = 20270102, 10000, 1000


def check_sha(path, key):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != SHA[key]:
        sys.exit(f"checksum mismatch: {key}")


def gaps_of(row, last_col, dur_col):
    """The n-1 gaps of a usable coda, or None."""
    try:
        v = float(row["nClicks" if "nClicks" in row else "nclicks"])
        n = int(v)
        if v != n or not 4 <= n <= 10:
            return None
        g = [float(row[f"ICI{k}"]) for k in range(1, n)]
        tail = [float(row[f"ICI{k}"]) for k in range(n, last_col + 1) if row[f"ICI{k}"].strip()]
        dur = float(row[dur_col])
    except ValueError:
        return None
    if not all(math.isfinite(x) and x >= 0.015 for x in g) or any(x != 0 for x in tail):
        return None
    if not (dur > 0 and abs(dur - sum(g)) <= 0.005):
        return None
    return g


def known(idn):
    s = idn.strip()
    return s if s.isdigit() and s not in ("0", "9999") else None


def load_s01(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    second, other = coda_pairs.second("DominicaCodas"), coda_pairs.other("DominicaCodas")
    seen, out, contested = set(), [], 0
    for line, r in enumerate(rows, 2):
        label = r["CodaType"].strip()
        low = label.lower()
        if line in second or r["Clan"] not in ("EC1", "EC2") or low in ("", "na", "#n/a", "noise") or low.endswith("-noise"):
            continue
        g = gaps_of(r, 9, "Duration")
        if g is None:
            continue
        d, m, y = map(int, r["Date"].replace("-", "/").split("/"))
        date = datetime.date(y, m, d).isoformat()
        key = (date, r["Clan"], len(g), tuple(round(x, 6) for x in g))
        if key in seen:
            continue
        seen.add(key)
        group, todo = {line}, [line]
        while todo:
            for b in other.get(todo.pop(), ()):
                if b not in group:
                    group.add(b)
                    todo.append(b)
        ids = {known(rows[i - 2]["IDN"]) for i in group} - {None}
        contested += len(ids) > 1
        out.append({"clan": r["Clan"], "date": date, "gaps": g, "label": label,
                    "whale": ids.pop() if len(ids) == 1 else None})
    return out, contested


def load_s02(path):
    seen, out = set(), []
    with open(path, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            if r["clan_name"] not in CLANS:
                continue
            try:
                date = datetime.date.fromisoformat(r["date"].strip()).isoformat()
                ids = float(r["grpvar"]), float(r["coda_type"])
            except ValueError:
                continue
            if any(v != int(v) for v in ids) or not r["coda_number"].strip():
                continue
            g = gaps_of(r, 30, "duration")
            if g is None:
                continue
            key = (date, r["clan_name"], len(g), tuple(round(x, 6) for x in g))
            if key not in seen:
                seen.add(key)
                out.append({"clan": r["clan_name"], "date": date, "gaps": g, "label": None, "whale": None})
    return out


def cells_of(codas, by):
    """(group, date) -> list of (clicks, ln duration)."""
    cells = collections.defaultdict(list)
    for c in codas:
        cells[(c[by], c["date"])].append((len(c["gaps"]) + 1, math.log(sum(c["gaps"]))))
    return cells


def moments(cell):
    x = np.log([n - 1 for n, _ in cell])
    y = np.array([v for _, v in cell])
    dx = x - x.mean()
    if len({n for n, _ in cell}) < 2:
        return 0.0, 0.0
    return float(dx @ dx), float(dx @ (y - y.mean()))


def boot_matrix(g):
    draws = np.random.default_rng(SEED).integers(0, g, size=(BOOT, g))
    m = np.zeros((BOOT, g))
    np.add.at(m, (np.arange(BOOT)[:, None], draws), 1)
    return m


def date_boot(w, s, dates, m=None):
    """Pooled slope and percentile interval. w: cells; s: cells or cells x worlds."""
    order = sorted(set(dates))
    onto = np.array([[d == u for d in dates] for u in order], float)
    wd, sd = onto @ w, onto @ s
    m = boot_matrix(len(order)) if m is None else m
    draws = m @ sd / (m @ wd).reshape((-1,) + (1,) * (sd.ndim - 1))
    lo, hi = np.percentile(draws, [2.5, 97.5], axis=0)
    return s.sum(axis=0) / w.sum(), lo, hi


def group_summary(cells):
    """Counts, slope and variance of every group."""
    by = collections.defaultdict(list)
    for (grp, date), cell in sorted(cells.items()):
        by[grp].append((date, cell, *moments(cell)))
    out = {}
    for grp, items in by.items():
        eff = [i for i in items if i[2] > 0]
        row = {"codas": sum(len(i[1]) for i in items), "dates": len(items), "eff_dates": len(eff),
               "eff_codas": sum(len(i[1]) for i in eff),
               "off_mode": sum(len(i[1]) - max(collections.Counter(n for n, _ in i[1]).values()) for i in eff),
               "alpha": None, "se": None}
        row["enters"] = row["eff_dates"] >= 3 and row["eff_codas"] >= 30 and row["off_mode"] >= 10
        if eff:
            w, s = np.array([i[2] for i in eff]), np.array([i[3] for i in eff])
            alpha = s.sum() / w.sum()
            row["alpha"] = float(alpha)
            if len(eff) > 1:
                u = s - alpha * w
                row["se"] = float(math.sqrt(len(eff) / (len(eff) - 1) * (u @ u)) / w.sum())
        out[grp] = row
    return out


def re_hk(a, v):
    """DerSimonian-Laird mean with floored Hartung-Knapp interval. a, v: groups x worlds."""
    k = a.shape[0]
    w = 1 / v
    fixed = (w * a).sum(0) / w.sum(0)
    q = (w * (a - fixed) ** 2).sum(0)
    tau2 = np.maximum(0, (q - (k - 1)) / (w.sum(0) - (w ** 2).sum(0) / w.sum(0)))
    ws = 1 / (v + tau2)
    mean = (ws * a).sum(0) / ws.sum(0)
    hk = (ws * (a - mean) ** 2).sum(0) / (k - 1)
    half = T975[k - 2] * np.sqrt(np.maximum(1, hk) / ws.sum(0))
    return mean, mean - half, mean + half, tau2


def combine(cells, groups, s=None):
    """All numbers of the verdict rule. s: cells x worlds of made-up cross products."""
    keys = [k for k in sorted(cells) if k[0] in groups and moments(cells[k])[0] > 0]
    w = np.array([moments(cells[k])[0] for k in keys])
    real = s is None
    if real:
        s = np.array([moments(cells[k])[1] for k in keys])[:, None]
    alphas, variances = [], []
    for grp in groups:
        i = [j for j, k in enumerate(keys) if k[0] == grp]
        a = s[i].sum(0) / w[i].sum()
        u = s[i] - a * w[i][:, None]
        alphas.append(a)
        variances.append(len(i) / (len(i) - 1) * (u ** 2).sum(0) / w[i].sum() ** 2)
    a, v = np.array(alphas), np.array(variances)
    mean, lo, hi, tau2 = re_hk(a, v)
    pooled, blo, bhi = date_boot(w, s, [k[1] for k in keys])
    loo = np.array([re_hk(np.delete(a, j, 0), np.delete(v, j, 0))[0] for j in range(len(groups))])
    holds = (hi < 1) & (bhi < 1) & (loo < 1).all(0)
    mix = ~holds & (lo > 0.8) & (blo > 0.8)
    if not real:
        return holds, mix
    half = T975[len(groups) - 2] * a.std(0, ddof=1) / math.sqrt(len(groups))
    verdict = "HOLDS" if holds[0] else "MIX" if mix[0] else "CANNOT_TELL"
    return {"entering": list(groups), "re": [mean[0], lo[0], hi[0]], "tau2": tau2[0],
            "date_boot": [pooled[0], blo[0], bhi[0]], "loo": dict(zip(groups, loo[:, 0].tolist())),
            "plain_mean": [a.mean(0)[0], (a.mean(0) - half)[0], (a.mean(0) + half)[0]],
            "dates": len({k[1] for k in keys}), "codas": sum(len(cells[k]) for k in keys),
            "small": bool(holds[0] and lo[0] > 0.8 and blo[0] > 0.8), "verdict": verdict}


def pooled_only(codas, by):
    cells = cells_of(codas, by)
    keys = [k for k in sorted(cells) if moments(cells[k])[0] > 0]
    if len({k[1] for k in keys}) < 3:
        return None
    w, s = (np.array([moments(cells[k])[i] for k in keys]) for i in (0, 1))
    a, lo, hi = date_boot(w, s, [k[1] for k in keys])
    return {"pooled": [a, lo, hi], "dates": len({k[1] for k in keys}), "codas": sum(len(cells[k]) for k in keys)}


def power(name, cells, groups, alphas=(1, 0.9, 0.8, 0.5, 0), tau_groups=(0, 0.2)):
    keys = [k for k in sorted(cells) if k[0] in groups]
    ss = df = 0
    for k in keys:
        by_n = collections.defaultdict(list)
        for n, y in cells[k]:
            by_n[n].append(y)
        for ys in by_n.values():
            ss += sum((y - sum(ys) / len(ys)) ** 2 for y in ys)
            df += len(ys) - 1
    sigma = math.sqrt(ss / df)
    keys = [k for k in keys if moments(cells[k])[0] > 0]
    xs = [np.log([n - 1 for n, _ in cells[k]]) for k in keys]
    dxs = [x - x.mean() for x in xs]
    w = np.array([moments(cells[k])[0] for k in keys])
    gi = np.array([groups.index(k[0]) for k in keys])
    out = []
    for alpha in alphas:
        for tg in tau_groups:
            for td in (0, 0.3):
                rng = np.random.default_rng(SEED)
                slope = alpha + tg * rng.standard_normal((len(groups), WORLDS))[gi] + td * rng.standard_normal((len(keys), WORLDS))
                # s = slope * w + sum(dx * e); e is iid normal, so that sum is normal with variance sigma^2 * w
                s = slope * w[:, None] + sigma * np.sqrt(w)[:, None] * rng.standard_normal((len(keys), WORLDS))
                holds, mix = combine({k: cells[k] for k in keys}, groups, s)
                out.append({"question": name, "sigma": round(sigma, 4), "alpha": alpha, "tau_group": tg, "tau_date": td,
                            "holds": holds.mean(), "mix": mix.mean(), "cannot_tell": round(1 - holds.mean() - mix.mean(), 3)})
    return out


def rounded(o):
    if isinstance(o, dict):
        return {k: rounded(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [rounded(v) for v in o]
    if isinstance(o, float):
        return round(float(o), 6)
    return o


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--s01", required=True)
    ap.add_argument("--s02", required=True)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--power", action="store_true", help="only the made-up worlds; no real slope")
    args = ap.parse_args()
    check_sha(args.s01, "s01")
    check_sha(args.s02, "s02")
    check_sha(coda_pairs.LIST, "pairs")
    args.out.mkdir(parents=True, exist_ok=True)
    s01, contested = load_s01(args.s01)
    codas = s01 + load_s02(args.s02)
    by_clan = cells_of(codas, "clan")

    named = [c for c in s01 if c["whale"]]
    regular = [c for c in codas if max(c["gaps"]) / min(c["gaps"]) <= 1.5 + 1e-9]
    sets = {"A": cells_of(named, "whale"), "B": cells_of(regular, "clan")}
    groups = {q: group_summary(c) for q, c in sets.items()}
    entering = {q: [g for g, r in groups[q].items() if r["enters"]] for q in sets}
    entering = {q: sorted(v) for q, v in entering.items()}

    if args.power:
        rows = [r for q in sets for r in power(q, sets[q], entering[q])]
        with open(args.out / "power.csv", "w", newline="") as f:
            out = csv.DictWriter(f, rows[0], lineterminator="\n")
            out.writeheader()
            out.writerows(rows)
        return

    gate = {}
    for clan, (count, alpha) in GATE.items():
        row = group_summary({k: v for k, v in by_clan.items() if k[0] == clan})[clan]
        if row["codas"] != count or abs(row["alpha"] - alpha) > 5e-5:
            sys.exit(f"gate failed for {clan}: {row['codas']} codas, alpha {row['alpha']:.4f}")
        gate[clan] = [row["codas"], row["alpha"]]

    res = {"gate_t5002_cohorts": gate, "named_codas": len(named), "contested_codas": contested,
           "regular_codas": len(regular), "all_codas": len(codas)}
    for q in sets:
        res[q] = {"groups": groups[q], **combine(sets[q], entering[q])}
    whales = entering["A"]
    cmp = {"A_same_codas_whale_ignored": pooled_only([c for c in named if c["whale"] in whales], "clan"),
           "other_family": pooled_only([c for c in codas if max(c["gaps"]) / min(c["gaps"]) > 1.5 + 1e-9], "clan"),
           "regular_inside_whales": pooled_only([c for c in regular if c["whale"] in whales], "whale")}
    for fam, pat in (("R", r"\d+R\d*"), ("i", r"\d+i"), ("D", r"\d+D\d*")):
        cmp["label_" + fam] = pooled_only([c for c in s01 if re.fullmatch(pat, c["label"])], "clan")
    res["comparisons"] = cmp
    (args.out / "results.json").write_text(json.dumps(rounded(res), indent=1) + "\n")
    for q in sets:
        print(q, res[q]["verdict"], "re", rounded(res[q]["re"]), "boot", rounded(res[q]["date_boot"]))


if __name__ == "__main__":
    main()
