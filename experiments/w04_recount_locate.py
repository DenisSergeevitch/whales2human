"""Locate #28's W04 cases in the public Watkins cuts and, optionally, cut sealed blind clips (#63).

Plan: experiments/w04-blind-recount-plan.md, section "Locating targets in the public
Watkins cuts (review revision)". This script locates annotated codas by their
interval pattern. It never counts clicks of a located coda and prints no clip ID.

Rule. Detected peaks: 2-20 kHz band-pass, Hilbert envelope smoothed over 1 ms, peaks
at least 15 ms apart above max(median + 6 MAD, 0.15 x max), threshold computed per
10 s block (--whole-file: per file, as in w04_recount_scout.py). A fit starts at a
peak and reproduces every annotated gap with the nearest peak within 3 ms. Fits on
any channel of one segment whose first clicks lie within 0.1 s are one event. A coda
is located if exactly one event fits across the public segments of its own tape.

Decoy check. S28V codas from 1981, 1984, 2019 and 2020 cannot be on these 1990 tapes.
Each is searched in every tape's cuts with the same rule; their location rate by
tape and click count is the false-location rate. A target is used only if that
rate is below 5 % for its tape and click count.

  --vachon  S28V rsos211737_si_002.xlsx (sheet FULL), read as zipped XML
  --cases   #28 experiments/w04-transfer-cases.csv at commit
            421478dcbdbd654063467a243d5aa24dbabfb4f0
            (PR #28), SHA-256
            71aa89c761d3f69995dafb7bbffcacdb37212b0186289ee23790bb9ee556ac60
  --cuts    directory with the 44 channel cuts listed in SEGMENTS as 16-bit WAV,
            decoded from the wmmsdb FLAC files (S63W) with `flac -d`
  --clips   optional output directory for blind clips; needs --key
  --key     optional path of the sealed key (JSON)

Sensitivity, added after the freeze (not the frozen rule; default output unchanged):
  --force-rate CUT=HZ  read CUT at HZ instead of its header rate. The header of
            90039002 says 43,900 Hz; its siblings, the archive listing and the
            multiplexed 90039001 say 40 kHz (@vezmenov on #63, 2026-12-21).
  --omit CUT  leave the channel cut CUT out of its segment.

Needs numpy and scipy. Run with python3 -I. Takes a few minutes.
"""
import argparse
import csv
import hashlib
import json
import random
import re
import secrets
import wave
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.signal import butter, find_peaks, hilbert, sosfiltfilt

TOL = 0.003          # frozen tolerance for 1981-1990 tapes
SAME_EVENT = 0.1     # s, channel views of one event
BLOCK = 10.0         # s, threshold block
FALSE_MAX = 0.05     # decoy false-location rate allowed for a used target
PRE, LEN = 1.5, 6.0  # frozen clip window
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"

# Public segments per tape (wmmsdb / SoundWave metadata): channel cuts A-D, 40 kHz.
SEGMENTS = {
    "90007": [("16:14.309-18:32.998", "90007007 90007008 90007009 9000700A"),
              ("22:35.361-27:6.648", "9000700C 9000700D 9000700E 9000700F")],
    "90008": [("0:3.227-2:6.221", "90008002 90008003 90008004 90008005"),
              ("7:26.832-8:35.120", "90008007 90008008 90008009 9000800A"),
              ("16:45.487-21:16.412", "9000800C 9000800D 9000800E 9000800F")],
    "90009": [("7:31.800-10:42.224", "90009002 90009003 90009004 90009005"),
              ("20:44.007-24:23.157", "90009007 90009008 90009009 9000900A")],
    "90011": [("10:17.971-21:56.655", "90011002 90011003 90011004 90011005")],
    "90033": [("20:40.020-26:2.973", "90033002 90033003 90033004 90033005")],
    "90039": [("0:31.116-1:53.771", "90039002 90039003 90039004 90039005"),
              ("5:24.605-6:53.794", "90039007 90039008 90039009 9003900A")],
}
NO_PUBLIC_CUT = {"81031", "81032", "84015", "90036", "90040"}
FORCE_RATE = {}      # post-freeze sensitivity only (--force-rate); empty by default


def xlsx_rows(path, sheet):
    with zipfile.ZipFile(path) as z:
        strings = ["".join(t.text or "" for t in si.iter(NS + "t"))
                   for si in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(NS + "si")]
        targets = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
        name = next(targets[s.get(REL)] for s in ET.fromstring(z.read("xl/workbook.xml")).iter(NS + "sheet")
                    if s.get("name") == sheet)
        header = None
        with z.open("xl/" + name.lstrip("/").removeprefix("xl/")) as stream:
            for _, el in ET.iterparse(stream):
                if el.tag != NS + "row":
                    continue
                row = {}
                for c in el.iter(NS + "c"):
                    v = c.find(NS + "v")
                    if v is None:
                        continue
                    col = 0
                    for ch in re.match(r"[A-Z]+", c.get("r")).group(0):
                        col = col * 26 + ord(ch) - 64
                    row[col - 1] = strings[int(v.text)] if c.get("t") == "s" else v.text
                el.clear()
                if header is None:
                    header = [row.get(i) for i in range(max(row) + 1)]
                    continue
                yield {h: row.get(i) for i, h in enumerate(header)}


def opening(gaps):
    """#28's W04 opening at click four: 'sharp', 'mild' or None."""
    if len(gaps) < 3:
        return None
    g1, g2, g3 = (round(g, 7) for g in gaps[:3])
    if g1 < .220 or g2 < .220 or not (.015 <= g3 < .160):
        return None
    return "sharp" if g3 / ((g1 + g2) / 2) < 1 / 3 else "mild"


def read(path):
    with wave.open(str(path)) as w:
        sr, nc, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
        assert sw == 2 and nc == 1, path
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
    return FORCE_RATE.get(Path(path).stem, sr), x


def peaks(x, sr, whole_file):
    sos = butter(4, [2000, min(20000, sr / 2 * 0.9)], btype="band", fs=sr, output="sos")
    e = np.abs(hilbert(sosfiltfilt(sos, x.astype(float))))
    k = int(sr * 0.001)
    e = np.convolve(e, np.ones(k) / k, "same")
    blocks = [(0, len(e))] if whole_file else [(i, min(i + int(BLOCK * sr), len(e)))
                                              for i in range(0, len(e), int(BLOCK * sr))]
    height = np.empty_like(e)
    for a, b in blocks:
        seg = e[a:b]
        med = np.median(seg)
        mad = np.median(np.abs(seg - med)) + 1e-9
        height[a:b] = max(med + 6 * mad, 0.15 * seg.max())
    pk, _ = find_peaks(e, height=height, distance=int(sr * 0.015))
    return pk / sr


def fits(t, gaps):
    """Start times and max gap errors of every chain reproducing all gaps within TOL."""
    if len(t) < len(gaps) + 1:
        return []
    ok, cur, worst = np.ones(len(t), bool), t.copy(), np.zeros(len(t))
    for g in gaps:
        tgt = cur + g
        j = np.clip(np.searchsorted(t, tgt), 1, len(t) - 1)
        near = np.where(np.abs(t[j] - tgt) < np.abs(t[j - 1] - tgt), t[j], t[j - 1])
        err = np.abs(near - tgt)
        ok &= err <= TOL
        worst = np.maximum(worst, err)
        cur = near
    return [(float(t[i]), float(worst[i])) for i in np.flatnonzero(ok)]


def events(tape_peaks, gaps):
    """Distinct events: list of [segment, best (cut, start, maxerr)] over channel views."""
    out = []
    for seg, chans in tape_peaks:
        found = sorted((s, e, cut) for cut, t in chans for s, e in fits(t, gaps))
        groups = []
        for s, e, cut in found:
            if groups and s - groups[-1][-1][0] <= SAME_EVENT:
                groups[-1].append((s, e, cut))
            else:
                groups.append([(s, e, cut)])
        for g in groups:
            s, e, cut = min(g, key=lambda f: (f[1], f[2]))
            out.append((seg, cut, s, e))
    return out


def locate(tape_peaks, gaps):
    ev = events(tape_peaks, gaps)
    if len(ev) == 1:
        return "LOCATED", ev
    return ("NOT LOCATED (no fit)" if not ev else f"NOT LOCATED (ambiguous, {len(ev)} events)"), ev


def explore_scale(rows, foreign, tp, matched, unmatched, peers, case_ids):
    """EXPLORATORY (added after the frozen rule located no target). Scale every annotated gap
    by a per-tape factor before applying the unchanged 3 ms rule. The factor is chosen on
    each tape's ordinary codas only (not a case or peer of #28): it maximises the share of
    them with any fit minus the share of 400 foreign 5-click decoys with any fit."""
    rng = random.Random(1)
    f5 = [r for r in foreign if r["n"] == 5]
    f5 = rng.sample(f5, min(400, len(f5)))
    flong = [r for r in foreign if r["n"] >= 6]
    grid = [round(0.90 + 0.005 * i, 3) for i in range(45)]
    print("\nEXPLORATORY time-scale check (not the frozen rule; no clip is cut from it)")
    print("  tape: best scale | ordinary own codas with any fit | 5-click decoys with any fit | "
          "at scale 1: own, decoys")
    targets = {c["coda"]: c for c in matched + unmatched}
    for tape, segs in tp.items():
        own = [r for r in rows if r["rec"] == tape and r["coda"] not in case_ids]
        def rate(lst, sc):
            return sum(bool(events(segs, [g * sc for g in r["gaps"]])) for r in lst) / len(lst)
        scores = {sc: (rate(own, sc), rate(f5, sc)) for sc in grid}
        best = max(grid, key=lambda sc: (scores[sc][0] - scores[sc][1], -abs(sc - 1)))
        o, f = scores[best]
        print(f"  {tape}: {best:.3f} | {o * len(own):.0f}/{len(own)} | {f * len(f5):.0f}/{len(f5)} | "
              f"{scores[1.0][0] * len(own):.0f}/{len(own)}, {scores[1.0][1] * len(f5):.0f}/{len(f5)}")
        fl = Counter(r["n"] for r in flong)
        fl_loc = Counter(r["n"] for r in flong
                         if len(events(segs, [g * best for g in r["gaps"]])) == 1)
        print("    decoys located at that scale by click count: "
              + ", ".join(f"{n}c {fl_loc[n]}/{fl[n]}" for n in sorted(fl)))
        for r in rows:
            if r["rec"] == tape and (r["coda"] in targets or r["coda"] in peers):
                ev = events(segs, [g * best for g in r["gaps"]])
                st = "one event" if len(ev) == 1 else f"{len(ev)} events"
                role = ("hit" if targets[r["coda"]]["seven"] == "1" else "matched non-hit"
                        if targets[r["coda"]]["peer_codas"] else "unmatched sharp") \
                    if r["coda"] in targets else "peer"
                print(f"    {r['coda']} {role}: {st}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vachon", type=Path, required=True)
    ap.add_argument("--cases", type=Path, required=True)
    ap.add_argument("--cuts", type=Path, required=True)
    ap.add_argument("--whole-file", action="store_true", help="sensitivity: one threshold per file")
    ap.add_argument("--explore-scale", action="store_true",
                    help="exploratory, after the frozen rule located nothing: per-tape time-scale scan")
    ap.add_argument("--force-rate", action="append", default=[], metavar="CUT=HZ",
                    help="post-freeze sensitivity: read CUT at HZ instead of its header rate")
    ap.add_argument("--omit", action="append", default=[], metavar="CUT",
                    help="post-freeze sensitivity: leave channel cut CUT out")
    ap.add_argument("--clips", type=Path)
    ap.add_argument("--key", type=Path)
    args = ap.parse_args()
    all_cuts = {c for segs in SEGMENTS.values() for _, cuts in segs for c in cuts.split()}
    for spec in args.force_rate:
        cut, hz = spec.split("=")
        assert cut in all_cuts, cut
        FORCE_RATE[cut] = int(hz)
    assert all(c in all_cuts for c in args.omit), args.omit
    if FORCE_RATE or args.omit:
        print("SENSITIVITY (post-freeze, not the frozen rule): "
              + "; ".join([f"rate {c} forced to {hz} Hz" for c, hz in sorted(FORCE_RATE.items())]
                          + [f"{c} omitted" for c in sorted(set(args.omit))]))

    rows = []
    for r in xlsx_rows(args.vachon, "FULL"):
        n = int(float(r["NumClicks"]))
        rows.append(dict(coda=r["coda#"], rec=r["REC"], year=int(r["Year"]), n=n,
                         gaps=[float(r[f"ICI{i}"]) for i in range(1, n)]))
    by_id = {r["coda"]: r for r in rows}
    with args.cases.open(newline="") as f:
        cases = list(csv.DictReader(f))
    matched = [c for c in cases if c["peer_codas"]]
    unmatched = [c for c in cases if not c["peer_codas"]]
    peers = sorted({p for c in matched for p in c["peer_codas"].split()})
    case_ids = {c["coda"] for c in cases} | set(peers)

    print("Peaks per channel cut (threshold per", "file)" if args.whole_file else f"{BLOCK:.0f} s block)")
    tp = {}
    for tape, segs in SEGMENTS.items():
        tp[tape] = []
        for pos, cuts in segs:
            chans = []
            for cut in cuts.split():
                if cut in args.omit:
                    continue
                sr, x = read(args.cuts / f"{cut}.wav")
                chans.append((cut, peaks(x, sr, args.whole_file)))
            tp[tape].append((pos, chans))
        print(f"  {tape}: " + "; ".join(f"{pos} " + "/".join(str(len(t)) for _, t in ch) for pos, ch in tp[tape]))

    # Decoy check: codas that cannot be on 1990 tapes.
    foreign = [r for r in rows if r["year"] in (1981, 1984, 2019, 2020)]
    false = {}
    print(f"\nDecoy check: {len(foreign)} S28V codas from 1981, 1984, 2019 and 2020 searched in each tape's cuts")
    print("  tape: located / searched (any fit) by click count")
    for tape in SEGMENTS:
        tot, loc, anyf = Counter(), Counter(), Counter()
        for r in foreign:
            st, ev = locate(tp[tape], r["gaps"])
            tot[r["n"]] += 1
            loc[r["n"]] += st == "LOCATED"
            anyf[r["n"]] += bool(ev)
        false[tape] = {n: loc[n] / tot[n] for n in tot}
        print(f"  {tape}: " + ", ".join(f"{n}c {loc[n]}/{tot[n]} ({anyf[n]})" for n in sorted(tot)))

    # Coverage: each tape's own S28V codas.
    print("\nCoverage: own S28V codas located / on tape (ambiguous, no fit); then located/on tape by click count")
    own_status = {}
    for tape in SEGMENTS:
        st, tot, loc = Counter(), Counter(), Counter()
        for r in rows:
            if r["rec"] == tape:
                s, ev = locate(tp[tape], r["gaps"])
                own_status[r["coda"]] = (s, ev)
                st["LOCATED" if s == "LOCATED" else "amb" if ev else "none"] += 1
                tot[r["n"]] += 1
                loc[r["n"]] += s == "LOCATED"
        print(f"  {tape}: {st['LOCATED']}/{sum(st.values())} ({st['amb']}, {st['none']}); "
              + ", ".join(f"{n}c {loc[n]}/{tot[n]}" for n in sorted(tot)))

    def status(cid):
        r = by_id[cid]
        if r["rec"] in NO_PUBLIC_CUT or r["rec"] not in SEGMENTS:
            return "NO CUT IN COPIES CHECKED", []
        s, ev = own_status[cid]
        if s == "LOCATED" and false[r["rec"]].get(r["n"], 1.0) >= FALSE_MAX:
            return "LOCATED, UNRELIABLE", ev
        return s, ev

    print("\n19 matched cases (hits marked *), 5 unmatched sharp cases, 41 peers")
    used_targets = []
    for c in matched:
        s, _ = status(c["coda"])
        if s == "LOCATED":
            used_targets.append(c)
        print(f"  {'*' if c['seven'] == '1' else ' '} {c['coda']} {c['rec'][:34]:34s} {s}")
    hits = [c for c in matched if c["seven"] == "1"]
    print(f"Hits located: {sum(status(c['coda'])[0] == 'LOCATED' for c in hits)}/7 (frozen guard: 5)")
    print(f"Matched cases located: {len(used_targets)}/19")
    for c in unmatched:
        print(f"    {c['coda']} unmatched sharp {status(c['coda'])[0]}")
    pst = Counter(status(p)[0] for p in peers)
    print(f"Peers ({len(peers)}): " + ", ".join(f"{k} {v}" for k, v in sorted(pst.items())))
    for p in peers:
        if by_id[p]["rec"] in SEGMENTS:
            print(f"    {p} peer {by_id[p]['rec']} {status(p)[0]}")

    # Decoys for located targets, as frozen.
    recs = [rec for rec in dict.fromkeys(r["rec"] for r in rows)
            if rec in {c["rec"] for c in used_targets}]
    plan = [(c["coda"], "target") for c in used_targets]
    plan += [(p, "peer") for c in used_targets for p in c["peer_codas"].split()]
    plan += [(c["coda"], "unmatched sharp") for c in unmatched if status(c["coda"])[0] == "LOCATED"]
    for rec in recs:
        rng = random.Random(63)
        pool = [r for r in rows if r["rec"] == rec and r["coda"] not in case_ids and opening(r["gaps"]) is None]
        long_ = [r["coda"] for r in pool if r["n"] >= 7]
        short = [r["coda"] for r in pool if r["n"] in (5, 6)]
        plan += [(cid, "ordinary long") for cid in rng.sample(long_, min(2, len(long_)))]
        plan += [(cid, "ordinary short") for cid in rng.sample(short, min(2, len(short)))]
    plan = list(dict.fromkeys(plan))
    print(f"\nClip plan: {len(plan)} codas")
    for role in ("target", "peer", "unmatched sharp", "ordinary long", "ordinary short"):
        st = Counter(status(cid)[0] for cid, rl in plan if rl == role)
        if st:
            print(f"  {role}: " + ", ".join(f"{k} {v}" for k, v in sorted(st.items())))

    if args.explore_scale:
        explore_scale(rows, foreign, tp, matched, unmatched, peers, case_ids)
    if not args.clips:
        return
    assert args.key, "--clips needs --key"
    args.clips.mkdir(parents=True, exist_ok=True)
    assert not any(args.clips.iterdir()), "clip directory must be empty"
    key = []
    todo = [(cid, role) for cid, role in plan if status(cid)[0] == "LOCATED"]
    random.SystemRandom().shuffle(todo)
    for cid, role in todo:
        seg, cut, start, err = status(cid)[1][0]
        sr, x = read(args.cuts / f"{cut}.wav")
        a = int(round((start - PRE) * sr))
        n = int(round(LEN * sr))
        y = np.zeros(n)
        lo, hi = max(a, 0), min(a + n, len(x))
        y[lo - a:hi - a] = x[lo:hi]
        y = np.round(y / (np.abs(y).max() or 1) * 32767).astype(np.int16)
        cid_hex = secrets.token_hex(4)
        out = args.clips / f"{cid_hex}.wav"
        with wave.open(str(out), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(sr)
            w.writeframes(y.tobytes())
        key.append(dict(clip=cid_hex, coda=cid, role=role, rec=by_id[cid]["rec"], cut=cut, segment=seg,
                        first_click_s=round(start, 4), max_gap_error_ms=round(err * 1000, 2),
                        padded=bool(a < 0 or a + n > len(x)),
                        sha256=hashlib.sha256(out.read_bytes()).hexdigest()))
    args.key.write_text(json.dumps(dict(plan="experiments/w04-blind-recount-plan.md (review revision)",
                                        clips=sorted(key, key=lambda k: k["clip"])), indent=1))
    print(f"\nWrote {len(key)} clips and a sealed key. Clip IDs are not printed.")


if __name__ == "__main__":
    main()
