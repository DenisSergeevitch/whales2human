"""Usage: python3 -I experiments/remote_shortage.py DATA_DIR [--gate | --test]

Does T-465's post-coda shortage transfer to the 33 CETI 2022-23 remote recordings (T-1056)? See
remote-shortage-plan.md. DATA_DIR holds Remote/*.xls and *.WAV (checked against paired-opening.sha256),
S04/*.xls and *.flac for the reported instrument check (inputs.sha256, sensor-shape.sha256,
may-audio.sha256) and t465/own_cycle.py from #465 at 82356744, checked by SHA-256 and imported unchanged.
Requires numpy, scipy, soundfile and xlrd 2.0.2. Nothing is written.

--test runs the self-tests (no recordings needed), --gate prints the outcome-free gate, and no flag
prints the gate and then scores.
"""

import argparse
import bisect
import hashlib
import itertools
import math
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd
from scipy.signal import butter, hilbert, sosfiltfilt

T465 = "d73c77da9378a46945499b3e4249a9c9f0ff28e1b477ae43cbd198c5f4b0cf47"
# Instrument (plan: "pulse interval per coda"); seconds unless named ms
BAND = (2000, 24000)
PULSE = (0.002, 0.004)  # direct pulse searched from -2 to +4 ms of the annotated click
ENV = (0.0005, 0.008)  # envelope from -0.5 to +8 ms of the direct pulse
LAG = (1.8e-3, 5.0e-3)
AGREE, MIN_AGREE, MIN_CLICKS = 0.05, 0.6, 4  # ms, share, clicks
# Identity rule (ms): voice gap and size, then listener width, own codas and own window; cue separation
GAP, MINV, SEP = 0.04, 8, 0.10
PRIMARY = (0.035, 8, 0.05)
STRICT = (0.02, 15, 0.03)
# Gate
PRECISION, SPLIT_CLICKS, MIN_ENCOUNTERS = 0.02, 6, 3
MERGE = 5  # reported encounter grouping: file numbers at most 5 apart
S04_CLIPS = (
    [("sw140a", c) for c in (2, 3, 15, 16)]
    + [("sw140b", c) for c in (11, 12, 13, 14, 25, 27)]
    + [("sw143a", c) for c in range(1, 10)]
)


def sha256(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def manifest(name):
    entries = Path(__file__).with_name(name).read_text().split()
    return dict(zip(entries[1::2], entries[0::2]))


def checked(path, digest):
    if sha256(path) != digest:
        raise SystemExit(f"SHA-256 mismatch for {path.parent.name}/{path.name}")
    return path


def load_t465(directory):
    checked(directory / "own_cycle.py", T465)
    sys.path.insert(0, str(directory))
    import own_cycle

    return own_cycle


def ratio(a, b):
    return f"{a / b:.6f}" if b else "undefined"


def median(values):
    return float(np.median(values))


# ---------------------------------------------------------------- instrument


def bandpass(y, rate):
    return sosfiltfilt(butter(4, BAND, btype="bandpass", fs=rate, output="sos"), y)


def prep(path):
    y, rate = sf.read(path, always_2d=True)
    return bandpass(y.mean(axis=1), rate), rate


def coda_ipi(y, rate, clicks):
    """(IPI in ms or None, click agreement, clicks used) for click times in seconds. A click whose
    windows leave the file is not used."""
    lo, hi = math.ceil(LAG[0] * rate), math.floor(LAG[1] * rate)
    p0, p1, e0, e1 = (round(x * rate) for x in (*PULSE, *ENV))
    acs, peaks = [], []
    for c in clicks:
        i = round(c * rate)
        if i - p0 - e0 < 0 or i + p1 + e1 >= len(y):
            continue
        k = i - p0 + int(np.argmax(np.abs(y[i - p0 : i + p1 + 1])))
        e = np.abs(hilbert(y[k - e0 : k + e1 + 1]))
        e -= np.median(e)
        ac = np.correlate(e, e, "full")[len(e) - 1 :][: hi + 2]
        if ac[0] <= 0:
            continue
        ac /= ac[0]
        acs.append(ac)
        peaks.append(lo + int(np.argmax(ac[lo : hi + 1])))
    if not acs:
        return None, 0.0, 0
    m = np.mean(acs, axis=0)
    local = [j for j in range(lo, hi + 1) if m[j] >= m[j - 1] and m[j] >= m[j + 1]]
    if not local:
        return None, 0.0, len(acs)
    j = max(local, key=lambda j: m[j])
    curve = m[j - 1] - 2 * m[j] + m[j + 1]
    ipi = (j + (0.5 * (m[j - 1] - m[j + 1]) / curve if curve else 0.0)) / rate * 1000
    agree = sum(abs(p / rate * 1000 - ipi) <= AGREE for p in peaks) / len(peaks)
    return ipi, agree, len(acs)


def coda(y, rate, seconds, **fields):
    """A coda with its IPI, reliability and odd/even-click IPIs (reliable codas with >= 6 clicks)."""
    ipi, agree, used = coda_ipi(y, rate, seconds)
    reliable = ipi is not None and len(seconds) >= MIN_CLICKS and agree >= MIN_AGREE
    halves = None
    if reliable and len(seconds) >= SPLIT_CLICKS:
        halves = (coda_ipi(y, rate, seconds[0::2])[0], coda_ipi(y, rate, seconds[1::2])[0])
    return dict(fields, n=len(seconds), ipi=ipi, agree=agree, used=used, reliable=reliable, halves=halves)


def recording(data, name, digests, first_line):
    """The codas of one remote recording, ordered by first click (ties by worksheet row)."""
    sheet = xlrd.open_workbook(checked(data / f"Remote/{name}.xls", digests[f"Remote/{name}.xls"])).sheet_by_index(0)
    raw = []
    for r in range(sheet.nrows):
        values = [v for v in sheet.row_values(r) if v != ""]
        if len(values) < 2:
            continue
        seconds = [float(v) for v in values]
        if any(b <= a for a, b in itertools.pairwise(seconds)):
            raise SystemExit(f"{name} row {r + 1}: click times not increasing")
        raw.append((seconds[0], r, seconds))
    y, rate = prep(checked(data / f"Remote/{name}.WAV", digests[f"Remote/{name}.WAV"]))
    out = []
    for k, (_, r, seconds) in enumerate(sorted(raw, key=lambda x: x[:2])):
        times = [round(Fraction(repr(s)), 12) for s in seconds]
        out.append(coda(y, rate, seconds, name=name, row=r + 1, line=first_line + k, times=times))
    return out


# ---------------------------------------------------------------- identity


def voices(ipis):
    """(centre, width, codas) of each gap group of at least MINV IPIs."""
    groups, cur = [], []
    for x in sorted(ipis):
        if cur and x - cur[-1] > GAP:
            groups.append(cur)
            cur = []
        cur.append(x)
    if cur:
        groups.append(cur)
    out = []
    for g in groups:
        if len(g) >= MINV:
            centre = median(g)
            out.append((centre, median([abs(x - centre) for x in g]), len(g)))
    return out


def listeners(codas, rule=PRIMARY):
    """(centre, width) of each listener of one recording."""
    tight, minl, near = rule
    ipis = [c["ipi"] for c in codas if c["reliable"]]
    vs = voices(ipis)
    out = []
    for k, (centre, width, _) in enumerate(vs):
        if (
            width <= tight
            and all(abs(o - centre) >= SEP for j, (o, _, _) in enumerate(vs) if j != k)
            and sum(abs(x - centre) <= near for x in ipis) >= minl
        ):
            out.append((centre, width))
    return out


def role(c, centre, near, unknown_cues=False):
    """'own', 'cue' or 'unknown' for listener centre. unknown_cues (reported only): an unknown coda
    with no IPI or at least SEP from the centre is a cue."""
    d = None if c["ipi"] is None else abs(c["ipi"] - centre)
    if c["reliable"]:
        if d <= near:
            return "own"
        if d >= SEP:
            return "cue"
    elif unknown_cues and (d is None or d >= SEP):
        return "cue"
    return "unknown"


def encounter(name):
    return re.sub(r"[a-z]$", "", name)


def merged(encounters):
    """Reported grouping: encounters of one year whose numbers are at most MERGE apart, chained."""
    groups = []
    for year, num in sorted(e.split("-") for e in encounters):
        if groups and groups[-1][0] == year and int(num) - int(groups[-1][-1]) <= MERGE:
            groups[-1].append(num)
        else:
            groups.append([year, num])
    return {f"{g[0]}-{n}": f"{g[0]}-{g[1]}" + (f"..{g[-1]}" if len(g) > 2 else "") for g in groups for n in g[1:]}


# ---------------------------------------------------------------- timelines and silences


def make(oc, c, tag, focal, enc):
    """One coda as a T-465 row on listener tag's timeline."""
    start = c["times"][0] * oc.U
    assert start.denominator == 1
    gaps = [str(b - a) for a, b in zip(c["times"], c["times"][1:])]
    return oc.make_row(c["line"], tag, c["n"], gaps, int(start), focal, enc)


def timelines(oc, recs, rule=PRIMARY, unknown_cues=False):
    """Rows of every listener's timeline, its encounter, the sorted starts of its unknown codas and
    (recording, tag, centre, width, role counts) per listener."""
    rows, tdate, unknown, found = [], {}, {}, []
    for name in sorted(recs):
        for centre, width in listeners(recs[name], rule):
            tag = f"{name} {centre:.3f}"
            tdate[tag], unknown[tag], n = encounter(name), [], Counter()
            for c in recs[name]:
                r = role(c, centre, rule[2], unknown_cues)
                n[r] += 1
                if r == "unknown":
                    unknown[tag].append(int(c["times"][0] * oc.U))
                else:
                    rows.append(make(oc, c, tag, int(r == "own"), tdate[tag]))
            unknown[tag].sort()
            found.append((name, tag, centre, width, n))
    return rows, tdate, unknown, found


def silences(oc, rows, tdate, unknown):
    """T-465's intervals without the duplicate rule; a retained silence from E to its stop is then
    censored at the first unknown start s with E < s < stop. Returns ivs, T-465 reasons, context and
    the cause of each censoring."""
    ivs, why, ctx = oc.build(rows, tdate, flagged=set())
    cause = Counter()
    for v in ivs:
        E, stop, starts = v["E"], v["E"] + v["L"], unknown[v["tag"]]
        k = bisect.bisect_right(starts, E)
        if k < len(starts) and starts[k] < stop:
            v.update(L=starts[k] - E, event=False, target=None)
            cause["unknown coda"] += 1
        elif not v["event"]:
            cause["cluster end" if stop == ctx[v["tag"]]["clusters"][v["cl"]][1] else "other"] += 1
    return ivs, why, ctx, cause


def clocks(oc, ctx):
    """Per listener: sorted ends of its cue codas and of its own codas."""
    oth = {t: oc.ends_index(c["group"]) for t, c in ctx.items()}
    own = {t: sorted(r["end"] for r in c["group"] if r["focal"] == 1 and r["complete"]) for t, c in ctx.items()}
    return oth, own


# ---------------------------------------------------------------- scoring (T-738's run, encounters for dates)


def jackknife(oc, ivs, build):
    """Delete-one-encounter jackknife SE of the cue coefficient, with T-465's formula. A deleted
    encounter's silences leave the data entirely, risk sets included, before the refit."""
    keys = sorted({v["date"] for v in ivs if v["event"]})
    bs = [oc.fit(build([v for v in ivs if v["date"] != k]), oc.FULL)[0] for k in keys]
    mean = sum(bs) / len(bs)
    return math.sqrt((len(bs) - 1) / len(bs) * sum((b - mean) ** 2 for b in bs))


def report(oc, name, ivs, build):
    D = build(ivs)
    beta = oc.fit(D, oc.FULL)[0]
    se = jackknife(oc, ivs, build)
    print(
        f"  {name}: silences {len(ivs)}, events {len(D)}, O {oc.observed(D)}, E_own {oc.e_own(D):.6f}, "
        f"beta {beta:.6f}, HR {math.exp(beta):.6f} (encounter jackknife {math.exp(beta - 1.96 * se):.6f} "
        f"to {math.exp(beta + 1.96 * se):.6f})"
    )


def verdict(n_ev, e_rot, beta, p_lower, p_upper, gain, per, beta_dom, per_enc, low):
    if n_ev < 100 or e_rot < 30:
        return "evidence gap"
    scored = [g for n, g in per.values() if n >= 10]
    if (
        beta < 0
        and p_lower <= 0.05
        and gain > 0
        and scored
        and 2 * sum(g > 0 for g in scored) >= len(scored)
        and beta_dom < 0
    ):
        return "supported"
    if (beta >= 0 and all(b >= 0 for b in per_enc.values()) and low > 0.70) or (beta > 0 and p_upper <= 0.05):
        return "refuted"
    return "inconclusive"


def decide(oc, ivs, D, build, e_rot, betas):
    """Verdict inputs on D, whose first field is the grouping; betas are the rotated cue betas."""
    beta = oc.fit(D, oc.FULL)
    gain, per = oc.heldout(D)
    se = jackknife(oc, ivs, build)
    lo, hi = math.exp(beta[0] - 1.96 * se), math.exp(beta[0] + 1.96 * se)
    groups = Counter(d for d, _, _ in D)
    per_enc = {g: oc.fit([x for x in D if x[0] == g], oc.FULL)[0] for g in sorted(groups)}
    dom = groups.most_common(1)[0][0]
    beta_dom = oc.fit([x for x in D if x[0] != dom], oc.FULL)[0]
    R = len(betas)
    p_lower = (1 + sum(b <= beta[0] for b in betas)) / (1 + R)
    p_upper = (1 + sum(b >= beta[0] for b in betas)) / (1 + R)
    print(
        "full fit beta (cue, other activity, own activity) = "
        + ", ".join(f"{b:.6f}" for b in beta)
        + f"; HR cue {math.exp(beta[0]):.6f}; encounter jackknife SE {se:.6f}, HR {lo:.6f} to {hi:.6f}"
    )
    print(f"without the encounter with the most events ({dom}, {groups[dom]} events): beta cue {beta_dom:.6f}")
    print(
        f"held-out gain {gain:.6f} nats/event; "
        + ", ".join(f"{d}: events {n}, gain {g:.6f}{'' if n >= 10 else ' (not scored)'}" for d, (n, g) in per.items())
    )
    print(
        f"rotations {R}: median rotated beta {sorted(betas)[R // 2]:.6f}, p_lower {p_lower:.4f}, p_upper {p_upper:.4f}"
    )
    return verdict(len(D), e_rot, beta[0], p_lower, p_upper, gain, per, beta_dom, per_enc, lo), per_enc


# ---------------------------------------------------------------- gate


def precision(recs):
    """Gate 1: |IPI(odd clicks) - IPI(even clicks)| per recording, and codas lacking a half."""
    out, missing = {}, 0
    for name, codas in recs.items():
        for c in codas:
            if c["halves"] is None:
                continue
            a, b = c["halves"]
            if a is None or b is None:
                missing += 1
            else:
                out.setdefault(name, []).append(abs(a - b))
    return out, missing


def s04_check(data):
    """Gate 4, reported only: the estimator on the 19 S04 sample clips against the worksheets' IPI."""
    xls = manifest("inputs.sha256") | {f"S04/{k}": v for k, v in manifest("sensor-shape.sha256").items()}
    flac = manifest("may-audio.sha256")
    res = []
    for tag, clip in S04_CLIPS:
        name = f"S04/{tag}_Coda_{clip}"
        sheet = xlrd.open_workbook(checked(data / f"{name}.xls", xls[f"{name}.xls"])).sheet_by_index(0)
        y, rate = prep(checked(data / f"{name}.flac", flac[f"{name}.flac"]))
        for r in range(1, sheet.nrows):
            seconds = [float(v) for v in sheet.row_values(r)[4:] if v != ""]
            if len(seconds) < 2:
                continue
            focal, ann = sheet.cell_value(r, 1), sheet.cell_value(r, 3)
            c = coda(y, rate, seconds, focal={1.0: 1, 0.0: 0}.get(focal), ann=None if ann == "" else float(ann))
            res.append(c)
    print(f"== Gate 4, reported and not a gate: the estimator on {len(S04_CLIPS)} S04 clips against `IPI [ms]`")
    for label, focal in (("wearer", 1), ("other", 0)):
        for sub, keep in (("all", lambda c: True), ("reliable", lambda c: c["reliable"])):
            d = np.array(
                [
                    abs(c["ann"] - c["ipi"])
                    for c in res
                    if c["focal"] == focal and keep(c) and c["ann"] is not None and c["ipi"] is not None
                ]
            )
            print(
                f"  {label} codas, {sub}: n {len(d)}, median |audio - sheet| {np.median(d):.4f} ms, "
                f"within 0.05 ms {np.mean(d <= 0.05):.3f}, within 0.10 ms {np.mean(d <= 0.10):.3f}"
            )
        h = [
            abs(a - b)
            for c in res
            if c["focal"] == focal and c["halves"]
            for a, b in [c["halves"]]
            if a is not None and b is not None
        ]
        print(
            f"  {label} codas, split-half (reliable, >= 6 clicks): n {len(h)}, median |odd - even| {median(h):.4f} ms"
        )
    print(f"  rows with no Focal label: {sum(c['focal'] is None for c in res)}; rows {len(res)}")


# ---------------------------------------------------------------- run


def load(data):
    digests = {k: v for k, v in manifest("paired-opening.sha256").items() if k.startswith("Remote/")}
    assert len(digests) == 66, len(digests)
    recs, line = {}, 1
    for name in sorted(k[7:-4] for k in digests if k.endswith(".xls")):
        recs[name] = recording(data, name, digests, line)
        line += len(recs[name])
    return recs


def run(oc, data, gate_only):
    recs = load(data)
    n_codas = sum(map(len, recs.values()))
    print(
        f"inputs: t465/own_cycle.py and the 66 Remote files match their SHA-256; worksheets {len(recs)}, "
        f"codas (rows with >= 2 clicks) {n_codas}, encounters {len({encounter(n) for n in recs})}"
    )
    print(
        f"codas with an IPI {sum(c['ipi'] is not None for v in recs.values() for c in v)}, reliable "
        f"(>= {MIN_CLICKS} clicks, click agreement >= {MIN_AGREE}) {sum(c['reliable'] for v in recs.values() for c in v)}"
    )

    diffs, missing = precision(recs)
    every = [d for v in diffs.values() for d in v]
    gate1 = bool(every) and median(every) <= PRECISION
    print(f"== Gate 1: instrument precision (reliable codas with >= {SPLIT_CLICKS} clicks, odd against even clicks)")
    for name in sorted(diffs):
        print(f"  {name}: codas {len(diffs[name])}, median |odd - even| {median(diffs[name]):.4f} ms")
    print(
        f"  all: codas {len(every)} ({missing} more lack an IPI on one half), median |odd - even| "
        f"{median(every):.4f} ms, within 0.02 ms {np.mean(np.array(every) <= 0.02):.3f}; "
        f"limit {PRECISION} ms: {'pass' if gate1 else 'FAIL'}"
    )

    rows, tdate, unknown, found = timelines(oc, recs)
    print("== Gate 2: coverage (identity rule per recording)")
    for name in sorted(recs):
        vs = voices([c["ipi"] for c in recs[name] if c["reliable"]])
        print(
            f"  {name}: codas {len(recs[name])}, reliable {sum(c['reliable'] for c in recs[name])}; voices "
            + (", ".join(f"{m:.3f} (n {k}, width {w:.4f})" for m, w, k in vs) or "none")
        )
        for n_, tag, centre, width, n in found:
            if n_ == name:
                print(
                    f"    listener {centre:.3f} (width {width:.4f}): own {n['own']}, cue {n['cue']}, unknown {n['unknown']}"
                )
    with_l = sorted({tdate[t] for _, t, *_ in found})
    gate2 = len(with_l) >= MIN_ENCOUNTERS
    print(
        f"  listeners {len(found)} in {len({n for n, *_ in found})} recordings; own {sum(x[4]['own'] for x in found)}, "
        f"cue {sum(x[4]['cue'] for x in found)}, unknown {sum(x[4]['unknown'] for x in found)}; "
        f"encounters with a listener {len(with_l)} ({', '.join(with_l)}); at least {MIN_ENCOUNTERS}: "
        f"{'pass' if gate2 else 'FAIL'}"
    )

    print("== Gate 3: volume")
    ivs, why, ctx, cause = silences(oc, rows, tdate, unknown)
    rs = oc.risk_sets(ivs)
    print("own codas: " + ", ".join(f"{k} {why[k]}" for k in oc.REASONS) + f"; sum {sum(why.values())}")
    print(
        f"silences {len(ivs)}, events {len(rs)}, censored {len(ivs) - len(rs)} ("
        + ", ".join(f"{k} {cause[k]}" for k in ("cluster end", "unknown coda", "other"))
        + f"); activity clusters {sum(len(c['clusters']) for c in ctx.values())}"
    )
    oth, own = clocks(oc, ctx)
    shifts = oc.rotation_shifts(ctx, oc.ROTATIONS)
    rot_z, betas = [0] * len(rs), []
    for rot in shifts:
        Dr = oc.design(ivs, rs, {t: sorted(rot[t].values()) for t in ctx}, own)
        rot_z = [a + X[pos][0] for a, (_, X, pos) in zip(rot_z, Dr)]
        if not gate_only:
            betas.append(oc.fit(Dr, oc.FULL)[0])
    R = len(shifts)
    e_rot = [z / R for z in rot_z]
    for name, key in (("encounter", "date"), ("listener", "tag")):
        print(f"-- by {name}: silences, events, E_rot")
        labels = [ivs[i][key] for i, _, _ in rs]
        for g in sorted({v[key] for v in ivs}):
            pick = [k for k, x in enumerate(labels) if x == g]
            print(f"   {g}: {sum(v[key] == g for v in ivs)}, {len(pick)}, {sum(e_rot[k] for k in pick):.6f}")
    E_rot = sum(e_rot)
    floor = len(rs) >= 100 and E_rot >= 30
    print(
        f"rotations {R}: E_rot {E_rot:.6f}; evidence floor (events >= 100, E_rot >= 30): {'met' if floor else 'not met'}"
    )
    s04_check(data)
    print(f"GATE: precision {'pass' if gate1 else 'FAIL'}, coverage {'pass' if gate2 else 'FAIL'}")
    if not (gate1 and gate2):
        print("VERDICT: failed instrument")
        return
    if gate_only:
        return

    def build(iv, lo_cue=0):
        return oc.design(iv, oc.risk_sets(iv), oth, own, lo_cue=lo_cue)

    D = build(ivs)
    O, E_own = oc.observed(D), oc.e_own(D)
    print("== Primary")
    print(f"O {O}; E_own {E_own:.6f} (O/E_own {ratio(O, E_own)}); E_rot {E_rot:.6f} (O/E_rot {ratio(O, E_rot)})")
    v, per_enc = decide(oc, ivs, D, build, E_rot, betas)
    print(f"VERDICT: {v}")

    print("-- reported, never in the verdict")
    print("per encounter: events, O, E_own, beta cue")
    for g, b in per_enc.items():
        sub = [x for x in D if x[0] == g]
        print(f"   {g}: {len(sub)}, {oc.observed(sub)}, {oc.e_own(sub):.6f}, {b:.6f}")
    report(oc, "cue window (0.25, 2]", ivs, lambda iv: build(iv, lo_cue=oc.CUE // 8))
    for name, rule, cues in (
        (f"strict identity (width <= {STRICT[0]}, >= {STRICT[1]} own, own within {STRICT[2]} ms)", STRICT, False),
        ("unknown codas with no IPI or >= 0.10 ms from the centre as cues", PRIMARY, True),
    ):
        rows_x, tdate_x, unknown_x, found_x = timelines(oc, recs, rule, cues)
        ivs_x, _, ctx_x, cause_x = silences(oc, rows_x, tdate_x, unknown_x)
        oth_x, own_x = clocks(oc, ctx_x)
        print(
            f"  {name}: listeners {len(found_x)} in {len({tdate_x[t] for _, t, *_ in found_x})} encounters; own "
            f"{sum(x[4]['own'] for x in found_x)}, cue {sum(x[4]['cue'] for x in found_x)}, unknown "
            f"{sum(x[4]['unknown'] for x in found_x)}; censored: "
            + ", ".join(f"{k} {cause_x[k]}" for k in ("cluster end", "unknown coda", "other"))
        )
        report(oc, name, ivs_x, lambda iv, o=oth_x, w=own_x: oc.design(iv, oc.risk_sets(iv), o, w))
    group = merged(sorted(set(tdate.values())))
    print(f"  encounter grouping (numbers at most {MERGE} apart): " + ", ".join(sorted(set(group.values()))))
    ivs_m = [dict(v, date=group[v["date"]]) for v in ivs]
    v_m, per_m = decide(oc, ivs_m, build(ivs_m), build, E_rot, betas)
    print("  beta cue per group: " + ", ".join(f"{g} {b:.6f}" for g, b in per_m.items()))
    print(f"  verdict under this grouping: {v_m}")


# ---------------------------------------------------------------- self-tests


def synth_train(rate, ipi_ms, clicks, rng):
    """Clicks of three pulses each, ipi_ms apart, as Gaussian-windowed 10 kHz tones at exact times."""
    t = np.arange(round((clicks[-1] + 0.05) * rate)) / rate
    y = rng.normal(0, 0.002, len(t))
    for c in clicks:
        for k, amp in enumerate((1.0, 0.5, 0.25)):
            u = t - (c + k * ipi_ms / 1000)
            near = np.abs(u) < 0.001
            y[near] += amp * np.exp(-((u[near] / 1e-4) ** 2)) * np.sin(2 * np.pi * 10000 * u[near])
    return bandpass(y, rate)


def synth_coda(line, name, start, clicks, ipi, reliable=True):
    times = [round(Fraction(start + k * clicks[1]), 4) for k in range(clicks[0])]
    return {"name": name, "row": line, "line": line, "times": times, "n": clicks[0], "ipi": ipi, "reliable": reliable}


def synth_world(name, mode, seed, first_line, n=160):
    """One recording, as T-465's synth_tag: other whales (IPIs spread over 3.5-5.0 ms, so no listener) at
    random, a listener (IPI 3.0 ms) every ~1-10 s. 'withhold': the listener starts no coda within 2 s
    after another coda ends; 'ignore': its starts do not depend on others."""
    rng = np.random.default_rng(seed)
    codas, t, others = [], 10.0, []
    for _ in range(n):
        t += rng.uniform(0.5, 8.0)
        others.append(round(t, 4))
    ends = sorted(s + 0.6 for s in others)
    for j, s in enumerate(others):
        codas.append(synth_coda(0, name, s, (4, 0.2), 3.5 + 1.5 * j / n))
    t = 10.0
    while t < others[-1]:
        s = t + 1.0 + rng.exponential(3.0)
        if mode == "withhold":
            k = bisect.bisect_right(ends, s) - 1
            while k >= 0 and s - ends[k] <= 2.0:
                s = ends[k] + 2.0 + rng.uniform(0.01, 1.0)
                k = bisect.bisect_right(ends, s) - 1
        s = round(s, 4)
        codas.append(synth_coda(0, name, s, (5, 0.25), 3.0 + rng.uniform(-0.005, 0.005)))
        t = s + 1.0
    codas.sort(key=lambda c: c["times"][0])
    for k, c in enumerate(codas):
        c["line"] = c["row"] = first_line + k
    return codas


def self_test(oc):
    oc.self_test()
    # IPI: a multipulse click train with a known pulse interval; a click too close to the file start is not used
    rng = np.random.default_rng(1056)
    for ipi in (2.1234, 3.2468, 4.4321):
        clicks = [0.0003, 0.1, 0.35, 0.6, 0.8]
        y = synth_train(96000, ipi, clicks, rng)
        jitter = [c + d for c, d in zip(clicks, (0.0, 0.001, -0.0015, -0.003, 0.0))]
        est, agree, used = coda_ipi(y, 96000, jitter)
        assert abs(est - ipi) < 0.005 and agree == 1.0 and used == 4, (ipi, est, agree, used)
        c = coda(y, 96000, jitter)
        assert c["reliable"] and c["halves"] is None
    # identity rule on hand-made IPI lists (ms)
    A = [3.00 + 0.002 * k for k in range(-5, 5)]  # tight, far from all: listener
    B = [3.40 + 0.03 * k for k in range(8)]  # voice of width 0.06: no listener, still a voice
    C = [3.80 + 0.001 * k for k in range(8)] + [3.87 + 0.001 * k for k in range(8)]  # two voices 0.07 apart
    E = [2.50, 2.51, 2.52, 2.53, 2.54, 2.57, 2.60, 2.63]  # width 0.03 but only 6 within 0.05
    F = [4.30 + 0.001 * k for k in range(7)]  # 7 codas: not a voice
    assert [round(m, 4) for m, _, _ in voices(A + B + C + E + F)] == [2.535, 2.999, 3.505, 3.8035, 3.8735]
    codas = [{"ipi": x, "reliable": True} for x in A + B + C + E + F]
    extra = [{"ipi": 3.01, "reliable": False}, {"ipi": None, "reliable": False}, {"ipi": 2.85, "reliable": False}]
    extra += [{"ipi": 3.07, "reliable": True}, {"ipi": 3.10, "reliable": True}]
    ((centre, width),) = listeners(codas + extra)
    assert abs(centre - 2.999) < 1e-9 and abs(width - 0.005) < 1e-9
    assert all(role(c, centre, PRIMARY[2]) == "own" for c in codas[:10])
    assert [role(c, centre, PRIMARY[2]) for c in extra] == ["unknown", "unknown", "unknown", "unknown", "cue"]
    assert [role(c, centre, PRIMARY[2], True) for c in extra] == ["unknown", "cue", "cue", "unknown", "cue"]
    assert listeners(codas + extra, STRICT) == []  # 10 own codas < 15
    assert listeners([{"ipi": x, "reliable": True} for x in A[:7]] + [{"ipi": 3.0, "reliable": False}] * 3) == []
    # encounters and the reported grouping
    assert encounter("CETI23-203b") == encounter("CETI23-203c") == "CETI23-203"
    g = merged(
        [
            "CETI22-027",
            "CETI23-037",
            "CETI23-038",
            "CETI23-104",
            "CETI23-109",
            "CETI23-116",
            "CETI23-221",
            "CETI23-225",
            "CETI23-232",
        ]
    )
    assert g["CETI23-109"] == g["CETI23-104"] == "CETI23-104..109" and g["CETI23-116"] == "CETI23-116"
    assert g["CETI23-225"] == "CETI23-221..225" and g["CETI22-027"] == "CETI22-027", g
    # censoring at an unknown coda start: only E < s < stop
    for s, L, event in ((5, 4.4, False), (0.6, 9.4, True), (0.3, 9.4, True), (10, 9.4, True)):
        cs = [
            synth_coda(1, "T", 0, (4, 0.2), 3.0),
            synth_coda(2, "T", 10, (4, 0.2), 3.0),
            synth_coda(3, "T", s, (3, 0.1), 3.07),
        ]
        cs += [synth_coda(4 + k, "T", 20 + k, (4, 0.2), 3.0) for k in range(6)]
        rows, tdate, unknown, found = timelines(oc, {"T": cs})
        assert [x[4]["unknown"] for x in found] == [1]
        ivs, _, _, cause = silences(oc, rows, tdate, unknown)
        v = ivs[0]
        assert v["E"] == int(Fraction("0.6") * oc.U) and v["L"] == int(Fraction(str(L)) * oc.U), (s, v)
        assert v["event"] is event and cause["unknown coda"] == (not event)
    # a listener that withholds starts for 2 s after other codas end, and one that ignores them
    for mode in ("withhold", "ignore"):
        recs, line = {}, 1
        for k in range(6):
            name = f"SYN-{100 + 10 * k}"
            recs[name] = synth_world(name, mode, 1056 + k, line)
            line += len(recs[name])
        rows, tdate, unknown, found = timelines(oc, recs)
        assert len(found) == 6
        ivs, _, ctx, _ = silences(oc, rows, tdate, unknown)
        oth, own = clocks(oc, ctx)
        D = oc.design(ivs, oc.risk_sets(ivs), oth, own)
        beta = oc.fit(D, oc.FULL)[0]
        print(f"  synthetic {mode}: events {len(D)}, O {oc.observed(D)}, E_own {oc.e_own(D):.2f}, beta {beta:.3f}")
        assert beta < -1.0 if mode == "withhold" else abs(beta) < 0.3, (mode, beta)
    assert verdict(500, 100, -1.0, 0.01, 0.99, 0.1, {"a": (50, 0.1)}, -1.0, {"a": -1.0}, 0.2) == "supported"
    assert verdict(500, 100, 0.2, 0.9, 0.2, -0.1, {"a": (50, -0.1)}, 0.2, {"a": 0.1, "b": 0.3}, 0.8) == "refuted"
    assert verdict(500, 100, 0.2, 0.9, 0.2, -0.1, {"a": (50, -0.1)}, 0.2, {"a": -0.1, "b": 0.3}, 0.8) == "inconclusive"
    assert verdict(99, 100, -1.0, 0.01, 0.99, 0.1, {"a": (50, 0.1)}, -1.0, {"a": -1.0}, 0.2) == "evidence gap"
    print("self-tests passed")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("data_dir", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--gate", action="store_true")
    mode.add_argument("--test", action="store_true")
    args = parser.parse_args()
    oc = load_t465(args.data_dir / "t465")
    if args.test:
        return self_test(oc)
    run(oc, args.data_dir, args.gate)


if __name__ == "__main__":
    main()
