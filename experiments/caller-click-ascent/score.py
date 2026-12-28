"""caller-click-ascent scorer. Every rule is in plan.md.

python3 -I experiments/caller-click-ascent/score.py --data ~/whales-data --dev-only --out experiments/caller-click-ascent/dev.txt
python3 -I experiments/caller-click-ascent/score.py --data ~/whales-data --out experiments/caller-click-ascent/result.txt
"""
import argparse
import hashlib
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402

EXCLUDED = {"sw16_134a": "clall depth does not match S06 (clock_check.txt)"}
RIVAL = ["depth", "vz", "pitch", "hspeed", "ln_elapsed", "maxsofar", "relz"]
CUES = ["C1_silence", "C2_pace", "C3_count"]
SIGN_EXPECTED = {"C1_silence": +1, "C2_pace": +1, "C3_count": -1}
LAM = 1.0


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def rows_for_tag(data, tag, clicks, log):
    rec = C.load_record(data, tag)
    z, th = rec["z"], rec["pitch"]
    sss = clicks[0]
    out = []
    cnt = dict(dives=0, deep=0, noclick=0, grid=0, shallow=0, nopitch=0)
    for dv in C.dives(rec):
        cnt["dives"] += 1
        if dv["dmax"] < C.DMAX_MIN:
            continue
        cnt["deep"] += 1
        s, e = dv["start"], dv["end"]
        seg = z[s:e]
        A = s + int(np.nonzero(seg >= C.ASCENT_FRAC * dv["dmax"])[0].max())
        cl = sss[(sss >= s) & (sss < e)]
        if len(cl) == 0:
            cnt["noclick"] += 1
            continue
        t0 = max(s + C.WIN, int(np.ceil(cl[0])))
        dive_id = f"{tag}:{s}"
        last_click = float(cl[-1])
        for t in range(t0, A, C.STEP):
            cnt["grid"] += 1
            if not (z[t] >= C.RISK_DEPTH):
                cnt["shallow"] += 1
                continue
            w = th[t - C.WIN + 1:t + 1]
            if not np.isfinite(w).all() or not np.isfinite(z[t - C.WIN]):
                cnt["nopitch"] += 1
                continue
            vz = (z[t] - z[t - C.WIN]) / C.WIN
            tm = float(np.mean(w))
            hs = min(abs(vz) * abs(np.cos(tm)) / max(abs(np.sin(tm)), np.sin(np.radians(20))), 4.0)
            msf = float(np.max(z[s:t + 1]))
            past = cl[cl < t + 1]  # clicks up to the end of whole second t (depth z[t] is the mean of that second)
            since = min(t + 1 - past[-1], 600.0) if len(past) else 600.0
            win = past[past > t + 1 - C.WIN]
            ici = np.diff(win)
            ici = ici[(ici >= 0.20) & (ici <= 2.50)]
            pace = float(np.log(np.median(ici))) if len(ici) >= 3 else np.nan
            out.append(dict(tag=tag, date=C.date_of(tag), dev=C.is_dev(tag), dive=dive_id, t=t, A=A,
                            y=int(A - t <= C.HORIZON), depth=z[t], vz=vz, pitch=tm, hspeed=hs,
                            ln_elapsed=np.log1p(t - s), maxsofar=msf, relz=z[t] / msf,
                            C1_silence=np.log1p(since), C2_pace=pace, C3_count=np.log1p(len(win)),
                            last_click=last_click))
    log.append(f"{tag}\t" + "\t".join(f"{k}={v}" for k, v in cnt.items()))
    return out


def table(rows, cols):
    return np.array([[r[c] for c in cols] for r in rows], float)


def weights(rows):
    from collections import Counter
    n = Counter(r["dive"] for r in rows)
    return np.array([1.0 / n[r["dive"]] for r in rows])


def fit(X, y, w):
    k = X.shape[1]

    def f(b):
        eta = b[0] + X @ b[1:]
        ll = np.logaddexp(0, eta) - y * eta
        p = 1 / (1 + np.exp(-eta))
        g0 = w @ (p - y)
        g = X.T @ (w * (p - y)) + 2 * LAM * b[1:]
        return w @ ll + LAM * b[1:] @ b[1:], np.concatenate([[g0], g])

    return minimize(f, np.zeros(k + 1), jac=True, method="L-BFGS-B").x


def dive_loss(b, X, y, rows):
    eta = b[0] + X @ b[1:]
    ll = np.logaddexp(0, eta) - y * eta
    out = {}
    for r, v in zip(rows, ll):
        out.setdefault(r["dive"], []).append(v)
    return {d: float(np.mean(v)) for d, v in out.items()}


def design(train, test, cols, c2_fill):
    def mat(rows):
        X = table(rows, cols)
        if "C2_pace" in cols:
            j = cols.index("C2_pace")
            X[np.isnan(X[:, j]), j] = c2_fill
        return X
    Xtr, Xte = mat(train), mat(test)
    mu, sd = Xtr.mean(0), Xtr.std(0)
    sd[sd == 0] = 1
    return (Xtr - mu) / sd, (Xte - mu) / sd


def compare(train, test, cue, c2_fill):
    """per-dive log loss on test of rival and rival+cue, both fitted on train"""
    ytr, yte, wtr = table(train, ["y"]).ravel(), table(test, ["y"]).ravel(), weights(train)
    res = {}
    for name, cols in (("rival", RIVAL), ("full", RIVAL + [cue])):
        Xtr, Xte = design(train, test, cols, c2_fill)
        b = fit(Xtr, ytr, wtr)
        res[name] = (dive_loss(b, Xte, yte, test), b)
    return res


def gain_of(res, dives=None):
    r, f = res["rival"][0], res["full"][0]
    ds = list(r) if dives is None else dives
    return float(np.mean([r[d] - f[d] for d in ds]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--dev-only", action="store_true")
    a = ap.parse_args()
    data = Path(a.data).expanduser()
    L = []
    say = L.append

    say("# inputs")
    for f in ("clall.txt", "ListOfTagsUsed.txt"):
        say(f"S429C/{f} sha256 {sha(data / 'S429C' / f)}")
    exp = dict(line.split()[::-1] for line in (data / "S06" / "expected.sha256").read_text().splitlines() if line.strip())
    tags = [t for t in C.TAGS if t not in EXCLUDED]
    bad = 0
    for t in tags:
        f = sorted((data / "S06").glob(f"{t}prh*.mat"))[0]
        ok = exp.get(f.name) == sha(f)
        bad += not ok
        if not ok:
            say(f"S06 {f.name} CHECKSUM MISMATCH")
    say(f"S06 prh files checked against expected.sha256: {len(tags) - bad} of {len(tags)} match")
    for t, why in EXCLUDED.items():
        say(f"excluded tag {t}: {why}")
    say("excluded tag sw16_115b: no posture repair (plan)")

    clall = C.read_clall(data)
    rows, log = [], []
    for t in tags:
        rows += rows_for_tag(data, t, clall[C.TAGS[t]], log)
    say("# funnel per tag")
    L += log
    dev = [r for r in rows if r["dev"]]
    held = [r for r in rows if not r["dev"]]
    nd = lambda rs: len({r["dive"] for r in rs})  # noqa: E731
    say(f"development: {len(dev)} grid times, {nd(dev)} dives, {len({r['date'] for r in dev})} dates")
    say(f"held out: {len(held)} grid times, {nd(held)} dives, {len({r['date'] for r in held})} dates (no held-out outcome is scored or printed in --dev-only)")
    say(f"C2 missing (fewer than 3 ICIs in window): dev {sum(np.isnan(r['C2_pace']) for r in dev)}, held {sum(np.isnan(r['C2_pace']) for r in held)}")
    c2_fill = float(np.nanmedian([r["C2_pace"] for r in dev]))
    say(f"C2 fill value (development median): {c2_fill:.4f}")
    say(f"development events (y=1 grid times): {sum(r['y'] for r in dev)}")

    say("# cue choice: leave-one-development-date-out gain (nats, dive-weighted)")
    dates = sorted({r["date"] for r in dev})
    mean_gain = {}
    for cue in CUES:
        g = []
        for d in dates:
            res = compare([r for r in dev if r["date"] != d], [r for r in dev if r["date"] == d], cue, c2_fill)
            g.append(gain_of(res))
        mean_gain[cue] = float(np.mean(g))
        say(f"{cue}\tmean {mean_gain[cue]:+.5f}\tfolds " + " ".join(f"{x:+.5f}" for x in g) + f"\tpositive {sum(x > 0 for x in g)}/7")
    cue = max(CUES, key=lambda c: mean_gain[c])
    full_dev = compare(dev, dev, cue, c2_fill)
    coef = full_dev["full"][1][-1]
    say(f"chosen cue: {cue} (dev LODO mean gain {mean_gain[cue]:+.5f}); standardized coefficient on all 7 dates {coef:+.4f} "
        f"(expected sign {SIGN_EXPECTED[cue]:+d})")
    for c in CUES:
        b = compare(dev, dev, c, c2_fill)["full"][1]
        say(f"  dev full-fit coefficient {c}: {b[-1]:+.4f}")
    if a.dev_only:
        Path(a.out).write_text("\n".join(L) + "\n")
        print("\n".join(L))
        return

    say("# held-out score (frozen dev fit)")
    say(f"held-out events (y=1 grid times): {sum(r['y'] for r in held)}")
    results = {}
    for c in CUES:
        res = compare(dev, held, c, c2_fill)
        results[c] = res
    res = results[cue]
    r_l, f_l = res["rival"][0], res["full"][0]
    dv = sorted(r_l)
    g = gain_of(res)
    say(f"rival log loss {np.mean([r_l[d] for d in dv]):.5f}  full log loss {np.mean([f_l[d] for d in dv]):.5f}  gain {g:+.5f} nats over {len(dv)} dives")
    date_of_dive = {r["dive"]: r["date"] for r in held}
    hdates = sorted(set(date_of_dive.values()))
    pos = 0
    for d in hdates:
        ds = [x for x in dv if date_of_dive[x] == d]
        gd = gain_of(res, ds)
        pos += gd > 0
        say(f"  date {d}: {len(ds)} dives, gain {gd:+.5f}")
    rng = np.random.default_rng(0)
    by_date = {d: [x for x in dv if date_of_dive[x] == d] for d in hdates}
    diff = {x: r_l[x] - f_l[x] for x in dv}
    boots, boots_dive = [], []
    for _ in range(2000):
        pick = []
        for d in rng.choice(hdates, len(hdates)):
            ds = by_date[d]
            pick += list(rng.choice(ds, len(ds)))
        boots.append(np.mean([diff[x] for x in pick]))
    rng2 = np.random.default_rng(0)
    for _ in range(2000):
        boots_dive.append(np.mean([diff[x] for x in rng2.choice(dv, len(dv))]))
    lo, hi = np.percentile(boots, [2.5, 97.5])
    lo2, hi2 = np.percentile(boots_dive, [2.5, 97.5])
    say(f"two-stage (date, dive) bootstrap 95% interval: {lo:+.5f} to {hi:+.5f}")
    say(f"dive-only bootstrap 95% interval (not deciding): {lo2:+.5f} to {hi2:+.5f}")
    crit = [mean_gain[cue] > 0, g > 0, lo > 0, pos > len(hdates) / 2]
    say(f"criteria: (1) dev LODO gain > 0: {crit[0]}; (2) held gain > 0: {crit[1]}; (3) bootstrap 2.5% > 0: {crit[2]}; "
        f"(4) gain > 0 on {pos} of {len(hdates)} dates (> half): {crit[3]}")
    if len(dv) < 20:
        verdict = "INCONCLUSIVE (fewer than 20 held-out dives)"
    elif all(crit):
        verdict = "HELD"
    elif g <= 0:
        verdict = "FAILED"
    else:
        verdict = "NOT HELD (inconclusive)"
    say(f"VERDICT: {verdict}")

    say("# reported, not deciding")
    for c in CUES:
        say(f"held-out gain {c}: {gain_of(results[c]):+.5f}")
    single = [x for x in dv if date_of_dive[x] not in ("sw15_091", "sw15_100")]
    say(f"held-out gain of {cue} without two-tag dates 091 and 100: {gain_of(res, single):+.5f} over {len(single)} dives")
    worst = sorted(dv, key=lambda x: diff[x])[:5]
    best = sorted(dv, key=lambda x: -diff[x])[:5]
    say("largest counterexamples (dive, gain): " + ", ".join(f"{x} {diff[x]:+.4f}" for x in worst))
    say("largest wins (dive, gain): " + ", ".join(f"{x} {diff[x]:+.4f}" for x in best))
    say(f"dives where the cue helped: {sum(diff[x] > 0 for x in dv)} of {len(dv)}")
    say("# last listed click of the dive relative to the ascent start A (all scored dives)")
    seen = {}
    for r in rows:
        seen.setdefault(r["dive"], (r["last_click"] - r["A"], r["dev"]))
    for lab, keep in (("development", True), ("held out", False)):
        v = np.array([d for d, k in seen.values() if k == keep])
        say(f"{lab}: {len(v)} dives; last click minus A: median {np.median(v):+.0f} s; before A in {int((v < 0).sum())}; "
            f"quartiles {np.percentile(v, 25):+.0f} / {np.percentile(v, 75):+.0f} s")
    Path(a.out).write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
