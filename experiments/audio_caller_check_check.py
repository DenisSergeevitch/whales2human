"""Usage: python3 -I experiments/audio_caller_check_check.py DATA_DIR [--gate | --test]

Independent recount of T-1059 from audio-caller-check-plan.md: T-738's caller check on the 2018 S04 tags
with pulse intervals (IPI) measured from the audio by T-1056's estimator instead of the `IPI [ms]` column.
DATA_DIR holds S04/*.xls and *.flac, t465/own_cycle.py (#465 at 82356744), t738/own_cycle_2018.py
(T-738 at b9d73c0a, with inputs.sha256 and sensor-shape.sha256 beside it) and t1056/remote_shortage.py
(T-1056 at 8dc0d7c4). All three are checked by SHA-256 and imported unchanged; the FLACs are checked
against may-audio.sha256 beside this script. Requires numpy, scipy, soundfile and xlrd 2.0.2. Nothing is
written.

--test runs the self-tests, --gate prints the outcome-free counts, and no flag prints the counts and
then scores. Reading precedence (the plan's three ranges overlap for 0.90 <= HR < 1): erased first,
then survives, then weakened.
"""

import argparse
import hashlib
import importlib.util
import math
import statistics
from fractions import Fraction
from pathlib import Path

import numpy as np
import xlrd

T738 = "75e566c9cd4b2ee61118f2e02ac6e619225fac440a267e91699d3b48705caf1c"
T1056 = "6ebd0ee5aa34e883220f21708a5fb6c9b1c3f464f3d26236dfc87cc9a7e323a3"
BAND = "0.10"  # ms, T-465's caller check
BANDS = ("0.05", "0.10", "0.15")
MIN_SIG = 10  # wearer codas from the tag's other sample clips
FULL = (0, 1, 2)  # cue, other activity, own activity


def sha256(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def pinned(path, digest):
    if sha256(path) != digest:
        raise SystemExit(f"SHA-256 mismatch for {path.parent.name}/{path.name}")
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def reliable(ipi, agree, n, est):
    """T-1056's rule: an IPI, at least 4 clicks and click agreement of at least 0.6."""
    return ipi is not None and n >= est.MIN_CLICKS and agree >= est.MIN_AGREE


def audio(m, est, s04, sample):
    """{line: (audio IPI in ms or None, reliable)} for the rows of the 19 sample clips, with T-738's
    line numbering over all 30 worksheets; click times from the worksheet row, FLAC offset 0."""
    entries = Path(__file__).with_name("may-audio.sha256").read_text().split()
    flac = dict(zip(entries[1::2], entries[0::2]))
    n_of = {r["line"]: r["n"] for r in sample}
    out, line = {}, 0
    for tag in sorted(m.DATES):
        for clip in sorted(m.SAMPLE.get(tag, ()) + m.FLAGS_ONLY.get(tag, ())):
            sheet = xlrd.open_workbook(s04 / f"{tag}_Coda_{clip}.xls").sheet_by_index(0)
            y = None
            if clip in m.SAMPLE.get(tag, ()):
                name = f"{tag}_Coda_{clip}.flac"
                if sha256(s04 / name) != flac[f"S04/{name}"]:
                    raise SystemExit(f"SHA-256 mismatch for {name}")
                y, rate = est.prep(s04 / name)
            for r in range(1, sheet.nrows):
                seconds = [float(v) for v in sheet.row_values(r)[4:] if v != ""]
                if len(seconds) < 2:
                    continue
                line += 1
                if y is not None:
                    assert n_of[line] == len(seconds), (tag, clip, r)
                    ipi, agree, _ = est.coda_ipi(y, rate, seconds)
                    out[line] = (ipi, reliable(ipi, agree, len(seconds), est))
    assert set(out) == set(n_of)
    return out


def signatures(group, clip_of, value):
    """{clip: median value of the tag's wearer rows in its other sample clips, or None if < 10}."""
    wear = [(clip_of[r["line"]], value(r)) for r in group if r["focal"] == 1 and value(r) is not None]
    out = {}
    for k in {clip_of[r["line"]] for r in group}:
        v = [x for c, x in wear if c != k]
        out[k] = statistics.median(v) if len(v) >= MIN_SIG else None
    return out


def near(group, clip_of, value, band):
    """Lines of complete other codas whose value lies within band of their clip's wearer signature.
    Rows with no value, or in a clip with no signature, are not near (they stay in the cue)."""
    sig = signatures(group, clip_of, value)
    return {
        r["line"]
        for r in group
        if r["focal"] == 0
        and r["complete"]
        and value(r) is not None
        and sig[clip_of[r["line"]]] is not None
        and abs(value(r) - sig[clip_of[r["line"]]]) <= band
    }


def by_audio(a):
    return lambda r: a[r["line"]][0] if a[r["line"]][1] else None


def by_sheet(r):
    return r["ipi"]


def reading(hr, hi):
    if hr >= 0.90:
        return "erased"
    return "survives" if hi < 1 else "weakened"


def cohort(m, oc, data):
    rows, sample, clip_of = m.worksheets(oc, data / "S04")
    flagged = oc.flag_duplicates(rows, m.DATES)
    ivs, why, ctx = oc.build(sample, m.DATES, flagged, censor_flags=True)
    oth = {t: oc.ends_index(c["group"]) for t, c in ctx.items()}
    own = {
        t: sorted(r["end"] for r in c["group"] if r["focal"] == 1 and r["complete"] and r["line"] not in flagged)
        for t, c in ctx.items()
    }
    return sample, clip_of, ivs, why, ctx, oth, own


def removed_sets(ctx, clip_of, a):
    """Per variant name, per tag, the lines of complete other codas removed from the cue."""
    sets = {}
    for band in BANDS:
        sets[f"audio {band}"] = {t: near(c["group"], clip_of, by_audio(a), float(band)) for t, c in ctx.items()}
    sets["worksheet 0.10"] = {t: near(c["group"], clip_of, by_sheet, Fraction(BAND)) for t, c in ctx.items()}
    sets["audio 0.10 + unreliable"] = {
        t: sets[f"audio {BAND}"][t]
        | {r["line"] for r in c["group"] if r["focal"] == 0 and r["complete"] and not a[r["line"]][1]}
        for t, c in ctx.items()
    }
    return sets


def gate(oc, ctx, clip_of, ivs, why, a, sets):
    rs = oc.risk_sets(ivs)
    print("candidate wearer rows: " + ", ".join(f"{k} {why[k]}" for k in oc.REASONS) + f"; sum {sum(why.values())}")
    print(f"intervals {len(ivs)}, events {len(rs)}, censored {len(ivs) - len(rs)}")
    assert (len(ivs), len(rs)) == (244, 234), "not T-738's cohort"

    def line(label, x):
        print(
            f"   {label}: others {x['others']}; reliable {x['rel_oth']} other, {x['rel_wear']} of "
            f"{x['wear']} wearer; near audio {x['audio']}, worksheet {x['sheet']}, both {x['both']}; "
            f"audio 0.05 {x['a05']}, 0.15 {x['a15']}; unreliable others {x['unrel']}; "
            f"wearer strays {x['stray']} of {x['wsig']}"
        )

    tot = {}
    print(
        "-- per tag: complete other codas; reliable audio IPI (other complete, wearer all); "
        "IPI-near by audio / worksheet / both (0.10 ms); audio near at 0.05 / 0.15; unreliable others; "
        "wearer rows > 0.10 ms from their own audio signature (of reliable wearer rows with a signature)"
    )
    for t, c in sorted(ctx.items()):
        g = c["group"]
        comp = [r for r in g if r["focal"] == 0 and r["complete"]]
        wear = [r for r in g if r["focal"] == 1]
        sig = signatures(g, clip_of, by_audio(a))
        wsig = [(r, sig[clip_of[r["line"]]]) for r in wear if a[r["line"]][1] and sig[clip_of[r["line"]]] is not None]
        au, ws = sets[f"audio {BAND}"][t], sets["worksheet 0.10"][t]
        rel_oth = sum(a[r["line"]][1] for r in comp)
        row = {
            "others": len(comp),
            "rel_oth": rel_oth,
            "rel_wear": sum(a[r["line"]][1] for r in wear),
            "wear": len(wear),
            "audio": len(au),
            "sheet": len(ws),
            "both": len(au & ws),
            "a05": len(sets["audio 0.05"][t]),
            "a15": len(sets["audio 0.15"][t]),
            "unrel": len(comp) - rel_oth,
            "stray": sum(abs(a[r["line"]][0] - s) > float(BAND) for r, s in wsig),
            "wsig": len(wsig),
        }
        for k, v in row.items():
            tot[k] = tot.get(k, 0) + v
        print(
            f"   {t} audio signatures by clip: "
            + ", ".join(f"{k[1]} {'none' if v is None else f'{v:.4f}'}" for k, v in sorted(sig.items()))
        )
        line(t, row)
    line("all", tot)
    assert (tot["sheet"], tot["others"]) == (99, 241), "not T-738's worksheet caller check"


def score(m, oc, ctx, clip_of, ivs, oth, own, sets):
    def far_cue(far):
        """T-738's variant: the cue from the end list far; other and own activity unchanged."""

        def fn(tag, t, e):
            return (1 if oc.count_in(far[tag], t - oc.CUE, t) else 0, *oc.covariates(t, oth[tag], own[tag])[1:])

        return lambda iv: oc.diag_design(iv, oc.risk_sets(iv), fn)

    def hr(name, removed):
        b = far_cue(
            {
                t: sorted(
                    r["end"] for r in c["group"] if r["focal"] == 0 and r["complete"] and r["line"] not in removed[t]
                )
                for t, c in ctx.items()
            }
        )
        D = b(ivs)
        beta = oc.fit(D, FULL)[0]
        se = m.jackknife(oc, ivs, clip_of, b, FULL)
        lo, h, hi = (math.exp(beta + k * 1.96 * se) for k in (-1, 0, 1))
        print(
            f"  {name}: O {oc.observed(D)}, E_own {oc.e_own(D):.6f}, HR {h:.6f} "
            f"(clip jackknife {lo:.6f} to {hi:.6f}); reading {reading(h, hi)}"
        )
        return beta, h, hi

    print("== Primary: audio IPI-near other codas (0.10 ms) removed from the cue")
    beta, h, hi = hr("audio 0.10", sets[f"audio {BAND}"])
    print(f"READING: {reading(h, hi)}")
    print("== T-738's worksheet-IPI caller check, same cohort and rule (comparison)")
    hr("worksheet 0.10", sets["worksheet 0.10"])
    print("-- reported, never in the reading")
    for name in ("audio 0.05", "audio 0.15", "audio 0.10 + unreliable"):
        hr(name, sets[name])
    removed = sets[f"audio {BAND}"]
    betas = []
    for rot in oc.rotation_shifts(ctx, oc.ROTATIONS):
        far = {t: sorted(e for line, e in rot[t].items() if line not in removed[t]) for t in ctx}
        betas.append(oc.fit(far_cue(far)(ivs), FULL)[0])
    R = len(betas)
    print(
        f"  primary rotations {R} (far ends rotated, other and own activity as observed): median rotated beta "
        f"{sorted(betas)[R // 2]:.6f}, p_lower {(1 + sum(b <= beta for b in betas)) / (1 + R):.4f}"
    )


def self_test(m, oc, est):
    m.self_test(oc)
    # The estimator recovers a 3.0 ms pulse interval from clicks carrying a second pulse 3 ms later.
    rate, clicks = 60000, [0.1 + 0.2 * k for k in range(6)]
    y = np.random.default_rng(0).normal(0, 1e-4, rate * 2)
    for c in clicks:
        y[round(c * rate)] += 1.0
        y[round((c + 0.003) * rate)] += 0.5
    y = est.bandpass(y, rate)
    ipi, agree, used = est.coda_ipi(y, rate, clicks)
    assert abs(ipi - 3.0) < 0.02 and used == 6 and reliable(ipi, agree, 6, est), (ipi, agree, used)
    assert not reliable(ipi, agree, 3, est) and not reliable(ipi, 0.5, 6, est) and not reliable(None, 1.0, 6, est)
    # Leave-clip-out signature: clip 2's codas are judged against clip 3's wearer rows only, and clip 3
    # (only 9 wearer rows elsewhere) has no signature, so its other codas stay in the cue.
    rows, line = [], 0

    def add(clip, focal, ipi, t0):
        nonlocal line
        line += 1
        rows.append(m.make(oc, line, "sw140a", clip, [Fraction(t0), Fraction(t0) + Fraction(1, 5)], focal, ipi))

    for k in range(9):
        add(2, 1, Fraction("5.00"), 10 + k)  # clip 2 wearer: far from clip 3's
    for k in range(10):
        add(3, 1, Fraction("4.00"), 10 + k)
    add(2, 0, Fraction("4.10"), 50)  # within 0.10 of 4.00 inclusive: near
    add(2, 0, Fraction("4.11"), 51)  # not near
    add(2, 0, None, 52)  # no IPI: kept
    add(3, 0, Fraction("5.00"), 50)  # clip 3 has only 9 wearer rows elsewhere: kept
    clip_of = {r["line"]: (r["tag"], 2 if r["start"] < 3 * m.SHIFT * oc.U else 3) for r in rows}
    assert near(rows, clip_of, by_sheet, Fraction(BAND)) == {20}
    a = {r["line"]: (None if r["ipi"] is None else float(r["ipi"]), r["line"] != 20) for r in rows}
    assert near(rows, clip_of, by_audio(a), 0.10) == set()  # unreliable rows are kept
    assert reading(0.95, 0.99) == "erased" and reading(0.89, 0.99) == "survives" and reading(0.6, 1.0) == "weakened"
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
    m = pinned(args.data_dir / "t738" / "own_cycle_2018.py", T738)
    est = pinned(args.data_dir / "t1056" / "remote_shortage.py", T1056)
    oc = m.load_t465(args.data_dir / "t465")
    if args.test:
        return self_test(m, oc, est)
    sample, clip_of, ivs, why, ctx, oth, own = cohort(m, oc, args.data_dir)
    a = audio(m, est, args.data_dir / "S04", sample)
    sets = removed_sets(ctx, clip_of, a)
    gate(oc, ctx, clip_of, ivs, why, a, sets)
    if not args.gate:
        score(m, oc, ctx, clip_of, ivs, oth, own, sets)


if __name__ == "__main__":
    main()
