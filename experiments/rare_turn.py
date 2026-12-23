"""Does a rare coda from another voice predict that the tag wearer turns?

Implements experiments/rare-turn-plan.md. Usage:
    python -I experiments/rare_turn.py "$D" [--details]
    python -I experiments/rare_turn.py --selftest
where $D holds S01/, S19A/ and S06/ as listed in the SHA-256 manifests.
"""
import argparse
import csv
import hashlib
import math
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
SEC = 10_000_000                      # S01 times have at most 7 decimals
TOL = SEC // 500                      # 2 ms
DEV = {"2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02",
       "2015-03-19", "2015-03-26", "2015-03-31"}
RELEASE = {"061b": 26830, "078a": 35600, "085a": 34260, "090b": 32485,
           "106a": 30655, "106b": 32175, "114b": 23390,
           "119a": 33470, "119b": 31620}
SENSORS = {"106a": "sw14_106aprh10.mat", "106b": "sw14_106bprh10.mat",
           "119a": "sw14_119aprh10.mat", "119b": "sw14_119bprh10.mat",
           "078a": "sw15_078aprh10.mat", "078b": "sw15_078bprh10.mat",
           "078c": "sw15_078cprh10.mat", "090a": "sw15_090aprh10.mat",
           "090b": "sw15_090bprh10.mat", "091a": "sw15_091aprh10.mat",
           "091b": "sw15_091bprh10.mat", "100a": "sw15_100aprh10.mat",
           "100b": "sw15_100bprh10.mat", "133a": "sw16_133aprh10.mat",
           "133b": "sw16_133bprh13.mat"}
# S06 files that returned HTTP 403 when the plan was frozen and are now present
# and hash-checked. The plan's no_sensor rule ("there is no local sensor file
# for the tag") admits them; --tags original keeps the first 15 only.
ADDED = {"061b": "sw15_061bprh10.mat", "085a": "sw15_085aprh10.mat",
         "097a": "sw15_097aprh10.mat", "114a": "sw14_114aprh10.mat",
         "114b": "sw14_114bprh10.mat", "115b": "sw16_115bprh10.mat",
         "134a": "sw16_134aprh13.mat"}
BINS = 40
# Rarity counting dates. "plan" (primary since review): every development date
# used for training, as the frozen plan says ("the whole S01 dialogue file on the
# training dates only"). "as-scored": only dates that have a retained training
# case, as first published (left out 2014-04-24, 2015-03-02 and 2015-03-26).
CONFIG = {"rarity": "plan", "collision": "click", "s19a_dates": False, "tags": "all"}


def sensors():
    return dict(SENSORS, **ADDED) if CONFIG["tags"] == "all" else SENSORS
# Collision reading of plan step 5 ("another annotated mark ... falls within 2 ms
# of one of the cue's clicks. Only marks at or before t0 count"). "click"
# (primary): a mark is one annotated click; any click of another row at or
# before t0 counts. "mark" (sensitivity): a mark is a whole annotated row, which
# counts only if its last click is at or before t0.
LAMBDA = 0.01
HORIZON, HIST, LONG = 20, 20, 60      # seconds
STEEP = 70.0
NAMES = ("turn_prev20", "turn_prev60_20", "depth", "vspeed", "abs_pitch5",
         "wearer_codas60", "other_codas60")


def manifest():
    out = {}
    for name in ("inputs.sha256", "recipient/inputs.sha256",
                 "paired-opening.sha256", "rare-turn.sha256"):
        for line in (HERE / name).read_text().splitlines():
            sha, path = line.split()
            out[path] = sha
            out[Path(path).name] = sha
    return out


HASHES = manifest()


def checked(path):
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != HASHES.get(f"{path.parent.name}/{path.name}", HASHES.get(path.name)):
        raise ValueError(f"Unexpected input: {path}")
    return path


def ticks(value):
    t = Decimal(value) * SEC
    if t != int(t):
        raise ValueError("Unexpected time precision")
    return int(t)


def iso(date):
    d, m, y = date.replace("/", "-").split("-")
    return f"{y}-{m}-{d}"


def load_codas(root):
    """S01 dialogue rows with tag-clock click times (ticks) and the tag date."""
    dates_by_num = {}
    with checked(root / "S01/DominicaCodas.csv").open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            dates_by_num[r["codaNUM2018"]] = iso(r["Date"])
    join = {}
    with checked(root / "S19A/dswp-2014-2016-retagged-maor-2025.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            join[r["REC"], round(float(r["TsTo"]), 3)] = r["codaNUM2018"]
    rows, tag_dates = [], defaultdict(set)
    with checked(root / "S01/sperm-whale-dialogues.csv").open(newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            n = int(r["nClicks"])
            gaps = [ticks(r[f"ICI{k}"]) for k in range(1, n)]
            start = ticks(r["TsTo"])
            times = [start]
            for g in gaps:
                times.append(times[-1] + g)
            tag = r["REC"][2:6]
            rows.append({"row": i, "tag": tag, "role": int(r["Whale"]),
                         "n": n, "gaps": gaps, "times": times, "end": times[-1]})
            num = join.get((r["REC"], round(float(r["TsTo"]), 3)))
            if num in dates_by_num:
                tag_dates[tag].add(dates_by_num[num])
    dates = {}
    for tag, found in tag_dates.items():
        if len(found) != 1:
            raise ValueError(f"Tag {tag} has several dates: {found}")
        dates[tag] = found.pop()
    if CONFIG["s19a_dates"]:
        # Post hoc sensitivity: a tag with no joined DominicaCodas date takes the
        # unanimous numeric S19A `Date` of its rows (133a: 2016-05-12).
        s19 = defaultdict(set)
        with checked(root / "S19A/dswp-2014-2016-retagged-maor-2025.csv").open(newline="") as f:
            for r in csv.DictReader(f):
                if r["Date"].replace("-", "").isdigit():
                    s19[r["REC"][2:6]].add(iso(r["Date"]))
        for tag in {r["tag"] for r in rows} - set(dates):
            if len(s19.get(tag, ())) == 1:
                dates[tag] = next(iter(s19[tag]))
    for r in rows:
        r["date"] = dates.get(r["tag"])
    return rows


def flag_duplicates(rows):
    """Role-1 codas repeated on another tag of the same date; flag both sides."""
    flagged = set()
    by_date = defaultdict(list)
    for r in rows:
        if r["date"]:
            by_date[r["date"]].append(r)
    for group in by_date.values():
        for a in group:
            if a["role"] != 1:
                continue
            for b in group:
                if (b["tag"] != a["tag"] and b["n"] == a["n"] and all(
                        abs(x - y) <= TOL for x, y in zip(a["gaps"], b["gaps"]))):
                    flagged.add(a["row"])
                    flagged.add(b["row"])
    return flagged


def rarity_table(rows, train_dates):
    counts = Counter(r["n"] for r in rows if r["role"] >= 2 and r["date"] in train_dates)
    total = sum(counts.values())
    return lambda n: -math.log((counts[n] + 1) / (total + BINS))


def rarity_total(rows, train_dates):
    return sum(1 for r in rows if r["role"] >= 2 and r["date"] in train_dates)


def dev_cases(cases):
    return [c for c in cases if c["date"] in DEV]


class Tag:
    def __init__(self, root, tag):
        from scipy.io import loadmat
        path = checked(root / "S06" / sensors()[tag])
        d = loadmat(path, squeeze_me=True, variable_names=["p", "pitch", "head", "fs"])
        self.fs = Fraction(str(float(d["fs"])))
        n = len(d["p"])
        if tag in RELEASE:
            n = min(n, int((RELEASE[tag] - 30) * self.fs))
        self.p = np.array(d["p"][:n], float)
        self.p[0] = self.p[1]
        self.pitch = np.degrees(np.array(d["pitch"][:n], float))
        self.head = np.degrees(np.array(d["head"][:n], float))
        self.n = n

    def index(self, t_ticks):
        """Last sample at or before t (floor, never round)."""
        return math.floor(Fraction(t_ticks, SEC) * self.fs)


def turn(head, idx):
    h = head[np.asarray(idx)]
    step = (np.diff(h) + 180.0) % 360.0 - 180.0
    return float(np.abs(step).sum())


def features(tag, t0, wearer_ends, other_ends):
    """Everything here uses samples with index <= floor(t0 * fs)."""
    i0 = tag.index(t0)
    back = [tag.index(t0 - j * SEC) for j in range(0, LONG + 1)]
    prev20 = turn(tag.head, back[HIST::-1])
    prev60 = turn(tag.head, back[LONG:HIST - 1:-1])
    i5 = tag.index(t0 - 5 * SEC)
    vspeed = (tag.p[i0] - tag.p[i5]) / 5.0
    pitch5 = float(np.abs(tag.pitch[i5:i0 + 1]).mean())
    lo = t0 - LONG * SEC
    w = sum(lo <= e <= t0 for e in wearer_ends)
    o = sum(lo <= e <= t0 for e in other_ends)
    return [math.log1p(prev20), math.log1p(prev60), float(tag.p[i0]), vspeed,
            pitch5, float(w), float(o)]


def outcome(tag, t0):
    idx = [tag.index(t0 + j * SEC) for j in range(0, HORIZON + 1)]
    return math.log1p(turn(tag.head, idx))


def select(root, rows, flagged, by_end=False):
    """Return retained cases and the exclusion counter.

    A case is blocked if the cue is a flagged row or if any click of a flagged
    row lies in the history window [t0 - 60 s, t0] (by_end=False, primary).
    by_end=True reproduces the frozen plan wording: only flagged rows whose
    last click lies in that window block a case.
    """
    reasons = Counter()
    cases = []
    by_tag = defaultdict(list)
    for r in rows:
        by_tag[r["tag"]].append(r)
    for tag_name in sorted(by_tag):
        tag_rows = by_tag[tag_name]
        cues = sorted((r for r in tag_rows if r["role"] >= 2), key=lambda r: r["end"])
        if tag_name not in sensors() or not (root / "S06" / sensors()[tag_name]).exists():
            reasons["no_sensor"] += len(cues)
            continue
        if tag_rows[0]["date"] is None:
            reasons["no_date"] += len(cues)
            continue
        tag = Tag(root, tag_name)
        marks = sorted((t, r["row"], r["end"]) for r in tag_rows for t in r["times"])
        mark_t = np.array([m[0] for m in marks], dtype=np.int64)
        flagged_marks = sorted(t for r in tag_rows if r["row"] in flagged
                               for t in ([r["end"]] if by_end else r["times"]))
        wearer_ends = [r["end"] for r in tag_rows if r["role"] == 1]
        last_kept = None
        for c in cues:
            t0 = c["end"]
            lo_i, hi_i = tag.index(t0 - LONG * SEC), tag.index(t0 + HORIZON * SEC)
            if lo_i < 1 or hi_i >= tag.n or not all(
                    np.isfinite(a[lo_i:hi_i + 1]).all()
                    for a in (tag.p, tag.pitch, tag.head)):
                reasons["coverage"] += 1
                continue
            if c["row"] in flagged or any(t0 - LONG * SEC <= e <= t0 for e in flagged_marks):
                reasons["duplicate"] += 1
                continue
            hit = False
            for t in c["times"]:
                a = np.searchsorted(mark_t, t - TOL, "left")
                b = np.searchsorted(mark_t, min(t + TOL, t0), "right")
                if CONFIG["collision"] == "mark":
                    b = np.searchsorted(mark_t, t + TOL, "right")
                if any(marks[k][1] != c["row"] and (CONFIG["collision"] == "click" or marks[k][2] <= t0)
                       for k in range(a, b)):
                    hit = True
                    break
            if hit:
                reasons["collision"] += 1
                continue
            i20, i0 = tag.index(t0 - HIST * SEC), tag.index(t0)
            if np.abs(tag.pitch[i20:i0 + 1]).max() > STEEP:
                reasons["steep"] += 1
                continue
            if last_kept is not None and t0 - last_kept < HORIZON * SEC:
                reasons["overlap"] += 1
                continue
            last_kept = t0
            other_ends = [r["end"] for r in tag_rows if r["role"] >= 2 and r["row"] != c["row"]]
            cases.append({"row": c["row"], "tag": tag_name, "date": c["date"],
                          "n": c["n"], "t0": t0, "gaps": c["gaps"],
                          "x": features(tag, t0, wearer_ends, other_ends),
                          "y": outcome(tag, t0)})
    reasons["retained"] = len(cases)
    return cases, reasons


def ridge_fit(X, y):
    mu, sd = X.mean(0), X.std(0)
    sd[sd == 0] = 1.0
    Z = (X - mu) / sd
    n, k = Z.shape
    Zc, yc = Z - Z.mean(0), y - y.mean()
    beta = np.linalg.solve(Zc.T @ Zc / n + LAMBDA * np.eye(k), Zc.T @ yc / n)
    b0 = y.mean() - Z.mean(0) @ beta
    return lambda Xn: b0 + ((Xn - mu) / sd) @ beta, beta


def design(cases, rar, cue, length=False):
    X = []
    for c in cases:
        row = list(c["x"])
        if length:
            row.append(math.log(c["n"]))
        if cue:
            row.append(c["cue"] if "cue" in c else rar(c["n"]))
        X.append(row)
    return np.array(X)


def rarity_dates(train, drop=()):
    """Dates whose non-wearer codas define rarity for a fit on `train`.

    `drop` names development dates withheld from training (leave-one-out and
    dominant-date refits)."""
    if CONFIG["rarity"] == "as-scored":
        return {c["date"] for c in train}
    return DEV - set(drop)


def score(rows, train, test, length=False, cue_key=None, drop=()):
    """Return (gain, mse_base, mse_cue, beta_cue, per-date gains, preds)."""
    rar = rarity_table(rows, rarity_dates(train, drop))

    def cuevals(cs):
        return [dict(c, cue=(c[cue_key] if cue_key else rar(c["n"]))) for c in cs]
    tr, te = cuevals(train), cuevals(test)
    ytr = np.array([c["y"] for c in tr])
    yte = np.array([c["y"] for c in te])
    base, _ = ridge_fit(design(tr, rar, False, length), ytr)
    full, beta = ridge_fit(design(tr, rar, True, length), ytr)
    pb, pf = base(design(te, rar, False, length)), full(design(te, rar, True, length))
    eb, ef = (yte - pb) ** 2, (yte - pf) ** 2
    per = {}
    for d in sorted({c["date"] for c in te}):
        m = np.array([c["date"] == d for c in te])
        per[d] = (int(m.sum()), float(eb[m].mean() - ef[m].mean()))
    return float(eb.mean() - ef.mean()), float(eb.mean()), float(ef.mean()), float(beta[-1]), per, (pb, pf)


def placebo_gains(rows, cases, placebo):
    """Permute click counts (hence rarity) within each tag, seed 20261220, refit."""
    rng = np.random.default_rng(20261220)
    plac = []
    for _ in range(placebo):
        perm = []
        for t in sorted({c["tag"] for c in cases}):
            cs = [c for c in cases if c["tag"] == t]
            ns = rng.permutation([c["n"] for c in cs])
            perm += [dict(c, n=int(k)) for c, k in zip(cs, ns)]
        pd_, pl = [c for c in perm if c["date"] in DEV], [c for c in perm if c["date"] not in DEV]
        plac.append(score(rows, pd_, pl)[0])
    return plac


def dates_needed(per):
    """Plan: "> 0 on at least 2 of the 3 later dates". With another number of
    later dates (all sensor files give four) this is read as at least two thirds,
    rounded up: a post hoc generalisation, fixed before the added tags were scored."""
    return math.ceil(2 * len(per) / 3)


def grid(root, placebo):
    """Every reading: collision x rarity x tag set. Prints one line each."""
    print("collision,rarity,tags,n,later_n,gain,beta,per_date_gains,placebo95,placebo_share,"
          "c1_gain,c2_beta,c3_dates,c4_placebo,verdict")
    for tags, s19 in (("original", False), ("original", True), ("all", False), ("all", True)):
        for collision in ("click", "mark"):
            for rarity in ("as-scored", "plan"):
                CONFIG.update(tags=tags, s19a_dates=s19, collision=collision, rarity=rarity)
                rows = load_codas(root)
                cases, _ = select(root, rows, flag_duplicates(rows))
                dev = dev_cases(cases)
                later = [c for c in cases if c["date"] not in DEV]
                g, _, _, b, per, _ = score(rows, dev, later)
                plac = placebo_gains(rows, cases, placebo)
                q95 = float(np.quantile(plac, 0.95))
                pos = sum(v > 0 for _, v in per.values())
                ok = [g > 0, b > 0, pos >= dates_needed(per), g > q95]
                verdict = ("INCONCLUSIVE" if len(later) < 20 else
                           "SUPPORTED" if all(ok) else "NOT SUPPORTED")
                label = tags + ("+s19a-dates" if s19 else "")
                print(f"{collision},{rarity},{label},{len(cases)},{len(later)},{g:+.5f},{b:+.3f},"
                      + " ".join(f"{gd:+.4f}" for _, gd in per.values())
                      + f",{q95:+.5f},{np.mean(np.array(plac) < g) * 100:.1f}%,"
                      + f"{ok[0]},{ok[1]},{pos}/{len(per)},{ok[3]},{verdict}")


def report(rows, cases, placebo=200, details=False):
    """Score the retained cases and print the verdict; return the verdict."""
    dev = [c for c in cases if c["date"] in DEV]
    later = [c for c in cases if c["date"] not in DEV]
    dev_dates = sorted({c["date"] for c in dev})
    print(f"\nDevelopment: {len(dev)} cases on {len(dev_dates)} dates; later: {len(later)} cases")
    if not dev or not later:
        # Nothing to fit or nothing to score (e.g. every later tag is no_sensor).
        verdict = "INCONCLUSIVE (no later cases)" if not later else "INCONCLUSIVE (no development cases)"
        print(f"\nPRIMARY later dates: n={len(later)}; scoring skipped")
        print(f"  Verdict: {verdict}")
        return verdict

    print("\nDevelopment, leave one date out (gain = MSE base - MSE cue)")
    for d in dev_dates if len(dev_dates) > 1 else ():
        g, mb, mf, b, _, _ = score(rows, [c for c in dev if c["date"] != d], [c for c in dev if c["date"] == d],
                                   drop=(d,))
        print(f"  {d}: n={sum(c['date'] == d for c in dev):3d} gain={g:+.6f} base={mb:.6f} beta={b:+.4f}")

    g, mb, mf, b, per, _ = score(rows, dev, later)
    print(f"\nPRIMARY later dates: n={len(later)} gain={g:+.8f} MSE base={mb:.8f} cue={mf:.8f} "
          f"rarity beta (std units)={b:+.6f}")
    for d, (n, gd) in per.items():
        print(f"  {d}: n={n:3d} gain={gd:+.8f}")
    pos = sum(gd > 0 for _, gd in per.values())

    plac = placebo_gains(rows, cases, placebo)
    q95 = float(np.quantile(plac, 0.95))
    print(f"  Placebo (within-tag permutation, {placebo} runs): median={np.median(plac):+.8f} "
          f"95th={q95:+.8f}; real exceeds {np.mean(np.array(plac) < g) * 100:.1f}%")

    need = dates_needed(per)
    ok = [g > 0, b > 0, pos >= need, g > q95]
    print(f"  Criteria: gain>0 {ok[0]}; beta>0 {ok[1]}; dates positive {pos}/{len(per)} "
          f"(need {need}) {ok[2]}; beats placebo {ok[3]}")
    if len(later) < 20:
        verdict = "INCONCLUSIVE (fewer than 20 later cases)"
    else:
        verdict = "SUPPORTED" if all(ok) else "NOT SUPPORTED"
    print(f"  Verdict: {verdict}")

    g2, _, _, b2, per2, _ = score(rows, dev, later, length=True)
    print(f"\nSecondary (baseline + ln clicks, then + rarity): gain={g2:+.8f} beta={b2:+.6f} "
          + " ".join(f"{d}:{gd:+.6f}" for d, (_, gd) in per2.items()))
    # Rival alone: does ln(click count) help instead of rarity?
    for c in cases:
        c["lnn"] = math.log(c["n"])
    g3, _, _, b3, per3, _ = score(rows, dev, later, cue_key="lnn")
    print(f"Rival (baseline + ln clicks instead of rarity): gain={g3:+.8f} beta={b3:+.6f} "
          + " ".join(f"{d}:{gd:+.6f}" for d, (_, gd) in per3.items()))

    print("\nDominant-group check: drop one development date from TRAINING, refit, score later dates")
    for d in dev_dates if len(dev_dates) > 1 else ():
        train = [c for c in dev if c["date"] != d]
        gd, mbd, _, bd, perd, _ = score(rows, train, later, drop=(d,))
        print(f"  without {d}: gain={gd:+.8f} base MSE={mbd:.6f} beta={bd:+.6f} "
              f"max train depth={max(c['x'][2] for c in train):.1f} m positive dates "
              f"{sum(v > 0 for _, v in perd.values())}/{len(perd)}")
    for d in per:
        rest = [c for c in later if c["date"] != d]
        if not rest:
            print(f"  later dates without {d}: no cases left; skipped")
            continue
        gd = score(rows, dev, rest)[0]
        print(f"  later dates without {d}: gain={gd:+.8f}")

    if details:
        _, _, _, _, _, (pb, pf) = score(rows, dev, later)
        rar = rarity_table(rows, rarity_dates(dev))
        print("\nrow,tag,date,clicks,t0_s,rarity," + ",".join(NAMES) + ",y,turn_deg,pred_base,pred_cue")
        for c, b_, f_ in zip(later, pb, pf):
            print(f"{c['row']},{c['tag']},{c['date']},{c['n']},{c['t0'] / SEC:.4f},{rar(c['n']):.4f},"
                  + ",".join(f"{v:.4f}" for v in c["x"]) + f",{c['y']:.4f},{math.expm1(c['y']):.1f},{b_:.9f},{f_:.9f}")

    return verdict


def selftest():
    """Synthetic cohorts: an empty or tiny later cohort must end INCONCLUSIVE, not crash."""
    import contextlib
    import io
    import tempfile
    rng = np.random.default_rng(1)
    dev_dates = sorted(DEV)[:3]
    rows = [{"row": i, "tag": "106a", "role": 2, "n": int(n), "date": dev_dates[i % 3]}
            for i, n in enumerate(rng.choice([4, 5, 5, 5, 6, 8], 60))]

    def case(i, date, tag):
        return {"row": i, "tag": tag, "date": date, "n": int(rng.choice([5, 6, 8])),
                "t0": i * 30 * SEC, "gaps": [], "x": list(rng.normal(size=len(NAMES))),
                "y": float(rng.normal(3, 1))}
    dev = [case(i, dev_dates[i % 3], "106a") for i in range(30)]
    quiet = io.StringIO()
    # 1. Real selection path: no S06 files at all, so every candidate is no_sensor.
    with tempfile.TemporaryDirectory() as empty:
        sel_rows = [dict(r, gaps=[], times=[r["row"] * SEC], end=r["row"] * SEC) for r in rows]
        cases, reasons = select(Path(empty), sel_rows, set())
        assert cases == [] and reasons["no_sensor"] == len(rows), dict(reasons)
        with contextlib.redirect_stdout(quiet):
            v = report(rows, cases, placebo=5)
        assert v.startswith("INCONCLUSIVE"), v
    # 2. Development cases but an empty later cohort.
    with contextlib.redirect_stdout(quiet):
        v = report(rows, dev, placebo=5)
    assert v == "INCONCLUSIVE (no later cases)", v
    # 3. A later cohort of 5 cases on a single date: scored, but below the 20-case floor.
    later = [case(100 + i, "2015-04-01", "091a") for i in range(5)]
    with contextlib.redirect_stdout(quiet):
        v = report(rows, dev + later, placebo=5)
    assert v == "INCONCLUSIVE (fewer than 20 later cases)", v
    print("selftest OK: no sensor files, an empty later cohort and a 5-case later cohort "
          "all end INCONCLUSIVE without an error")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path, nargs="?")
    ap.add_argument("--details", action="store_true")
    ap.add_argument("--selftest", action="store_true",
                    help="synthetic check of the empty and small later-cohort paths")
    ap.add_argument("--placebo", type=int, default=200)
    ap.add_argument("--log-depth", action="store_true",
                    help="post hoc sensitivity: use ln(1 + depth) in the baseline")
    ap.add_argument("--rarity", choices=("plan", "as-scored"), default="plan",
                    help="rarity counts: every training development date (plan, primary) "
                         "or only dates with a retained case (as first published)")
    ap.add_argument("--collision", choices=("click", "mark"), default="click",
                    help="plan step 5: clicks at or before t0 veto (primary) or only whole "
                         "rows that end by t0 veto (sensitivity)")
    ap.add_argument("--s19a-dates", action="store_true",
                    help="post hoc: date a tag with no joined DominicaCodas date by its S19A Date")
    ap.add_argument("--tags", choices=("all", "original"), default="all",
                    help="S06 files read: every annotated tag with a pinned file (all, primary) "
                         "or the 15 available when the plan was frozen (original)")
    ap.add_argument("--grid", action="store_true",
                    help="print the primary score under every collision x rarity x tag-set reading")
    ap.add_argument("--by-end", action="store_true",
                    help="frozen-plan duplicate rule (flagged row ends in history)")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        return
    if a.root is None:
        ap.error("root is required unless --selftest is given")
    if a.grid:
        grid(a.root, a.placebo)
        return
    CONFIG["rarity"] = a.rarity
    CONFIG["collision"] = a.collision
    CONFIG["s19a_dates"] = a.s19a_dates
    CONFIG["tags"] = a.tags
    print(f"Configuration: tags={a.tags} rarity={a.rarity} collision={a.collision}"
          + (" s19a-dates (post hoc)" if a.s19a_dates else ""))
    rows = load_codas(a.root)
    flagged = flag_duplicates(rows)
    tag_dates = {}
    for r in rows:
        tag_dates.setdefault(r["tag"], r["date"])
    print("Tag dates from DominicaCodas.csv:", ", ".join(
        f"{t}={d}" for t, d in sorted(tag_dates.items())))
    print(f"Flagged role-1 cross-view duplicates: {len(flagged)} rows "
          f"({sum(1 for r in rows if r['row'] in flagged and r['role'] == 1)} role-1)")
    cases, reasons = select(a.root, rows, flagged, a.by_end)
    if not a.by_end:
        _, alt = select(a.root, rows, flagged, True)
        print(f"Duplicate rule: any flagged click in history blocks; "
              f"{reasons['duplicate'] - alt['duplicate']} more blocked than the end-only rule")
    if a.log_depth:
        for c in cases:
            c["x"][2] = math.log1p(max(c["x"][2], 0.0))
        print("POST HOC SENSITIVITY: depth enters as ln(1 + depth)")
    cand = sum(r["role"] >= 2 for r in rows)
    print(f"\nNon-wearer codas (candidates): {cand}")
    for k in ("no_sensor", "no_date", "coverage", "duplicate", "collision", "steep", "overlap", "retained"):
        print(f"  {k:10s} {reasons[k]}")
    total = sum(reasons.values())
    print(f"  {'total':10s} {total}  {'reconciled' if total == cand else 'MISMATCH'}")
    if total != cand:
        raise SystemExit("Exclusion accounting does not reconcile")

    print("\nRetained cases by date and tag (mean y = ln(1 + 20 s turn in degrees))")
    by = defaultdict(list)
    for c in cases:
        by[c["date"], c["tag"]].append(c)
    for (d, t), cs in sorted(by.items()):
        ys = [c["y"] for c in cs]
        print(f"  {d} {t} {'dev' if d in DEV else 'later':5s} n={len(cs):3d} "
              f"mean_y={np.mean(ys):.4f} median_turn={np.median(np.expm1(ys)):.1f} "
              f"clicks: {dict(sorted(Counter(c['n'] for c in cs).items()))}")
    # Shared cue events across tags (same date, equal count, gaps within 2 ms)
    shared = 0
    for i, c in enumerate(cases):
        for o in cases[i + 1:]:
            if (o["date"] == c["date"] and o["tag"] != c["tag"] and o["n"] == c["n"]
                    and all(abs(x - y) <= TOL for x, y in zip(c["gaps"], o["gaps"]))):
                shared += 1
    print(f"  Pairs of retained cases sharing one cue across tags: {shared}")

    rar = rarity_table(rows, rarity_dates(dev_cases(cases)))
    print(f"\nRarity ({a.rarity}): N={rarity_total(rows, rarity_dates(dev_cases(cases)))} non-wearer codas; "
          f"5 clicks {rar(5):.2f}, 8 clicks {rar(8):.2f}")
    report(rows, cases, a.placebo, a.details)


if __name__ == "__main__":
    main()
