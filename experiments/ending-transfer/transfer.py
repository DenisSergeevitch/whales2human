"""Forecast, at click three, the time to a call's last click. See plan.md."""

import argparse
import csv
from datetime import datetime
from hashlib import sha256
from pathlib import Path

import numpy as np

K = 32
SEED = 20261226
DRAWS = 10_000
MIN_DATE = 10
LOW, HIGH = 0.015, 0.600
TAGS = "106a 114b 119a 061b 078a 085a 090a 091a 097a 100b 103a 115b 133a 134a".split()
SAME = (("078a", "085a"), ("114b", "133a"), ("091a", "097a"))
SHA = {
    "s19a": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "s02": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "s782m": "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71",
    "s03": "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
}


def rows(path, key):
    if sha256(path.read_bytes()).hexdigest() != SHA[key]:
        raise SystemExit(f"{path.name} differs from the pinned {key} table")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def number(text):
    try:
        return float(text)
    except (TypeError, ValueError):
        return 0.0


def eligible(gaps, declared):
    """Gaps in seconds for an eligible call, else None."""
    if declared < 3 or len(gaps) < declared - 1:
        return None
    gaps = gaps[:declared - 1]
    if any(g <= 0 for g in gaps) or not all(LOW <= g <= HIGH for g in gaps[:2]):
        return None
    return gaps


def table(calls):
    """calls: (date, gaps, strata dict). Returns arrays and labels."""
    dates = np.array([c[0] for c in calls])
    g1 = np.array([c[1][0] for c in calls])
    g2 = np.array([c[1][1] for c in calls])
    rest = np.array([sum(c[1][2:]) for c in calls])
    clicks = np.array([len(c[1]) + 1 for c in calls])
    strata = {k: np.array([c[2][k] for c in calls]) for k in (calls[0][2] if calls else {})}
    return dict(date=dates, x=np.column_stack([np.log(g1), np.log(g2)]),
                span=np.log(g1 + g2), r=rest, clicks=clicks, strata=strata)


def ici(row, scale=1.0):
    out = []
    for j in range(1, 60):
        if f"ICI{j}" not in row:
            break
        out.append(number(row[f"ICI{j}"]) * scale)
    return out


def read_s19a(path, round_ms=False):
    calls = []
    for r in rows(path, "s19a"):
        tag = r["REC"][2:6]
        if tag not in TAGS:
            continue
        gaps = ici(r)
        if round_ms:
            gaps = [round(g, 3) for g in gaps]
        gaps = eligible(gaps, int(r["nClicks"]))
        if gaps:
            calls.append((tag, gaps, {}))
    return table(calls)


def read_s02(path):
    calls = []
    for r in rows(path, "s02"):
        if len(r["date"]) != 10:
            continue
        gaps = eligible(ici(r), int(r["nclicks"]))
        if gaps:
            calls.append((r["date"], gaps, {"clan": r["clan_name"], "area": r["loc"]}))
    return table(calls)


def read_s782m(path, contaminated=False):
    calls = []
    for r in rows(path, "s782m"):
        if r["codacontam"] != "clean" and not contaminated:
            continue
        gaps = eligible(ici(r), int(r["nclicks"]))
        if gaps:
            day = datetime.strptime(r["date"], "%m/%d/%Y").date().isoformat()
            calls.append((day, gaps, {"area": r["loc"]}))
    return table(calls)


def read_s03(path):
    raw = rows(path, "s03")
    first = sorted(number(r["ICI1"]) for r in raw if number(r["ICI1"]) > 0)
    scale = 0.001 if first[len(first) // 2] > 5 else 1.0
    calls = []
    for r in raw:
        gaps = ici(r, scale)
        declared = 1 + sum(g > 0 for g in gaps)
        gaps = eligible([g for g in gaps if g > 0], declared)
        if gaps:
            calls.append((r["date"], gaps, {}))
    return table(calls)


def nearest(query, train, k, banned=None):
    """Indices of the k nearest training rows, ties by training order."""
    if query.ndim == 1:
        query, train = query[:, None], train[:, None]
    out = np.empty((len(query), k), dtype=np.int64)
    for a in range(0, len(query), 500):
        q = query[a:a + 500]
        d = ((q[:, None, :] - train[None, :, :]) ** 2).sum(axis=2)
        if banned is not None:
            d[banned[a:a + 500]] = np.inf
        out[a:a + 500] = np.argsort(d, axis=1, kind="stable")[:, :k]
    return out


def crps(values, truth):
    """values: (n, m) forecast values for n calls. truth: (n,)."""
    v = np.sort(values, axis=1)
    m = v.shape[1]
    spread = (v * (2 * np.arange(m) - m + 1)).sum(axis=1) / (m * m)
    return np.abs(v - truth[:, None]).mean(axis=1) - spread


def crps_all(pool, truth, banned=None):
    """CRPS of the whole pool as one forecast; banned masks pool rows per call."""
    out = np.empty(len(truth))
    order = np.argsort(pool, kind="stable")
    v = pool[order]
    for a in range(0, len(truth), 500):
        t = truth[a:a + 500]
        if banned is None:
            m = len(v)
            spread = (v * (2 * np.arange(m) - m + 1)).sum() / (m * m)
            out[a:a + 500] = np.abs(v[None, :] - t[:, None]).mean(axis=1) - spread
            continue
        keep = ~banned[a:a + 500][:, order]
        m = keep.sum(axis=1)
        rank = np.cumsum(keep, axis=1) - 1
        spread = (keep * v[None, :] * (2 * rank - m[:, None] + 1)).sum(axis=1) / (m * m)
        out[a:a + 500] = (keep * np.abs(v[None, :] - t[:, None])).sum(axis=1) / m - spread
    return out


def forecasts(target, train, k=K, local=True):
    """Per-call CRPS of every forecast."""
    out = {
        "full": crps(train["r"][nearest(target["x"], train["x"], k)], target["r"]),
        "none": crps_all(train["r"], target["r"]),
        "tempo": crps(train["r"][nearest(target["span"], train["span"], k)], target["r"]),
    }
    if local:
        same = target["date"][:, None] == target["date"][None, :]
        out["local none"] = crps_all(target["r"], target["r"], same)
        out["local full"] = crps(target["r"][nearest(target["x"], target["x"], k, same)],
                                 target["r"])
    return out


def by_date(dates, score, minimum=MIN_DATE):
    names, index, count = np.unique(dates, return_inverse=True, return_counts=True)
    means = np.bincount(index, weights=score) / count
    return names[count >= minimum], means[count >= minimum]


def gain(dates, score, name, base, minimum=MIN_DATE, draws=DRAWS, seed=SEED):
    _, a = by_date(dates, score[name], minimum)
    names, b = by_date(dates, score[base], minimum)
    out = dict(dates=len(names), full=a.mean(), base=b.mean(),
               gain=100 * (1 - a.mean() / b.mean()), better=int((a < b).sum()))
    if draws:
        pick = np.random.default_rng(seed).integers(0, len(names), (draws, len(names)))
        g = 100 * (1 - a[pick].mean(axis=1) / b[pick].mean(axis=1))
        out["low"], out["high"] = np.percentile(g, [2.5, 97.5])
    return out


def decide(none, tempo):
    if none["gain"] <= 0:
        return "FAILED"
    held = (none["gain"] >= 5 and tempo["gain"] >= 2 and none["low"] > 0 and tempo["low"] > 0
            and 2 * none["better"] > none["dates"] and 2 * tempo["better"] > tempo["dates"])
    return "HELD" if held else "UNDECIDED"


def line(label, g):
    rng = f" ({g['low']:+.2f} to {g['high']:+.2f})" if "low" in g else ""
    return (f"{label}: {g['full']:.6f} against {g['base']:.6f} s, gain {g['gain']:+.2f}%{rng}, "
            f"better on {g['better']} of {g['dates']} dates")


def subset(target, keep):
    out = {k: v[keep] for k, v in target.items() if k != "strata"}
    out["strata"] = {k: v[keep] for k, v in target["strata"].items()}
    return out


def report(name, target, train, decisive=True):
    score = forecasts(target, train)
    d = target["date"]
    print(f"\n== {name}: {len(d)} eligible calls on {len(np.unique(d))} dates")
    none, tempo = gain(d, score, "full", "none"), gain(d, score, "full", "tempo")
    print(line("Full against no opening", none))
    print(line("Full against tempo", tempo))
    if decisive:
        print("DECISION", decide(none, tempo))
    print(line("1. Full against local, no opening", gain(d, score, "full", "local none")))
    local = gain(d, score, "local full", "local none")
    print(line("1. Local full against local, no opening", local))
    print(line("1. Local full against no opening", gain(d, score, "local full", "none")))
    rng = np.random.default_rng(SEED)
    moved = dict(target, x=target["x"][rng.permutation(len(d))])
    print(line("2. Openings moved, against no opening",
               gain(d, {"full": forecasts(moved, train, local=False)["full"], "none": score["none"]},
                    "full", "none", draws=0)))
    for label, keep in (("3. Without three clicks", target["clicks"] > 3),
                        ("3. Five clicks or more", target["clicks"] >= 5)):
        part = {k: v[keep] for k, v in score.items()}
        print(line(f"{label}, no opening", gain(d[keep], part, "full", "none", draws=0)))
        print(line(f"{label}, tempo", gain(d[keep], part, "full", "tempo", draws=0)))
    for key, values in target["strata"].items():
        for v in sorted(set(values)):
            keep = values == v
            if len(by_date(d[keep], score["full"][keep])[0]) < 3:
                continue
            part = {k: s[keep] for k, s in score.items()}
            print(line(f"4. {key} {v}, {int(keep.sum())} calls, no opening",
                       gain(d[keep], part, "full", "none", draws=0)))
            print(line(f"4. {key} {v}, tempo", gain(d[keep], part, "full", "tempo", draws=0)))
    for k in (8, 128):
        s = forecasts(target, train, k, local=False)
        print(line(f"4. {k} neighbours, no opening", gain(d, s, "full", "none", draws=0)))
        print(line(f"4. {k} neighbours, tempo", gain(d, s, "full", "tempo", draws=0)))
    for base in ("none", "tempo"):
        a, b = score["full"].mean(), score[base].mean()
        print(f"5. Every call once, {base}: {a:.6f} against {b:.6f} s, gain {100 * (1 - a / b):+.2f}%")
    return score


def home(train, shuffle=False):
    """Dominica alone: each tag forecast from the tags of other wearers."""
    r = train["r"].copy()
    if shuffle:
        r = np.random.default_rng(SEED).permutation(r)
    score = {k: np.empty(len(r)) for k in ("full", "none", "tempo")}
    for tag in TAGS:
        out = {tag} | {b for pair in SAME for a, b in (pair, pair[::-1]) if a == tag}
        test, fit = train["date"] == tag, ~np.isin(train["date"], list(out))
        t = dict(x=train["x"][test], span=train["span"][test], r=r[test])
        f = dict(x=train["x"][fit], span=train["span"][fit], r=r[fit])
        for k, v in forecasts(t, f, local=False).items():
            score[k][test] = v
    label = "shuffled" if shuffle else "as recorded"
    for base in ("none", "tempo"):
        print(line(f"Dominica {label}, full against {base}", gain(train["date"], score, "full", base)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s19a", type=Path)
    parser.add_argument("--s02", type=Path)
    parser.add_argument("--s782m", type=Path)
    parser.add_argument("--s03", type=Path)
    args = parser.parse_args()
    train = read_s19a(args.s19a)
    print(f"Training: {len(train['r'])} Dominica calls on {len(TAGS)} tags, "
          f"{int((train['clicks'] == 3).sum())} of three clicks")
    if not args.s02:
        home(train)
        home(train, shuffle=True)
        return
    verdicts = []
    for name, path, reader in (("S02 Pacific", args.s02, read_s02),
                               ("S782M Mediterranean", args.s782m, read_s782m)):
        target = reader(path)
        score = report(name, target, train)
        d = target["date"]
        verdicts.append(decide(gain(d, score, "full", "none"), gain(d, score, "full", "tempo")))
        rounded = forecasts(target, read_s19a(args.s19a, round_ms=True), local=False)
        print(line("6. Training gaps rounded to 1 ms, no opening", gain(d, rounded, "full", "none", draws=0)))
        print(line("6. Training gaps rounded to 1 ms, tempo", gain(d, rounded, "full", "tempo", draws=0)))
    with_contam = read_s782m(args.s782m, contaminated=True)
    s = forecasts(with_contam, train, local=False)
    print(line("4. Mediterranean with contaminated calls, no opening",
               gain(with_contam["date"], s, "full", "none", draws=0)))
    print(line("4. Mediterranean with contaminated calls, tempo",
               gain(with_contam["date"], s, "full", "tempo", draws=0)))
    report("S03 Galápagos 2023, reported only", read_s03(args.s03), train, decisive=False)
    print("\nVERDICT", "TRANSFERRED" if verdicts == ["HELD", "HELD"] else
          "FAILED" if "FAILED" in verdicts else "UNDECIDED", verdicts)


if __name__ == "__main__":
    main()
