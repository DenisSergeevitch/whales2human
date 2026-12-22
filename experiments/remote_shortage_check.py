"""Independent recount of experiments/remote-shortage-plan.md (T-1056).

Written from the frozen plan, T-465's frozen plan and result page and T-738's
plan alone, without the scorer. T-465's own_cycle.py is imported unchanged for
the intervals, risk sets, Cox fit, held-out gain, jackknife and rotations.

    P=<python with numpy, scipy, soundfile, xlrd>
    "$P" -I experiments/remote_shortage_check.py "$D" --test
    "$P" -I experiments/remote_shortage_check.py "$D" --gate
    "$P" -I experiments/remote_shortage_check.py "$D"

D holds Remote/ (33 CETI2x-*.xls and .WAV, checked against
paired-opening.sha256) and t465/own_cycle.py (SHA-256 checked below).
"""

import argparse
import hashlib
import importlib.util
import math
import re
import statistics
import sys
from bisect import bisect_right
from collections import Counter
from fractions import Fraction
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd
from scipy.signal import butter, hilbert, sosfiltfilt

OWN_CYCLE_SHA = "d73c77da9378a46945499b3e4249a9c9f0ff28e1b477ae43cbd198c5f4b0cf47"
MS = Fraction(1, 1000)
BAND = (2000, 24000)  # Hz, 4th-order Butterworth, zero phase
PULSE = (-2 * MS, 4 * MS)  # direct-pulse search around the annotated click
ENV = (-MS / 2, 8 * MS)  # envelope window around the direct pulse
LAGS = (Fraction(18, 10) * MS, 5 * MS)
AGREE_MS, MIN_AGREE, MIN_CLICKS = 0.05, 0.6, 4
GAP, MIN_VOICE, MAX_WIDTH, SEP, OWN, MIN_OWN = 0.04, 8, 0.035, 0.10, 0.05, 8
SPLIT_CLICKS, MAX_SPLIT = 6, 0.02
MIN_ENCOUNTERS = 3


def sha256(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def load_own_cycle(data):
    path = data / "t465" / "own_cycle.py"
    if sha256(path) != OWN_CYCLE_SHA:
        raise ValueError("t465/own_cycle.py: unexpected SHA-256")
    spec = importlib.util.spec_from_file_location("own_cycle", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def recordings(data):
    """Recording names after checking all 66 Remote files."""
    names = []
    for line in Path(__file__).with_name("paired-opening.sha256").read_text().splitlines():
        if not line.strip():
            continue
        h, name = line.split()
        if not name.startswith("Remote/"):
            continue
        if sha256(data / name) != h:
            raise ValueError(f"Unexpected input: {name}")
        if name.endswith(".xls"):
            names.append(name[len("Remote/") : -len(".xls")])
    if len(names) != 33:
        raise ValueError(f"expected 33 Remote worksheets, found {len(names)}")
    return sorted(names)


def encounter(name):
    return re.sub(r"[a-z]$", "", name)


# ---------------------------------------------------------------- worksheets


def parse_sheet(rows):
    """rows: cell values per worksheet row (floats for numbers). Returns codas,
    each (worksheet row, [click time strings]), by first click then row."""
    codas = []
    for r, cells in enumerate(rows):
        clicks = [repr(v) for v in cells if isinstance(v, float)]
        if len(clicks) >= 2:
            codas.append((r, clicks))
    return sorted(codas, key=lambda c: (Fraction(c[1][0]), c[0]))


def read_sheet(path):
    s = xlrd.open_workbook(str(path)).sheet_by_index(0)
    return parse_sheet([s.row_values(r) for r in range(s.nrows)])


# ---------------------------------------------------------------- instrument


def samples(t, fs):
    v = Fraction(t) * fs
    if v.denominator != 1:
        raise ValueError(f"time {t} is not on the sample grid at {fs} Hz")
    return int(v)


def band_passed(path):
    x, fs = sf.read(str(path), dtype="float64", always_2d=True)
    x = x.mean(axis=1)
    sos = butter(4, BAND, btype="bandpass", fs=fs, output="sos")
    return sosfiltfilt(sos, x), fs


def lag_range(fs):
    return math.ceil(LAGS[0] * fs), math.floor(LAGS[1] * fs)


def click_ac(x, fs, t):
    c = samples(t, fs)
    a, b = c + samples(PULSE[0], fs), c + samples(PULSE[1], fs)
    if a < 0 or b >= len(x):
        raise ValueError(f"click {t} s: pulse window outside the recording")
    p = a + int(np.argmax(np.abs(x[a : b + 1])))
    lo, hi = p + samples(ENV[0], fs), p + samples(ENV[1], fs)
    if lo < 0 or hi >= len(x):
        raise ValueError(f"click {t} s: envelope window outside the recording")
    env = np.abs(hilbert(x[lo : hi + 1]))
    env -= np.median(env)
    ac = np.correlate(env, env, "full")[len(env) - 1 :]
    return ac / ac[0]


def peak(ac, fs):
    """Highest local maximum at lags in 1.8-5.0 ms, parabola-refined, in ms."""
    k0, k1 = lag_range(fs)
    ks = [k for k in range(k0, k1 + 1) if ac[k] > ac[k - 1] and ac[k] >= ac[k + 1]]
    if not ks:
        return None
    k = max(ks, key=lambda j: ac[j])
    y0, y1, y2 = ac[k - 1], ac[k], ac[k + 1]
    return (k + 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2)) * 1000 / fs


def coda_ipi(acs, fs):
    """(IPI in ms or None, click agreement or None) from click autocorrelations."""
    ipi = peak(acs.mean(axis=0), fs)
    if ipi is None:
        return None, None
    k0, k1 = lag_range(fs)
    own = (k0 + np.argmax(acs[:, k0 : k1 + 1], axis=1)) * 1000 / fs
    return ipi, float(np.mean(np.abs(own - ipi) <= AGREE_MS))


def measure(x, fs, clicks):
    acs = np.array([click_ac(x, fs, t) for t in clicks])
    ipi, agree = coda_ipi(acs, fs)
    reliable = len(clicks) >= MIN_CLICKS and ipi is not None and agree >= MIN_AGREE
    halves = None
    if reliable and len(clicks) >= SPLIT_CLICKS:  # odd clicks (1st, 3rd, ...) vs even
        halves = (peak(acs[0::2].mean(axis=0), fs), peak(acs[1::2].mean(axis=0), fs))
    return {"ipi": ipi, "agree": agree, "reliable": reliable, "halves": halves}


# ---------------------------------------------------------------- identity


def voices(ipis):
    """Groups of sorted reliable IPIs split at gaps > 0.04 ms; (centre, width, n) of
    groups with at least 8 codas."""
    groups = []
    for v in sorted(ipis):
        if groups and v - groups[-1][-1] <= GAP:
            groups[-1].append(v)
        else:
            groups.append([v])
    out = []
    for g in groups:
        if len(g) >= MIN_VOICE:
            c = statistics.median(g)
            out.append((c, statistics.median(abs(v - c) for v in g), len(g)))
    return out


def listeners(ipis):
    vs = voices(ipis)
    return [
        c
        for i, (c, w, _) in enumerate(vs)
        if w <= MAX_WIDTH
        and all(abs(c2 - c) >= SEP for j, (c2, _, _) in enumerate(vs) if j != i)
        and sum(1 for v in ipis if abs(v - c) <= OWN) >= MIN_OWN
    ]


def role(coda, centre):
    if not coda["reliable"]:
        return "unknown"
    d = abs(coda["ipi"] - centre)
    return "own" if d <= OWN else "cue" if d >= SEP else "unknown"


# ---------------------------------------------------------------- timelines


def instrument(data, names):
    recs = []
    for name in names:
        x, fs = band_passed(data / "Remote" / f"{name}.WAV")
        codas = []
        for r, clicks in read_sheet(data / "Remote" / f"{name}.xls"):
            codas.append(dict(row=r, clicks=clicks, **measure(x, fs, clicks)))
        del x
        rel = [c["ipi"] for c in codas if c["reliable"]]
        recs.append(
            {
                "name": name,
                "enc": encounter(name),
                "codas": codas,
                "voices": voices(rel),
                "listeners": listeners(rel),
            }
        )
    return recs


def timelines(oc, recs):
    """T-465 rows per listener (tag = recording:Lk, k by ascending centre),
    unknown-coda starts per tag and tag -> encounter."""
    rows, unknown, tdate, roles = [], {}, {}, {}
    for rec in recs:
        for k, centre in enumerate(sorted(rec["listeners"]), 1):
            tag = f"{rec['name']}:L{k}"
            tdate[tag], unknown[tag] = rec["enc"], []
            cnt = Counter()
            for line, c in enumerate(rec["codas"], 1):
                kind = role(c, centre)
                cnt[kind] += 1
                start = oc.ticks(c["clicks"][0])
                if kind == "unknown":
                    unknown[tag].append(start)
                    continue
                gaps = [
                    str(Fraction(b) - Fraction(a)) for a, b in zip(c["clicks"], c["clicks"][1:])
                ]
                rows.append(
                    oc.make_row(
                        line,
                        tag,
                        len(c["clicks"]),
                        gaps,
                        start,
                        1 if kind == "own" else 0,
                        rec["enc"],
                        c["ipi"],
                    )
                )
            unknown[tag].sort()
            roles[tag] = (centre, cnt)
    return rows, unknown, tdate, roles


def censor_unknown(ivs, unknown, ctx):
    """Censor each retained silence at the first unknown coda start s with
    E < s < stop; returns censoring counts by reason."""
    why = Counter()
    for v in ivs:
        u = unknown[v["tag"]]
        k = bisect_right(u, v["E"])
        if k < len(u) and u[k] < v["E"] + v["L"]:
            v["L"], v["event"], v["target"] = u[k] - v["E"], False, None
            why["unknown coda"] += 1
        elif not v["event"]:
            end = ctx[v["tag"]]["clusters"][v["cl"]][1]
            why["cluster end" if v["E"] + v["L"] == end else "other"] += 1
    return why


def prepare(oc, data):
    recs = instrument(data, recordings(data))
    rows, unknown, tdate, roles = timelines(oc, recs)
    ivs, excl, ctx = oc.build(rows, tdate, flagged=set())
    cens = censor_unknown(ivs, unknown, ctx)
    rs = oc.risk_sets(ivs)
    oth = {t: oc.ends_index(c["group"]) for t, c in ctx.items()}
    own = {
        t: sorted(r["end"] for r in c["group"] if r["focal"] == 1 and r["complete"])
        for t, c in ctx.items()
    }
    return {
        "recs": recs,
        "rows": rows,
        "roles": roles,
        "ivs": ivs,
        "excl": excl,
        "ctx": ctx,
        "cens": cens,
        "rs": rs,
        "oth": oth,
        "own": own,
        "D": oc.design(ivs, rs, oth, own),
    }


def rotations(oc, P, R):
    """Per rotation: (cue count at events, rotated design)."""
    for rot in oc.rotation_shifts(P["ctx"], R):
        Dr = oc.design(P["ivs"], P["rs"], {t: sorted(rot[t].values()) for t in P["ctx"]}, P["own"])
        yield oc.observed(Dr), Dr


# ---------------------------------------------------------------- gate


def gate(oc, P, out=print):
    recs = P["recs"]
    out(
        f"codas (rows with >= 2 clicks): {sum(len(r['codas']) for r in recs)} "
        f"in {len(recs)} recordings; reliable "
        f"{sum(c['reliable'] for r in recs for c in r['codas'])}"
    )
    # 1. split-half precision
    diffs, skipped = [], 0
    out("== gate 1: instrument precision (reliable codas with >= 6 clicks, odd vs even clicks)")
    for r in recs:
        d = []
        for c in r["codas"]:
            if c["halves"] is None:
                continue
            a, b = c["halves"]
            if a is None or b is None:
                skipped += 1
            else:
                d.append(abs(a - b))
        diffs += d
        if d:
            out(
                f"   {r['name']}: codas {len(d)}, median |odd - even| {statistics.median(d):.4f} ms"
            )
    med = statistics.median(diffs) if diffs else math.inf
    g1 = med <= MAX_SPLIT
    out(
        f"gate 1: codas {len(diffs)} (a half without a peak: {skipped}); median |difference| "
        f"{med:.6f} ms; limit {MAX_SPLIT} -> {'PASS' if g1 else 'FAIL'}"
    )
    # 2. coverage
    out("== gate 2: coverage per recording (voices: centre/width/n; listeners: own, cue, unknown)")
    for r in recs:
        vs = ", ".join(f"{c:.4f}/{w:.4f}/{n}" for c, w, n in r["voices"]) or "-"
        out(
            f"   {r['name']} ({r['enc']}): codas {len(r['codas'])}, reliable "
            f"{sum(c['reliable'] for c in r['codas'])}, voices [{vs}]"
        )
        for tag, (centre, cnt) in P["roles"].items():
            if tag.split(":")[0] == r["name"]:
                out(
                    f"      {tag} centre {centre:.4f} ms: own {cnt['own']}, cue {cnt['cue']}, "
                    f"unknown {cnt['unknown']}"
                )
    tags = P["roles"]
    encs = sorted({r["enc"] for r in recs if r["listeners"]})
    g2 = len(encs) >= MIN_ENCOUNTERS
    tot = Counter()
    for _, cnt in tags.values():
        tot.update(cnt)
    out(
        f"gate 2: listeners {len(tags)} in {sum(bool(r['listeners']) for r in recs)} recordings, "
        f"{len(encs)} encounters {encs}; own {tot['own']}, cue {tot['cue']}, unknown "
        f"{tot['unknown']}; need >= {MIN_ENCOUNTERS} encounters -> {'PASS' if g2 else 'FAIL'}"
    )
    # 3. volume
    ivs, excl, cens = P["ivs"], P["excl"], P["cens"]
    n_ev = sum(v["event"] for v in ivs)
    out("== gate 3: volume")
    out(
        "candidate own codas: "
        + ", ".join(f"{k} {excl[k]}" for k in oc.REASONS if excl[k])
        + f"; sum {sum(excl.values())}"
    )
    out(
        f"silences {len(ivs)}, events {n_ev}, censored {len(ivs) - n_ev}: cluster end "
        f"{cens['cluster end']}, unknown coda {cens['unknown coda']}, other {cens['other']}"
    )
    e_rot = sum(c for c, _ in rotations(oc, P, oc.ROTATIONS)) / oc.ROTATIONS
    floor = n_ev >= 100 and e_rot >= 30
    out(
        f"E_rot {e_rot:.6f} ({oc.ROTATIONS} rotations); evidence floor (events >= 100, "
        f"E_rot >= 30): {'met' if floor else 'NOT met (evidence gap)'}"
    )
    out("gate 4 (S04 instrument check, reported only): not run by this recount")
    return g1 and g2


# ---------------------------------------------------------------- scored run


def verdict(n_ev, e_rot, beta, p_lower, p_upper, gain, per, beta_dom, enc_betas, ci_lo_hr):
    if n_ev < 100 or e_rot < 30:
        return "evidence gap"
    scored = [g for n, g in per.values() if n >= 10]
    half = bool(scored) and 2 * sum(1 for g in scored if g > 0) >= len(scored)
    if beta < 0 and p_lower <= 0.05 and gain > 0 and half and beta_dom < 0:
        return "supported"
    if (beta >= 0 and all(b >= 0 for b in enc_betas.values()) and ci_lo_hr > 0.70) or (
        beta > 0 and p_upper <= 0.05
    ):
        return "refuted"
    return "inconclusive"


def score(oc, P, R, out=print):
    D, FULL = P["D"], oc.FULL
    n_ev = len(D)
    beta = oc.fit(D, FULL)
    O, Eo = oc.observed(D), oc.e_own(D)
    rb, rc = [], []
    for c, Dr in rotations(oc, P, R):
        rb.append(oc.fit(Dr, FULL)[0])
        rc.append(c)
    e_rot = sum(rc) / R
    p_lower = (1 + sum(b <= beta[0] for b in rb)) / (1 + R)
    p_upper = (1 + sum(b >= beta[0] for b in rb)) / (1 + R)
    gain, per = oc.heldout(D)
    se, _ = oc.jackknife(D)
    lo, hi = math.exp(beta[0] - 1.96 * se), math.exp(beta[0] + 1.96 * se)
    dom = Counter(d for d, _, _ in D).most_common(1)[0][0]
    beta_dom = oc.fit([x for x in D if x[0] != dom], FULL)[0]
    encs = sorted({d for d, _, _ in D})
    enc_betas = {e: oc.fit([x for x in D if x[0] == e], FULL)[0] for e in encs}
    out(
        f"events {n_ev}; beta (cue, other activity, own activity) "
        + ", ".join(f"{b:.6f}" for b in beta)
        + f"; HR {math.exp(beta[0]):.6f}"
    )
    out(f"O {O}; E_own {Eo:.6f}; E_rot {e_rot:.6f}; p_lower {p_lower:.4f}; p_upper {p_upper:.4f}")
    out(f"held-out gain {gain:.8f} nats/event")
    out("-- per encounter: events, O, E_own, beta alone, held-out gain")
    for e in encs:
        sub = [x for x in D if x[0] == e]
        n, g = per[e]
        out(
            f"   {e}: {n}, {oc.observed(sub)}, {oc.e_own(sub):.6f}, {enc_betas[e]:.6f}, "
            f"{g:.8f}{'' if n >= 10 else ' (not scored)'}"
        )
    out(f"without dominant encounter {dom}: beta {beta_dom:.6f}")
    out(f"encounter jackknife SE {se:.6f}; HR 95% interval {lo:.6f} to {hi:.6f}")
    v = verdict(n_ev, e_rot, beta[0], p_lower, p_upper, gain, per, beta_dom, enc_betas, lo)
    out(f"VERDICT: {v}")
    return {"beta": beta[0], "verdict": v}


# ---------------------------------------------------------------- self-tests


def self_test(oc):
    # parser: >= 2 numeric clicks, order by first click then worksheet row
    got = parse_sheet([[1.5, 1.6, ""], [0.5, 0.7, 0.9], [2.0, "", ""], [0.5, 0.6, ""]])
    assert [r for r, _ in got] == [1, 3, 0] and got[0][1] == ["0.5", "0.7", "0.9"], got
    assert encounter("CETI23-203b") == encounter("CETI23-203c") == "CETI23-203"
    assert encounter("CETI22-027") == "CETI22-027"
    # IPI estimator on a synthetic train: pulses at 0, +3.2 and +6.4 ms
    fs, ipi_true = 96000, 3.2
    rng = np.random.default_rng(1)
    x = rng.normal(0, 1e-3, fs * 2)
    tt = np.arange(-48, 49) / fs
    burst = np.exp(-((tt / 4e-5) ** 2)) * np.cos(2 * np.pi * 12000 * tt)
    clicks = []
    for k, t in enumerate((0.2, 0.5, 0.75, 1.0, 1.3, 1.6)):
        p = int(t * fs) + 37
        for j, amp in enumerate((1.0, 0.5, 0.25)):
            q = p + round(j * ipi_true * fs / 1000)
            x[q - 48 : q + 49] += amp * burst
        clicks.append(repr(round(t + (k % 3) / 1000, 3)))  # annotation 0-2 ms after the pulse
    m = measure(x, fs, clicks)
    assert m["reliable"] and m["agree"] == 1.0 and abs(m["ipi"] - ipi_true) < 0.01, m
    assert all(abs(h - ipi_true) < 0.01 for h in m["halves"]), m
    # identity: two separated tight voices are listeners; a small group is not a voice
    ipis = (
        [3.0 + 0.002 * i for i in range(-5, 5)] + [3.5 + 0.001 * i for i in range(10)] + [3.07] * 3
    )
    assert [round(c, 4) for c in listeners(ipis)] == [2.999, 3.5045], listeners(ipis)
    assert listeners([3.0] * 10 + [3.08] * 10) == []  # voices closer than 0.10 ms
    assert listeners([3.0 + 0.02 * i for i in range(10)]) == []  # width 0.05 > 0.035
    rel = {"reliable": True}
    assert [role(dict(rel, ipi=v), 3.0) for v in (3.05, 3.06, 3.1, 2.9)] == [
        "own",
        "unknown",
        "cue",
        "cue",
    ]
    assert role({"reliable": False, "ipi": 3.0}, 3.0) == "unknown"
    # censoring at unknown codas: strictly inside follow-up only
    T = oc.ticks
    rows = [
        oc.make_row(1, "A", 2, ["1"], T("0"), 1, "e"),
        oc.make_row(2, "A", 2, ["1"], T("10"), 1, "e"),
        oc.make_row(3, "A", 2, ["1"], T("20"), 1, "e"),
        oc.make_row(4, "A", 2, ["1"], T("25"), 1, "e"),
        oc.make_row(5, "A", 2, ["0.5"], T("30"), 0, "e"),
    ]
    ivs, _why, ctx = oc.build(rows, {"A": "e"}, flagged=set())
    cens = censor_unknown(ivs, {"A": [T("5"), T("25"), T("27")]}, ctx)
    got = {v["line"]: (v["L"], v["event"]) for v in ivs}
    assert got[1] == (T("4"), False) and got[2] == (T("9"), True), got
    assert got[3] == (T("4"), True) and got[4] == (T("1"), False), got
    assert cens == Counter({"unknown coda": 2}), cens
    # verdict: floor, supported, refuted with every encounter beta >= 0
    per = {"a": (50, 0.1), "b": (40, -0.1)}
    assert verdict(99, 50, -1, 0.01, 0.99, 0.1, per, -1, {}, 0.5) == "evidence gap"
    assert verdict(200, 29.9, -1, 0.01, 0.99, 0.1, per, -1, {}, 0.5) == "evidence gap"
    assert verdict(200, 50, -1, 0.01, 0.99, 0.1, per, -1, {}, 0.5) == "supported"
    assert verdict(200, 50, -1, 0.01, 0.99, 0.1, per, 0.1, {}, 0.5) == "inconclusive"
    assert verdict(200, 50, 0.1, 0.9, 0.2, -0.1, per, 0.1, {"a": 0.1, "b": 0.0}, 0.8) == "refuted"
    assert (
        verdict(200, 50, 0.1, 0.9, 0.2, -0.1, per, 0.1, {"a": 0.1, "b": -0.1}, 0.8)
        == "inconclusive"
    )
    assert verdict(200, 50, 0.1, 0.9, 0.01, -0.1, per, 0.1, {"a": -1}, 0.5) == "refuted"
    # planted shortage through this pipeline gives beta < 0
    rows = []
    for k in range(4):
        rows += oc.synth_tag(f"T{k}", "short", 100 + k, f"e{k}")
    ivs, _, ctx = oc.build(rows, {f"T{k}": f"e{k}" for k in range(4)}, flagged=set())
    censor_unknown(ivs, {t: [] for t in ctx}, ctx)
    rs = oc.risk_sets(ivs)
    oth = {t: oc.ends_index(c["group"]) for t, c in ctx.items()}
    own = {t: sorted(r["end"] for r in c["group"] if r["focal"] == 1) for t, c in ctx.items()}
    P = {"ivs": ivs, "ctx": ctx, "rs": rs, "own": own, "D": oc.design(ivs, rs, oth, own)}
    assert score(oc, P, 9, out=lambda s: None)["beta"] < 0
    print("self-tests passed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data", help="input directory holding Remote/ and t465/")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--gate", action="store_true")
    a = ap.parse_args()
    data = Path(a.data)
    oc = load_own_cycle(data)
    if a.test:
        self_test(oc)
        return
    P = prepare(oc, data)
    ok = gate(oc, P)
    if a.gate:
        return
    if not ok:
        print("VERDICT: failed instrument")
        sys.exit(1)
    print("== scored run")
    score(oc, P, oc.ROTATIONS)


if __name__ == "__main__":
    main()
