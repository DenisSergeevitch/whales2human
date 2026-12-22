"""W02 on the six later dialogue dates. Scorer for experiments/w02-later-plan.md.

    python3 -I experiments/w02_later.py --dialogues DIALOGUES.csv --retag RETAG.csv --tags S06_DIR --dev
    python3 -I experiments/w02_later.py --dialogues DIALOGUES.csv --retag RETAG.csv --tags S06_DIR --later

--dev selects events on the development tags with the same code and compares
them with experiments/dive-events.csv (implementation check only).
--later scores the frozen test. Prints dialogue row numbers (header = row 1),
derived spans, depths and decisions; no source rows are written.
"""
import argparse
import csv
import hashlib
import math
import os
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, str(HERE))
import dive  # noqa: E402  (report(): exact within-tag exchange distribution)

DIALOGUES_SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
RETAG_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV_FLAGS = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
             "sw106a": 30655, "sw106b": 32175, "sw114b": 23390,
             "sw119a": 33470, "sw119b": 31620}  # copied from dive.py
DEV_TAGS = ["sw106a", "sw106b", "sw114b", "sw119a", "sw119b", "sw061b", "sw078a", "sw078b",
            "sw078c", "sw085a", "sw090a", "sw090b"]
LATER_TAGS = ["sw091a", "sw091b", "sw097a", "sw100a", "sw100b", "sw115b", "sw133a", "sw133b", "sw134a"]
SUBSTITUTE = True  # amendment before scoring: needed to reproduce the W02 manifest (see plan)
HEBREW_MONTH = {"מרץ": "03", "אפר": "04", "אפר׳": "04", "אפריל": "04", "מאי": "05"}
YEAR = {"106": 14, "114": 14, "119": 14, "103": 16, "115": 16, "133": 16, "134": 16}


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def tag_dates(retag):
    if sha(retag) != RETAG_SHA:
        raise SystemExit("retag checksum mismatch")
    out = {}
    with open(retag, newline="", encoding="utf-8-sig") as fh:
        for r in csv.DictReader(fh):
            if r["Tag"] not in out and r["Date"]:
                d, m, y = r["Date"].split("-")
                m = HEBREW_MONTH.get(m, m)  # some rows spell the month in Hebrew
                if m.isdigit():
                    out[r["Tag"]] = f"{y}-{int(m):02d}-{int(d):02d}"
                else:
                    raise SystemExit(f"unparsed date {r['Date']!r} for {r['Tag']}")
    return out


def load_calls(path, tags):
    if sha(path) != DIALOGUES_SHA:
        raise SystemExit("dialogue checksum mismatch")
    calls = defaultdict(list)
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for i, r in enumerate(csv.DictReader(fh), start=2):
            tag = r["REC"][:6]
            if tag not in tags:
                continue
            n = int(r["nClicks"])
            ici = [float(r[f"ICI{k}"]) for k in range(1, min(n, 29))]
            calls[tag].append({"row": i, "tag": tag, "t": float(r["TsTo"]), "n": n, "ici": ici,
                               "whale": r["Whale"], "end": float(r["TsTo"]) + sum(ici)})
    for v in calls.values():
        v.sort(key=lambda c: (c["t"], c["row"]))
    return calls


def load_s19a_calls(path, tag):
    """Addendum A1: wearer and other rows for one S19A-only tag (Focal = 1 as wearer)."""
    if sha(path) != RETAG_SHA:
        raise SystemExit("retag checksum mismatch")
    out = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for i, r in enumerate(csv.DictReader(fh), start=2):
            if r["Tag"] != tag:
                continue
            n = int(float(r["nClicks"]))
            ici = [float(r[f"ICI{k}"]) for k in range(1, min(n, 41))]
            foc = r["Focal"]
            whale = "1" if foc not in ("", "NaN", "nan") and float(foc) == 1 else "0"
            out.append({"row": i, "tag": tag, "t": float(r["TsTo"]), "n": n, "ici": ici,
                        "whale": whale, "end": float(r["TsTo"]) + sum(ici)})
    out.sort(key=lambda c: (c["t"], c["row"]))
    return {tag: out}


def load_depth(tagdir, tag, dev):
    import numpy as np
    from scipy.io import loadmat
    from scipy.ndimage import median_filter
    cands = sorted(Path(tagdir).glob(f"sw{YEAR.get(tag[2:5], 15)}_{tag[2:]}prh*.mat"))
    if len(cands) != 1:
        raise SystemExit(f"{tag}: expected one prh file, found {cands}")
    d = loadmat(cands[0], squeeze_me=True, variable_names=["p", "fs"])
    fs = float(d["fs"])
    raw = np.asarray(d["p"], float).copy()
    if dev and tag in DEV_FLAGS:
        raw = raw[:round(fs * (DEV_FLAGS[tag] - 30))]
    raw[0] = raw[1]
    w = 2 * round(0.25 * fs) + 1  # 5 samples at 10 Hz, as in dive.py
    good = np.isfinite(raw)
    filled = np.where(good, raw, np.interp(np.arange(len(raw)), np.flatnonzero(good), raw[good]))
    depth = np.roll(median_filter(filled, w, mode="nearest"), w // 2)
    depth[:w - 1] = np.nan
    depth[~good] = np.nan
    end = len(depth)
    if not dev:  # attachment window: 60 s after the last sample deeper than 10 m
        deep = np.flatnonzero(depth > 10)
        end = min(end, int(deep[-1]) + round(60 * fs) + 1) if len(deep) else 0
    return {"fs": fs, "depth": depth, "end": end, "file": cands[0].name, "sha": sha(cands[0])}


def same(a, b, tol=0.003):
    return a["n"] == b["n"] and all(abs(x - y) <= tol for x, y in zip(a["ici"][:4], b["ici"][:4]))


def duplicates(calls, tags, dates):
    import numpy as np
    dup = set()
    for x in tags:
        for y in tags:
            if x >= y or dates.get(x) != dates.get(y) or not calls.get(x) or not calls.get(y):
                continue
            dts = np.array([b["t"] - a["t"] for a in calls[x] for b in calls[y]
                            if a["n"] >= 5 and same(a, b)])
            if len(dts) < 5:
                continue
            bins = np.floor(dts / 2.0)
            vals, cnt = np.unique(bins, return_counts=True)
            centre = (vals[np.argmax(cnt)] + 0.5) * 2.0
            near = dts[np.abs(dts - centre) <= 1.0]
            if len(near) < 5:
                continue
            off = float(np.median(near))
            for a in calls[x]:
                if a["whale"] != "1" or a["n"] < 5:
                    continue
                for b in calls[y]:
                    if b["whale"] == "1" and abs(b["t"] - a["t"] - off) <= 2 and same(a, b):
                        dup.add(a["row"])
                        dup.add(b["row"])
    return dup


def conflicts(calls):
    """Amendment before scoring (fixed on development tags only): a wearer row with a
    click within 1 ms of a click of ANY other annotated row on the same tag
    (conflicting click times). Reproduces three W02 manifest choices."""
    import numpy as np

    def clicks(c):
        return c["t"] + np.concatenate([[0.0], np.cumsum(c["ici"])])

    bad = set()
    for v in calls.values():
        for c in v:
            if c["whale"] != "1":
                continue
            kc = clicks(c)
            for o in v:
                if o is c or abs(o["t"] - c["t"]) > 30:
                    continue
                if np.min(np.abs(kc[:, None] - clicks(o)[None, :])) <= 0.001:
                    bad.add(c["row"])
                    break
    return bad


def events(calls, deps, tags, dates, excluded):
    import numpy as np
    out, log = [], defaultdict(int)
    for tag in tags:
        rec = deps[tag]
        fs, depth, end = rec["fs"], rec["depth"], rec["end"]
        L5, H, cov = round(5 * fs), round(1200 * fs), round(1205 * fs)
        near = np.nan_to_num(depth[:end], nan=99.0) <= 10
        vis = np.convolve(near.astype(int), np.ones(L5, int), "valid") == L5
        vstart = np.flatnonzero(vis)
        taken_excursion = set()
        for c in calls.get(tag, []):
            if c["whale"] != "1" or c["n"] < 5:
                continue
            span = sum(c["ici"][:4])
            fifth = math.floor(fs * (c["t"] + span))
            if fifth >= end or not np.isfinite(depth[fifth]) or depth[fifth] <= 10:
                continue
            exc = int(np.searchsorted(vstart, fifth))  # number of visit starts before the fifth click
            if exc in taken_excursion:
                continue
            if c["row"] in excluded:
                log["eligible call excluded (duplicate or conflict)"] += 1
                if not SUBSTITUTE:
                    taken_excursion.add(exc)
                continue
            taken_excursion.add(exc)
            if fifth + cov > end:
                log["first call without 1205 s coverage"] += 1
                continue
            i6, i1 = round((c["t"] - 6) * fs), round((c["t"] - 1) * fs)
            speed = (depth[i1] - depth[i6]) / 5 if i6 >= 0 else math.nan
            ahead = vstart[(vstart >= fifth) & (vstart < fifth + H)]
            nxt = vstart[vstart >= fifth]
            ret = (nxt[0] - fifth) / fs / 60 if len(nxt) else math.nan
            out.append({"date": dates.get(tag, "?"), "tag": tag, "dialogue_row": c["row"], "span": span,
                        "z5": float(depth[fifth]), "speed": speed, "fast": int(span < 0.5),
                        "descending": int(speed >= 0.9), "away": int(len(ahead) == 0), "return_min": ret,
                        "tail_min": (end - fifth - cov) / fs / 60})
    return out, log


def summary(ev):
    from scipy.stats import fisher_exact
    fa = sum(e["away"] for e in ev if e["fast"])
    fn = sum(e["fast"] for e in ev)
    sa = sum(e["away"] for e in ev if not e["fast"])
    sn = len(ev) - fn
    correct = sum(e["fast"] == e["away"] for e in ev)
    p = fisher_exact([[fa, fn - fa], [sa, sn - sa]], alternative="greater")[1] if fn and sn else math.nan
    diff = (fa / fn if fn else math.nan) - (sa / sn if sn else math.nan)
    return fa, fn, sa, sn, correct, p, diff


def verdict(ev):
    fa, fn, sa, sn, correct, p, diff = summary(ev)
    if len(ev) < 10 or fn < 3 or sn < 3 or len({e["date"] for e in ev}) < 3:
        return "INSUFFICIENT"
    if diff >= 0.5 and correct >= 0.8 * len(ev) and p <= 0.05:
        return "HELD"
    if diff < 0.25 or p > 0.20:
        return "FAILED"
    return "WEAKENED"


def show(ev):
    fa, fn, sa, sn, correct, p, diff = summary(ev)
    print(f"  events {len(ev)} on {len({e['date'] for e in ev})} dates from {len({e['tag'] for e in ev})} tags")
    print(f"  fast: {fa}/{fn} away; slower: {sa}/{sn} away; difference {diff:+.3f}")
    print(f"  sound correct {correct}/{len(ev)}; movement correct {sum(e['descending'] == e['away'] for e in ev)}/{len(ev)}; "
          f"Fisher one-sided p {p:.4g}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dialogues", required=True)
    ap.add_argument("--retag", required=True)
    ap.add_argument("--tags", required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--dev", action="store_true")
    g.add_argument("--later", action="store_true")
    g.add_argument("--a1", action="store_true", help="addendum A1: sw103a from S19A, pooled with the later dates")
    a = ap.parse_args()
    dates = tag_dates(a.retag)
    if a.a1:
        later_calls = load_calls(a.dialogues, set(LATER_TAGS))
        later_deps = {t: load_depth(a.tags, t, False) for t in LATER_TAGS}
        lex = duplicates(later_calls, LATER_TAGS, dates) | conflicts(later_calls)
        later, _ = events(later_calls, later_deps, LATER_TAGS, dates, lex)
        c103 = load_s19a_calls(a.retag, "sw103a")
        d103 = {"sw103a": load_depth(a.tags, "sw103a", False)}
        r = d103["sw103a"]
        print(f"{dates.get('sw103a')} sw103a {r['file']} fs={r['fs']:g} sha256={r['sha']} "
              f"wearer rows={sum(c['whale'] == '1' for c in c103['sw103a'])} window end {r['end'] / r['fs']:.0f} s")
        ev103, log = events(c103, d103, ["sw103a"], dates, conflicts(c103))
        print("selection: " + ", ".join(f"{k} {v}" for k, v in log.items()))
        for e in ev103:
            print(f"  {e['date']} {e['tag']} S19A line {e['dialogue_row']} span {e['span']:.3f} depth5 {e['z5']:.1f} "
                  f"speed {e['speed']:+.2f} fast {e['fast']} desc {e['descending']} away {e['away']} "
                  f"return {e['return_min']:.1f} min")
        print("\nA1 sw103a alone:")
        if ev103:
            show(ev103)
        print("\nA1 pooled with the later dates:")
        show(later + ev103)
        print(f"  VERDICT: {verdict(later + ev103)}")
        return
    tags = DEV_TAGS if a.dev else LATER_TAGS
    calls = load_calls(a.dialogues, set(tags))
    deps = {t: load_depth(a.tags, t, a.dev) for t in tags}
    for t in tags:
        r = deps[t]
        print(f"{dates.get(t, '?')} {t} {r['file']} fs={r['fs']:g} sha256={r['sha']} wearer rows="
              f"{sum(c['whale'] == '1' for c in calls.get(t, []))} window end {r['end'] / r['fs']:.0f} s")
    excluded = duplicates(calls, tags, dates) | conflicts(calls)
    ev, log = events(calls, deps, tags, dates, excluded)
    print("selection: " + ", ".join(f"{k} {v}" for k, v in log.items()))
    print("\n  date tag row span_s depth5_m speed_m/s fast desc away return_min tail_min")
    for e in ev:
        print(f"  {e['date']} {e['tag']} {e['dialogue_row']} {e['span']:.3f} {e['z5']:.1f} {e['speed']:+.2f} "
              f"{e['fast']} {e['descending']} {e['away']} {e['return_min']:.1f} {e['tail_min']:.1f}")
    if a.dev:
        with (HERE / "dive-events.csv").open(newline="", encoding="utf-8") as fh:
            man = {int(r["dialogue_row"]): r for r in csv.DictReader(fh)}
        mine = {e["dialogue_row"]: e for e in ev}
        both = set(man) & set(mine)
        agree = sum(all(int(man[r][k]) == mine[r][k] for k in ("fast", "descending", "away")) for r in both)
        print(f"\nDEV CHECK: manifest {len(man)}, selected {len(mine)}, shared rows {len(both)}, "
              f"identical decisions {agree}; only in manifest {sorted(set(man) - set(mine))}; "
              f"only selected {sorted(set(mine) - set(man))}")
        show(ev)
        return
    print("\nPRIMARY")
    show(ev)
    print(f"  VERDICT: {verdict(ev)}")
    rows = [dict(e) for e in ev]
    print("\nwithin-tag exchange (dive.py report):")
    dive.report(rows)
    print("\nper date:")
    for d in sorted({e["date"] for e in ev}):
        x = [e for e in ev if e["date"] == d]
        fa, fn, sa, sn, c, _, _ = summary(x)
        print(f"  {d}: fast {fa}/{fn} away, slower {sa}/{sn} away, sound correct {c}/{len(x)}")
    nd = [e for e in ev if not e["descending"]]
    fa, fn, sa, sn, c, p, diff = summary(nd)
    print(f"\nrival, events not descending at the call: fast {fa}/{fn} away, slower {sa}/{sn} away")
    late = [e for e in ev if e["tail_min"] >= 30]
    print(f"sensitivity, outcome window ends >= 30 min before the attachment end: {len(late)} events -> {verdict(late)}")
    show(late)


if __name__ == "__main__":
    main()
