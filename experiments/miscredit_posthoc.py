"""Usage: python3 -I experiments/miscredit_posthoc.py DATA_DIR [--audio | --measure] [--procs N] | --figure

Additions to T-1232 after the plan was frozen. (1) Where the frozen readings mislead, as @DenisSergeevitch asked in
review: wrong labels with strange pulse intervals, and wrong labels together with holding back. (2) What the hazard
ratios of the real recordings mean if nobody responds and all labels are right: the reference that earlier pages took to
be 1. (3) What either explanation predicts, next to the real ratios. (4) The same ratios without the tag that supplies
most starts. DATA_DIR is the one of miscredit.py. --figure draws miscredit.svg from the recorded output of (2) and (3).

--audio repeats the primary test on S04 with the pulse intervals of miscredit-audio-ipi.tsv instead of the worksheets'.
--measure prints that table: the audio intervals of #1059, by its unchanged code. It needs the inputs of that script.
"""

import argparse
import contextlib
import io
import multiprocessing
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import miscredit as mc

BOTH = ((0.1, 0.7), (0.1, 0.8), (0.05, 0.7))  # share of wrong labels; part of the starts within 2 s still made
_JOB = {}


def one(job):
    name, share, kept, joins, number = job
    rng = np.random.default_rng((mc.SEED, 7, number, *(round(1000 * x) for x in (share, kept, joins)), *name.encode()))
    return mc.measure(mc.world(_JOB[name], rng, share=share, kept=kept, joins=joins)[0])


def rates(made, name, some):
    got = [mc.reading(mc.verdict(made, name, x)) for x in some]
    return "; ".join(f"{got.count(words) / len(got):.2f}" for words in mc.READINGS.values())


def expected(made, name, kinds, seen, column):
    """The worlds that miscredit.odds compares: median, 5% and 95% of their silence after near or far codas."""
    pool = np.concatenate([w for k, w in made.items() if k[0] == name and k[1] in kinds])
    match = [mc.CLOSE + mc.FAR - column, mc.JOINING]
    off = (((pool[:, match] - seen[match]) / made[name, "mistakes", 0, 0][:, match].std(0)) ** 2).sum(1)
    n = len(pool) // mc.MATCHED
    return np.exp(np.percentile(pool[np.argpartition(off, n)[:n], column], (50, 5, 95)))


def figure():
    """Real ratios as black marks and what the simulated recordings give as bars, from the recorded output."""
    here = Path(__file__).parent
    text = (here / "miscredit-checks.md").read_text()
    left, wide, high = 270, 330, 236
    x = lambda v: np.log(float(v) / 0.28) / np.log(1.8 / 0.28) * wide
    groups = (
        ("near", "after codas like its own (near)", "holding back", "if it holds back after every coda", "#1f5f8b"),
        ("far", "after other codas (far)", "wrong labels", "if labels are wrong", "#c0392b"),
    )
    size = f'width="{left + 2 * wide + 50}" height="{high}"'
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {left + 2 * wide + 50} {high}" font-family="sans-serif" font-size="14">',
        f'<rect {size} fill="#fff"/>',
    ]
    for g, (_, words, _, claim, color) in enumerate(groups):
        y = 52 + 82 * g
        for dy, some, ink, weight in (
            (0, words, "#222", "bold"),
            (22, "if nobody responds", "#777", "normal"),
            (44, claim, color, "normal"),
        ):
            out.append(
                f'<text x="{left - 14}" y="{y + dy}" text-anchor="end" fill="{ink}" font-weight="{weight}">{some}</text>'
            )
    for c, (name, title) in enumerate((("S19A", "2014–2016"), ("S04", "2018"))):
        x0 = left + c * (wide + 30)
        out.append(
            f'<text x="{x0 + wide / 2}" y="20" text-anchor="middle" fill="#222" font-weight="bold">{title}</text>'
        )
        for v in (0.3, 0.5, 0.7, 1, 1.4):
            at = f"{x0 + x(v):.1f}"
            out.append(f'<path d="M{at} 34V{high - 38}" stroke="{"#999" if v == 1 else "#e3e3e3"}"/>')
            out.append(f'<text x="{at}" y="{high - 22}" text-anchor="middle" fill="#555">{v}</text>')
        for g, (kind, _, who, _, color) in enumerate(groups):
            y = 69 + 82 * g
            for dy, words, ink in ((0, f"after {kind} codas", "#8a8a8a"), (22, f"after {kind} codas, {who}", color)):
                mid, low, top, real = re.search(
                    rf"  {name} {words}: ([\d.]+) \(([\d.]+)-([\d.]+)\); real ([\d.]+)", text
                ).groups()
                out.append(
                    f'<path d="M{x0 + x(low):.1f} {y + dy}H{x0 + x(top):.1f}" stroke="{ink}" stroke-width="10" opacity="0.45"/>'
                )
                out.append(f'<path d="M{x0 + x(mid):.1f} {y + dy - 7}v14" stroke="{ink}" stroke-width="2"/>')
            out.append(f'<path d="M{x0 + x(real):.1f} {y - 11}v44" stroke="#111" stroke-width="3"/>')
    words = "starts of the wearer in the 2 s after such a coda, relative to its own rhythm (black: real recordings)"
    out.append(f'<text x="{left + wide + 15}" y="{high - 4}" text-anchor="middle" fill="#555">{words}</text></svg>')
    (here / "miscredit.svg").write_text("\n".join(out) + "\n")


def measure(data):
    """Every sample coda of S04 with its interval measured from the audio, "-" if #1059 calls it unreliable."""
    import audio_caller_check as sound

    sound.load(data)
    with contextlib.redirect_stdout(io.StringIO()):
        sample, clip_of, *_ = sound.cohort(data)
        found = sound.audio(data / "S04", sample, clip_of)
    print("tag\tclip\trow\taudio_ipi_ms")
    for r in sample:
        ipi = found[r["line"]]
        print(*clip_of[r["line"]], r["line"], "-" if ipi is None else f"{float(ipi):.4f}", sep="\t")


def from_audio(data, unknown):
    """The S04 tags with near and far decided by the audio intervals. unknown: whether a coda of another whale without
    one counts as far. In the plan's rule it counts as near."""
    import catch_up as cu

    table = [x.split("\t") for x in Path(__file__).with_name("miscredit-audio-ipi.tsv").read_text().splitlines()[1:]]
    ipi = {int(row): None if v == "-" else float(v) for _, _, row, v in table}
    m, oc = cu.load(data)
    cohorts, _, clip_of = cu.cohorts(m, oc, data)
    _, flagged, _, _, ctx = cohorts["S04"]
    for c in ctx.values():
        for r in c["group"]:
            r["ipi"] = ipi[r["line"]]
    known = cu.signatures({"S04": cohorts["S04"]}, clip_of)
    out = []
    for t, c in sorted(ctx.items()):
        far = {r["line"]: unknown for r in c["group"]} | mc.distant("S04", t, c, known, clip_of)
        out.append(mc.Tag(oc.U, c["group"], c["clusters"], c["blocks"], flagged, far))
    return out


def audio(data, procs):
    for unknown in (False, True):
        cohorts = {"S04": from_audio(data, unknown)}
        tags, seen = cohorts["S04"], mc.measure(cohorts["S04"])
        made = mc.worlds(cohorts, procs)
        words = "far" if unknown else "near, as in the plan"
        print(f"== S04 with pulse intervals measured from the audio (#1059). Codas without one count as {words}")
        print(
            f"  {sum((~t.far).sum() for t in tags)} near and {sum(t.far.sum() for t in tags)} far codas; {sum(t.own_far.sum() for t in tags)} of the wearer's {sum(len(t.start) for t in tags)} look far"
        )
        print("  real: " + "; ".join(f"{n} {np.exp(x):.2f}" for n, x in zip(mc.NAMES, seen, strict=True)))
        p = mc.verdict(made, "S04", seen)
        print(f"  p of wrong labels {p[0]:.4f}, p of holding back after every coda alike {p[1]:.4f}: {mc.reading(p)}")
        for kinds, column, words in (
            (("mistakes",), mc.FAR, "far codas, wrong labels"),
            (mc.ANSWERS, mc.CLOSE, "near codas, holding back"),
        ):
            mid, low, high = expected(made, "S04", kinds, seen, column)
            print(f"  after {words}: {mid:.2f} ({low:.2f}-{high:.2f}); real {np.exp(seen[column]):.2f}")
        print(f"  how often each reading comes out: {'; '.join(mc.READINGS.values())}")
        for kind, level in (("mistakes", 0.1), ("mistakes", 0.2), ("lost", 0.7), ("lost", 0.6)):
            print(
                f"    {kind} {level}, 15% joins: {rates(made, 'S04', made['S04', kind, level, 0.15][: mc.WORLDS // 2])}"
            )


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path, nargs="?")
    for option in ("--figure", "--audio", "--measure"):
        ap.add_argument(option, action="store_true")
    ap.add_argument("--procs", type=int, default=1)
    args = ap.parse_args()
    if args.figure:
        return figure()
    if args.measure:
        return measure(args.data)
    if args.audio:
        return audio(args.data, args.procs)
    cohorts = mc.load(args.data)
    made = mc.worlds(cohorts, args.procs)
    _JOB.update(cohorts)
    print(f"== How often each frozen reading comes out: {'; '.join(mc.READINGS.values())}")
    for name in cohorts:
        for kind in ("mistakes", *mc.NOISY):
            for share in (0.1, 0.2):
                for j in mc.JOINS[1:3]:
                    words = "as many look far as of the wearer's own" if kind == "mistakes" else kind
                    some = made[name, kind, share, j][: mc.WORLDS // 2]
                    print(
                        f"  {name}, {100 * share:.0f}% wrong labels, {words}, {100 * j:.0f}% joins: {rates(made, name, some)}"
                    )
        for share, kept in BOTH:
            for j in mc.JOINS[1:3]:
                with multiprocessing.get_context("fork").Pool(args.procs) as pool:
                    some = np.array(
                        pool.map(one, [(name, share, kept, j, i) for i in range(mc.WORLDS // 2)], chunksize=10)
                    )
                print(
                    f"  {name}, {100 * share:.0f}% wrong labels and {100 * kept:.0f}% of the starts made, {100 * j:.0f}% joins: {rates(made, name, some)}"
                )
    print(
        "== If nobody responds and all labels are right: median (5-95%), and how often the ratio is as low as the real one"
    )
    for name, tags in cohorts.items():
        seen = mc.measure(tags)
        pool = np.concatenate([made[name, "mistakes", 0, j] for j in mc.JOINS])
        off = np.abs(pool[:, mc.JOINING] - seen[mc.JOINING])
        some = pool[np.argsort(off)[: mc.WORLDS]]
        for column, words in ((mc.ALL, "after any coda"), (mc.CLOSE, "after near codas"), (mc.FAR, "after far codas")):
            low, mid, high = np.exp(np.percentile(some[:, column], (5, 50, 95)))
            print(
                f"  {name} {words}: {mid:.2f} ({low:.2f}-{high:.2f}); real {np.exp(seen[column]):.2f}, reached in {(1 + (some[:, column] <= seen[column]).sum()) / (1 + len(some)):.4f}"
            )

    print(
        "== What each explanation predicts: median (5-95%) of the simulated recordings that the primary test compares"
    )
    for name, tags in cohorts.items():
        seen = mc.measure(tags)
        for kinds, column, words in (
            (("mistakes",), mc.FAR, "far codas, wrong labels"),
            (mc.ANSWERS, mc.CLOSE, "near codas, holding back"),
        ):
            mid, low, high = expected(made, name, kinds, seen, column)
            print(f"  {name} after {words}: {mid:.2f} ({low:.2f}-{high:.2f}); real {np.exp(seen[column]):.2f}")
    print("== S19A by tag: starts, and the hazard ratio after near codas, after far codas and for joining")
    most = max(cohorts["S19A"], key=lambda t: len(t.start))
    for words, tags in (
        ("the tag with most codas", [most]),
        ("the other tags", [t for t in cohorts["S19A"] if t is not most]),
    ):
        starts = sum(int(t.silences()[:, 2].sum()) for t in tags)
        print(f"  {words}: {starts} starts; " + ", ".join(f"{np.exp(x):.2f}" for x in mc.measure(tags)[1:]))


if __name__ == "__main__":
    main()
