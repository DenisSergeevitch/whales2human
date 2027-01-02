"""POST HOC AFTER A SECOND INDEPENDENT REVIEW (2026-12-23). Not part of the frozen test.

Usage:
  python3 -I experiments/s62r_end_level_review2.py XLS_DIR WAV_DIR

Written after the result and after a second review of the branch. It reads the
same hash-checked inputs as s62r_end_level.py and rebuilds its rows in one pass
over the WAVs, keeping the 36 crowded rows aside. It checks that the frozen
numbers come out again, then prints:

V1 the duplicate views of #1058's rule that match a row of another encounter;
V2 E_end with the crowded rows' interior clicks put back into the floor pool
   (the plan's text says "measurable kept rows with n >= 4");
V3 margins: the last click against the first click and against a followed
   click (last click removed), under the three floors; level by position;
V4 the instrument check like for like: F minus the median peak of 6 ms blocks
   in the noise window (a click level is itself a 6 ms peak), next to F minus
   the median absolute sample that the scorer printed;
V5 planted fades with a steady downward drift of 0, -1, -2 or -3 dB per click
   added to every step drawn from the pooled interior steps. Drift 0 is the
   planting of the earlier post hoc scripts. Point criteria over 10 seeds per
   share, the full frozen rule (1,000 bootstrap draws) over 3 seeds at 5% and
   10%, and the plan's "supported" criteria at 100%;
V6 the band between #1592's candidate threshold (half the row's median click
   amplitude, -6.02 dB) and F;
V7 named rows: the 9- and 10-click rows, and the slowed endings at start and end.
"""
import random
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

import remote_shortage as rs  # noqa: E402  (unchanged)
import s62r_end_level as el  # noqa: E402  (frozen scorer: floors, score; unchanged)
import s62r_seven_merge as sm  # noqa: E402  (unchanged)
import w04_remote as w4  # noqa: E402  (unchanged)

CAP = 30
DRIFTS = (0.0, -1.0, -2.0, -3.0)
SHARES = (0.05, 0.10, 0.15, 0.20, 1.00)
BIG = 6.0          # dB: a single step at least this large counts as a sudden drop
HALF_DB = 20 * np.log10(0.5)


def block_peak_db(ay, rate, t0, t1):
    """Median over non-overlapping blocks (as long as the -2..+4 ms click window) of the block's peak |y|."""
    i0, i1 = max(0, round(t0 * rate)), min(len(ay), round(t1 * rate))
    w = round(0.002 * rate) + round(0.004 * rate) + 1
    nb = (i1 - i0) // w
    if nb < 1:
        return None
    pk = ay[i0:i0 + nb * w].reshape(nb, w).max(axis=1)
    return 20 * np.log10(max(float(np.median(pk)), 1e-12))


def collect(xls_dir, wav_dir):
    rows, dropped, _ = w4.build(xls_dir)
    raw = defaultdict(dict)
    for file, i, t in w4.read_rows(xls_dir):
        raw[file][f"{file}:{i}"] = np.array(t)
    dup_of = defaultdict(set)
    for a, b in dropped:
        dup_of[b].add(a)
    want = sm.wav_manifest()
    by_file = defaultdict(list)
    for r in rows:
        by_file[r["file"]].append(r)
    recs = []
    for file in sorted(by_file):
        y, rate = sm.load_wav(wav_dir, file, want)
        ay = np.abs(y)
        dur = len(y) / rate
        for r in by_file[file]:
            key = f"{file}:{r['row']}"
            if r["n"] < el.MIN_N:
                continue
            t = raw[file][key]
            ms = [sm.click_measure(y, rate, x) for x in t]
            if any(m is None for m in ms):
                continue
            skip = {key} | dup_of[key]
            others = [tt for k, tt in raw[file].items() if k not in skip]
            others = np.concatenate(others) if others else np.array([])
            crowded = bool(len(others)) and bool(np.min(np.abs(others - t[0])) < el.CROWD
                                                 or np.min(np.abs(others - t[-1])) < el.CROWD)
            gaps = np.diff(t)
            a0, a1 = t[-1] + el.LOCAL_WIN[0], min(dur, t[-1] + el.LOCAL_WIN[1])
            recs.append(dict(key=key, file=file, n=r["n"], lv=[m["level"] for m in ms], overlap=r["overlap"],
                             enc=rs.encounter(file), crowded=crowded,
                             slowed=bool(gaps[-1] >= el.SLOW * np.median(gaps[:-1])),
                             n_end=el.noise_db(y, rate, a0, a1),
                             n_start=el.noise_db(y, rate, max(0.0, t[0] - el.LOCAL_WIN[1]), t[0] - el.LOCAL_WIN[0]),
                             pk_end=block_peak_db(ay, rate, a0, a1)))
    groups = rs.merged({r["enc"] for r in recs if not r["crowded"]})   # as in the scorer
    every = rs.merged({r["enc"] for r in recs})
    for r in recs:
        r["group"] = groups.get(r["enc"], every[r["enc"]])
    return [r for r in recs if not r["crowded"]], [r for r in recs if r["crowded"]], dropped


def boot(use, fl, draws, seed):
    """Group bootstrap of (E_end, E_end - E_start) with floors held fixed, as in the scorer."""
    gl = sorted({r["group"] for r in use})
    gr = {g: [r for r in use if r["group"] == g] for g in gl}
    rng = random.Random(seed)
    e, d = [], []
    for _ in range(draws):
        pick = []
        for _ in gl:
            pick.extend(gr[rng.choice(gl)])
        s = el.score(pick, fl)
        e.append(s["E_end"])
        d.append(s["E_end"] - s["E_start"])
    e.sort()
    d.sort()
    return (e[int(0.025 * draws)], e[int(0.975 * draws) - 1]), (d[int(0.025 * draws)], d[int(0.975 * draws) - 1])


def plant(use, fl, steps, share, drift, rng):
    """A share of rows (those not already at or below F) continue by a walk of pooled steps plus a drift,
    redrawn until it falls below F within CAP steps, and are cut at the last click above F."""
    out, info = [], []
    for r in use:
        F = fl[r["key"]]
        lv = list(r["lv"])
        if lv[-1] >= F and rng.random() < share:
            for _ in range(1000):
                walk = [lv[-1]]
                for _ in range(CAP):
                    walk.append(walk[-1] + rng.choice(steps) + drift)
                    if walk[-1] < F:
                        break
                if walk[-1] < F:
                    info.append((len(walk) - 2, walk[-2] - walk[-1], walk[-2] - F))
                    lv = lv + walk[1:-1]
                    break
        out.append(dict(r, lv=lv))
    return out, info


def main(xls_dir, wav_dir):
    recs, crowded, dropped = collect(xls_dir, wav_dir)
    fl = el.floors(recs)
    use = [r for r in recs if fl[r["key"]] is not None]
    s0 = el.score(use, fl)
    print(f"REBUILT eligible {len(recs)}, crowded {len(crowded)}, scored {s0['n']} (groups {s0['groups']}): "
          f"E_end {s0['E_end']:.4f}  E_start {s0['E_start']:.4f}  trend {s0['trend']:.4f}  (frozen: 0.0759 0.0630 0.0777)")

    print("\nV1 duplicate views dropped by #1058's rule (click count equal, every gap within 2 ms)")
    kind = defaultdict(list)
    for a, b in dropped:
        fa, fb = a.split(":")[0], b.split(":")[0]
        k = "same file" if fa == fb else ("same encounter" if rs.encounter(fa) == rs.encounter(fb) else "other encounter")
        kind[k].append(f"{a} (kept {b})")
    for k in ("same file", "same encounter", "other encounter"):
        print(f"  {k}: {len(kind[k])}" + (f"  {'; '.join(kind[k])}" if k != "same file" else ""))

    print("\nV2 floor pool with the crowded rows' interior clicks put back")
    s = el.score(use, el.floors(recs + crowded))
    print(f"  rows {s['n']}: E_end {s['E_end']:.4f}  E_start {s['E_start']:.4f}  trend {s['trend']:.4f}")

    print("\nV3 MARGINS (dB above F)")
    me = np.array([r["lv"][-1] - fl[r["key"]] for r in use])
    mst = np.array([r["lv"][0] - fl[r["key"]] for r in use])
    dif = me - mst
    byg = defaultdict(list)
    for r, v in zip(use, dif):
        byg[r["group"]].append(v)
    gl = sorted(byg)
    rng = random.Random(el.SEED)
    bm = sorted(float(np.median(np.concatenate([byg[rng.choice(gl)] for _ in gl]))) for _ in range(el.DRAWS))
    print(f"  M_end - M_start: median {np.median(dif):+.2f} dB, group bootstrap 95% "
          f"[{bm[int(0.025 * el.DRAWS)]:+.2f}, {bm[int(0.975 * el.DRAWS) - 1]:+.2f}] ({el.DRAWS} draws); "
          f"group medians below 0 in {sum(np.median(v) < 0 for v in byg.values())} of {len(byg)}; "
          f"rows with last below first {np.mean(dif < 0):.3f}")
    five = [r for r in use if r["n"] >= 5]
    m_last = np.array([r["lv"][-1] - fl[r["key"]] for r in five])
    m_foll = np.array([r["lv"][-2] - fl[r["key"]] for r in five])
    m_first = np.array([r["lv"][0] - fl[r["key"]] for r in five])
    print(f"  n >= 5 ({len(five)} rows): median margin last {np.median(m_last):.2f}, followed (n-1) {np.median(m_foll):.2f}, "
          f"first {np.median(m_first):.2f} dB; median last - followed {np.median(m_last - m_foll):+.2f}, "
          f"last - first {np.median(m_last - m_first):+.2f} dB")
    base = [dict(r, lv=r["lv"][:-1]) for r in five]
    for label, f2 in (("5th percentile", fl), ("1st percentile", el.floors(recs, q=1.0)),
                      ("minimum", el.floors(recs, how="min"))):
        a, b, c = el.score(use, f2), el.score(base, f2), el.score(five, f2)
        print(f"  floor {label}: all rows E_end {a['E_end']:.4f} E_start {a['E_start']:.4f} below-end {a['below']:.4f} | "
              f"n >= 5: last click {c['E_end']:.4f}, followed click {b['E_end']:.4f} (below {c['below']:.4f} vs {b['below']:.4f})")
    for n in (5, 6, 7):
        rr = [r for r in use if r["n"] == n]
        prof = np.median([np.array(r["lv"]) - r["lv"][0] for r in rr], axis=0)
        print(f"  n={n} ({len(rr)} rows) median level against the first click by position: "
              + " ".join(f"{v:+.1f}" for v in prof))

    print("\nV4 INSTRUMENT CHECK (dB, per file: F minus the file's median noise reading 20-220 ms after the last click)")
    lo_abs, lo_pk, offs = [], [], []
    for f in sorted({r["file"] for r in use}):
        rr = [r for r in use if r["file"] == f and r["n_end"] is not None and r["pk_end"] is not None]
        if not rr:
            continue
        F = fl[rr[0]["key"]]
        a = F - float(np.median([r["n_end"] for r in rr]))
        b = F - float(np.median([r["pk_end"] for r in rr]))
        lo_abs.append((a, f))
        lo_pk.append((b, f))
        offs.append(a - b)
    print(f"  against the median absolute sample (as printed by the scorer): {min(lo_abs)[0]:.1f} ({min(lo_abs)[1]}) "
          f"to {max(lo_abs)[0]:.1f} ({max(lo_abs)[1]})")
    print(f"  against the median 6 ms block peak (like for like):           {min(lo_pk)[0]:.1f} ({min(lo_pk)[1]}) "
          f"to {max(lo_pk)[0]:.1f} ({max(lo_pk)[1]}); median per-file offset {np.median(offs):.1f} dB, files {len(lo_pk)}")
    rr = [r for r in use if r["n_end"] is not None and r["pk_end"] is not None]
    gap = np.array([r["pk_end"] - r["n_end"] for r in rr])
    print(f"  per row: block peak minus median absolute sample, median {np.median(gap):.1f} dB; "
          f"S2 floor (N_loc + 6 dB) below the noise's median block peak in {np.mean(gap > el.LOCAL_DB):.3f} of {len(rr)} rows")

    print("\nV5 PLANTED FADES WITH A DRIFT (walk of pooled signed interior steps plus a drift per click,")
    print("   redrawn until it falls below F within 30 steps, cut at the last click above F; floors held fixed)")
    steps = []
    for r in use:
        lv = r["lv"]
        steps.extend(lv[k + 1] - lv[k] for k in range(1, len(lv) - 2))
    st = np.array(steps)
    print(f"  pooled steps n {len(st)}, mean {st.mean():+.3f} dB, sd {st.std():.2f}, "
          f"share of drops >= {BIG:.0f} dB {np.mean(-st >= BIG):.3f}")
    print("  point criteria (E_end <= 0.10 and trend <= 0.10), 10 seeds per share:")
    for drift in DRIFTS:
        for share in SHARES:
            es, ts, ok, info = [], [], 0, []
            for seed in range(10):
                p, inf = plant(use, fl, steps, share, drift, random.Random(3000 + seed))
                s = el.score(p, fl)
                es.append(s["E_end"])
                ts.append(s["trend"])
                ok += s["E_end"] <= 0.10 and s["trend"] <= 0.10
                info.extend(inf)
            add, dropx, marg = (np.array(v) for v in zip(*info))
            print(f"    drift {drift:+.0f} dB/click, share {share:.2f}: E_end {min(es):.4f}-{max(es):.4f} (mean {np.mean(es):.4f}), "
                  f"trend mean {np.mean(ts):.4f}; still 'ruled out' {ok}/10 | planted rows: median added clicks "
                  f"{np.median(add):.0f}, crossing by one drop >= {BIG:.0f} dB {np.mean(dropx >= BIG):.2f}, "
                  f"median margin of the new last click {np.median(marg):.1f} dB")
    print("  full frozen rule (point criteria, bootstrap upper bound <= 0.15 with 1,000 draws, leave-one-group-out max <= 0.15), 3 seeds:")
    for drift in DRIFTS[1:]:
        for share in (0.05, 0.10):
            res = []
            for seed in range(3):
                p, _ = plant(use, fl, steps, share, drift, random.Random(4000 + seed))
                s = el.score(p, fl)
                (lo, hi), _ = boot(p, fl, 1000, seed)
                lmax = max(el.score([r for r in p if r["group"] != g], fl)["E_end"] for g in gl)
                ok = s["E_end"] <= 0.10 and hi <= 0.15 and s["trend"] <= 0.10 and lmax <= 0.15
                res.append(f"{'pass' if ok else 'fail'} E {s['E_end']:.3f} tr {s['trend']:.3f} hi {hi:.3f} logo {lmax:.3f}")
            print(f"    drift {drift:+.0f}, share {share:.2f}: still 'ruled out' {sum(x.startswith('pass') for x in res)}/3  "
                  f"({'; '.join(res)})")
    print("  'supported' criteria at share 1.00 (E_end >= 0.30, E_end - E_start >= 0.10, bootstrap lower bound of the difference > 0), 3 seeds:")
    for drift in DRIFTS:
        res = []
        for seed in range(3):
            p, _ = plant(use, fl, steps, 1.0, drift, random.Random(5000 + seed))
            s = el.score(p, fl)
            _, (dlo, _) = boot(p, fl, 1000, seed)
            ok = s["E_end"] >= 0.30 and s["E_end"] - s["E_start"] >= 0.10 and dlo > 0
            res.append(f"{'yes' if ok else 'no'} E {s['E_end']:.3f} diff {s['E_end'] - s['E_start']:+.3f} lo {dlo:+.3f}")
        print(f"    drift {drift:+.0f}: supported {sum(x.startswith('yes') for x in res)}/3  ({'; '.join(res)})")

    print("\nV6 BAND BETWEEN #1592's CANDIDATE THRESHOLD (row median click level - 6.02 dB) AND F")
    band = np.array([float(np.median(r["lv"])) + HALF_DB - fl[r["key"]] for r in use])
    print(f"  threshold minus F: median {np.median(band):+.1f} dB (quartiles {np.percentile(band, 25):+.1f}, "
          f"{np.percentile(band, 75):+.1f}); threshold above F in {np.mean(band > 0):.3f} of {len(band)} rows")

    print("\nV7 NAMED ROWS")
    for r in use:
        if r["n"] >= 9:
            F = fl[r["key"]]
            print(f"  {r['key']} n={r['n']} M_end {r['lv'][-1] - F:+.1f} M_start {r['lv'][0] - F:+.1f} "
                  f"last step {r['lv'][-1] - r['lv'][-2]:+.1f} dB, slowed {r['slowed']}")
    for label, rr in (("slowed", [r for r in use if r["slowed"]]), ("other", [r for r in use if not r["slowed"]])):
        a = np.array([r["lv"][-1] - fl[r["key"]] for r in rr])
        b = np.array([r["lv"][0] - fl[r["key"]] for r in rr])
        m = np.array([float(np.median(r["lv"])) - fl[r["key"]] for r in rr])
        s = el.score(rr, fl)
        print(f"  {label} ({len(rr)} rows): median M_end {np.median(a):.1f}, M_start {np.median(b):.1f}, "
              f"row median level {np.median(m):.1f} dB above F; median M_end - M_start {np.median(a - b):+.2f} dB; "
              f"E_end {s['E_end']:.4f} E_start {s['E_start']:.4f}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2])
