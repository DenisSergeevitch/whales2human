"""Independent recount of rare_turn.py (same model and objective, separate code).

Differences in code path only: the inputs are re-read with the csv module into
plain lists, the duplicate flags use a dictionary of click-count buckets, and the
sample indices use integer arithmetic (ticks * fs_num // (SEC * fs_den)). Turning is
summed in an explicit loop. Ridge is solved as an augmented least-squares problem
([Z; sqrt(n * lambda) I] b = [y; 0], intercept unpenalized via centering) instead
of the normal equations. Every CSV and MAT input is checked against the same
SHA-256 manifests as the scorer before it is parsed; a mismatch or an unlisted
file stops the run. Prints counts and the primary scores to compare.
Usage: python -I experiments/rare_turn_check.py "$D" [--rarity=as-scored] [--collision=mark] [--s19a-dates] [--tags=original]
       python -I experiments/rare_turn_check.py "$D" --grid
       python -I experiments/rare_turn_check.py --selftest
"""
import csv
import hashlib
import math
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

import numpy as np
from scipy.io import loadmat

SEC = 10**7
TOL = SEC // 500
DEV = ("2014-04-16", "2014-04-24", "2014-04-29", "2015-03-02",
       "2015-03-19", "2015-03-26", "2015-03-31")
STOP = {"061b": 26830, "078a": 35600, "085a": 34260, "090b": 32485, "106a": 30655,
        "106b": 32175, "114b": 23390, "119a": 33470, "119b": 31620}
ORIGINAL = {"106a": "sw14_106aprh10.mat", "106b": "sw14_106bprh10.mat",
            "119a": "sw14_119aprh10.mat", "119b": "sw14_119bprh10.mat",
            "078a": "sw15_078aprh10.mat", "078b": "sw15_078bprh10.mat",
            "078c": "sw15_078cprh10.mat", "090a": "sw15_090aprh10.mat",
            "090b": "sw15_090bprh10.mat", "091a": "sw15_091aprh10.mat",
            "091b": "sw15_091bprh10.mat", "100a": "sw15_100aprh10.mat",
            "100b": "sw15_100bprh10.mat", "133a": "sw16_133aprh10.mat",
            "133b": "sw16_133bprh13.mat"}
# Files refused (HTTP 403) when the plan was frozen, now present and pinned.
LATE = {"061b": "sw15_061bprh10.mat", "085a": "sw15_085aprh10.mat",
        "097a": "sw15_097aprh10.mat", "114a": "sw14_114aprh10.mat",
        "114b": "sw14_114bprh10.mat", "115b": "sw16_115bprh10.mat",
        "134a": "sw16_134aprh13.mat"}
FILES = {**ORIGINAL, **LATE}


MANIFESTS = ("inputs.sha256", "recipient/inputs.sha256", "paired-opening.sha256", "rare-turn.sha256")


def load_manifests(here=Path(__file__).resolve().parent):
    """Map 'dir/name' and bare 'name' to the expected SHA-256 (same lookup as the scorer)."""
    want = {}
    for m in MANIFESTS:
        with open(here / m, encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    digest, rel = line.split()
                    want[rel] = digest
                    want[rel.rsplit("/", 1)[-1]] = digest
    return want


WANT = load_manifests()


def verified(path):
    """Return path if its SHA-256 matches the manifest; raise otherwise."""
    path = Path(path)
    expect = WANT.get(f"{path.parent.name}/{path.name}") or WANT.get(path.name)
    if expect is None:
        raise SystemExit(f"Input not in any manifest: {path.parent.name}/{path.name}")
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    if h.hexdigest() != expect:
        raise SystemExit(f"SHA-256 mismatch for {path.parent.name}/{path.name}")
    return path


def to_ticks(text):
    whole, _, frac = text.partition(".")
    frac = (frac + "0" * 7)
    if frac[7:].strip("0"):
        raise ValueError(text)
    sign = -1 if whole.startswith("-") else 1
    return sign * (abs(int(whole or "0")) * SEC + int(frac[:7]))


def read(root):
    nums = {}
    for r in csv.reader(open(verified(root / "S01/DominicaCodas.csv"), encoding="utf-8-sig")):
        if r[0] != "codaNUM2018":
            d, m, y = r[1].replace("/", "-").split("-")
            nums[r[0]] = f"{y}-{m}-{d}"
    s19 = list(csv.DictReader(open(verified(root / "S19A/dswp-2014-2016-retagged-maor-2025.csv"))))
    link = {(r["REC"], f"{float(r['TsTo']):.3f}"): r["codaNUM2018"] for r in s19}
    s19_dates = defaultdict(set)
    for r in s19:
        parts = r["Date"].split("-")
        if len(parts) == 3 and all(p.isdigit() for p in parts):
            s19_dates[r["REC"][2:6]].add(f"{parts[2]}-{parts[1]}-{parts[0]}")
    out, seen = [], defaultdict(set)
    for k, r in enumerate(csv.DictReader(open(verified(root / "S01/sperm-whale-dialogues.csv")))):
        n = int(r["nClicks"])
        g = [to_ticks(r[f"ICI{j}"]) for j in range(1, n)]
        t = [to_ticks(r["TsTo"])]
        for x in g:
            t.append(t[-1] + x)
        out.append(dict(row=k + 2, tag=r["REC"][2:6], role=int(r["Whale"]), n=n, g=g, t=t))
        key = (r["REC"], f"{float(r['TsTo']):.3f}")
        if link.get(key) in nums:
            seen[r["REC"][2:6]].add(nums[link[key]])
    for c in out:
        d = seen.get(c["tag"], set())
        if not d and MODE["s19a_dates"]:
            d = s19_dates.get(c["tag"], set())
        c["date"] = next(iter(d)) if len(d) == 1 else None
    return out


def flags(rows):
    bucket = defaultdict(list)
    for c in rows:
        if c["date"]:
            bucket[c["date"], c["n"]].append(c)
    f = set()
    for group in bucket.values():
        for a in group:
            if a["role"] == 1:
                for b in group:
                    if b["tag"] != a["tag"] and max([abs(x - y) for x, y in zip(a["g"], b["g"])] or [0]) <= TOL:
                        f.update((a["row"], b["row"]))
    return f


class Sensor:
    def __init__(self, path, tag):
        m = loadmat(verified(path), squeeze_me=True, variable_names=["p", "pitch", "head", "fs"])
        fs = Fraction(str(float(m["fs"])))
        self.num, self.den = fs.numerator, fs.denominator
        n = m["p"].size
        if tag in STOP:
            n = min(n, (STOP[tag] - 30) * self.num // self.den)
        self.p = [float(v) for v in m["p"][:n]]
        self.p[0] = self.p[1]
        self.pi = [math.degrees(v) for v in m["pitch"][:n]]
        self.h = [math.degrees(v) for v in m["head"][:n]]
        self.n = n

    def at(self, ticks):
        return (ticks * self.num) // (SEC * self.den)


def turning(h, idx):
    total = 0.0
    for a, b in zip(idx, idx[1:]):
        d = h[b] - h[a]
        while d > 180:
            d -= 360
        while d <= -180:
            d += 360
        total += abs(d)
    return total


def feats(s, t0, wear, other):
    i0 = s.at(t0)
    prev20 = turning(s.h, [s.at(t0 - j * SEC) for j in range(20, -1, -1)])
    prev60 = turning(s.h, [s.at(t0 - j * SEC) for j in range(60, 19, -1)])
    i5 = s.at(t0 - 5 * SEC)
    seg = [abs(v) for v in s.pi[i5:i0 + 1]]
    return [math.log(1 + prev20), math.log(1 + prev60), s.p[i0], (s.p[i0] - s.p[i5]) / 5,
            sum(seg) / len(seg),
            float(len([e for e in wear if t0 - 60 * SEC <= e <= t0])),
            float(len([e for e in other if t0 - 60 * SEC <= e <= t0]))]


def cohort(root, rows, f, sensor_override=None):
    tags = defaultdict(list)
    for c in rows:
        tags[c["tag"]].append(c)
    kept, why = [], defaultdict(int)
    for tag in sorted(tags):
        rs = tags[tag]
        cues = sorted([c for c in rs if c["role"] > 1], key=lambda c: c["t"][-1])
        path = root / "S06" / FILES.get(tag, "missing")
        if tag not in FILES or not path.exists():
            why["no_sensor"] += len(cues)
            continue
        if rs[0]["date"] is None:
            why["no_date"] += len(cues)
            continue
        s = sensor_override(tag) if sensor_override else Sensor(path, tag)
        fl_clicks = [t for c in rs if c["row"] in f for t in c["t"]]
        wear = [c["t"][-1] for c in rs if c["role"] == 1]
        last = None
        for c in cues:
            t0 = c["t"][-1]
            lo, hi = s.at(t0 - 60 * SEC), s.at(t0 + 20 * SEC)
            if lo < 1 or hi >= s.n or any(not math.isfinite(v) for arr in (s.p, s.pi, s.h) for v in arr[lo:hi + 1]):
                why["coverage"] += 1
                continue
            if c["row"] in f or any(t0 - 60 * SEC <= t <= t0 for t in fl_clicks):
                why["duplicate"] += 1
                continue
            if any(o is not c and (MODE["collision"] == "click" or o["t"][-1] <= t0)
                   and any(abs(u - v) <= TOL and u <= t0 for u in o["t"] for v in c["t"]) for o in rs):
                why["collision"] += 1
                continue
            if max(abs(v) for v in s.pi[s.at(t0 - 20 * SEC):s.at(t0) + 1]) > 70:
                why["steep"] += 1
                continue
            if last is not None and t0 - last < 20 * SEC:
                why["overlap"] += 1
                continue
            last = t0
            other = [o["t"][-1] for o in rs if o["role"] > 1 and o is not c]
            y = math.log(1 + turning(s.h, [s.at(t0 + j * SEC) for j in range(21)]))
            kept.append(dict(row=c["row"], tag=tag, date=c["date"], n=c["n"],
                             x=feats(s, t0, wear, other), y=y))
    why["retained"] = len(kept)
    return kept, why


def fit(X, y, lam=0.01):
    X, y = np.asarray(X, float), np.asarray(y, float)
    mu = X.mean(axis=0)
    sd = np.sqrt(((X - mu) ** 2).mean(axis=0))
    sd = np.where(sd == 0, 1.0, sd)
    Z = (X - mu) / sd
    zm, ym = Z.mean(axis=0), y.mean()
    n, k = Z.shape
    A = np.vstack([Z - zm, math.sqrt(n * lam) * np.eye(k)])
    b = np.concatenate([y - ym, np.zeros(k)])
    beta = np.linalg.lstsq(A, b, rcond=None)[0]
    return (lambda Xn: ym + ((np.asarray(Xn, float) - mu) / sd - zm) @ beta), beta


MODE = {"rarity": "plan", "collision": "click", "s19a_dates": False}


def run(rows, train, test, held=()):
    """Fit on train, score test. Rarity counts every development date not in
    `held` (plan) or only dates with a retained training case (as-scored)."""
    cnt = defaultdict(int)
    if MODE["rarity"] == "as-scored":
        dates = {c["date"] for c in train}
    else:
        dates = {d for d in DEV if d not in held}
    for c in rows:
        if c["role"] > 1 and c["date"] in dates:
            cnt[c["n"]] += 1
    tot = sum(cnt.values())

    def rar(n):
        return -math.log((cnt[n] + 1) / (tot + 40))
    ytr, yte = [c["y"] for c in train], np.array([c["y"] for c in test])
    fb, _ = fit([c["x"] for c in train], ytr)
    ff, beta = fit([c["x"] + [rar(c["n"])] for c in train], ytr)
    pb, pf = fb([c["x"] for c in test]), ff([c["x"] + [rar(c["n"])] for c in test])
    return float(np.mean((yte - pb) ** 2) - np.mean((yte - pf) ** 2)), float(beta[-1]), pb, pf


class Fake:
    """Synthetic sensor for self-tests: fs = 10 Hz, heading a ramp."""
    def __init__(self, n=4000, fs=Fraction(10)):
        self.num, self.den, self.n = fs.numerator, fs.denominator, n
        self.p = [10.0] * n
        self.pi = [0.0] * n
        self.h = [(i * 0.5) % 360 - 180 for i in range(n)]

    def at(self, ticks):
        return (ticks * self.num) // (SEC * self.den)


def selftest():
    t0 = 200 * SEC + 34567  # between samples
    s = Fake()
    a = feats(s, t0, [190 * SEC], [195 * SEC])
    i0 = s.at(t0)
    for k in range(i0 + 1, s.n):  # change every sample after t0
        s.p[k], s.pi[k], s.h[k] = 999.0, 89.0, -s.h[k]
    assert feats(s, t0, [190 * SEC], [195 * SEC]) == a, "future sample leaked into features"
    # A wearer coda ending after t0 must not count
    assert feats(s, t0, [190 * SEC, t0 + 1], [195 * SEC])[5] == a[5]
    # Selection path: flagged wearer row in history blocks; a mark after t0 cannot veto
    def mk(row, role, start, n=5, gap=2 * SEC // 10):
        t = [start + i * gap for i in range(n)]
        return dict(row=row, tag="106a", role=role, n=n, g=[gap] * (n - 1), t=t, date="2014-04-16")
    cue = mk(10, 2, 300 * SEC)
    end = cue["t"][-1]
    later_mark = dict(mk(11, 1, end + TOL // 2, n=3), t=[end + TOL // 2, end + 5 * SEC, end + 6 * SEC])
    rows = [mk(9, 1, 270 * SEC), cue, later_mark]
    root = Path("/nonexistent")
    FILES_SAVE = dict(FILES)

    class P:
        def __truediv__(self, o):
            return self

        def exists(self):
            return True
    try:
        kept, why = cohort(P(), rows, set(), lambda tag: Fake())
        assert why["retained"] == 1 and why["collision"] == 0, dict(why)
        kept, why = cohort(P(), rows, {9}, lambda tag: Fake())
        assert why["duplicate"] == 1 and why["retained"] == 0, dict(why)
        early = dict(mk(12, 1, end - TOL // 2, n=1), t=[end - TOL // 2])
        kept, why = cohort(P(), rows + [early], set(), lambda tag: Fake())
        assert why["collision"] == 1, dict(why)
        # A row with a click 1 ms before t0 that ends after t0: vetoes under the
        # click reading, not under the whole-mark reading.
        straddle = dict(mk(13, 1, end - TOL // 2, n=2), t=[end - TOL // 2, end + 3 * SEC])
        kept, why = cohort(P(), rows + [straddle], set(), lambda tag: Fake())
        assert why["collision"] == 1, dict(why)
        MODE["collision"] = "mark"
        kept, why = cohort(P(), rows + [straddle], set(), lambda tag: Fake())
        assert why["collision"] == 0 and why["retained"] == 1, dict(why)
        kept, why = cohort(P(), rows + [early], set(), lambda tag: Fake())
        assert why["collision"] == 1, dict(why)
    finally:
        MODE["collision"] = "click"
        FILES.clear()
        FILES.update(FILES_SAVE)
    # Hash gate: an unlisted file and a listed name with other contents are both refused.
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        for rel in ("S01/not-listed.csv", "S01/DominicaCodas.csv", "S01/sperm-whale-dialogues.csv",
                    "S06/sw14_106aprh10.mat"):
            fake = Path(tmp) / rel
            fake.parent.mkdir(exist_ok=True)
            fake.write_bytes(b"tampered\n")
            try:
                verified(fake)
            except SystemExit:
                pass
            else:
                raise AssertionError(f"unverified input accepted: {rel}")
        try:
            read(Path(tmp))
        except SystemExit:
            pass
        else:
            raise AssertionError("read() parsed unverified CSVs")
    print("selftest OK: no sample after t0 enters a feature; flagged history blocks; "
          "a mark after t0 cannot veto; a mark at t0 - 1 ms does; "
          "a row ending after t0 vetoes only under the click reading; "
          "unlisted or modified CSV/MAT inputs are refused")


def grid(root):
    """Counts and later-date gains under every reading (no placebo here)."""
    print("collision,rarity,tags,n,later_n,gain,beta")
    for tags, s19 in (("original", False), ("original", True), ("all", False), ("all", True)):
        for collision in ("click", "mark"):
            for rarity in ("as-scored", "plan"):
                FILES.clear()
                FILES.update(ORIGINAL if tags == "original" else {**ORIGINAL, **LATE})
                MODE.update(collision=collision, rarity=rarity, s19a_dates=s19)
                rows = read(root)
                kept, _ = cohort(root, rows, flags(rows))
                dev = [c for c in kept if c["date"] in DEV]
                later = [c for c in kept if c["date"] not in DEV]
                g, b, _, _ = run(rows, dev, later)
                label = tags + ("+s19a-dates" if s19 else "")
                print(f"{collision},{rarity},{label},{len(kept)},{len(later)},{g:+.5f},{b:+.3f}")


def main():
    if "--selftest" in sys.argv:
        selftest()
        return
    if "--grid" in sys.argv:
        grid(Path(sys.argv[1]))
        return
    if "--tags=original" in sys.argv:
        for t in LATE:
            FILES.pop(t)
    if "--s19a-dates" in sys.argv:
        MODE["s19a_dates"] = True
    if "--collision=mark" in sys.argv:
        MODE["collision"] = "mark"
    if "--rarity=as-scored" in sys.argv:
        MODE["rarity"] = "as-scored"
    root = Path(sys.argv[1])
    rows = read(root)
    f = flags(rows)
    kept, why = cohort(root, rows, f)
    print("flagged rows", len(f))
    print({k: why[k] for k in ("no_sensor", "no_date", "coverage", "duplicate", "collision",
                               "steep", "overlap", "retained")}, "total", sum(why.values()),
          "of", sum(c["role"] > 1 for c in rows))
    dev = [c for c in kept if c["date"] in DEV]
    later = [c for c in kept if c["date"] not in DEV]
    g, b, pb, pf = run(rows, dev, later)
    print(f"primary later gain {g:+.10f} beta {b:+.8f} n={len(later)}")
    for d in sorted({c["date"] for c in later}):
        m = np.array([c["date"] == d for c in later])
        y = np.array([c["y"] for c in later])
        print(f"  {d} gain {np.mean((y[m] - pb[m]) ** 2) - np.mean((y[m] - pf[m]) ** 2):+.10f}")
    for d in sorted({c["date"] for c in dev}):
        print(f"  without {d} in training: gain {run(rows, [c for c in dev if c['date'] != d], later, (d,))[0]:+.10f}")
    for c, u, v in zip(later, pb, pf):
        print(f"pred {c['row']} {u:.9f} {v:.9f}")


if __name__ == "__main__":
    main()
