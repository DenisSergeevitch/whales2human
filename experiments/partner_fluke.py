"""Does the other tagged whale's call start the listener fluking? See partner-fluke-plan.md.

    python -I experiments/partner_fluke.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06" [--onsets]

Needs NumPy and SciPy. Links, voices and signatures follow the voice marker audit (#71).
"""
import argparse
import csv
import hashlib
import statistics as st
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.signal import butter, filtfilt

TABLE_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
MONTHS = {"מרץ": "03", "מאי": "05"}
PRIMARY = [("2015-03-19", "sw078a", "sw078c"), ("2015-03-31", "sw090a", "sw090b"), ("2015-04-01", "sw091a", "sw091b")]
SENSITIVITY = [("2014-04-29", "sw119a", "sw119b")]
FS = 10
# Suspected releases flagged in the W02 replay, file seconds
FLAGS = {"078a": 35600, "090b": 32485, "119a": 33470, "119b": 31620}


def iso(date):
    d, m, y = date.split("-")
    return f"{y}-{MONTHS.get(m, m)}-{d}"


def load_table(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != TABLE_SHA:
        raise SystemExit("Unexpected S19A checksum")
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for n, r in enumerate(csv.DictReader(f), start=2):
            k = int(r["nClicks"])
            ipis = [float(r[f"IPI{j}"]) for j in range(1, 41) if r[f"IPI{j}"] not in ("", "0", "0.0")]
            ipis = [x for x in ipis if 0 < x != 65535.0]
            rows.append({"line": n, "tag": r["Tag"], "date": iso(r["Date"]), "t": float(r["TsTo"]),
                         "dur": float(r["Duration"]), "n": k, "focal": r["Focal"] == "1.0",
                         "gaps": [float(r[f"ICI{j}"]) for j in range(1, min(k, 41))],
                         "ipi": st.median(ipis) if ipis else None})
    return rows


def link_pair(a_rows, b_rows):
    cands = []
    for a in a_rows:
        for b in b_rows:
            if a["n"] == b["n"] and a["n"] >= 3 and max(abs(x - y) for x, y in zip(a["gaps"], b["gaps"])) < 0.002:
                cands.append((b["t"] - a["t"], max(abs(x - y) for x, y in zip(a["gaps"], b["gaps"])), a, b))
    offs = sorted(c[0] for c in cands)
    best = []
    for i, o in enumerate(offs):
        win = [x for x in offs[i:] if x <= o + 2.0]
        if len(win) > len(best):
            best = win
    if len(best) < 5:
        return []
    off = st.median(best)
    used_a, used_b, links = set(), set(), []
    for d, diff, a, b in sorted((c for c in cands if abs(c[0] - off) <= 1.0), key=lambda c: (c[1], abs(c[0] - off))):
        if a["line"] not in used_a and b["line"] not in used_b:
            used_a.add(a["line"]); used_b.add(b["line"])
            links.append((a, b))
    return links


def signature(rows, tag, doubled):
    v = [r["ipi"] for r in rows if r["tag"] == tag and r["focal"] and r["ipi"] is not None and r["line"] not in doubled]
    return st.median(v) if len(v) >= 10 else None


class Tag:
    def __init__(self, path):
        d = loadmat(path, squeeze_me=True, variable_names=["p", "Aw", "fs"])
        if float(d["fs"]) != FS:
            raise SystemExit(f"{path}: expected {FS} Hz")
        self.p = np.asarray(d["p"], float)
        aw = np.asarray(d["Aw"], float)
        n = len(self.p)
        ok = np.isfinite(self.p) & np.isfinite(aw).all(axis=1)
        deep = np.flatnonzero(self.p >= 1)
        final = deep[-1] + 1 if len(deep) else 0  # start of the final run below 1 m
        release = final if n - final >= 6000 else n
        release = min(release, FLAGS.get(Path(path).name[5:9], n // FS) * FS)
        self.end = min(release - 600, n)
        z = np.where(np.isfinite(aw[:, 2]), aw[:, 2], 0.0)
        b, a = butter(2, [0.1, 1.0], btype="band", fs=FS)
        zf = filtfilt(b, a, z)
        level = np.sqrt(np.convolve(zf ** 2, np.ones(51) / 51, "same"))
        usable = np.zeros(n, bool)
        usable[:max(self.end, 0)] = True
        usable &= ok
        self.usable = usable
        self.threshold = 0.5 * np.percentile(level[usable], 90)
        self.stroking = level >= self.threshold

    def eligible(self, i, horizon):
        if i - 300 < 0 or i + (horizon + 2) * FS > self.end:
            return "coverage"
        if not self.usable[i - 300:i + (horizon + 2) * FS + 1].all():
            return "coverage"
        if self.p[i] > 30:
            return "deep"
        if self.stroking[i - 300:i - 19].any():
            return "stroking"
        if self.p[i] - self.p[i - 100] >= 2:
            return "descending"
        return None

    def onset(self, i, horizon):
        return bool(self.stroking[i + 1:i + horizon * FS + 1].any())


def tail(ps, observed):
    dist = np.zeros(len(ps) + 1)
    dist[0] = 1.0
    for p in ps:
        dist[1:] = dist[1:] * (1 - p) + dist[:-1] * p
        dist[0] *= 1 - p
    return float(dist[observed:].sum())


def episodes(cues):
    kept, last = [], None
    for c in sorted(cues, key=lambda c: c["t"]):
        if last is None or c["t"] - last >= 30:
            kept.append(c)
            last = c["t"]
    return kept


def collect(rows, days, tags_dir):
    """Cues per listener: (listener rows, caller row, kind)."""
    out = []
    for date, ta, tb in days:
        year = date[2:4]
        a_rows = [r for r in rows if r["tag"] == ta]
        b_rows = [r for r in rows if r["tag"] == tb]
        links = link_pair(a_rows, b_rows)
        doubled = {v["line"] for a, b in links if a["focal"] and b["focal"] for v in (a, b)}
        sig = {t: signature(rows, t, doubled) for t in (ta, tb)}
        files = {t: Tag(Path(tags_dir) / f"sw{year}_{t[2:]}prh10.mat") for t in (ta, tb)}
        for listener, caller in ((ta, tb), (tb, ta)):
            fl, fc = sig[listener], sig[caller]
            cues = []
            for a, b in links:
                lrow, crow = (a, b) if a["tag"] == listener else (b, a)
                if lrow["ipi"] is None:
                    continue
                if crow["focal"] and not lrow["focal"]:
                    if abs(lrow["ipi"] - fc) <= 0.10 and abs(lrow["ipi"] - fc) < abs(lrow["ipi"] - fl):
                        cues.append({"kind": "partner", "row": lrow, "crow": crow})
                elif not crow["focal"] and not lrow["focal"]:
                    if abs(lrow["ipi"] - fc) > 0.10 and abs(lrow["ipi"] - fl) > 0.10:
                        cues.append({"kind": "third", "row": lrow, "crow": crow})
            for c in cues:
                c["t"] = c["row"]["t"]
            out.append({"date": date, "listener": listener, "caller": caller, "cues": cues,
                        "tag": files[listener], "ctag": files[caller], "sig": (fl, fc), "links": len(links)})
    return out


def score(groups, horizon, report=False):
    results = {}
    for kind in ("partner", "third"):
        recs, abst = [], Counter()
        for g in groups:
            tag = g["tag"]
            allcues = [int(round(FS * c["t"])) for c in g["cues"]]
            for c in episodes([c for c in g["cues"] if c["kind"] == kind]):
                i = int(round(FS * (c["row"]["t"] + c["row"]["dur"])))
                why = tag.eligible(i, horizon)
                if why:
                    abst[why] += 1
                    continue
                base = []
                for j in range(i - 6000, i + 6001, 50):
                    if j == i or any(abs(j - q) <= 300 for q in allcues):
                        continue
                    if tag.eligible(j, horizon) is None:
                        base.append(tag.onset(j, horizon))
                if len(base) < 10:
                    abst["base<10"] += 1
                    continue
                y = tag.onset(i, horizon)
                k = int(round(FS * (c["crow"]["t"] + c["crow"]["dur"])))
                moving = bool(g["ctag"].stroking[max(k - 100, 0):k + 1].any()) if 0 <= k < len(g["ctag"].stroking) else None
                delay = None
                if y:
                    delay = (int(np.argmax(tag.stroking[i + 1:i + horizon * FS + 1])) + 1) / FS
                recs.append({"date": g["date"], "listener": g["listener"], "y": y, "p": float(np.mean(base)),
                             "line": c["row"]["line"], "t": c["row"]["t"], "moving": moving, "delay": delay})
        results[kind] = (recs, abst)
    return results


def summarize(recs, label):
    O = sum(r["y"] for r in recs)
    E = sum(r["p"] for r in recs)
    p = tail([r["p"] for r in recs], O) if recs else float("nan")
    ratio = O / E if E else float("nan")
    print(f"{label}: {len(recs)} episodes, O {O}, E {E:.2f}, O/E {ratio:.2f}, P(X>=O) {p:.4f}")
    return O, E, p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("table")
    ap.add_argument("tags")
    ap.add_argument("--onsets", action="store_true")
    args = ap.parse_args()
    rows = load_table(args.table)
    groups = collect(rows, PRIMARY, args.tags)
    for g in groups:
        kinds = Counter(c["kind"] for c in g["cues"])
        print(f"{g['date']} listener {g['listener']} (F {g['sig'][0]:.4f}) caller {g['caller']} (F {g['sig'][1]:.4f}): "
              f"{g['links']} links; partner cues {kinds['partner']} -> {len(episodes([c for c in g['cues'] if c['kind'] == 'partner']))} episodes; "
              f"third-whale cues {kinds['third']} -> {len(episodes([c for c in g['cues'] if c['kind'] == 'third']))}; "
              f"threshold {g['tag'].threshold:.4f}, usable to {g['tag'].end / FS:.0f} s")

    res = score(groups, 30)
    print("\nPrimary, 30 s horizon")
    out = {}
    for kind in ("partner", "third"):
        recs, abst = res[kind]
        print(f"  abstentions {kind}: {dict(abst)}")
        out[kind] = summarize(recs, f"  {kind}")
        for d in sorted({r['date'] for r in recs}):
            sub = [r for r in recs if r["date"] == d]
            print(f"    {d}: {len(sub)} episodes, O {sum(r['y'] for r in sub)}, E {sum(r['p'] for r in sub):.2f}")
        for lst in sorted({r['listener'] for r in recs}):
            sub = [r for r in recs if r["listener"] == lst]
            print(f"    listener {lst}: {len(sub)} episodes, O {sum(r['y'] for r in sub)}, E {sum(r['p'] for r in sub):.2f}")
    precs = res["partner"][0]
    O, E, p = out["partner"]
    O3, E3, _ = out["third"]
    days = Counter(r["date"] for r in precs)
    pos_days = sum(sum(r["y"] for r in precs if r["date"] == d) > sum(r["p"] for r in precs if r["date"] == d) for d in days)
    if days:
        top = days.most_common(1)[0][0]
        summarize([r for r in precs if r["date"] != top], f"  partner without {top}")
    for flag, name in ((False, "caller still"), (True, "caller stroking"), (None, "caller unknown")):
        sub = [r for r in precs if r["moving"] is flag]
        if sub:
            summarize(sub, f"  partner, {name}")
    r1 = O / E if E else 0
    r3 = O3 / E3 if E3 else float("nan")
    if len(precs) < 15:
        verdict = "INCONCLUSIVE (fewer than 15 eligible partner episodes)"
    elif O <= E or (r1 <= r3 and r1 > 1 and r3 > 1):
        verdict = "FAIL" + (" (partner no better than third-whale calls: supports B)" if O > E else "")
    elif r1 >= 1.5 and p < 0.05 and pos_days >= 2 and r1 > r3:
        verdict = "SUPPORT"
    else:
        verdict = "INCONCLUSIVE"
    print(f"  days with O > E: {pos_days}/{len(days)}")
    print(f"Verdict: {verdict}")

    if args.onsets:
        print("\nPartner onsets")
        for r in precs:
            if r["y"]:
                print(f"  {r['date']} {r['listener']} line {r['line']} TsTo {r['t']:.2f} delay {r['delay']:.1f} s "
                      f"base {r['p']:.2f} caller stroking {r['moving']}")

    print("\nSensitivity")
    for h in (15, 60):
        res_h = score(groups, h)
        summarize(res_h["partner"][0], f"  partner, {h} s")
        summarize(res_h["third"][0], f"  third-whale, {h} s")
    extra = collect(rows, SENSITIVITY, args.tags)
    for g in extra:
        kinds = Counter(c["kind"] for c in g["cues"])
        print(f"  {g['date']} listener {g['listener']} (F {g['sig'][0]:.4f}) caller {g['caller']} (F {g['sig'][1]:.4f}): "
              f"partner cues {kinds['partner']}, third {kinds['third']}")
    res_all = score(groups + extra, 30)
    summarize(res_all["partner"][0], "  partner with 2014-04-29")
    summarize(res_all["third"][0], "  third-whale with 2014-04-29")


if __name__ == "__main__":
    main()
