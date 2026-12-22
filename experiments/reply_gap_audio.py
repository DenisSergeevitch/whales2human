"""Usage: python3 -I experiments/reply_gap_audio.py DATA_DIR [--gate | --sensitivity | --cases | --posthoc | --tags
                                                              | --injection | --pair | --trains]

Checks the S04 audio for loud, unmarked wearer codas after another whale's coda (T-404).
DATA_DIR holds S04/*.xls and the matching S04/*.flac, and t124/ with T-124's reply_direction_2018.py,
reply_direction.py, ipi_roles.py and inputs.sha256 from #124's branch (the three code files are
byte-identical at 8cfb5a9 and in the rebuilt 968cf2b). SHA-256 digests are checked before parsing.
Requires NumPy, SciPy, soundfile and xlrd. Nothing is written.
See reply-gap-audio-plan.md.
"""

import argparse
import contextlib
import hashlib
import io
import random
import sys
from bisect import bisect_left
from collections import Counter
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, find_peaks, sosfiltfilt
from scipy.stats import binom, fisher_exact

T124 = {
    "reply_direction_2018.py": "c91b7c41b49dd2b6392049da5cf25acc9efab52839bb71c94b739cff98c0b577",
    "reply_direction.py": "0e1cfbec42da624d593907e1a827a70fd3e1308d9861ac34715906607992cc0a",
    "ipi_roles.py": "f7df4415392dbf532ce04bb6d5eb9b93af6bbdc9dfbcbfbfbdec2ea779fbebe2",
}
RECORDINGS = ([f"sw140a_Coda_{n}" for n in (2, 3, 15, 16)]
              + [f"sw140b_Coda_{n}" for n in (11, 12, 13, 14, 25, 27)]
              + [f"sw143a_Coda_{n}" for n in range(1, 10)])
# The 20 May 2018 clips recorded on both tags (#202); used only by --pair.
PAIR_A = [f"sw140a_Coda_{n}" for n in (2, 3, 15, 16)]
PAIR_B = [f"sw140b_Coda_{n}" for n in (19, 21, 26)]
SEED = 20261221
BAND = (2000, 24000)
WINDOW = 0.002
MIN_RATIO = 5
SPACING = 0.030
CLICKS = (3, 15)
SPAN = 3.0
WIDEN = 0.05
RECALL = 0.80
QUICK, LATER = 2.0, 4.0
GRID = (0.25, 0.75, 1.25, 1.75, 2.25, 2.75, 3.25, 3.75)  # post hoc injection gaps after a non-wearer coda end, s
MARGIN = 0.010


def sha256(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def verify(path, expected):
    got = sha256(path)
    if got != expected:
        raise SystemExit(f"SHA-256 mismatch for {path.name}: expected {expected}, got {got}")


def load_t124(directory):
    for name, digest in T124.items():
        verify(directory / name, digest)
    sys.path.insert(0, str(directory))
    import reply_direction_2018
    return reply_direction_2018


def worksheet(path):
    """Annotated rows of the first worksheet: (focal, ipi, click times); rows under 2 clicks dropped."""
    sheet = xlrd.open_workbook(path).sheet_by_index(0)
    rows = []
    for r in range(1, sheet.nrows):
        clicks = [float(sheet.cell_value(r, c)) for c in range(4, sheet.ncols) if sheet.cell_value(r, c) != ""]
        if len(clicks) < 2:
            continue
        focal, ipi = sheet.cell_value(r, 1), sheet.cell_value(r, 3)
        rows.append((None if focal == "" else int(float(focal)) == 1, float(ipi) if ipi != "" else None, clicks))
    return rows


def band(path):
    """Band-passed channel mean, float32 to bound memory."""
    signal, rate = sf.read(path, always_2d=True)
    sos = butter(4, BAND, btype="bandpass", fs=rate, output="sos")
    return sosfiltfilt(sos, signal.mean(axis=1)).astype(np.float32), rate


@lru_cache(maxsize=None)
def envelope(path):
    """|band-passed signal| and its ±2 ms running maximum."""
    y, rate = band(path)
    env = np.abs(y)
    return env, maximum_filter1d(env, 2 * round(WINDOW * rate) + 1), rate


class Recording:
    def __init__(self, data, name, codas, rows, sig, voice):
        self.name, self.tag, self.codas = name, name[:6], codas
        verify_inputs(data, name)
        self.path = data / "S04" / f"{name}.flac"
        self.env, self.maxed, self.rate = envelope(self.path)
        self.spans = [(c[0], c[-1]) for _, _, c in rows]
        # Voice-checked wearer rows, exactly as T-124 selects them.
        wearer = [clicks for focal, ipi, clicks in rows if focal and (
            not voice or self.tag not in sig or (ipi is not None and abs(ipi - sig[self.tag]) <= 0.10))]
        listed = sorted(c["s"] for c in codas if c["spk"] == "W")
        if sorted(c[0] for c in wearer) != listed:
            raise SystemExit(f"{name}: wearer rows differ from T-124's list")
        self.wearer = wearer
        self.other = [clicks for focal, _, clicks in rows if focal is False]
        self.offset, self.ratio = self.align()

    def peaks(self, times, offset=0.0):
        index = np.round((np.asarray(times) + offset) * self.rate).astype(int)
        index = index[(index >= 0) & (index < len(self.env))]
        return self.maxed[index]

    def align(self):
        clicks = [t for coda in self.wearer for t in coda]
        if not clicks:
            return None, 0.0
        rng = np.random.default_rng(SEED)
        background = np.median(self.env[rng.integers(0, len(self.env), 200)])
        ratio = np.median(self.peaks(clicks)) / background
        if ratio >= MIN_RATIO:
            return 0.0, ratio
        offsets = np.arange(-1000, 1001) / 1000
        best = max(offsets, key=lambda o: np.median(self.peaks(clicks, o)))
        shifted = np.median(self.peaks(clicks, best)) / background
        return (best, shifted) if shifted >= MIN_RATIO else (None, ratio)

    def wearer_peaks(self):
        return self.peaks([t for coda in self.wearer for t in coda], self.offset)

    def picks(self, threshold):
        index, _ = find_peaks(self.env, height=threshold, distance=round(SPACING * self.rate))
        return index / self.rate - self.offset

    def candidates(self, threshold, gap):
        return grouped(self.picks(threshold), gap, lambda a, b: False)

    def marked(self, group):
        return any(group[0] <= b + WIDEN and group[-1] >= a - WIDEN for a, b in self.spans)

    def loose(self, threshold, gap, picks=None):
        """Post hoc: drop clicks inside annotated spans, regroup the rest, never across a span."""
        times = [t for t in (self.picks(threshold) if picks is None else picks)
                 if not any(a - WIDEN <= t <= b + WIDEN for a, b in self.spans)]
        between = lambda t1, t2: any(t1 < a - WIDEN and b + WIDEN < t2 for a, b in self.spans)
        return (*grouped(times, gap, between), times)


def grouped(times, gap, split):
    groups, current = [], []
    for t in times:
        if current and (t - current[-1] > gap or split(current[-1], t)):
            groups.append(current)
            current = []
        current.append(t)
    if current:
        groups.append(current)
    keep = [g for g in groups if CLICKS[0] <= len(g) <= CLICKS[1] and g[-1] - g[0] <= SPAN]
    return keep, sum(len(g) > CLICKS[1] or g[-1] - g[0] > SPAN for g in groups)


def verify_inputs(data, name):
    for manifest, suffix in (("inputs.sha256", "xls"), ("may-audio.sha256", "flac")):
        entries = Path(__file__).with_name(manifest).read_text().split()
        digests = dict(zip(entries[1::2], entries[0::2]))
        verify(data / "S04" / f"{name}.{suffix}", digests[f"S04/{name}.{suffix}"])


def preceding_other_gap(codas, start):
    """Gap from the immediately preceding listed coda's end, if that coda is a non-wearer's."""
    k = bisect_left([c["s"] for c in codas], start) - 1
    if k < 0 or codas[k]["spk"] != "O":
        return None
    return start - (codas[k]["s"] + codas[k]["d"])


def binned(gaps):
    gaps = [g for g in gaps if g is not None]
    return (sum(g < 0 for g in gaps), sum(0 <= g <= QUICK for g in gaps), sum(QUICK < g <= LATER for g in gaps))


def thresholds(recordings, factor):
    pooled = {}
    for rec in recordings:
        pooled.setdefault(rec.tag, []).extend(rec.wearer_peaks())
    out = {}
    for rec in recordings:
        own = rec.wearer_peaks()
        base = own if len(own) >= 20 else np.array(pooled[rec.tag])
        out[rec.name] = factor * np.percentile(base, 10)
    return out


def gate(recordings, limits, gap, report):
    covered = critical = covered_critical = total = 0
    for rec in recordings:
        groups, _ = rec.candidates(limits[rec.name], gap)
        listed = {c["s"]: c for c in rec.codas}
        for coda in rec.wearer:
            hit = any(g[0] <= coda[-1] and g[-1] >= coda[0] for g in groups)
            g_other = preceding_other_gap(rec.codas, listed[coda[0]]["s"])
            total += 1
            covered += hit
            if g_other is not None and 0 <= g_other <= LATER:
                critical += 1
                covered_critical += hit
        if report:
            w = rec.wearer_peaks()
            o = rec.peaks([t for coda in rec.other for t in coda], rec.offset)
            print(f"  {rec.name}: offset={rec.offset:+.3f}s ratio={rec.ratio:.1f} threshold={limits[rec.name]:.6f} "
                  f"wearer clicks above={np.mean(w >= limits[rec.name]):.3f} (n={len(w)}) "
                  f"other clicks above={np.mean(o >= limits[rec.name]) if len(o) else float('nan'):.3f} (n={len(o)})")
    overall = covered / total
    subset = covered_critical / critical if critical else float("nan")
    passed = overall >= RECALL and (critical < 10 or subset >= RECALL)
    print(f"  recall overall={overall:.3f} ({covered}/{total}); after a non-wearer coda 0-4 s={subset:.3f} "
          f"({covered_critical}/{critical}); gate={'pass' if passed else 'fail'}")
    return passed


def oe_with_interval(t124, recs):
    obs, exp = t124.per_recording(recs)
    _, _, observed = t124.ratio(obs, exp, t124.FILES, "W")
    rng = random.Random(1)
    draws = []
    for _ in range(2000):
        pick = [rng.choice(t124.FILES) for _ in t124.FILES]
        draws.append(t124.ratio(obs, exp, pick, "W")[2])
    draws = sorted(x for x in draws if x == x)
    return observed, draws[int(0.025 * len(draws))], draws[int(0.975 * len(draws)) - 1]


def score(t124, recs, recordings, limits, gap, label, cases=False, posthoc=False):
    unmarked, trains, loose_gaps = {}, 0, []
    for rec in recordings:
        if posthoc:
            groups, long_trains, times = rec.loose(limits[rec.name], gap)
            unmarked[rec.name] = groups
            loose_gaps += [preceding_other_gap(rec.codas, t) for t in times]
        else:
            groups, long_trains = rec.candidates(limits[rec.name], gap)
            unmarked[rec.name] = [g for g in groups if not rec.marked(g)]
        trains += long_trains
    u_gaps = [preceding_other_gap(rec.codas, g[0]) for rec in recordings for g in unmarked[rec.name]]
    a_gaps = [preceding_other_gap(rec.codas, c["s"]) for rec in recordings for c in rec.codas if c["spk"] == "W"]
    (u_over, u_quick, u_later), (a_over, a_quick, a_later) = binned(u_gaps), binned(a_gaps)
    p = fisher_exact([[u_quick, u_later], [a_quick, a_later]], alternative="greater")[1]
    augmented = augment(recs, unmarked)
    oe, low, high = oe_with_interval(t124, augmented)
    print(f"{label}: unmarked candidates={sum(map(len, unmarked.values()))} long trains={trains}")
    print(f"  unmarked after a non-wearer coda: overlap={u_over} quick={u_quick} later={u_later}")
    print(f"  annotated wearer codas:          overlap={a_over} quick={a_quick} later={a_later}")
    print(f"  Fisher one-sided p={p:.4f}; rerun wearer O/E={oe:.3f} [{low:.3f}, {high:.3f}]")
    if posthoc:
        _, quick_clicks, later_clicks = binned(loose_gaps)
        print(f"  unmarked loud clicks after a non-wearer coda: quick={quick_clicks} later={later_clicks}")
    if cases:
        print("recording start_s clicks span_s gap_s")
        for rec in recordings:
            for g in unmarked[rec.name]:
                gap_other = preceding_other_gap(rec.codas, g[0])
                if gap_other is not None and 0 <= gap_other <= QUICK:
                    print(f"{rec.name} {g[0]:.3f} {len(g)} {g[-1] - g[0]:.3f} {gap_other:.3f}")
    return u_quick, p, oe, high, augmented


def augment(recs, unmarked):
    """T-124's list with every unmarked candidate added as a wearer coda."""
    return {name: sorted(codas + [{"s": g[0], "d": g[-1] - g[0], "spk": "W", "date": name[:6]}
                                  for g in unmarked.get(name, [])], key=lambda c: c["s"])
            for name, codas in recs.items()}


def in_bin(gap, kind):
    return gap is not None and (0 <= gap <= QUICK if kind == "quick" else QUICK < gap <= LATER)


def per_tag(t124, recs, recordings, limits):
    """Planned report, not decisive: counts per tag, and T-124's wearer quick replies per tag."""
    tally, unmarked = {}, {}
    for rec in recordings:
        groups, _ = rec.candidates(limits[rec.name], 1.0)
        unmarked[rec.name] = [g for g in groups if not rec.marked(g)]
        t = tally.setdefault(rec.tag, Counter())
        t["recordings"] += 1
        t["unmarked"] += len(unmarked[rec.name])
        for coda in rec.wearer:
            hit = any(g[0] <= coda[-1] and g[-1] >= coda[0] for g in groups)
            gap_other = preceding_other_gap(rec.codas, coda[0])
            t["wearer"] += 1
            t["covered"] += hit
            if gap_other is not None and 0 <= gap_other <= LATER:
                t["after"] += 1
                t["covered after"] += hit
        for key, starts in (("unmarked", [g[0] for g in unmarked[rec.name]]), ("annotated", [c[0] for c in rec.wearer])):
            for kind, n in zip(("overlap", "quick", "later"), binned(preceding_other_gap(rec.codas, s) for s in starts)):
                t[key, kind] += n
    plain, added = t124.per_recording(recs), t124.per_recording(augment(recs, unmarked))
    for tag, t in tally.items():
        names = [n for n in t124.FILES if n.startswith(tag)]
        o, e, r = t124.ratio(*plain, names, "W")
        o2, e2, r2 = t124.ratio(*added, names, "W")
        print(f"{tag}: recordings={t['recordings']} wearer codas={t['wearer']} recall={t['covered']}/{t['wearer']} "
              f"after a non-wearer coda 0-4 s={t['covered after']}/{t['after']}")
        print(f"  unmarked={t['unmarked']} overlap={t['unmarked', 'overlap']} quick={t['unmarked', 'quick']} "
              f"later={t['unmarked', 'later']}; annotated overlap={t['annotated', 'overlap']} "
              f"quick={t['annotated', 'quick']} later={t['annotated', 'later']}")
        print(f"  T-124 wearer quick replies {o} vs {e:.1f} expected (O/E {r:.3f}); "
              f"with unmarked added {o2} vs {e2:.1f} (O/E {r2:.3f})")


def injection(recordings, limits, gap):
    """Post hoc: a real wearer coda from the same recording added at fixed gaps after each non-wearer coda end."""
    rng = random.Random(SEED)
    tally, skipped = Counter(), Counter()
    for rec in recordings:
        y, rate = band(rec.path)
        limit = limits[rec.name]
        donors = sorted(rec.wearer)
        clicks = {c[0]: c for c in rec.other}
        starts = [c["s"] for c in rec.codas]
        for k, coda in enumerate(rec.codas):
            if coda["spk"] != "O":
                continue
            loud = bool((rec.peaks(clicks[coda["s"]], rec.offset) >= limit).any())
            for g in GRID:
                donor = rng.choice(donors)  # drawn before the skip checks, so a skip never shifts later draws
                start = coda["s"] + coda["d"] + g
                stop = start + donor[-1] - donor[0]
                i0 = round((donor[0] + rec.offset - MARGIN) * rate)
                i1 = round((donor[-1] + rec.offset + MARGIN) * rate)
                j0 = round((start + rec.offset - MARGIN) * rate)
                j1 = j0 + i1 - i0
                if k + 1 < len(starts) and starts[k + 1] <= start:
                    skipped["another listed coda starts first"] += 1
                    continue
                if rec.marked([start, stop]):
                    skipped["slot holds an annotated row"] += 1
                    continue
                if min(i0, j0) < 0 or max(i1, j1) > len(y):
                    skipped["outside the recording"] += 1
                    continue
                saved = rec.env[j0:j1].copy()
                rec.env[j0:j1] = np.abs(y[j0:j1] + y[i0:i1])
                try:
                    picks = rec.picks(limit)
                finally:
                    rec.env[j0:j1] = saved
                kind = "quick" if g <= QUICK else "later"
                frozen = [f for f in grouped(picks, gap, lambda a, b: False)[0] if not rec.marked(f)]
                loose = rec.loose(limit, gap, picks)[0]
                for key in (g, kind):
                    for subset in ("all", "loud") if loud else ("all",):
                        tally[key, subset, "n"] += 1
                        for name, groups in (("frozen", frozen), ("loose", loose)):
                            tally[key, subset, name] += any(
                                f[0] <= stop + MARGIN and f[-1] >= start - MARGIN
                                and in_bin(preceding_other_gap(rec.codas, f[0]), kind) for f in groups)
    print("  skipped: " + ", ".join(f"{reason}={n}" for reason, n in sorted(skipped.items())))
    for subset, label in (("all", "after any non-wearer coda"),
                          ("loud", "after a non-wearer coda with an annotated click above the threshold")):
        print(f"  {label}: placements, recovered by the frozen pipeline, recovered click by click")
        for key in (*GRID, "quick", "later"):
            n, f, c = (tally[key, subset, x] for x in ("n", "frozen", "loose"))
            print(f"    {key}: n={n} frozen={f} ({f / n:.2f}) click-by-click={c} ({c / n:.2f})")
        n, f, c = (tally["quick", subset, x] for x in ("n", "frozen", "loose"))
        print(f"    if 8 quick wearer codas were missing: P(frozen finds at most 3)={binom.cdf(3, 8, f / n):.3f}, "
              f"P(click by click finds none)={(1 - c / n) ** 8:.1e}")


def decision(passed, quick, p, oe, high):
    if not passed:
        return "not informative (gate failed)"
    if quick >= 8 and p <= 0.05 and (oe >= 0.8 or high >= 1):
        return "missing marks explain the 2018 shortage"
    if quick <= 3 and oe < 0.8 and high < 1:
        return "the 2018 shortage is not missing marks"
    return "inconclusive"


def pair_inventory(s04):
    """20 May 2018 tag pair: clip pairs that share codas, and own-tag codas inside each overlap."""
    manifest = Path(__file__).with_name("sensor-shape.sha256").read_text().split()
    digests = dict(zip(manifest[1::2], manifest[0::2]))
    sheets = {}
    for name in PAIR_A + PAIR_B:
        verify(s04 / f"{name}.xls", digests[f"{name}.xls"])
        sheets[name] = [(focal, clicks) for focal, _, clicks in worksheet(s04 / f"{name}.xls") if focal is not None]
    for a in PAIR_A:
        for b in PAIR_B:
            links = [(cb[0] - ca[0], fa, fb) for fa, ca in sheets[a] for fb, cb in sheets[b]
                     if len(ca) == len(cb) >= 3
                     and all(abs((y - x) - (v - u)) <= 0.002 for x, y, u, v in zip(ca, ca[1:], cb, cb[1:]))]
            if len(links) < 3:
                continue
            mode = Counter(round(d) for d, _, _ in links).most_common(1)[0][0]
            links = [link for link in links if abs(link[0] - mode) <= 3]
            shift = float(np.median([d for d, _, _ in links]))  # tag-b time minus tag-a time
            lo = max(min(c[0] for _, c in sheets[a]), min(c[0] for _, c in sheets[b]) - shift)
            hi = min(max(c[-1] for _, c in sheets[a]), max(c[-1] for _, c in sheets[b]) - shift)
            own_a = sum(1 for f, c in sheets[a] if f and lo <= c[0] <= hi)
            own_b = sum(1 for f, c in sheets[b] if f and lo <= c[0] - shift <= hi)
            spread = max(d for d, _, _ in links) - min(d for d, _, _ in links)
            print(f"{a} / {b}: {len(links)} shared codas, {sum(fa and fb for _, fa, fb in links)} credited to both "
                  f"wearers, offset spread {spread * 1000:.0f} ms; overlap {hi - lo:.1f} s holds {own_a} sw140a and "
                  f"{own_b} sw140b wearer codas")


def trains(recordings, limits, gap):
    """Planned report added after review: each long train of the planned grouping, its gap after the preceding
    non-wearer coda, and the annotated wearer codas no kept group covers (the recall misses)."""
    total = quick = 0
    for rec in recordings:
        times, groups, current = rec.picks(limits[rec.name]), [], []
        for t in times:
            if current and t - current[-1] > gap:
                groups.append(current)
                current = []
            current.append(t)
        if current:
            groups.append(current)
        long = [g for g in groups if len(g) > CLICKS[1] or g[-1] - g[0] > SPAN]
        kept = [g for g in groups if CLICKS[0] <= len(g) <= CLICKS[1] and g[-1] - g[0] <= SPAN]
        for g in long:
            g_other = preceding_other_gap(rec.codas, g[0])
            total += 1
            quick += g_other is not None and 0 <= g_other <= QUICK
            print(f"  {rec.name}: long train at {g[0]:.3f} s, {len(g)} clicks over {g[-1] - g[0]:.3f} s, "
                  f"gap after the preceding non-wearer coda {'none' if g_other is None else f'{g_other:.3f} s'}")
        for coda in rec.wearer:
            if not any(g[0] <= coda[-1] and g[-1] >= coda[0] for g in kept):
                inside = any(g[0] <= coda[-1] and g[-1] >= coda[0] for g in long)
                print(f"  {rec.name}: wearer coda at {coda[0]:.3f} s not covered; inside a long train: "
                      f"{'yes' if inside else 'no'}")
    print(f"  long trains {total}; starting 0-2 s after a non-wearer coda {quick}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data_dir", type=Path)
    modes = parser.add_mutually_exclusive_group()
    for mode in ("gate", "sensitivity", "cases", "posthoc", "tags", "injection", "pair", "trains"):
        modes.add_argument(f"--{mode}", action="store_true")
    args = parser.parse_args()
    data = args.data_dir
    if args.pair:
        return pair_inventory(data / "S04")
    t124 = load_t124(data / "t124")

    def build(voice):
        with contextlib.redirect_stdout(io.StringIO()):
            recs, _, sig = t124.read(data / "S04", voice=voice)
        recordings = [Recording(data, name, recs[name], worksheet(data / "S04" / f"{name}.xls"), sig, voice)
                      for name in RECORDINGS]
        dropped = [r.name for r in recordings if r.offset is None]
        print(f"alignment: dropped {dropped or 'none'}; offsets "
              f"{ {r.name: r.offset for r in recordings if r.offset} or 'none'}")
        return recs, [r for r in recordings if r.offset is not None]

    recs, recordings = build(True)
    limits = thresholds(recordings, 0.5)
    print("Gate (voice-checked wearer codas)")
    passed = gate(recordings, limits, 1.0, report=True)
    if args.gate:
        return
    if args.tags:
        return per_tag(t124, recs, recordings, limits)
    if args.trains:
        print("Planned report (long trains), added after review")
        return trains(recordings, limits, 1.0)
    if args.injection:
        print("POST HOC, not in the plan: injection and recovery of real wearer codas")
        return injection(recordings, limits, 1.0)
    if args.posthoc:
        print("POST HOC, not in the plan: clicks marked one by one, so a coda touching an annotated one is seen")
        for factor in (0.5, 0.3):
            score(t124, recs, recordings, thresholds(recordings, factor), 1.0,
                  f"  factor {factor}", cases=True, posthoc=True)
        return
    if args.sensitivity:
        for factor in (0.3, 0.7):
            other = thresholds(recordings, factor)
            print(f"threshold factor {factor}")
            gate(recordings, other, 1.0, report=False)
            score(t124, recs, recordings, other, 1.0, f"  factor {factor}")
        print("grouping gap 0.7 s")
        gate(recordings, limits, 0.7, report=False)
        score(t124, recs, recordings, limits, 0.7, "  gap 0.7 s")
        recs_all, recordings_all = build(False)
        limits_all = thresholds(recordings_all, 0.5)
        print("all focal rows (no voice check)")
        gate(recordings_all, limits_all, 1.0, report=False)
        score(t124, recs_all, recordings_all, limits_all, 1.0, "  all focal rows")
        return
    quick, p, oe, high, augmented = score(t124, recs, recordings, limits, 1.0, "Primary", cases=args.cases)
    if args.cases:
        return
    print("T-124's analyse() on the augmented list:")
    t124.analyse(augmented, "Rerun with unmarked candidates as wearer codas")
    print(f"Decision: {decision(passed, quick, p, oe, high)}")


if __name__ == "__main__":
    main()
