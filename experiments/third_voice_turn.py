"""Third voice versus partner: does the listener turn more after a coda of a whale that wears neither tag?

Plan: experiments/third-voice-turn/plan.md (committed before any heading outcome was computed).
Loader, clock-offset estimate and heading helpers copied from experiments/unanswered_turn.py
(T-1943, @aklto); headings, pitch and depth are read through tools/s06.py (all repairs on).

Usage (from the repository root):
  python3 -I experiments/third_voice_turn.py RETAG_CSV S06_DIR --census --out FILE
  python3 -I experiments/third_voice_turn.py RETAG_CSV S06_DIR --out FILE [--quick]

--census counts cue classes and eligibility only; it never reads a heading after a coda.
"""
import csv
import hashlib
import math
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))
os.environ.setdefault("S06_REPAIR", "faults,end,compass")
os.environ.setdefault("S06_COMPASS", "acc")
import s06  # noqa: E402

PAIRS = [("sw14_119a", "sw14_119b", -1870.161, "2014-04-29"),
         ("sw15_078a", "sw15_078c", -2466.838, "2015-03-19"),
         ("sw15_090a", "sw15_090b", -1449.715, "2015-03-31"),
         ("sw15_091a", "sw15_091b", -2000.202, "2015-04-01")]
FS = 10
SEED = 20261226
LINES = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    LINES.append(s)


def check_hash(path):
    digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    listed = (HERE / "inputs.sha256").read_text().split()
    assert digest in listed, f"hash of {path} not in inputs.sha256"
    return digest


# ---------------------------------------------------------------- inputs
def load_codas(path, tags):
    rows = defaultdict(list)
    tagon = {}
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            tag = tags.get(r["Tag"])
            if tag is None:
                continue
            n = int(float(r["nClicks"]))
            ici = [float(r[f"ICI{k}"]) for k in range(1, n)]
            if n < 2 or min(ici) <= 0:
                continue
            start = float(r["TsTo"])
            rows[tag].append(dict(start=start, end=start + sum(ici), ici=ici, n=n,
                                  focal=r["Focal"] == "1.0", rec=r["REC"]))
            tagon.setdefault(tag, r["TagOnTime"])
    for tag in rows:
        rows[tag].sort(key=lambda c: c["start"])
    return rows, tagon


def same_call(c, d, tol=0.002):
    return len(c["ici"]) == len(d["ici"]) and max(abs(x - y) for x, y in zip(c["ici"], d["ici"])) <= tol


def estimate_offset(ca, cb):
    diffs = []
    for c in ca:
        if len(c["ici"]) < 3:
            continue
        for d in cb:
            if same_call(c, d):
                diffs.append(d["start"] - c["start"])
    diffs = np.array(diffs)
    vals, counts = np.unique(np.round(diffs), return_counts=True)
    mode = vals[np.argmax(counts)]
    near = diffs[np.abs(diffs - mode) <= 2]
    return float(np.median(near)), len(near)


def load_prh(s06dir, tag):
    path = Path(s06dir) / f"{tag}prh10.mat"
    check_hash(path)
    m = s06.loadmat(str(path), variable_names=["p", "pitch", "roll", "head", "A", "fs"])
    assert int(np.squeeze(m["fs"])) == FS
    A = np.asarray(m["A"], float)
    k = np.ones(FS) / FS
    smooth = np.vstack([np.convolve(A[:, j], k, mode="same") for j in range(3)]).T
    dyn = np.linalg.norm(A - smooth, axis=1)
    head = np.asarray(m["head"], float).ravel()
    assert np.nanmax(np.abs(head)) < 2 * math.pi + 0.1, "heading not in radians"
    return dict(p=np.asarray(m["p"], float).ravel(), pitch=np.asarray(m["pitch"], float).ravel(),
                roll=np.asarray(m["roll"], float).ravel(), head=head, dyn=dyn,
                notes="; ".join(s06.notes(m)) or "nothing to repair")


# ---------------------------------------------------------------- motion helpers
def idx(t):
    return int(round(t * FS))


def circ_mean(h, t0, t1):
    seg = h["head"][idx(t0):idx(t1) + 1]
    return math.atan2(np.nanmean(np.sin(seg)), np.nanmean(np.cos(seg)))


def pitch_ok(h, t0, t1, limit=70.0):
    seg = h["pitch"][idx(t0):idx(t1) + 1]
    return bool(np.all(np.abs(np.degrees(seg)) <= limit))


def turn(h, t0, t1):
    """Absolute heading change (deg) between [t0, t0+2] and [t1-2, t1]; None if undefined."""
    if not (pitch_ok(h, t0, t0 + 2) and pitch_ok(h, t1 - 2, t1)):
        return None
    d = circ_mean(h, t1 - 2, t1) - circ_mean(h, t0, t0 + 2)
    return abs(math.degrees(math.atan2(math.sin(d), math.cos(d))))


def depth(h, t):
    return float(h["p"][idx(t)])


def mean_abs(arr, t0, t1, deg=True):
    v = float(np.nanmean(np.abs(arr[idx(t0):idx(t1) + 1])))
    return math.degrees(v) if deg else v


def count_in(codas, t0, t1, focal):
    return sum(1 for c in codas if c["focal"] == focal and t0 <= c["start"] < t1)


def clock_hour(tagon, t):
    hh, mm, ss = (int(x) for x in tagon.split(":"))
    return ((hh * 3600 + mm * 60 + ss + t) / 3600.0) % 24


# ---------------------------------------------------------------- cue classes
def classify(d, cA, shift):
    """partner / third / single for a non-wearer coda d on B's tag."""
    match = [x for x in cA if abs(x["start"] - (d["start"] + shift)) <= 2 and same_call(d, x)]
    if any(x["focal"] for x in match):
        return "partner"
    if match:
        return "third"
    return "single"


COVS = ["prior_turn", "depthB", "vspeedB", "rollB", "pitchB", "dynB", "ownB60", "heardB60",
        "depthA", "vspeedA", "turnA", "ownA60", "ddepth", "tod_sin", "tod_cos"]


SKIPS = {"sw15_078c": 16346.0, "sw15_091a": 6432.0}  # unrepaired record skips named by tools/s06.py


def build(codas, tagon, prh, offsets, horizon=30.0, depth_gate=5.0, single_as_third=False,
          stats=None, census=False, drop_after_skip=False):
    out = []
    st = stats if stats is not None else Counter()
    for a, b, _, date in PAIRS:
        off = offsets[(a, b)]
        for B, A, shift in ((a, b, off), (b, a, -off)):  # t_A = t_B + shift
            cB, cA, hB, hA = codas[B], codas[A], prh[B], prh[A]
            spanB = (cB[0]["start"], cB[-1]["start"])
            spanA = (cA[0]["start"], cA[-1]["start"])
            ownB = [c for c in cB if c["focal"]]
            for d in cB:
                if d["focal"]:
                    continue
                st["heard codas on listener tag"] += 1
                s, t = d["start"], d["end"]
                cls = classify(d, cA, shift)
                st[f"class {cls}"] += 1
                if cls == "single":
                    if not single_as_third:
                        st["x heard on listener tag only (caller unknown)"] += 1
                        continue
                    cls = "third"
                need = (s - 60, t + max(horizon, 30))
                if not (need[0] >= 0 and idx(need[1]) < len(hB["p"]) and
                        need[0] + shift >= 0 and idx(need[1] + shift) < len(hA["p"]) and
                        spanB[0] <= s and t + horizon <= spanB[1] and
                        spanA[0] <= s + shift and t + horizon + shift <= spanA[1]):
                    st["x outside tag or annotated span"] += 1
                    continue
                if drop_after_skip and ((B in SKIPS and s - 60 >= SKIPS[B] - 100) or
                                        (A in SKIPS and s + shift - 60 >= SKIPS[A] - 100)):
                    st["x after an unrepaired record skip"] += 1
                    continue
                if depth(hB, s) < depth_gate or depth(hA, s + shift) < depth_gate:
                    st["x a wearer shallower than depth gate"] += 1
                    continue
                if any(s - 3 <= c["start"] <= t for c in ownB):
                    st["x listener's own coda starts within the cue"] += 1
                    continue
                if census:
                    st[f"eligible {cls} (before heading check)"] += 1
                    continue
                y = turn(hB, t, t + horizon)
                prior = turn(hB, t - 30, t)
                turnA = turn(hA, t - 30 + shift, t + shift)
                if y is None or prior is None or turnA is None:
                    st["x heading undefined (|pitch| > 70)"] += 1
                    continue
                st[f"used {cls}"] += 1
                hr = clock_hour(tagon[B], t)
                out.append(dict(
                    date=date, B=B, tA=(t if B == a else t + shift), y=y, third=int(cls == "third"),
                    n=d["n"],
                    placebo=turn(hB, s - 30, s), placebo_prior=turn(hB, s - 60, s - 30),
                    prior_turn=prior, depthB=depth(hB, t), vspeedB=(depth(hB, t) - depth(hB, t - 10)) / 10,
                    rollB=mean_abs(hB["roll"], t - 10, t), pitchB=mean_abs(hB["pitch"], t - 10, t),
                    dynB=mean_abs(hB["dyn"], t - 10, t, deg=False),
                    ownB60=count_in(cB, t - 60, t, True), heardB60=count_in(cB, t - 60, t, False),
                    depthA=depth(hA, t + shift),
                    vspeedA=(depth(hA, t + shift) - depth(hA, t + shift - 10)) / 10,
                    turnA=turnA, ownA60=count_in(cA, t + shift - 60, t + shift, True),
                    ddepth=abs(depth(hA, t + shift) - depth(hB, t)),
                    tod_sin=math.sin(2 * math.pi * hr / 24), tod_cos=math.cos(2 * math.pi * hr / 24)))
    out.sort(key=lambda r: (r["date"], r["tA"]))
    ep, last = -1, None
    for r in out:
        if last is None or r["date"] != last[0] or r["tA"] - last[1] > 120:
            ep += 1
        r["episode"] = ep
        last = (r["date"], r["tA"])
    return out


# ---------------------------------------------------------------- models
def design(rows, cue=True, fe=True, placebo=False, extra=()):
    dates = sorted({r["date"] for r in rows})
    X = []
    for r in rows:
        x = [1.0]
        for k in COVS:
            x.append(r["placebo_prior"] if (placebo and k == "prior_turn") else r[k])
        for k in extra:
            x.append(float(r[k]))
        if fe:
            x += [float(r["date"] == d) for d in dates[1:]]
        if cue:
            x.append(float(r["third"]))
        X.append(x)
    return np.array(X)


def coef(rows, placebo=False, fe=True, extra=()):
    use = [r for r in rows if not placebo or (r["placebo"] is not None and r["placebo_prior"] is not None)]
    if len(use) < len(COVS) + 6 or len({r["third"] for r in use}) < 2:
        return math.nan
    X = design(use, fe=fe, placebo=placebo, extra=extra)
    y = np.array([r["placebo"] if placebo else r["y"] for r in use])
    return float(np.linalg.lstsq(X, y, rcond=None)[0][-1])


def bootstrap(rows, reps, seed=SEED):
    rng = np.random.default_rng(seed)
    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        by[r["date"]][r["episode"]].append(r)
    F, P = [], []
    for _ in range(reps):
        sample = []
        for date, eps in by.items():
            keys = list(eps)
            for k in rng.choice(len(keys), len(keys), replace=True):
                sample += eps[keys[k]]
        F.append(coef(sample))
        P.append(coef(sample, placebo=True))
    F, P = np.array(F), np.array(P)
    ci = lambda v: tuple(np.nanpercentile(v, [2.5, 97.5]))
    return ci(F), ci(F - P), ci(P)


def lodo(rows):
    res = {}
    for d in sorted({r["date"] for r in rows}):
        tr = [r for r in rows if r["date"] != d]
        te = [r for r in rows if r["date"] == d]
        ytr = np.array([r["y"] for r in tr])
        yte = np.array([r["y"] for r in te])
        out = []
        for cue in (False, True):
            b = np.linalg.lstsq(design(tr, cue=cue, fe=False), ytr, rcond=None)[0]
            out.append(float(np.mean((design(te, cue=cue, fe=False) @ b - yte) ** 2)))
        res[d] = (len(te), out[0], out[1])
    return res


def summary(rows, label, reps):
    n = len(rows)
    nt = sum(r["third"] for r in rows)
    F = coef(rows)
    P = coef(rows, placebo=True)
    (fl, fh), (dl, dh), (pl, ph) = bootstrap(rows, reps)
    eps = len({r["episode"] for r in rows})
    say(f"{label}: n {n} ({nt} third, {n - nt} partner), episodes {eps}; "
        f"F {F:+.2f} deg [{fl:+.2f}, {fh:+.2f}]; P {P:+.2f} [{pl:+.2f}, {ph:+.2f}]; "
        f"D {F - P:+.2f} [{dl:+.2f}, {dh:+.2f}]")
    return F, (fl, fh), F - P, (dl, dh)


def main():
    args = sys.argv[1:]
    out_path = args[args.index("--out") + 1] if "--out" in args else None
    retag, s06dir = args[0], args[1]
    census = "--census" in args
    quick = "--quick" in args
    say("S19A sha256", check_hash(retag)[:12])
    tags = {t for a, b, _, _ in PAIRS for t in (a, b)}
    codas, tagon = load_codas(retag, {"sw" + t.split("_")[1]: t for t in tags})
    assert set(codas) == tags, sorted(codas)
    prh = {t: load_prh(s06dir, t) for t in sorted(tags)}
    say("prh files: hashes OK for", len(prh), "tags")
    for t in sorted(prh):
        say(f"  {t}: {prh[t]['notes']}")
    offsets = {}
    for a, b, pub, date in PAIRS:
        est, n = estimate_offset(codas[a], codas[b])
        say(f"offset {a}->{b} ({date}): estimated {est:+.3f} s from {n} shared codas, published {pub:+.3f}")
        assert abs(est - pub) <= 1.0, "offset disagrees with published value"
        offsets[(a, b)] = est

    stats = Counter()
    rows = build(codas, tagon, prh, offsets, stats=stats, census=census)
    say("\nEligibility (planned rule):")
    for k in sorted(stats):
        say(f"  {k}: {stats[k]}")
    if census:
        st2 = Counter()
        build(codas, tagon, prh, offsets, stats=st2, census=True, single_as_third=True)
        say("\nCensus with heard-on-listener-only codas counted as third (sensitivity):")
        for k in sorted(st2):
            if k.startswith("eligible"):
                say(f"  {k}: {st2[k]}")
        finish(out_path)
        return

    say("\nMoments by date and listener (third / all):")
    for d in sorted({r["date"] for r in rows}):
        for B in sorted({r["B"] for r in rows if r["date"] == d}):
            g = [r for r in rows if r["date"] == d and r["B"] == B]
            say(f"  {d} {B}: {sum(r['third'] for r in g)} / {len(g)}")
    nt = sum(r["third"] for r in rows)
    np_ = len(rows) - nt
    ept = len({r["episode"] for r in rows if r["third"]})
    epp = len({r["episode"] for r in rows if not r["third"]})
    say(f"\nFeasibility gate: third {nt} in {ept} episodes, partner {np_} in {epp} episodes")
    if nt < 20 or np_ < 20 or ept < 3 or epp < 3:
        say("VERDICT: NOT TESTABLE (feasibility gate failed)")
        finish(out_path)
        return

    reps = 200 if quick else 2000
    say("\nRaw mean heading change over 30 s (deg):")
    for u in (0, 1):
        g = [r["y"] for r in rows if r["third"] == u]
        say(f"  {'third voice' if u else 'partner'}: {np.mean(g):.2f} (n {len(g)})")

    say("\nPRIMARY (horizon 30 s, depth gate 5 m, third = logged on both tags, credited to neither):")
    F, Fci, D, Dci = summary(rows, "  all dates", reps)

    say("\nPer date (rival fitted within the date, no date effects):")
    signs = counted = 0
    for d in sorted({r["date"] for r in rows}):
        g = [r for r in rows if r["date"] == d]
        ntd = sum(r["third"] for r in g)
        f = coef(g, fe=False)
        ok = ntd >= 5 and (len(g) - ntd) >= 1 and not math.isnan(f)
        counted += ok
        signs += ok and f > 0
        say(f"  {d}: n {len(g)} ({ntd} third) F {f:+.2f}{'' if ok else '  (not counted)'}")
    say("\nLeaving out one date (with date effects):")
    for d in sorted({r["date"] for r in rows}):
        say(f"  without {d}: F {coef([r for r in rows if r['date'] != d]):+.2f}")

    say("\nHeld-out squared error, leave one date out (rival vs rival + cue):")
    res = lodo(rows)
    tot0 = sum(n * a for n, a, _ in res.values())
    tot1 = sum(n * b for n, _, b in res.values())
    for d, (n, a, b) in res.items():
        say(f"  {d}: n {n} MSE {a:.1f} -> {b:.1f}")
    say(f"  pooled: {tot0 / len(rows):.2f} -> {tot1 / len(rows):.2f}")

    crit = dict(a=F > 0 and Fci[0] > 0, b=Dci[0] > 0, c=tot1 < tot0, d=signs >= 3)
    opp = dict(a=F < 0 and Fci[1] < 0, b=Dci[1] < 0, c=tot1 < tot0)
    say("\nPass rule:", {k: bool(v) for k, v in crit.items()}, f"(positive dates {signs}/{counted})")
    if all(crit.values()):
        verdict = "FOUND (pattern beyond rival, expected direction)"
    elif all(opp.values()):
        verdict = "OPPOSITE-SIGN PATTERN (directional prediction failed; check not claimed)"
    else:
        verdict = "NOT SUPPORTED"
    say("VERDICT:", verdict)

    say("\nPlanned sensitivities (verdict unchanged by these):")
    sreps = 200 if quick else 500
    say(f"  coda click count added to the rival: F {coef(rows, extra=('n',)):+.2f}")
    for label, kw in [("horizon 15 s", dict(horizon=15.0)), ("horizon 60 s", dict(horizon=60.0)),
                      ("depth gate 10 m", dict(depth_gate=10.0)),
                      ("listener-only codas counted as third", dict(single_as_third=True)),
                      ("moments after unrepaired record skips dropped", dict(drop_after_skip=True))]:
        g = build(codas, tagon, prh, offsets, stats=Counter(), **kw)
        summary(g, "  " + label, sreps)
    finish(out_path)


def finish(out_path):
    if out_path:
        Path(out_path).write_text("\n".join(LINES) + "\n")


if __name__ == "__main__":
    main()
