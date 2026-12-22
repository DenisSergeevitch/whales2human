"""Independent recount of experiments/surface-chorus-plan.md (standard library only).

Run: python -I experiments/surface_chorus_check.py <inputs folder with S19A/ and S06/>

Interpretation choices (the plan is silent or ambiguous on these):
 1. Dates come from the S19A `Tag` column (tag -> date table below), not `Date`.
 2. Times are parsed exactly with Decimal. t0 = TsTo + Duration. Sample index of a
    time t is floor(fs*t); the sample time of index i is i/fs.
 3. Duplicates: within one tag and one Focal class, rows sorted by start; a row whose
    start is within 10 ms (|dt| <= 0.010 s) of the last kept row is dropped. Applied
    to focal anchors and to the non-focal rows used for C, C' and the older count.
    Rows with empty Focal are ignored everywhere.
 4. Usable record: W02 release flag in seconds -> keep samples [0, 10*(flag-30));
    sw103a also drops the last 300 samples; otherwise the whole file. p[0] = p[1].
    An anchor whose t0 sample is at or beyond the usable end is counted as
    "outside record" and excluded (none expected).
 5. Exclusion order: depth at t0 >= 10 m (or NaN); then no sample deeper than 30 m
    (p > 30) at any index < i0; then censored (no departure). Eligible = rest.
 6. Departure: first index k > i0 with p[k] >= 30 ("reaches 30 m") and p > 20 for
    every sample k+1 .. k+round(60*fs) (600 samples at 10 Hz); that whole window must
    lie inside the usable record, else the candidate cannot qualify. T_dep = (last
    index m < k with p[m] < 10)/fs. Y = T_dep - t0 (can be slightly negative, > -0.1 s).
 7. "Previous 30 m sample" / "end of the previous 30 m dive" = the last index j < i0
    with p[j] > 30; its time is j/fs. Surface interval = (tag, j). Weight =
    1/(eligible anchors with that key).
 8. With idx(t) = floor(fs*t): vertical speed over the last 10 s =
    (p[idx(t0)] - p[idx(t0-10)]) / 10 (m/s, positive = descending). Mean pitch over
    the last 5 s = mean of degrees(pitch) at samples idx(t0-5)+1 .. idx(t0) (50
    samples at 10 Hz). Pitch sign as stored (negative = nose down).
 9. Own coda count: focal (deduped) starts in [t0-60, t0], closed, which includes
    the anchor itself. Older non-focal count: starts in [t0-180, t0-30).
    C: non-focal start in [t0-30, t0] (closed). C': non-focal start in [t0-90, t0-60]
    (closed).
10. Score: per held-out date, mean over that date's surface intervals of the
    unweighted mean |error| of the interval's anchors (ln(Y+10) scale); dates
    averaged equally. 091a and 091b form one date (2015-04-01).
11. Movement screen: drop anchors with (p[idx(t0)] - p[idx(t0-5)])/5 >= 0.2 m/s or
    mean degrees(pitch) over samples idx(t0-1)+1 .. idx(t0) <= -5; then rerun the
    whole primary LODO with interval weights recomputed on the remaining anchors.
12. Later dates: fit once (M0, M1) on all eligible development anchors, score each
    later date with the same per-interval scoring; mean G averages dates equally.
12b. A held-out date with no eligible anchors has no score: its fold is still fitted
    (C coefficient reported) but the date is left out of the date mean and of the
    win count, which are taken over scored dates only. Same for later dates.
12c. fs is read from each file (sw134a is 12.5 Hz, everything else 10 Hz); all
    windows use idx(t) and the 60 s stay window is round(60*fs) samples. No
    resampling. The first samples of sw134a read 100 m and 39 m (start-of-record
    artifact); taken literally they count as a "previous 30 m dive".
12d. Input checks: S19A SHA-256 and every S06 file's SHA-256 from
    lead-runs/motion.tsv are verified before use. sw133b is not loaded.
13. Circular shift (optional, small): per dev tag, span = first..last deduped coda
    start (focal and non-focal); offset ~ random.Random(20261221).uniform(600,
    span-600) per tag per shift; non-focal s -> first + ((s-first+offset) mod span);
    C and the older count recomputed. Only 50 shifts; the RNG differs from any numpy
    implementation, so this p-value is only indicative. Shifts whose M1 design is
    singular in some fold (C constant in training) are skipped and counted.
"""
from bisect import bisect_left, bisect_right
import csv
from decimal import Decimal, ROUND_FLOOR
from hashlib import sha256
import math
from pathlib import Path
import random
import struct
import sys
import time
import zlib

DEV = [("2014-04-16", ["sw106a"]), ("2014-04-24", ["sw114b"]), ("2014-04-29", ["sw119a"]),
       ("2015-03-02", ["sw061b"]), ("2015-03-19", ["sw078a"]), ("2015-03-26", ["sw085a"]),
       ("2015-03-31", ["sw090a"])]
LATER = [("2015-04-01", ["sw091a", "sw091b"]), ("2015-04-07", ["sw097a"]),
         ("2015-04-10", ["sw100b"]), ("2016-04-12", ["sw103a"]), ("2016-05-13", ["sw134a"])]
RELEASE = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
           "sw106a": 30655, "sw106b": 32175, "sw114b": 23390, "sw119a": 33470, "sw119b": 31620}
YEAR = {"2014": "14", "2015": "15", "2016": "16"}
S19A_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TEN_MS = Decimal("0.010")


def mat_file(tag, date):
    kind = "prh13" if tag in ("sw133b", "sw134a") else "prh10"
    return f"sw{YEAR[date[:4]]}_{tag[2:]}{kind}.mat"


# ---------------------------------------------------------------- MAT v5 reader
def read_matrix(buf):
    """Return (name, list of floats) for a real double/single vector, else None."""
    mtype, = struct.unpack_from("<I", buf, 0)
    if mtype != 14:
        return None
    pos = 8
    # array flags subelement
    ftype, flen = struct.unpack_from("<II", buf, pos)
    flags_class = buf[pos + 8]
    pos += 8 + flen
    dtype, dlen = struct.unpack_from("<II", buf, pos)
    dims = struct.unpack_from("<" + "i" * (dlen // 4), buf, pos + 8)
    pos += 8 + ((dlen + 7) // 8) * 8
    # name (may be small-element format)
    word, = struct.unpack_from("<I", buf, pos)
    if word >> 16:
        nlen = word >> 16
        name = buf[pos + 4:pos + 4 + nlen].decode("ascii")
        pos += 8
    else:
        nlen, = struct.unpack_from("<I", buf, pos + 4)
        name = buf[pos + 8:pos + 8 + nlen].decode("ascii")
        pos += 8 + ((nlen + 7) // 8) * 8
    if name not in ("p", "pitch", "fs"):
        return None
    if flags_class not in (6, 7) or len(dims) != 2 or min(dims) != 1:
        raise ValueError(f"{name}: unexpected class/dims {flags_class} {dims}")
    word, = struct.unpack_from("<I", buf, pos)
    if word >> 16:
        etype, elen = word & 0xFFFF, word >> 16
        raw = buf[pos + 4:pos + 4 + elen]
    else:
        etype, elen = struct.unpack_from("<II", buf, pos)
        raw = buf[pos + 8:pos + 8 + elen]
    fmt = {1: "b", 2: "B", 3: "h", 4: "H", 5: "i", 6: "I", 7: "f", 9: "d"}.get(etype)
    if fmt is None:
        raise ValueError(f"{name}: element type {etype}")
    n = elen // struct.calcsize(fmt)
    if n != dims[0] * dims[1]:
        raise ValueError(f"{name}: length mismatch")
    return name, list(struct.unpack("<%d%s" % (n, fmt), raw))


def load_sensor(path, expect_hash, tag):
    data = path.read_bytes()
    if sha256(data).hexdigest() != expect_hash:
        raise ValueError(f"{path.name}: checksum mismatch")
    if data[126:128] != b"IM":
        raise ValueError("not little-endian MAT v5")
    cur, out = 128, {}
    while cur < len(data):
        etype, n = struct.unpack_from("<II", data, cur)
        body = data[cur + 8:cur + 8 + n]
        if etype == 15:
            buf = zlib.decompress(body)
        else:
            buf = data[cur:cur + 8 + n]
        r = read_matrix(buf)
        if r:
            out[r[0]] = r[1]
        cur += 8 + n
    fs = out["fs"][0]
    p, pitch = out["p"], out["pitch"]
    if len(p) != len(pitch):
        raise ValueError("p/pitch length")
    p[0] = p[1]
    end = len(p)
    if tag in RELEASE:
        end = int(round(fs * (RELEASE[tag] - 30)))
    if tag == "sw103a":
        end -= 300
    end = min(end, len(p))
    pitch_deg = [math.degrees(x) for x in pitch[:end]]
    return fs, p[:end], pitch_deg, len(p)


# ---------------------------------------------------------------- codas
def load_codas(path):
    data = path.read_bytes()
    if sha256(data).hexdigest() != S19A_SHA:
        raise ValueError("S19A checksum mismatch")
    rows = csv.DictReader(data.decode("utf-8-sig").splitlines())
    raw = {}
    for r in rows:
        f = r["Focal"].strip()
        if f == "":
            continue
        focal = int(float(f))
        raw.setdefault((r["Tag"], focal), []).append(
            (Decimal(r["TsTo"]), Decimal(r["Duration"])))
    out, dropped = {}, {}
    for key, items in raw.items():
        items.sort()
        kept = []
        for s, d in items:
            if kept and s - kept[-1][0] <= TEN_MS:
                continue
            kept.append((s, d))
        out[key] = kept
        dropped[key] = len(items) - len(kept)
    return out, dropped


def count_in(starts, lo, hi, lo_closed=True, hi_closed=True):
    a = bisect_left(starts, lo) if lo_closed else bisect_right(starts, lo)
    b = bisect_right(starts, hi) if hi_closed else bisect_left(starts, hi)
    return max(0, b - a)


# ---------------------------------------------------------------- anchors
def tag_anchors(tag, date, codas, sensor):
    fs, p, pitch, _ = sensor
    end = len(p)
    win = int(round(60 * fs))
    focal = codas.get((tag, 1), [])
    nonfocal = sorted(s for s, _ in codas.get((tag, 0), []))
    fstarts = sorted(s for s, _ in focal)
    # ok_after[k]: True when p > 20 for all samples k+1..k+win and k+win < end
    bad_next = [end] * (end + 1)  # smallest m >= k with not(p[m] > 20)
    nxt = end
    for m in range(end - 1, -1, -1):
        if not (p[m] > 20):
            nxt = m
        bad_next[m] = nxt
    counts = dict(focal=len(focal), outside=0, deep=0, noprior=0, censored=0, eligible=0)
    anchors = []
    fsD = Decimal(repr(fs))
    for s, d in focal:
        t0D = s + d
        t0 = float(t0D)
        i0 = int((fsD * t0D).to_integral_value(rounding=ROUND_FLOOR))
        if i0 >= end or i0 < 0:
            counts["outside"] += 1
            continue
        if not (p[i0] < 10):
            counts["deep"] += 1
            continue
        j = i0 - 1
        while j >= 0 and not (p[j] > 30):
            j -= 1
        if j < 0:
            counts["noprior"] += 1
            continue
        k, dep = i0 + 1, None
        while k + win < end:
            if p[k] >= 30 and bad_next[k + 1] > k + win:
                dep = k
                break
            k += 1
        if dep is None:
            counts["censored"] += 1
            continue
        m = dep - 1
        while not (p[m] < 10):
            m -= 1
        y = m / fs - t0
        counts["eligible"] += 1
        def idx(t):
            return int((fsD * t).to_integral_value(rounding=ROUND_FLOOR))

        def mean_pitch(secs):
            lo = idx(t0D - secs) + 1
            return sum(pitch[lo:i0 + 1]) / (i0 + 1 - lo)
        a = dict(tag=tag, date=date, t0=t0D, i0=i0, key=(tag, j), y=y,
                 since=t0 - j / fs, depth=p[i0],
                 vs10=(p[i0] - p[idx(t0D - 10)]) / 10.0,
                 pitch5=mean_pitch(5),
                 vs5=(p[i0] - p[idx(t0D - 5)]) / 5.0,
                 pitch1=mean_pitch(1),
                 own=count_in(fstarts, t0D - 60, t0D))
        anchors.append(a)
    set_nonfocal(anchors, nonfocal)
    return counts, anchors, nonfocal, fstarts


def set_nonfocal(anchors, nonfocal):
    for a in anchors:
        t0 = a["t0"]
        a["C"] = 1 if count_in(nonfocal, t0 - 30, t0) else 0
        a["Cp"] = 1 if count_in(nonfocal, t0 - 90, t0 - 60) else 0
        a["older"] = count_in(nonfocal, t0 - 180, t0 - 30, True, False)


def weights(anchors):
    n = {}
    for a in anchors:
        n[a["key"]] = n.get(a["key"], 0) + 1
    for a in anchors:
        a["w"] = 1.0 / n[a["key"]]


def features(a, extra):
    x = [1.0, math.log(a["since"]), a["depth"], a["vs10"], a["pitch5"],
         math.log(1 + a["own"]), math.log(1 + a["older"])]
    if extra:
        x.append(float(a[extra]))
    return x


def wls(rows, extra):
    k = 7 + (1 if extra else 0)
    A = [[0.0] * k for _ in range(k)]
    b = [0.0] * k
    for a in rows:
        x = features(a, extra)
        w = a["w"]
        t = math.log(a["y"] + 10)
        for i in range(k):
            wi = w * x[i]
            b[i] += wi * t
            Ai = A[i]
            for j in range(k):
                Ai[j] += wi * x[j]
    # Gaussian elimination with partial pivoting
    M = [A[i] + [b[i]] for i in range(k)]
    for c in range(k):
        piv = max(range(c, k), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        if abs(M[c][c]) < 1e-12:
            raise ValueError("singular design")
        for r in range(k):
            if r != c:
                f = M[r][c] / M[c][c]
                if f:
                    for j in range(c, k + 1):
                        M[r][j] -= f * M[c][j]
    return [M[i][k] / M[i][i] for i in range(k)]


def score(rows, beta, extra):
    by = {}
    for a in rows:
        pred = sum(bi * xi for bi, xi in zip(beta, features(a, extra)))
        by.setdefault(a["key"], []).append(abs(math.log(a["y"] + 10) - pred))
    return sum(sum(v) / len(v) for v in by.values()) / len(by)


def lodo(anchors, extra="C"):
    weights(anchors)
    dates = [d for d, _ in DEV]
    res = []
    for d in dates:
        train = [a for a in anchors if a["date"] != d]
        test = [a for a in anchors if a["date"] == d]
        b0, b1 = wls(train, None), wls(train, extra)
        if not test:
            res.append((d, None, None, b1[-1]))
            continue
        s0, s1 = score(test, b0, None), score(test, b1, extra)
        res.append((d, s0, s1, b1[-1]))
    return res


def mean(v):
    return sum(v) / len(v)


def main():
    start = time.time()
    root = Path(sys.argv[1])
    here = Path(__file__).resolve().parent
    hashes = {}
    for line in (here / "lead-runs" / "motion.tsv").read_text().splitlines():
        parts = line.split("\t")
        if len(parts) > 1:
            hashes[parts[0]] = parts[1]
    codas, dropped = load_codas(root / "S19A" / "retagged.csv")
    all_anchors, starts_by_tag, totals = {}, {}, {}
    print("per-tag counts (focal = focal anchors after dedupe)")
    print("set   tag     date        focal dup_dropped outside depth>=10 noprior30 censored "
          "eligible intervals C=1 C=0  nonfocal")
    for group, table in (("dev", DEV), ("later", LATER)):
        tot = dict(focal=0, outside=0, deep=0, noprior=0, censored=0, eligible=0,
                   intervals=0, c1=0, c0=0)
        for date, tags in table:
            for tag in tags:
                name = mat_file(tag, date)
                sensor = load_sensor(root / "S06" / name, hashes[name], tag)
                counts, anchors, nonfocal, fstarts = tag_anchors(tag, date, codas, sensor)
                starts_by_tag[tag] = (nonfocal, fstarts)
                all_anchors.setdefault(group, []).extend(anchors)
                nint = len({a["key"] for a in anchors})
                c1 = sum(a["C"] for a in anchors)
                print(f"{group:5s} {tag} {date} {counts['focal']:6d} {dropped.get((tag,1),0):6d} "
                      f"{counts['outside']:7d} {counts['deep']:9d} {counts['noprior']:9d} "
                      f"{counts['censored']:8d} {counts['eligible']:8d} {nint:9d} {c1:4d} "
                      f"{counts['eligible']-c1:4d} {len(nonfocal):6d}  fs={sensor[0]} "
                      f"usable={len(sensor[1])}/{sensor[3]}")
                for k in ("focal", "outside", "deep", "noprior", "censored", "eligible"):
                    tot[k] += counts[k]
                tot["intervals"] += nint
                tot["c1"] += c1
                tot["c0"] += counts["eligible"] - c1
        totals[group] = tot
        print(f"{group} totals: " + " ".join(f"{k}={v}" for k, v in tot.items()))

    dev = all_anchors["dev"]
    later = all_anchors["later"]

    # gate counts
    per_date_arms = {}
    for d, _ in DEV:
        rows = [a for a in dev if a["date"] == d]
        per_date_arms[d] = (sum(a["C"] for a in rows), sum(1 - a["C"] for a in rows))
    ok_dates = sum(1 for c1, c0 in per_date_arms.values() if c1 >= 10 and c0 >= 10)
    print("\ndev anchors per arm by date (C=1, C=0):",
          {d: v for d, v in per_date_arms.items()})
    print(f"dev dates with >=10 anchors in each arm: {ok_dates}; dev surface intervals: "
          f"{len({a['key'] for a in dev})}")

    # before the cue
    for arm in (1, 0):
        rows = [a for a in dev if a["C"] == arm]
        print(f"before the cue, C={arm}: n={len(rows)} mean vs10={mean([a['vs10'] for a in rows]):.6f} "
              f"mean pitch5={mean([a['pitch5'] for a in rows]):.6f} "
              f"mean depth={mean([a['depth'] for a in rows]):.6f}")

    def report(title, res):
        print(f"\n{title}")
        print("date        score_M0   score_M1   gain       C_coef")
        for d, s0, s1, c in res:
            if s0 is None:
                print(f"{d} (no eligible anchors; not scored)      {c:+.6f}")
            else:
                print(f"{d} {s0:.6f} {s1:.6f} {s0-s1:+.6f} {c:+.6f}")
        sc = [r for r in res if r[1] is not None]
        g = mean([s0 - s1 for _, s0, s1, _ in sc])
        wins = sum(1 for _, s0, s1, _ in sc if s1 < s0)
        pos = sum(1 for *_, c in res if c > 0)
        print(f"dates scored {len(sc)}/7  mean M0={mean([r[1] for r in sc]):.6f} "
              f"mean M1={mean([r[2] for r in sc]):.6f} G={g:.6f}  M1 wins {wins}/{len(sc)} "
              f"(of 7)  coef>0 in {pos}/7 folds, <0 in {7-pos}/7")
        return g

    res = lodo(dev, "C")
    G = report("PRIMARY leave-one-date-out (M1 = M0 + C)", res)
    resp = lodo(dev, "Cp")
    Gp = report("PLACEBO C' in [t0-90, t0-60]", resp)

    screened = [dict(a) for a in dev if not (a["vs5"] >= 0.2 or a["pitch1"] <= -5)]
    print(f"\nmovement screen keeps {len(screened)} of {len(dev)} dev anchors "
          f"({len({a['key'] for a in screened})} intervals)")
    ress = lodo(screened, "C")
    Gs = report("MOVEMENT SCREEN leave-one-date-out", ress)
    weights(dev)

    # later dates
    b0, b1 = wls(dev, None), wls(dev, "C")
    weights(later)
    print("\nLATER dates (fit on all 7 dev dates)")
    print(f"M0 coefs: " + " ".join(f"{x:.6f}" for x in b0))
    print(f"M1 coefs: " + " ".join(f"{x:.6f}" for x in b1))
    print("date        n   intervals score_M0   score_M1   gain")
    gl = []
    for d, _ in LATER:
        rows = [a for a in later if a["date"] == d]
        if not rows:
            print(f"{d}    0     0 (no eligible anchors; not scored)")
            continue
        s0, s1 = score(rows, b0, None), score(rows, b1, "C")
        gl.append(s0 - s1)
        print(f"{d} {len(rows):4d} {len({a['key'] for a in rows}):5d} {s0:.6f} {s1:.6f} {s0-s1:+.6f}")
    print(f"later mean G={mean(gl):.6f} over {len(gl)} scored dates")

    # small circular-shift null
    nshift = 50
    rng = random.Random(20261221)
    dev_tags = [t for _, ts in DEV for t in ts]
    spans = {}
    for t in dev_tags:
        nf, fo = starts_by_tag[t]
        allst = sorted(nf + fo)
        spans[t] = (allst[0], allst[-1] - allst[0])
    ge = singular = 0
    for _ in range(nshift):
        for t in dev_tags:
            first, span = spans[t]
            off = Decimal(repr(rng.uniform(600, float(span) - 600)))
            shifted = sorted(first + ((s - first + off) % span) for s in starts_by_tag[t][0])
            set_nonfocal([a for a in dev if a["tag"] == t], shifted)
        try:
            r = [x for x in lodo(dev, "C") if x[1] is not None]
        except ValueError:
            singular += 1
            continue
        if mean([s0 - s1 for _, s0, s1, _ in r]) >= G:
            ge += 1
    print(f"\ncircular shift (indicative, {nshift} shifts, stdlib RNG): "
          f"{ge}/{nshift - singular} usable shifts with G >= observed "
          f"({singular} shifts gave a singular M1 design, e.g. C constant in a training fold); "
          f"p ~ {ge/max(1, nshift - singular):.6f}")

    print(f"\nSUMMARY G={G:.6f} placebo G'={Gp:.6f} screen G={Gs:.6f} (n={len(screened)}) "
          f"later mean G={mean(gl):.6f}")
    print(f"runtime {time.time()-start:.1f} s")


if __name__ == "__main__":
    main()
