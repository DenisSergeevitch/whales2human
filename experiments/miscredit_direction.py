"""Usage: python3 -I experiments/miscredit_direction.py DATA_DIR

Later addition to T-1232, fixed before the near codas were looked at (miscredit-plan.md, "Direction of the near codas").
Are codas labelled "another whale" that match the wearer's pulse interval really the wearer's? sw061b, 2 March 2015, is
the only tag of S19A with public stereo audio. The two hydrophones give every coda a direction. DATA_DIR is the one of
miscredit.py plus S07/1204.wav to 1422.wav. The directions come from the unchanged code of #914. Needs soundfile too.
Below the reading, two things we looked at afterwards: how loud these codas are, and how many separate runs they form.
Nothing is written.
"""

import argparse
import collections
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catch_up as cu
import miscredit as mc
import stereo_caller_label as stereo

TAG, APART, SAME = "sw061b", 1.0, 4.0  # s: own codas are closer in 0.5% of cases; us: #914's cut for two sources
NEEDED = {"half": 0.276, "one in twenty": 0.126}  # share of near labels that must be wrong, from 11% and 5% of all


def directions(data):
    """Every coda of the stereo part: start, end, kind (wearer, near, far) and direction as a delay in us."""
    codas = stereo.load_rows(data / stereo.S19A_NAME, TAG)
    stereo.measure(codas, data / "S07", collections.Counter())
    m, oc = cu.load(data)
    cohorts, _, clip_of = cu.cohorts(m, oc, data)
    far = mc.distant("S19A", TAG, cohorts["S19A"][4][TAG], cu.signatures(cohorts, clip_of), clip_of)
    out = []
    for c in codas:
        if c["line"] in stereo.STEREO_LINES:
            kind = "wearer" if c["role"] == "W" else "far" if far.get(c["line"], False) else "near"
            out.append((c["line"], c["start"], c["reach"], kind, c["delay"]))
    return out


def against_wearer(codas, kind):
    """For every coda of this kind: line, silence to the closest wearer coda (0 if they overlap), and the difference of
    direction to the closest wearer coda that has one."""
    out = []
    for line, start, end, k, delay in codas:
        if k != kind:
            continue
        wait = [
            (max(s - end, start - e, 0), abs(s - start), d) for n, s, e, q, d in codas if q == "wearer" and n != line
        ]
        known = [w for w in wait if w[2] is not None]
        out.append((line, min(wait)[0], abs(min(known)[2] - delay) if delay is not None else np.nan))
    return np.array(out)


def wrong(k, n, own, others, rng, draws=20000):
    """How many of n codas are the wearer's if k match its direction: estimate and 95% limits. own and others are the
    matches and totals of the wearer's codas and of far codas; their rates are uncertain too."""
    a, b = (rng.beta(x + 1, m - x + 1, draws) for x, m in (own, others))
    fits = []
    for m in range(n + 1):
        got = rng.binomial(m, a) + rng.binomial(n - m, b)
        fits.append(min((got <= k).mean(), (got >= k).mean()) > 0.025)
    rate = own[0] / own[1], others[0] / others[1]
    return (k - n * rate[1]) / (rate[0] - rate[1]), min(np.flatnonzero(fits)), max(np.flatnonzero(fits))


def loudness(data):
    """Level of every coda of the stereo part: median peak of its clicks, dB re full scale."""
    import soundfile as sf
    from scipy.signal import butter, sosfiltfilt

    sos, out = butter(4, [2000, 45000], fs=stereo.FS, btype="bandpass", output="sos"), {}
    for clip, c in stereo.join_clips(stereo.load_rows(data / stereo.S19A_NAME, TAG)):
        y = np.abs(sosfiltfilt(sos, sf.read(str(data / "S07" / f"{clip}.wav"), always_2d=True)[0], axis=0))
        at = np.round((c["t"] - c["start"] + 0.5) * stereo.FS).astype(int)
        out[c["line"]] = 20 * np.log10(np.median([y[max(k - 240, 0) : k + 241].max() for k in at]))
    return out


def runs(codas, found, kind):
    """The codas of one kind that count, joined to a run if less than 30 s separate their starts: lines and matches."""
    start = {line: s for line, s, *_ in codas}
    some, out = sorted((start[int(line)], int(line), off <= SAME) for line, _, off in found[kind]), []
    for t, line, hit in some:
        if not out or t - out[-1][-1][0] >= 30:
            out.append([])
        out[-1].append((t, line, hit))
    return [([line for _, line, _ in r], sum(h for *_, h in r)) for r in out]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path)
    args = ap.parse_args()
    codas, count, found = directions(args.data), {}, {}
    for kind in ("wearer", "far", "near"):
        r = against_wearer(codas, kind)
        r = r[(r[:, 1] >= APART) & ~np.isnan(r[:, 2])]
        count[kind] = int((r[:, 2] <= SAME).sum()), len(r)
        found[kind] = r
        others = ", ".join(f"{(r[:, 2] <= x).sum()} within {x} us" for x in (2, 3, 6))
        total = sum(c[3] == kind for c in codas)
        print(
            f"{kind}: {total} codas, {len(r)} measured and {APART:g} s or more from a wearer coda; {count[kind][0]} from its direction ({others})"
        )
    for line, wait, off in r:
        print(f"  near coda in line {line:.0f}: {wait:.1f} s from a wearer coda, {off:.1f} us off")
    total = sum(c[3] == "near" for c in codas)
    guess, low, high = wrong(*count["near"], count["wearer"], count["far"], np.random.default_rng(mc.SEED))
    print(f"wrong labels among the {total} near codas: about {guess:.1f}, 95% limits {low} to {high}")
    need = {k: share * total for k, share in NEEDED.items()}
    print(
        "needed for the published silence: "
        + ", ".join(f"{v:.1f} ({k} of the simulated recordings)" for k, v in need.items())
    )
    few, many = high < need["one in twenty"], low >= need["one in twenty"]
    print(f"READING: {'too few wrong labels here' if few else 'enough wrong labels here' if many else 'undecided'}")
    print("== Looked at afterwards")
    level = loudness(args.data)
    own = {line: s for line, s, _, kind, _ in codas if kind == "wearer"}
    spread = np.percentile([level[n] for n in own], (5, 50, 95))
    print("  wearer codas: 5%, median, 95% of the level " + ", ".join(f"{x:.0f}" for x in spread) + " dB re full scale")
    start = {line: s for line, s, *_ in codas}
    for line, _, off in found["near"]:
        close = sorted(own, key=lambda n: abs(own[n] - start[line]))[:5]
        less = level[line] - np.median([level[n] for n in close])
        print(
            f"  near coda in line {line:.0f}: {less:+.0f} dB against the five closest wearer codas{', same direction' if off <= SAME else ''}"
        )
    for kind in ("near", "far"):
        some = runs(codas, found, kind)
        hits = [lines for lines, k in some if 2 * k > len(lines)]
        print(
            f"  {kind} codas form {len(some)} runs with less than 30 s between starts; {len(hits)} mostly from the wearer's direction: {hits}"
        )


if __name__ == "__main__":
    main()
