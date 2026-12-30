#!/usr/bin/env python3
"""Independent native replay and diagnostics. No import from the original scorer."""

from pathlib import Path
from collections import defaultdict, Counter
from itertools import combinations
import csv
import hashlib
import math
import sys
import numpy as np
from scipy.signal import firwin, find_peaks
from numpy.lib.stride_tricks import sliding_window_view

HERE = Path(__file__).resolve().parent
if not __debug__ or len(sys.argv) != 3:
    raise SystemExit("Run python3 -IB check.py INPUT OUTPUT after first.py")
SRC = Path(sys.argv[1])
ORIG = Path(sys.argv[2])
SIDES = ("A", "B", "C", "Top")
DATES = ("D28", "D15", "J11", "D29", "J01")
DEV = DATES[:3]
HELD = DATES[3:]
DEPTH = dict(zip("ABCD", (10.2, 19.1, 19.4, 9.6)))
SWAP = dict(zip("ABCD", "BADC"))
EDGE = 0.385
ALTITUDE = EDGE * np.sqrt(2 / 3)
KERNEL = firwin(81, [2000, 24000], fs=100000, pass_zero=False)
CUTOFF = math.cos(math.radians(10))
CLOCKS = np.arange(600, 3001)


def load(code, rec):
    pins = dict(
        (name, sha)
        for sha, name in (
            line.split() for line in (HERE / "samples.sha256").read_text().splitlines()
        )
    )
    arrays = []
    for side in SIDES:
        name = f"{code}/Rec-{rec}" + ("" if side == "A" else "-" + side) + ".npy"
        x = np.load(SRC / name, mmap_mode="r", allow_pickle=False)
        assert x.ndim == 1 and x.dtype.str == "<f4" and len(x) % 100000 == 0
        assert hashlib.sha256(x.view(np.uint8)).hexdigest() == pins[name]
        arrays.append(x)
    assert len({len(a) for a in arrays}) == 1
    return arrays


def filt(x, lo, hi):
    """FIR at inclusive lo/exclusive hi, using only corresponding raw support."""
    rawlo, rawhi = lo - 40, hi + 40
    p = np.asarray(x[max(0, rawlo) : min(len(x), rawhi)], dtype=np.float64)
    left, right = max(0, -rawlo), max(0, rawhi - len(x))
    if left or right:
        p = np.pad(p, (left, right))
    return np.convolve(p, KERNEL, "valid")


def energy(x):
    # Chunk by output index with explicit halos rather than whole-record FIR.
    e = np.empty(len(x), float)
    for lo in range(0, len(x), 500000):
        hi = min(len(x), lo + 500000)
        a = filt(x, max(0, lo - 15), min(len(x), hi + 15))
        a = (
            np.pad(a, (max(0, 15 - lo), max(0, hi + 15 - len(x))))
            if lo < 15 or hi + 15 > len(x)
            else a
        )
        e[lo:hi] = np.convolve(a * a, np.ones(31), "valid")
    return e


def local_peaks(e):
    # Every accepted ±30 maximum is an adjacent local maximum, or the left
    # end of its plateau. Explicitly test the two halves in small batches.
    _, prop = find_peaks(e, plateau_size=(1, None))
    c = prop["left_edges"]
    c = c[(c >= 102) & (c + 102 < len(e))]
    buf = []
    for lo in range(0, len(c), 8192):
        t = c[lo : lo + 8192]
        past = e[t[:, None] + np.arange(-30, 0)]
        future = e[t[:, None] + np.arange(1, 31)]
        ok = (e[t] > past.max(1)) & (e[t] >= future.max(1))
        buf.append(t[ok])
    return np.concatenate(buf) if buf else np.array([], int)


def trigger_list(e, times):
    last = -1000
    result = []
    for lo in range(0, len(times), 4096):
        tt = times[lo : lo + 4096]
        noise = np.maximum(np.median(e[tt[:, None] - np.arange(10000, 0, -100)], axis=1), 1e-30)
        for t, n in zip(tt[e[tt] >= 64 * noise], noise[e[tt] >= 64 * noise]):
            if t - last >= 120:
                last = int(t)
                result.append((last, float(n)))
    return result


def cosine(a, b):
    den = np.linalg.norm(a) * np.linalg.norm(b)
    return float(a @ b / den) if den else 0.0


def match(arr, t):
    ref = filt(arr[0], t - 25, t + 26)
    delays = [0.0]
    aligned = [ref]
    for x in arr[1:]:
        w = sliding_window_view(filt(x, t - 62, t + 63), 51)
        dot = w @ ref
        norms = np.linalg.norm(w, axis=1) * np.linalg.norm(ref)
        cs = np.divide(dot, norms, out=np.zeros_like(dot), where=norms > 0)
        ix = int(np.argmax(cs))
        if cs[ix] < 0.75:
            return None
        delta = 0.0
        if 0 < ix < 74:
            l, m, r = cs[ix - 1 : ix + 2]
            if 2 * m - l - r > 0:
                delta = 0.5 * (r - l) / (2 * m - l - r)
        delays.append(ix - 37 + delta)
        aligned.append(w[ix].copy())
    if min(cosine(aligned[a], aligned[b]) for a, b in combinations(range(1, 4), 2)) < 0.75:
        return None
    mean = sum(delays) / 4
    p = np.array(delays) - mean
    speed = EDGE * 100000 / (np.sqrt(2) * max(np.linalg.norm(p), 1e-30))
    if not 1300 <= speed <= 1650:
        return None
    return t + mean, p


def forecast(match_, rec):
    T, p = match_
    delta = p[3] - np.mean(p[:3])
    d = 2 * DEPTH[rec] * delta / ALTITUDE
    q = p + delta * np.array((0.5, 0.5, 0.5, -1.5))
    return T, d, p, q


def search(times, lo, hi):
    return times[np.searchsorted(times, lo) : np.searchsorted(times, hi, side="right")]


def preissue_check(arr, r, triggered):
    t = r["t"]
    cut = [a[: t + 103] for a in arr]
    base = t - 10100
    # Compute only the raw prefix window; all needed support is present.
    a = filt(cut[0], base - 15, t + 46)
    en = np.convolve(a * a, np.ones(31), "valid")
    j = t - base
    assert en[j] > en[j - 30 : j].max() and en[j] >= en[j + 1 : j + 31].max()
    n = max(1e-30, float(np.median(en[j - 10000 : j : 100])))
    assert np.isclose(n, r["noise"], rtol=1e-12, atol=1e-30)
    assert en[j] >= 64 * n
    prev = [k for k, _ in triggered if k < t]
    assert not prev or t - prev[-1] >= 120
    T, d, p, q = forecast(match(cut, t), r["rec"])
    assert (
        abs(T - r["T"]) < 1e-7
        and abs(d - r["d"]) < 1e-7
        and np.allclose(p, r["p"], atol=1e-9, rtol=0)
        and np.allclose(q, r["q"], atol=1e-9, rtol=0)
    )
    # A real mutation outside the cutoff cannot alter the local support;
    # this prefix already has no samples after t+102.


def record(code, rec):
    arr = load(code, rec)
    en = energy(arr[0])
    alltimes = local_peaks(en)
    times = alltimes[alltimes >= 10100]
    triggers = trigger_list(en, times)
    memo = {}
    logs = []
    scored = []
    coherent = 0
    rejected = Counter()

    def grab(j):
        j = int(j)
        if j not in memo:
            memo[j] = match(arr, j)
        return memo[j]

    for t, n in triggers:
        matched = grab(t)
        if matched is None:
            continue
        coherent += 1
        T, d, p, q = forecast(matched, rec)
        if d < 0:
            rejected["negative"] += 1
            continue
        if d < 600:
            rejected["short"] += 1
            continue
        if d > 3000:
            rejected["long"] += 1
            continue
        tail = int(len(en) - t < 3500)
        r = dict(
            code=code,
            rec=rec,
            t=t,
            end=t + 102,
            T=T,
            d=d,
            noise=n,
            level=10 * np.log10(en[t] / n),
            tail=tail,
            p=p,
            q=q,
        )
        logs.append(r)
        if tail:
            continue
        sw = d * DEPTH[SWAP[rec]] / DEPTH[rec]
        r["swapped"] = sw
        r["comparable"] = int(600 <= sw <= 3000)
        events = []
        for j in search(times, t + 205, t + 3375):
            if en[j] < 16 * n:
                continue
            obs = grab(j)
            if obs is None:
                continue
            S, v = obs
            events.append(
                dict(
                    code=code,
                    rec=rec,
                    t=t,
                    s=int(j),
                    actual=S - T,
                    mirror=cosine(q, v),
                    original=cosine(p, v),
                    received=10 * np.log10(en[j] / n),
                )
            )
        past = search(alltimes, t - 3000, t - 1)
        isolated = not any(en[j] >= 16 * n and grab(j) is not None for j in past)
        r["events"] = events
        r["isolated"] = int(isolated)
        scored.append(r)
    for i in sorted({0, len(logs) // 2, len(logs) - 1}) if logs else []:
        preissue_check(arr, logs[i], triggers)
    counts = dict(
        code=code,
        rec=rec,
        samples=len(en),
        peaks=len(times),
        trigger=len(triggers),
        coherent=coherent,
        issued=len(logs),
        tail=sum(r["tail"] for r in logs),
        scored=len(scored),
        cuts=min(3, len(logs)),
    )
    counts.update({k: rejected[k] for k in ("negative", "short", "long")})
    assert coherent == len(logs) + sum(rejected.values())
    return logs, scored, counts


def row_numeric(r):
    r = dict(r)
    pp = r.pop("p")
    qq = r.pop("q")
    for side, p, q in zip(SIDES, pp, qq):
        r["p" + side] = p
        r["q" + side] = q
    r.pop("events", None)
    r.pop("isolated", None)
    return r


def flags(r, events=None):
    events = r["events"] if events is None else events
    result = {
        k: 0
        for k in (
            "center",
            "left",
            "right",
            "time_center",
            "time_left",
            "time_right",
            "same",
            "swap",
        )
    }
    for e in events:
        d = e["actual"] - r["d"]
        mirror = e["mirror"] >= CUTOFF
        for k, off in [("center", 0), ("left", -250), ("right", 250)]:
            if abs(d - off) <= 75:
                result["time_" + k] = 1
                if mirror:
                    result[k] = 1
        if abs(d) <= 75 and e["original"] >= CUTOFF:
            result["same"] = 1
        if r["comparable"] and abs(e["actual"] - r["swapped"]) <= 75 and mirror:
            result["swap"] = 1
    return result


def clockmask(events):
    mask = np.zeros(len(CLOCKS), dtype=bool)
    for e in events:
        if e["mirror"] >= CUTOFF:
            mask |= abs(e["actual"] - CLOCKS) <= 75
    return mask


def score(rows):
    n = len(rows)
    keys = ("center", "left", "right", "time_center", "time_left", "time_right", "same", "swap")
    f = [flags(r) for r in rows]
    count = {k: sum(b[k] for b in f) for k in keys}
    count["comparable"] = sum(r["comparable"] for r in rows)
    count["common"] = sum(r["comparable"] * b["center"] for r, b in zip(rows, f))
    tally = np.zeros(len(CLOCKS), int)
    for r in rows:
        tally += clockmask(r["events"])
    shifts = np.zeros(n, int)
    ds = np.array([r["d"] for r in rows])
    for i, r in enumerate(rows):
        match_any = np.zeros(n, bool)
        for e in r["events"]:
            if e["mirror"] >= CUTOFF:
                match_any |= abs(e["actual"] - ds) <= 75
        shifts += match_any[(i + np.arange(n)) % n]
    if n:
        assert shifts[0] == count["center"]
    count.update(
        constant=int(tally.max()),
        fitted_tick=int(CLOCKS[tally.argmax()]),
        shift_median=float(np.median(shifts[1:])) if n > 1 else float("nan"),
        shift_max=int(max(shifts[1:])) if n > 1 else float("nan"),
    )
    return count, tally, f


def read_table(p):
    if not p.exists():
        return []
    with p.open() as f:
        return list(csv.DictReader(f, delimiter="\t"))


def compare(old, new, tolerance=2e-8):
    assert len(old) == len(new), (len(old), len(new))
    n = 0
    for a, b in zip(old, new):
        for key, value in a.items():
            expected = b[key]
            try:
                num = float(value)
                other = float(expected)
                ok = (math.isnan(num) and math.isnan(other)) or abs(num - other) <= tolerance
            except (TypeError, ValueError):
                ok = value == expected
            assert ok, (key, value, expected, a)
            n += 1
    return n


def check_record(code, rec):
    logs, rows, base = record(code, rec)
    counts, tally, flags_ = score(rows)
    prefix = ORIG / f"{code}-{rec}"
    n = compare(read_table(prefix.with_suffix(".issued.tsv")), [row_numeric(r) for r in logs])
    n += compare(
        read_table(prefix.with_suffix(".trials.tsv")),
        [dict(**row_numeric(r), **b) for r, b in zip(rows, flags_)],
    )
    n += compare(
        read_table(prefix.with_suffix(".probes.tsv")), [e for r in rows for e in r["events"]]
    )
    count = dict(**base, **counts)
    n += compare([r for r in read_table(ORIG / f"{code}-counts.tsv") if r["rec"] == rec], [count])
    return rows, count, tally, n


def disjoint(rows):
    keep = []
    last = -100000
    for row in rows:
        if row["t"] - last > 3579:
            keep.append(row)
            last = row["t"]
    return keep


def first_only(rows):
    return [dict(r, events=r["events"][:1]) for r in rows]


def continuous_oracle(rows):
    # Union of qualifying clock intervals within each issue; the inclusive
    # sweep then counts issues, never events. Compare at exact endpoints.
    endpoints = defaultdict(lambda: [0, 0])
    for r in rows:
        intervals = sorted(
            (max(600, e["actual"] - 75), min(3000, e["actual"] + 75))
            for e in r["events"]
            if e["mirror"] >= CUTOFF and e["actual"] + 75 >= 600 and e["actual"] - 75 <= 3000
        )
        merged = []
        for a, b in intervals:
            if merged and a <= merged[-1][1]:
                merged[-1] = (merged[-1][0], max(b, merged[-1][1]))
            else:
                merged.append((a, b))
        for a, b in merged:
            endpoints[a][0] += 1
            endpoints[b][1] += 1
    best = 0
    active = 0
    for x, (start, end) in sorted(endpoints.items()):
        active += start
        best = max(best, active)
        active -= end
    return best


def baseline(rows, train):
    state = train.copy()
    fixed_tick = int(CLOCKS[train.argmax()])
    completed = 0
    f = a = mid = 0
    chosen = []
    for i, r in enumerate(rows):
        while completed < i and rows[completed]["t"] + 3477 <= r["t"] + 102:
            state += clockmask(rows[completed]["events"])
            completed += 1
        tick = int(CLOCKS[state.argmax()])
        mask = clockmask(r["events"])
        f += int(mask[fixed_tick - 600])
        a += int(mask[tick - 600])
        mid += int(mask[1800 - 600])
        chosen.append(
            (
                r["t"],
                fixed_tick,
                tick,
                completed,
                int(mask[fixed_tick - 600]),
                int(mask[tick - 600]),
                int(mask[1800 - 600]),
            )
        )
    return f, a, mid, fixed_tick, chosen


def dump(path, rows):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def date_summary(rows):
    n = sum(v["scored"] for v in rows)
    m = sum(v["scored"] >= 10 for v in rows)
    s = lambda k: sum(v[k] for v in rows)
    gain = lambda rr: (
        sum(v["center"] - 0.5 * (v["left"] + v["right"]) for v in rr) / sum(v["scored"] for v in rr)
        if sum(v["scored"] for v in rr)
        else float("nan")
    )
    g = gain(rows)
    omitted = min(gain([v for v in rows if v["rec"] != k]) for k in "ABCD")
    verdict = (
        "few"
        if n < 40 or m < 2
        else "pass"
        if 100 * s("center") >= 15 * n
        and 10 * (s("center") - 0.5 * (s("left") + s("right"))) >= n
        and 20 * (s("center") - s("constant")) >= n
        and s("center") > s("same")
        and omitted > 0
        else "fail"
    )
    return dict(
        code=rows[0]["code"],
        n=n,
        buoys=m,
        hit=s("center"),
        left=s("left"),
        right=s("right"),
        gain=g,
        min_gain=omitted,
        same=s("same"),
        constant=s("constant"),
        comparable=s("comparable"),
        common=s("common"),
        swapped=s("swap"),
        cuts=s("cuts"),
        result=verdict,
    )


def main():
    raw = {}
    train = {r: np.zeros(len(CLOCKS), int) for r in "ABCD"}
    summaries = []
    attrition = []
    comparisons = 0
    for code in DATES:
        grp = []
        for rec in "ABCD":
            rows, c, tally, n = check_record(code, rec)
            raw[code, rec] = rows
            grp.append(c)
            attrition.append(c)
            comparisons += n
            if code in DEV:
                train[rec] += tally
            print(
                code,
                rec,
                "counts",
                c["scored"],
                c["center"],
                c["constant"],
                "verified fields",
                n,
                flush=True,
            )
        sm = date_summary(grp)
        comparisons += compare(read_table(ORIG / f"{code}-score.tsv"), [sm])
        summaries.append(sm)
    print("verified fields", comparisons, flush=True)
    dump(ORIG / "original-replayed.tsv", summaries)
    dump(ORIG / "attrition.tsv", attrition)
    diagnostics = []
    forecasts = []
    for (code, rec), rows in raw.items():
        allhits = Counter(
            e["s"]
            for row in rows
            for e in row["events"]
            if e["mirror"] >= CUTOFF and abs(e["actual"] - row["d"]) <= 75
        )
        for subset, subset_rows in [
            ("all", rows),
            ("next-only", first_only(rows)),
            ("disjoint", disjoint(rows)),
            ("isolated", [r for r in rows if r["isolated"]]),
        ]:
            totals, _, _ = score(subset_rows)
            info = dict(
                code=code,
                rec=rec,
                subset=subset,
                issues=len(subset_rows),
                **totals,
                continuous_constant=continuous_oracle(subset_rows),
                center_distinct_events=len(allhits) if subset == "all" else "",
                center_events_reused=sum(v - 1 for v in allhits.values())
                if subset == "all"
                else "",
                center_multiple_issues=sum(
                    sum(
                        e["mirror"] >= CUTOFF and abs(e["actual"] - r["d"]) <= 75
                        for e in r["events"]
                    )
                    > 1
                    for r in rows
                )
                if subset == "all"
                else "",
                order_inversion_issues=sum(
                    any(a["actual"] > b["actual"] for a, b in zip(r["events"], r["events"][1:]))
                    for r in rows
                )
                if subset == "all"
                else "",
            )
            if code in HELD:
                # For diagnostics that alter roster or target availability, a
                # baseline on the same roster/targets is still causal. The
                # development tally remains frozen from original all trials.
                fixed, online, mid, tick, chosen = baseline(subset_rows, train[rec])
                info.update(fixed=fixed, online=online, mid=mid, fixed_tick=tick)
                if subset == "all":
                    for row in chosen:
                        forecasts.append(
                            dict(
                                code=code,
                                rec=rec,
                                **dict(
                                    zip(
                                        (
                                            "t",
                                            "fixed_tick",
                                            "online_tick",
                                            "released_previous",
                                            "fixed_hit",
                                            "online_hit",
                                            "mid_hit",
                                        ),
                                        row,
                                    )
                                ),
                            )
                        )
            else:
                info.update(fixed="NA", online="NA", mid="NA", fixed_tick="NA")
            diagnostics.append(info)
    dump(ORIG / "diagnostics.tsv", diagnostics)
    dump(ORIG / "held-baselines.tsv", forecasts)
    for code in DATES:
        for subset in ("all", "next-only", "disjoint", "isolated"):
            rr = [r for r in diagnostics if r["code"] == code and r["subset"] == subset]
            print(
                code,
                subset,
                " ".join(
                    f"{k}={sum(int(r[k]) for r in rr)}"
                    for k in (
                        "issues",
                        "center",
                        "left",
                        "right",
                        "same",
                        "constant",
                        "continuous_constant",
                    )
                ),
                (
                    " ".join(
                        f"{k}={sum(int(r[k]) for r in rr)}" for k in ("fixed", "online", "mid")
                    )
                    if code in HELD
                    else "development"
                ),
                flush=True,
            )


if __name__ == "__main__":
    main()
