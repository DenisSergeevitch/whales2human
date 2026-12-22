"""POST HOC, written after the second review in #876. Not part of the frozen plan.

Recomputes the 18 later-date W02 trips of experiments/w02-later-plan.md (step 1
plus addendum A1) from the source files, without importing w02_later.py or
w02_later_check.py, and prints the numbers the review asked to see beside the
verdict:

  1. the trips, with opening span, earlier vertical speed and outcome;
  2. uncertainty: Clopper-Pearson interval for accuracy, Newcombe interval for
     the difference, date-cluster bootstrap, the always-"away" baseline;
  3. dependence on 1 April 2015: one trip per shared descent, and without it;
  4. the movement comparison: the sign of vertical speed, tempo within
     descending and non-descending trips, McNemar on the disagreements;
  5. implementation variants of the selection (frozen as written, amended,
     no substitution with the amended screen, no screens);
  6. W02's development trips (experiments/dive-events.csv) pooled with these;
  7. the sw103a caller notes (IPI of the selected rows, the 3189/3190 overlap)
     and the sw134a pressure spike.

    python3 -I experiments/w02_later_review2.py --dialogues DIALOGUES.csv --retag RETAG.csv --tags S06_DIR

Prints derived values and source line numbers only (header = line 1).
"""
import argparse
import csv
import hashlib
import math
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from scipy.io import loadmat
from scipy.stats import beta, binom, fisher_exact

DIALOGUES_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
RETAG_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
STEP1 = ["sw091a", "sw091b", "sw097a", "sw100a", "sw100b", "sw115b", "sw133a", "sw133b", "sw134a"]
A1 = "sw103a"
MONTHS = {"מרץ": 3, "אפר": 4, "מאי": 5}  # S19A spells some months in Hebrew
SEED = 20261221
Z95 = 1.959963984540054


# ---------------------------------------------------------------- inputs

def checked(path, want):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != want:
        raise SystemExit(f"checksum mismatch: {Path(path).name}")
    return path


def num(x):
    try:
        return float(x)
    except ValueError:
        return math.nan


def read_rows(path, keep, ici_cols):
    """Rows of one CSV as dicts with line, tag, t, n, ici (n - 1 gaps) and the raw record."""
    out = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for line, r in enumerate(csv.DictReader(fh), start=2):
            tag = keep(r)
            if not tag:
                continue
            n = int(num(r["nClicks"]))
            gaps = [num(r[f"ICI{k}"]) for k in range(1, min(n, ici_cols + 1))]
            out.append({"line": line, "tag": tag, "t": num(r["TsTo"]), "n": n, "ici": np.array(gaps), "r": r})
    return out


def tag_dates(retag, tags):
    out = {}
    with open(retag, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            if r["Tag"] in tags and r["Tag"] not in out and r["Date"]:
                d, m, y = r["Date"].split("-")
                mm = int(m) if m.isdigit() else next((v for k, v in MONTHS.items() if m.startswith(k)), None)
                if mm is None:
                    raise SystemExit(f"month not understood for {r['Tag']}")
                out[r["Tag"]] = f"{int(y):04d}-{mm:02d}-{int(d):02d}"
    return out


def pressure(tagdir, tag):
    files = sorted(Path(tagdir).glob(f"sw1?_{tag[2:]}prh*.mat"))
    if len(files) != 1:
        raise SystemExit(f"{tag}: expected one prh file")
    m = loadmat(files[0], squeeze_me=True, variable_names=["p", "fs"])
    p = np.asarray(m["p"], float).copy()
    if np.isnan(p).any():
        raise SystemExit(f"{tag}: missing pressure samples; this check assumes none")
    return p, float(m["fs"])


def smooth(p, fs):
    """Trailing median over 2*round(fs/4)+1 samples, first sample replaced by the second."""
    q = p.copy()
    q[0] = q[1]
    w = 2 * round(fs / 4) + 1
    z = np.full(len(q), np.nan)
    z[w - 1:] = np.median(sliding_window_view(q, w), axis=1)
    return z


def window_end(z, fs, min_run_s=0.0):
    """Attachment window: 60 s after the last sample deeper than 10 m.
    With min_run_s > 0, deeper-than-10 m runs shorter than that are ignored (spike check)."""
    deep = z > 10
    if min_run_s:
        idx = np.flatnonzero(deep)
        runs = np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1)
        keep = [r for r in runs if len(r) and len(r) >= min_run_s * fs]
        last = keep[-1][-1] if keep else -1
    else:
        idx = np.flatnonzero(deep)
        last = idx[-1] if len(idx) else -1
    return min(len(z), last + round(60 * fs) + 1) if last >= 0 else 0


def visit_starts(z, fs, end):
    """Indices where 5 s of consecutive samples at <= 10 m begin (inside the window)."""
    shallow = (np.nan_to_num(z[:end], nan=99.0) <= 10).astype(int)
    L = round(5 * fs)
    c = np.concatenate([[0], np.cumsum(shallow)])
    return np.flatnonzero(c[L:] - c[:-L] == L)


# ---------------------------------------------------------------- screens

def clicks(c):
    return c["t"] + np.concatenate([[0.0], np.cumsum(c["ici"])])


def shared_click(rows):
    """Amended screen: a wearer row with a click within 1 ms of a click of any other row on its tag."""
    bad = set()
    by_tag = {}
    for c in rows:
        by_tag.setdefault(c["tag"], []).append(c)
    for v in by_tag.values():
        times = np.concatenate([clicks(c) for c in v])
        owner = np.concatenate([np.full(len(clicks(c)), c["line"]) for c in v])
        o = np.argsort(times, kind="stable")
        times, owner = times[o], owner[o]
        for c in v:
            if not c["wearer"]:
                continue
            for k in clicks(c):
                lo, hi = np.searchsorted(times, [k - 0.001, k + 0.001 + 1e-12])
                if np.any(owner[lo:hi] != c["line"]):
                    bad.add(c["line"])
                    break
    return bad


def wearer_overlap(rows):
    """Screen as first written in the plan: a wearer row overlapping another wearer row on its tag."""
    bad = set()
    w = sorted((c for c in rows if c["wearer"]), key=lambda c: (c["tag"], c["t"]))
    for a, b in zip(w, w[1:]):
        if a["tag"] == b["tag"] and b["t"] < a["t"] + float(np.sum(a["ici"])):
            bad |= {a["line"], b["line"]}
    return bad


def clock_offset(xs, ys):
    """Offset t_y - t_x from codas on both tags (same n >= 5, first four gaps within 3 ms)."""
    d = []
    for a in xs:
        if a["n"] < 5:
            continue
        for b in ys:
            if b["n"] == a["n"] and np.all(np.abs(a["ici"][:4] - b["ici"][:4]) <= 0.003):
                d.append(b["t"] - a["t"])
    d = np.array(d)
    if len(d) < 5:
        return None
    bins, cnt = np.unique(np.floor(d / 2), return_counts=True)
    centre = 2 * (bins[np.argmax(cnt)] + 0.5)
    near = d[np.abs(d - centre) <= 1]
    return float(np.median(near)) if len(near) >= 5 else None


def duplicates(rows, dates):
    bad, offsets = set(), {}
    tags = sorted({c["tag"] for c in rows})
    for i, x in enumerate(tags):
        for y in tags[i + 1:]:
            if dates[x] != dates[y]:
                continue
            xs = [c for c in rows if c["tag"] == x]
            ys = [c for c in rows if c["tag"] == y]
            off = clock_offset(xs, ys)
            if off is None:
                continue
            offsets[(x, y)] = off
            for a in xs:
                if not a["wearer"] or a["n"] < 5:
                    continue
                for b in ys:
                    if (b["wearer"] and b["n"] == a["n"] and abs(b["t"] - a["t"] - off) <= 2
                            and np.all(np.abs(a["ici"][:4] - b["ici"][:4]) <= 0.003)):
                        bad |= {a["line"], b["line"]}
    return bad, offsets


# ---------------------------------------------------------------- trips

def trips(rows, tracks, dates, excluded, substitute=True):
    out = []
    for tag in sorted({c["tag"] for c in rows}):
        z, fs, end = tracks[tag]["z"], tracks[tag]["fs"], tracks[tag]["end"]
        vs = visit_starts(z, fs, end)
        done = set()
        for c in sorted((c for c in rows if c["tag"] == tag), key=lambda c: (c["t"], c["line"])):
            if not c["wearer"] or c["n"] < 5:
                continue
            span = float(np.sum(c["ici"][:4]))
            k5 = math.floor(fs * (c["t"] + span))
            if k5 >= end or not z[k5] > 10:
                continue
            exc = int(np.searchsorted(vs, k5))
            if exc in done:
                continue
            if c["line"] in excluded:
                if not substitute:
                    done.add(exc)
                continue
            done.add(exc)
            if k5 + round(1205 * fs) > end:
                continue
            nxt = vs[vs >= k5]
            out.append({"date": dates[tag], "tag": tag, "exc": exc, "line": c["line"], "src": c["src"], "t": c["t"],
                        "t5": k5 / fs, "span": span, "z5": float(z[k5]),
                        "speed": (z[round((c["t"] - 1) * fs)] - z[round((c["t"] - 6) * fs)]) / 5,
                        "away": not (len(nxt) and nxt[0] < k5 + round(1200 * fs)),
                        "ret": (nxt[0] - k5) / fs / 60 if len(nxt) else math.nan,
                        "outcome_end": (k5 + round(1205 * fs)) / fs})
    for e in out:
        e["fast"] = e["span"] < 0.5
        e["desc"] = e["speed"] >= 0.9
    return out


def table(ev):
    fa = sum(e["away"] for e in ev if e["fast"])
    fn = sum(e["fast"] for e in ev)
    sa = sum(e["away"] for e in ev if not e["fast"])
    sn = len(ev) - fn
    ok = sum(e["fast"] == e["away"] for e in ev)
    mv = sum(e["desc"] == e["away"] for e in ev)
    p = fisher_exact([[fa, fn - fa], [sa, sn - sa]], alternative="greater")[1] if fn and sn else math.nan
    diff = (fa / fn - sa / sn) if fn and sn else math.nan
    return fa, fn, sa, sn, ok, mv, p, diff


def decide(ev):
    fa, fn, sa, sn, ok, mv, p, diff = table(ev)
    if len(ev) < 10 or fn < 3 or sn < 3 or len({e["date"] for e in ev}) < 3:
        return "INSUFFICIENT"
    if diff >= 0.5 and ok >= 0.8 * len(ev) and p <= 0.05:
        return "HELD"
    if diff < 0.25 or p > 0.20:
        return "FAILED"
    return "WEAKENED"


def line(ev):
    fa, fn, sa, sn, ok, mv, p, diff = table(ev)
    return (f"{len(ev)} trips on {len({e['date'] for e in ev})} dates; fast {fa}/{fn} away, slower {sa}/{sn}; "
            f"difference {diff:+.3f}; sound {ok}/{len(ev)}; movement {mv}/{len(ev)}; Fisher one-sided p {p:.4f}; "
            f"{decide(ev)}")


# ---------------------------------------------------------------- statistics

def clopper_pearson(k, n):
    lo = beta.ppf(0.025, k, n - k + 1) if k else 0.0
    hi = beta.ppf(0.975, k + 1, n - k) if k < n else 1.0
    return lo, hi


def wilson(k, n):
    p = k / n
    c = Z95 * math.sqrt(p * (1 - p) / n + Z95 ** 2 / (4 * n * n))
    m = (p + Z95 ** 2 / (2 * n)) / (1 + Z95 ** 2 / n)
    return m - c / (1 + Z95 ** 2 / n), m + c / (1 + Z95 ** 2 / n)


def newcombe(k1, n1, k2, n2):
    p1, p2 = k1 / n1, k2 / n2
    l1, u1 = wilson(k1, n1)
    l2, u2 = wilson(k2, n2)
    d = p1 - p2
    return d - math.hypot(p1 - l1, u2 - p2), d + math.hypot(u1 - p1, p2 - l2)


def bootstrap(ev, reps=100_000):
    """Resample whole dates with replacement; share of replicates with accuracy >= 80 %."""
    dates = sorted({e["date"] for e in ev})
    ok = np.array([sum(e["fast"] == e["away"] for e in ev if e["date"] == d) for d in dates])
    n = np.array([sum(e["date"] == d for e in ev) for d in dates])
    rng = np.random.default_rng(SEED)
    draw = rng.integers(0, len(dates), size=(reps, len(dates)))
    acc = ok[draw].sum(1) / n[draw].sum(1)
    return float(np.mean(acc >= 0.8)), np.percentile(acc, [2.5, 97.5])


def mcnemar(ev):
    b = sum(e["fast"] == e["away"] and e["desc"] != e["away"] for e in ev)
    c = sum(e["desc"] == e["away"] and e["fast"] != e["away"] for e in ev)
    return b, c, min(1.0, 2 * binom.cdf(min(b, c), b + c, 0.5)) if b + c else math.nan


def split(ev, label):
    fa, fn, sa, sn, *_ = table(ev)
    p = fisher_exact([[fa, fn - fa], [sa, sn - sa]], alternative="greater")[1] if fn and sn else math.nan
    return f"{label}: fast {fa}/{fn} away, slower {sa}/{sn} away, Fisher one-sided p {p:.3f}"


def ipi(r):
    v = np.array([num(r.get(f"IPI{k}", "")) for k in range(1, 41)])
    v = v[np.isfinite(v) & (v > 0) & (v < 100)]  # 65535 and 0 are fill values
    return float(np.median(v)) if len(v) else math.nan


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dialogues", required=True)
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    a = ap.parse_args()
    checked(a.dialogues, DIALOGUES_SHA)
    checked(a.retag, RETAG_SHA)
    dates = tag_dates(a.retag, set(STEP1) | {A1})

    s1 = read_rows(a.dialogues, lambda r: r["REC"][:6] if r["REC"][:6] in STEP1 else None, 28)
    for c in s1:
        c["wearer"], c["src"] = num(c["r"]["Whale"]) == 1, "S01"
    s19 = read_rows(a.retag, lambda r: r["Tag"] if r["Tag"] == A1 else None, 40)
    for c in s19:
        c["wearer"], c["src"] = num(c["r"]["Focal"]) == 1, "S19A"

    tracks = {}
    for tag in STEP1 + [A1]:
        p, fs = pressure(a.tags, tag)
        z = smooth(p, fs)
        tracks[tag] = {"p": p, "z": z, "fs": fs, "end": window_end(z, fs)}

    dup, offsets = duplicates(s1, dates)
    amended1 = dup | shared_click(s1)
    amended19 = shared_click(s19)
    step1 = trips(s1, tracks, dates, amended1)
    a1 = trips(s19, tracks, dates, amended19)
    pooled = step1 + a1

    print("## 1. Trips (amended rule, as scored; POST HOC recomputation after review in #876)")
    print("  date tag source line span_s speed_m/s depth5_m fast desc away return_min")
    for e in pooled:
        print(f"  {e['date']} {e['tag']} {e['src']} {e['line']} {e['span']:.3f} {e['speed']:+.2f} {e['z5']:.1f} "
              f"{int(e['fast'])} {int(e['desc'])} {int(e['away'])} {e['ret']:.1f}")
    print(f"  step 1: {line(step1)}")
    print(f"  pooled: {line(pooled)}")

    print("\n## 2. Uncertainty (each trip counted as independent, including the two shared 1 April descents; see 3)")
    for name, ev in (("pooled", pooled), ("step 1", step1)):
        fa, fn, sa, sn, ok, mv, p, diff = table(ev)
        lo, hi = clopper_pearson(ok, len(ev))
        dlo, dhi = newcombe(fa, fn, sa, sn)
        pb, (blo, bhi) = bootstrap(ev)
        away = sum(e["away"] for e in ev)
        print(f"  {name}: sound {ok}/{len(ev)} = {ok / len(ev):.1%}, Clopper-Pearson 95% {lo:.1%} to {hi:.1%}; "
              f"difference {diff:+.3f}, Newcombe 95% {dlo:+.2f} to {dhi:+.2f}")
        print(f"    date bootstrap (100,000, seed {SEED}): P(accuracy >= 80%) = {pb:.2f}, "
              f"accuracy 95% {blo:.1%} to {bhi:.1%}; always 'away' scores {away}/{len(ev)}")

    print("\n## 3. Dependence on 1 April 2015")
    off = offsets.get(("sw091a", "sw091b"))
    print(f"  clock offset sw091b - sw091a from shared codas: {off:+.3f} s")
    xa = [e for e in pooled if e["tag"] == "sw091a"]
    xb = [e for e in pooled if e["tag"] == "sw091b"]
    pairs = []
    for ea in xa:
        for eb in xb:
            sep = (eb["t5"] - off) - ea["t5"]
            if abs(sep) <= 120:
                pairs.append((ea, eb))
                print(f"  shared descent: sw091a {ea['line']} and sw091b {eb['line']}, fifth clicks {abs(sep):.0f} s apart; "
                      f"fast {int(ea['fast'])}/{int(eb['fast'])}, away {int(ea['away'])}/{int(eb['away'])}")
    drop = {id(max(x, y, key=lambda e: e["t5"] - (off if e["tag"] == "sw091b" else 0))) for x, y in pairs}
    one = [e for e in pooled if id(e) not in drop]
    print(f"  one trip per shared descent (keep the earlier): {line(one)}")
    ok1 = sum(e["fast"] == e["away"] for e in one)
    lo1, hi1 = clopper_pearson(ok1, len(one))
    print(f"    sound {ok1}/{len(one)}, Clopper-Pearson 95% {lo1:.1%} to {hi1:.1%}")
    no01 = [e for e in pooled if e["date"] != "2015-04-01"]
    print(f"  without 1 April 2015, pooled: {line(no01)}")
    s1no = [e for e in step1 if e["date"] != "2015-04-01"]
    print(f"  without 1 April 2015, step 1: {line(s1no)}")
    print("  (the last field applies the plan's frozen thresholds; INSUFFICIENT = fewer than 10 trips, "
          "3 fast, 3 slower or 3 dates)")

    print("\n## 4. Movement")
    back = [e["speed"] for e in pooled if not e["away"]]
    away = [e["speed"] for e in pooled if e["away"]]
    print(f"  earlier vertical speed: back trips {min(back):+.2f} to {max(back):+.2f} m/s, "
          f"away trips {min(away):+.2f} to {max(away):+.2f} m/s")
    for name, ev in (("pooled", pooled), ("step 1", step1)):
        ok = sum((e["speed"] > 0) == e["away"] for e in ev)
        print(f"  {name}: 'away if descending at all' (speed > 0) correct {ok}/{len(ev)}; "
              f"any cutoff in ({max(back):+.2f}, {min(away):+.2f}] m/s gives the same")
    print("  " + split([e for e in pooled if e["desc"]], "pooled, descending at >= 0.9 m/s"))
    print("  " + split([e for e in pooled if not e["desc"]], "pooled, not descending (planned readout)"))
    print("  " + split([e for e in step1 if not e["desc"]], "step 1, not descending (planned readout)"))
    for e in pooled:
        if not e["desc"]:
            print(f"    {e['tag']} {e['line']}: {'fast' if e['fast'] else 'slower'}, speed {e['speed']:+.2f} m/s, "
                  f"{'away' if e['away'] else 'back'}")
    for name, ev in (("pooled", pooled), ("step 1", step1)):
        b, c, p = mcnemar(ev)
        print(f"  {name}: disagreements {b + c}, sound right {b}, movement right {c}, exact McNemar p {p:.3f}")

    print("\n## 5. Implementation variants of the selection")
    asw1 = trips(s1, tracks, dates, dup | wearer_overlap(s1), substitute=False)
    asw19 = trips(s19, tracks, dates, wearer_overlap(s19), substitute=False)
    hy1 = trips(s1, tracks, dates, amended1, substitute=False)
    hy19 = trips(s19, tracks, dates, amended19, substitute=False)
    no1 = trips(s1, tracks, dates, set())
    no19 = trips(s19, tracks, dates, set())
    for name, x, y in (("amended (as scored)", step1, a1),
                       ("frozen as first written (no substitution, duplicate and wearer-overlap screens)", asw1, asw19),
                       ("no substitution with the amended 1 ms screen", hy1, hy19),
                       ("no duplicate or click screens", no1, no19)):
        print(f"  {name}:")
        print(f"    step 1: {line(x)}")
        print(f"    pooled: {line(x + y)}")
        if x is step1:
            continue
        ref = {(e["tag"], e["exc"]): e for e in step1 + a1}
        alt = {(e["tag"], e["exc"]): e for e in x + y}
        swaps = [f"{ref[k]['line']}->{alt[k]['line']}" for k in sorted(set(ref) & set(alt))
                 if ref[k]["line"] != alt[k]["line"]]
        same = all((ref[k]["fast"], ref[k]["desc"], ref[k]["away"]) == (alt[k]["fast"], alt[k]["desc"], alt[k]["away"])
                   for k in set(ref) & set(alt))
        print(f"    against the amended selection: excursions only there {len(set(ref) - set(alt))}, "
              f"only here {len(set(alt) - set(ref))}; other line in the same excursion: {', '.join(swaps) or 'none'}; "
              f"decisions in shared excursions {'identical' if same else 'DIFFERENT'}")
    gone = sorted({e['line'] for e in step1} - {e['line'] for e in hy1})
    print(f"  trips lost without substitution under the amended screen: dialogue lines {gone}")

    print("\n## 6. Pooled with the W02 development trips (experiments/dive-events.csv), descriptive")
    with open(Path(__file__).with_name("dive-events.csv"), newline="", encoding="utf-8") as fh:
        dev = [{"date": r["date"], "fast": r["fast"] == "1", "desc": r["descending"] == "1",
                "away": r["away"] == "1"} for r in csv.DictReader(fh)]
    for name, ev in (("development + step 1", dev + step1), ("development + all 18 later", dev + pooled)):
        fa, fn, sa, sn, ok, mv, p, diff = table(ev)
        print(f"  {name}: {len(ev)} trips; fast {fa}/{fn} away, slower {sa}/{sn}; sound {ok}, movement {mv}")

    print("\n## 7a. sw103a caller notes (S19A lines; IPI = median inter-pulse interval of the row, ms)")
    wear = [c for c in s19 if c["wearer"]]
    med = float(np.median([ipi(c["r"]) for c in wear]))
    print(f"  wearer (Focal = 1) rows {len(wear)}, median IPI {med:.2f} ms")
    by = {c["line"]: c for c in s19}
    for ln in (3092, 3093, 3096, 3189, 3190, 3191):
        c = by[ln]
        r = c["r"]
        print(f"  line {ln}: TsTo {c['t']:.4f}, Focal {r['Focal']}, Whale {r['Whale']}, n {c['n']}, "
              f"span {float(np.sum(c['ici'][:4])):.3f} s, IPI {ipi(r):.2f} ms, overlap_pair {r['overlap_pair'] or '-'}")
    print(f"  line 3190 starts {1000 * (by[3190]['t'] - by[3189]['t']):.1f} ms after line 3189; "
          f"S19A pair indices count from 0 after the header, so overlap_pair 3188 is line 3190")
    for name, extra in (("lines 3092 and 3093 dropped (IPI far from the wearer's)", {3092, 3093}),
                        ("line 3189 dropped (possible double credit)", {3189}),
                        ("both", {3092, 3093, 3189})):
        alt = trips(s19, tracks, dates, amended19 | extra)
        print(f"  {name}: " + "; ".join(
            f"{e['line']} {'fast' if e['fast'] else 'slower'} {'away' if e['away'] else 'back'} "
            f"speed {e['speed']:+.2f}" for e in alt))
        print(f"    pooled: {line(step1 + alt)}")

    print("\n## 7b. Pressure spikes and the attachment window (later tags)")
    small = 0.0
    for tag in STEP1 + [A1]:
        t = tracks[tag]
        end2 = window_end(t["z"], t["fs"], min_run_s=5)
        shift = (t["end"] - end2) / t["fs"]
        if shift <= 60:
            small = max(small, shift)
        else:
            k = int(np.argmax(t["p"]))
            print(f"  {tag}: raw pressure peaks at {t['p'][k]:.0f} m at {k / t['fs']:.0f} s; window end "
                  f"{t['end'] / t['fs']:.0f} s as planned, {end2 / t['fs']:.0f} s if runs below 10 m shorter than 5 s are ignored")
            fixed = dict(tracks)
            fixed[tag] = dict(t, end=end2)
            alt = trips(s1, fixed, dates, amended1) + trips(s19, fixed, dates, amended19)
            print(f"    pooled with that window: {line(alt)}")
            for e in pooled:
                if e["tag"] == tag:
                    print(f"    {tag} line {e['line']}: depth {e['z5']:.1f} m, outcome window ends at {e['outcome_end']:.0f} s")
    print(f"  other later tags: window end moves by at most {small:.0f} s under that check")


if __name__ == "__main__":
    main()
