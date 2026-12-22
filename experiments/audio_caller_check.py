"""Usage: python3 -I experiments/audio_caller_check.py DATA_DIR [--gate | --test]

Does the 2018 own-cycle residual survive T-465's caller check when pulse intervals (IPIs) come from
the audio (T-1059)? See audio-caller-check-plan.md. DATA_DIR holds S04/*.xls and *.flac (checked
against may-audio.sha256 beside this script), t738/own_cycle_2018.py from #738 at b9d73c0a with its
inputs.sha256 and sensor-shape.sha256 (which must equal the copies beside this script),
t465/own_cycle.py from #465 at 82356744 and t1056/remote_shortage.py from #1056 at 8dc0d7c4. The
three scripts are checked by SHA-256 and imported unchanged. Requires numpy, scipy, soundfile and
xlrd 2.0.2. Nothing is written.

--test runs the self-tests (no recordings needed), --gate prints counts only (no O, E_own or hazard
ratio), and no flag prints the gate and then scores.
"""

import argparse
import contextlib
import hashlib
import importlib
import io
import re
import sys
from fractions import Fraction
from pathlib import Path

import xlrd

T738 = "75e566c9cd4b2ee61118f2e02ac6e619225fac440a267e91699d3b48705caf1c"
T1056 = "6ebd0ee5aa34e883220f21708a5fb6c9b1c3f464f3d26236dfc87cc9a7e323a3"
NEAR = Fraction(1, 10)  # ms, T-465's caller check
BANDS = (Fraction(1, 20), Fraction(3, 20))  # ms, reported only
WHICH = (0, 1, 2)  # cue, other activity, own activity: T-738's caller-check variant
# T-738's recorded worksheet-IPI caller check, reproduced as a built-in check
T738_CHECK = (20, "27.50", "0.644", "0.510", "0.814")
REPORT = re.compile(
    r"O (\d+), E_own ([\d.]+), HR ([\d.]+) \(clip jackknife ([\d.]+) to ([\d.]+)\)"
)
m = oc = rs = None  # T-738's scorer, T-465's model, T-1056's estimator


def sha256(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def manifest(path):
    entries = path.read_text().split()
    return dict(zip(entries[1::2], entries[0::2]))


def pinned(directory, name, digest):
    if sha256(directory / f"{name}.py") != digest:
        raise SystemExit(f"SHA-256 mismatch for {directory.name}/{name}.py")
    sys.path.insert(0, str(directory))
    return importlib.import_module(name)


def load(data):
    global m, oc, rs
    m = pinned(data / "t738", "own_cycle_2018", T738)
    for name in ("inputs.sha256", "sensor-shape.sha256"):
        if (data / "t738" / name).read_bytes() != Path(__file__).with_name(
            name
        ).read_bytes():
            raise SystemExit(f"t738/{name} differs from experiments/{name}")
    oc = m.load_t465(data / "t465")
    rs = pinned(data / "t1056", "remote_shortage", T1056)


# ---------------------------------------------------------------- inputs


def cohort(data):
    """T-738's cohort exactly as its run() builds it."""
    rows, sample, clip_of = m.worksheets(oc, data / "S04")
    flagged = oc.flag_duplicates(rows, m.DATES)
    ivs, _, ctx = oc.build(sample, m.DATES, flagged, censor_flags=True)
    n_ev = len(oc.risk_sets(ivs))
    print(f"intervals {len(ivs)}, events {n_ev} (T-738's cohort)")
    assert (len(ivs), n_ev) == (244, 234)
    oth = {t: oc.ends_index(c["group"]) for t, c in ctx.items()}
    own = {
        t: sorted(
            r["end"]
            for r in c["group"]
            if r["focal"] == 1 and r["complete"] and r["line"] not in flagged
        )
        for t, c in ctx.items()
    }
    return sample, clip_of, ivs, ctx, oth, own


def audio(s04, sample, clip_of):
    """{row line: audio IPI in ms if reliable, else None} for the sample rows: T-1056's estimator and
    reliability rule on the worksheet click times, the FLAC's offset 0."""
    digests = manifest(Path(__file__).with_name("may-audio.sha256"))
    out = {}
    for tag, clip in m.CLIPS:
        name = f"{tag}_Coda_{clip}"
        if sha256(s04 / f"{name}.flac") != digests[f"S04/{name}.flac"]:
            raise SystemExit(f"SHA-256 mismatch for {name}.flac")
        y, rate = rs.prep(s04 / f"{name}.flac")
        sheet = xlrd.open_workbook(s04 / f"{name}.xls").sheet_by_index(
            0
        )  # checked by T-738's worksheets()
        clicks = [
            [float(v) for v in sheet.row_values(r)[4:] if v != ""]
            for r in range(1, sheet.nrows)
        ]
        clicks = [s for s in clicks if len(s) >= 2]
        rows = [r for r in sample if clip_of[r["line"]] == (tag, clip)]
        assert len(rows) == len(clicks), name
        for r, seconds in zip(rows, clicks):
            assert r["start"] == (
                round(Fraction(repr(seconds[0])), 12) + clip * m.SHIFT
            ) * oc.U and r["n"] == len(seconds)
            c = rs.coda(y, rate, seconds)
            out[r["line"]] = c["ipi"] if c["reliable"] else None
    return out


# ---------------------------------------------------------------- caller check


def signatures(group, clip_of, ipi):
    """Per clip of a tag: (median IPI of the wearer rows in the tag's other sample clips, if at least
    10, else None; their number), as T-738's far_ends takes the worksheet IPI."""
    wear = [
        (clip_of[r["line"]], ipi[r["line"]])
        for r in group
        if r["focal"] == 1 and ipi[r["line"]] is not None
    ]
    out = {}
    for k in {clip_of[r["line"]] for r in group}:
        v = [x for c, x in wear if c != k]
        out[k] = (m.median(v) if len(v) >= 10 else None, len(v))
    return out


def near(ctx, clip_of, ipi, band=NEAR):
    """Per tag, the complete other rows with an IPI within band of their clip's wearer signature."""
    out = {}
    for tag, c in ctx.items():
        sig = signatures(c["group"], clip_of, ipi)
        out[tag] = {
            r["line"]
            for r in c["group"]
            if r["focal"] == 0
            and r["complete"]
            and (s := sig[clip_of[r["line"]]][0]) is not None
            and ipi[r["line"]] is not None
            and abs(ipi[r["line"]] - s) <= band
        }
    return out


def far(ctx, drop):
    """Per tag, sorted ends of the complete other rows not in drop."""
    return {
        t: sorted(
            r["end"]
            for r in c["group"]
            if r["focal"] == 0 and r["complete"] and r["line"] not in drop[t]
        )
        for t, c in ctx.items()
    }


def gate(ctx, clip_of, sound, sheet):
    """Counts only. Returns the audio and worksheet IPI-near sets."""
    a, w = near(ctx, clip_of, sound), near(ctx, clip_of, sheet)
    with contextlib.redirect_stdout(io.StringIO()):
        t738 = m.far_ends(oc, ctx, clip_of)
    assert (
        far(ctx, w) == t738
    )  # the mirror reproduces T-738's far_ends on the worksheet IPI
    print(
        "== Gate: counts before scoring (band 0.10 ms; signature from the tag's other sample clips, >= 10 codas)"
    )
    tot = [0] * 9

    def line(label, n):
        print(
            f"  {label}: complete other codas {n[0]}, with a reliable audio IPI {n[1]}; IPI-near by audio {n[2]}, "
            f"by worksheet {n[3]}, by both {n[4]}; wearer rows {n[5]}, with a reliable audio IPI {n[6]}, "
            f"of them with a signature {n[7]}, more than 0.10 ms from it {n[8]}"
        )

    for tag in sorted(ctx):
        group = ctx[tag]["group"]
        comp = [r for r in group if r["focal"] == 0 and r["complete"]]
        sig = signatures(group, clip_of, sound)
        wear = [r for r in group if r["focal"] == 1]
        scored = [
            r
            for r in wear
            if sound[r["line"]] is not None and sig[clip_of[r["line"]]][0] is not None
        ]
        stray = sum(
            abs(sound[r["line"]] - sig[clip_of[r["line"]]][0]) > NEAR for r in scored
        )
        n = (
            len(comp),
            sum(sound[r["line"]] is not None for r in comp),
            len(a[tag]),
            len(w[tag]),
            len(a[tag] & w[tag]),
            len(wear),
            sum(sound[r["line"]] is not None for r in wear),
            len(scored),
            stray,
        )
        tot = [x + y for x, y in zip(tot, n)]
        line(tag, n)
        ws = signatures(group, clip_of, sheet)
        for k in sorted(sig, key=lambda k: k[1]):
            s, v = sig[k], ws[k]
            print(
                f"    {tag}_Coda_{k[1]}: audio signature "
                f"{'none' if s[0] is None else f'{s[0]:.4f} ms'} from {s[1]} codas; worksheet signature "
                f"{'none' if v[0] is None else f'{float(v[0]):.4f} ms'} from {v[1]} codas"
            )
    line("all", tot)
    # T-738: 99 of 241 complete other codas are IPI-near by worksheet
    assert (tot[3], tot[0]) == (99, 241)
    return a, w


# ---------------------------------------------------------------- scoring


def cue_model(ctx, oth, own, drop):
    """T-738's 'IPI-near other codas removed from the cue': cue from the ends not in drop, base unchanged."""
    ends = far(ctx, drop)

    def fn(tag, t, e):
        return (1 if oc.count_in(ends[tag], t - oc.CUE, t) else 0), *oc.covariates(
            t, oth[tag], own[tag]
        )[1:]

    return lambda iv: oc.diag_design(iv, oc.risk_sets(iv), fn)


def show(name, ivs, clip_of, build):
    """T-738's report(), printed as it prints; returns (O, E_own, HR, low, high) as printed (6 decimals)."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        m.report(oc, name, ivs, clip_of, build, WHICH)
    print(buf.getvalue(), end="")
    return parse(buf.getvalue())


def parse(text):
    o, *rest = REPORT.search(text).groups()
    return int(o), *rest


def reading(hr, high):
    """The plan's reading. HR in [0.90, 1) meets 'erased' and one other condition: 'erased' wins."""
    if hr >= 0.90:
        return "erased"
    return "survives" if high < 1 else "weakened"


def p_lower(ctx, ivs, oth, own, drop, build, rotations):
    """Rotation p_lower of the cue coefficient: T-465's 499 rotations of the far ends (the drop set
    and the base covariates held as observed)."""
    pts = [
        (ivs[i]["date"], ivs[i]["tag"], [ivs[j]["E"] + e for j in R], R.index(i))
        for i, R, e in oc.risk_sets(ivs)
    ]
    base = [
        [oc.covariates(t, oth[tag], own[tag])[1:] for t in ts] for _, tag, ts, _ in pts
    ]

    def design(ends):
        return [
            (
                d,
                [
                    (1 if oc.count_in(ends[tag], t - oc.CUE, t) else 0, *x)
                    for t, x in zip(ts, b)
                ],
                pos,
            )
            for (d, tag, ts, pos), b in zip(pts, base)
        ]

    D = design(far(ctx, drop))
    assert D == build(ivs)
    beta = oc.fit(D, WHICH)[0]
    betas = [
        oc.fit(
            design(
                {
                    t: sorted(x for line, x in rot[t].items() if line not in drop[t])
                    for t in ctx
                }
            ),
            WHICH,
        )[0]
        for rot in oc.rotation_shifts(ctx, rotations)
    ]
    R = len(betas)
    return beta, sorted(betas)[R // 2], (1 + sum(b <= beta for b in betas)) / (1 + R), R


def score(ctx, clip_of, ivs, oth, own, sound, a, w):
    print(
        "== Primary: audio IPI-near other codas removed from the cue (T-738's variant, clip jackknife)"
    )
    build = cue_model(ctx, oth, own, a)
    _, _, hr, _, high = show(
        "IPI-near other codas removed from the cue, audio IPI", ivs, clip_of, build
    )
    print(f"READING: {reading(float(hr), float(high))}")
    print("== Beside it: T-738's worksheet-IPI caller check, same cohort")
    ws = show(
        "IPI-near other codas removed from the cue, worksheet IPI",
        ivs,
        clip_of,
        cue_model(ctx, oth, own, w),
    )
    assert (
        ws[0],
        *(f"{float(x):.{d}f}" for x, d in zip(ws[1:], (2, 3, 3, 3))),
    ) == T738_CHECK, ws
    print(
        f"  reproduces T-738's recorded O 20, E_own 27.50, HR 0.644 (0.510-0.814): yes; "
        f"same reading rule: {reading(float(ws[2]), float(ws[4]))}"
    )
    print("-- reported, never in the reading")
    for band in BANDS:
        show(
            f"audio band {float(band):.2f} ms",
            ivs,
            clip_of,
            cue_model(ctx, oth, own, near(ctx, clip_of, sound, band)),
        )
    unrel = {
        t: a[t]
        | {
            r["line"]
            for r in c["group"]
            if r["focal"] == 0 and r["complete"] and sound[r["line"]] is None
        }
        for t, c in ctx.items()
    }
    print(
        f"  removed with the unreliable: {sum(map(len, unrel.values()))} complete other codas"
    )
    show(
        "audio IPI-near and unreliable other codas removed",
        ivs,
        clip_of,
        cue_model(ctx, oth, own, unrel),
    )
    beta, med, p, R = p_lower(ctx, ivs, oth, own, a, build, oc.ROTATIONS)
    print(
        f"  primary rotations {R}: beta cue {beta:.6f}, median rotated beta {med:.6f}, p_lower {p:.4f}"
    )


def run(data, gate_only):
    sample, clip_of, ivs, ctx, oth, own = cohort(data)
    sound = audio(data / "S04", sample, clip_of)
    sheet = {r["line"]: r["ipi"] for r in sample}
    other = [r for r in sample if r["focal"] == 0]
    print(
        f"sample rows {len(sample)}: reliable audio IPI on {sum(v is not None for v in sound.values())} "
        f"({sum(sound[r['line']] is not None for r in other)} of {len(other)} other rows)"
    )
    a, w = gate(ctx, clip_of, sound, sheet)
    if not gate_only:
        score(ctx, clip_of, ivs, oth, own, sound, a, w)


# ---------------------------------------------------------------- self-tests


def self_test():
    m.self_test(oc)  # T-738's --test, T-465's self-tests included
    # T-1056's estimator at the S04 rate: known IPI recovered; fewer than 4 clicks is not reliable
    import numpy as np

    rng = np.random.default_rng(1059)
    clicks = [0.01, 0.2, 0.45, 0.7, 0.9]
    for ipi in (3.1234, 3.9876):
        y = rs.synth_train(60000, ipi, clicks, rng)
        c = rs.coda(y, 60000, clicks)
        assert c["reliable"] and abs(c["ipi"] - ipi) < 0.01, (ipi, c)
        assert not rs.coda(y, 60000, clicks[:3])["reliable"]
    # caller check on synthetic rows: the signature leaves the coda's own clip out, needs 10 wearer
    # codas, 0.10 ms is near, no IPI and incomplete rows are never near; equals T-738's far_ends
    rows, clip_of = [], {}

    def add(tag, clip, focal, ipi, t, gaps=(Fraction(1, 5), Fraction(1, 5))):
        times = [Fraction(t)]
        for g in gaps:
            times.append(times[-1] + g)
        r = m.make(
            oc,
            len(rows) + 1,
            tag,
            clip,
            times,
            focal,
            None if ipi is None else Fraction(ipi),
        )
        rows.append(r)
        clip_of[r["line"]] = (tag, clip)
        return r["line"]

    for k in range(10):
        add("sw140a", 2, 1, "3.00", 10 + 3 * k)
        add("sw140a", 3, 1, "3.50", 10 + 3 * k)
        add("sw143a", 1, 1, "3.00", 10 + 3 * k)
    add("sw140a", 15, 1, "9.00", 10)
    add("sw140a", 15, 1, "9.00", 13)
    edge = add(
        "sw140a", 15, 0, "3.35", 20
    )  # signature (3.00 x 10, 3.50 x 10) -> 3.25; exactly 0.10
    add("sw140a", 15, 0, "3.36", 30)
    add("sw140a", 15, 0, None, 40)
    add(
        "sw140a", 15, 0, "3.25", 50, gaps=(Fraction(1, 5), Fraction(-1, 10))
    )  # incomplete
    own_out = add(
        "sw140a", 3, 0, "3.00", 200
    )  # clips 2 and 15 -> 3.00; with clip 3 it would be 3.50
    add("sw140a", 2, 0, "3.00", 200)  # clips 3 and 15 -> 3.50
    add(
        "sw143a", 2, 0, "3.00", 200
    )  # only 10 wearer codas, all in clip 1 -> signature 3.00
    add("sw143a", 1, 0, "3.00", 300)  # its own clip holds all 10 -> no signature, kept
    ctx = {
        t: {"group": [r for r in rows if r["tag"] == t]} for t in ("sw140a", "sw143a")
    }
    ipi = {r["line"]: r["ipi"] for r in rows}
    got = near(ctx, clip_of, ipi)
    assert got == {"sw140a": {edge, own_out}, "sw143a": {len(rows) - 1}}, got
    with contextlib.redirect_stdout(io.StringIO()):
        assert far(ctx, got) == m.far_ends(oc, ctx, clip_of)
    assert near(ctx, clip_of, ipi, Fraction(1, 20))["sw140a"] == {own_out}
    # reading; report parsing
    assert [
        reading(*x)
        for x in ((0.644, 0.814), (0.7, 1.2), (0.95, 0.99), (1.1, 1.5), (0.899999, 1.0))
    ] == ["survives", "weakened", "erased", "erased", "weakened"]
    line = "  x: O 20, E_own 27.500000, HR 0.644000 (clip jackknife 0.510000 to 0.814000)\n"
    assert parse(line) == (20, "27.500000", "0.644000", "0.510000", "0.814000")
    # scoring path on a synthetic tag that withholds starts after other codas: nothing dropped
    # reproduces T-465's design, everything dropped leaves no cue, and rotated far ends rank the
    # observed cue coefficient lowest
    tag, day = "sw140a", "2018-05-20"
    rows = oc.synth_tag(tag, "short", 7, day, n=60)
    ivs, _, ctx = oc.build(rows, {tag: day})
    group = ctx[tag]["group"]
    clip_of = {r["line"]: (tag, k % 3) for k, r in enumerate(rows)}
    oth = {tag: oc.ends_index(group)}
    own = {tag: sorted(r["end"] for r in group if r["focal"] == 1 and r["complete"])}
    none, every = {tag: set()}, {tag: {r["line"] for r in group if r["focal"] == 0}}
    D = oc.design(ivs, oc.risk_sets(ivs), oth, own)
    assert cue_model(ctx, oth, own, none)(ivs) == D
    assert not any(x[0] for _, X, _ in cue_model(ctx, oth, own, every)(ivs) for x in X)
    with contextlib.redirect_stdout(io.StringIO()):
        assert show("synthetic", ivs, clip_of, cue_model(ctx, oth, own, none))[
            0
        ] == oc.observed(D)
    beta, _, p, R = p_lower(ctx, ivs, oth, own, none, cue_model(ctx, oth, own, none), 5)
    assert beta < 0 and (p, R) == (1 / 6, 5), (beta, p)
    print("self-tests passed")


def main():
    parser = argparse.ArgumentParser(
        description=__doc__.split("\n\n")[0],
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("data_dir", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--gate", action="store_true")
    mode.add_argument("--test", action="store_true")
    args = parser.parse_args()
    load(args.data_dir)
    if args.test:
        return self_test()
    run(args.data_dir, args.gate)


if __name__ == "__main__":
    main()
