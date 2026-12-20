"""T-79 follow-up. Do the wearer's move onsets cluster in the second before a heard coda?

Frozen rules: pre-coda-second-plan.md. Reuses the T-79 move detector from lead_lag.py
unchanged and adds a second timing for each move: the first 0.1 s step at which the
turn itself reaches 20 deg/s. Needs NumPy and SciPy.

    python -I experiments/pre_coda_second.py "$D" --calibrate        # movement only, T-79 tags
    python -I experiments/pre_coda_second.py "$D" --stage untouched  # 2016-05-12, scored once
    python -I experiments/pre_coda_second.py "$D" --stage dev        # discovery data, re-timed
    python -I experiments/pre_coda_second.py "$D" --stage later
"""
import argparse
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))  # this folder only, for lead_lag.py
import lead_lag as L  # noqa: E402

UNTOUCHED = {  # tag: (date, S06 file, SHA-256 from the Mendeley v2 listing)
    "sw133a": ("2016-05-12", "sw16_133aprh10.mat",
               "06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261"),
    "sw133b": ("2016-05-12", "sw16_133bprh13.mat",
               "83efd20d38baf9c3dd0131ffb616bd80c40177200eba8d43f29887a542768cd3"),
}
EDGES = np.array([-1.0, 0.0, 1.0])  # the second before and the second after coda onset
REACH = 4.0                         # anchor and jittered anchor need [x - 4, x + 4] submerged
REPS = 100_000
SEED = 79
ALPHA = 0.05


def turn_times(tag):
    """For each T-79 onset, the first step in its look-ahead second where the turn reaches ONSET_DEG."""
    lag = int(round(tag.fs))
    out = []
    for t in tag.onsets:
        i = tag.index(t)
        seg = tag.rate[i:i + lag]
        j = int(np.argmax(seg >= L.ONSET_DEG)) if np.any(seg >= L.ONSET_DEG) else lag - 1
        out.append((i + j) / tag.fs)
    return np.asarray(out)


def anchor_counts(tag, anchors, moves, bouts, edges=EDGES):
    """Per anchor: observed counts in each bin and the counts at every valid within-bout jitter."""
    offsets = np.arange(-L.J, L.J + L.JSTEP / 2, L.JSTEP)
    starts = np.array([b[0] for b in bouts])
    lo, hi = edges[0], edges[-1]
    rows = []
    for c in anchors:
        if not tag.submerged(c - REACH, c + REACH):
            continue
        b0, b1 = bouts[int(np.searchsorted(starts, c, "right")) - 1]
        if not b0 <= c <= b1:
            raise ValueError(f"anchor {c} outside its bout")
        obs = np.histogram(moves[(moves >= c + lo) & (moves < c + hi)] - c, edges)[0]
        null = []
        for u in offsets:
            x = c + u
            if b0 <= x <= b1 and tag.submerged(x - REACH, x + REACH):
                null.append(np.histogram(moves[(moves >= x + lo) & (moves < x + hi)] - x, edges)[0])
        rows.append((obs, np.array(null)))
    return rows


def monte_carlo(rows, b, rng):
    """One-sided p that the summed count in bin b is at least the observed sum under the jitter null."""
    obs = sum(int(o[b]) for o, _ in rows)
    tot = np.zeros(REPS)
    for _, null in rows:
        tot += null[rng.integers(0, len(null), REPS), b]
    return obs, sum(float(n[:, b].mean()) for _, n in rows), (1 + np.sum(tot >= obs - 1e-9)) / (1 + REPS)


def load(inputs, stage, s14=()):
    """[(tag name, date, Tag, codas)] for a stage."""
    if stage == "untouched":
        codas = L.read_codas(inputs, stage, only=set(UNTOUCHED), s14=s14)
        items = [(n, d, f, h) for n, (d, f, h) in UNTOUCHED.items()]
    else:
        codas = L.read_codas(inputs, stage)
        items = [(n, d, f, h) for n, (s, d, f, h, src) in L.TAGS.items() if s == stage and n not in UNTOUCHED]
    out = []
    for name, date, fname, digest in items:
        if name not in codas:
            continue
        path = inputs / "S06" / fname
        L.check(path, digest)
        out.append((name, date, L.Tag(path), codas[name]))
    return out


def calibrate(inputs):
    lead = []
    for stage in ("dev", "later"):
        for name, date, tag, _ in load(inputs, stage):
            lead.append(turn_times(tag) - tag.onsets)
    lead = np.concatenate(lead)
    q = np.quantile(lead, [0.1, 0.25, 0.5, 0.75, 0.9])
    print(f"T-79 move onsets on dev and later tags: {len(lead)}")
    print("turn reaches 20 deg/s this long after the onset time (s): "
          + ", ".join(f"q{int(p * 100)} {v:.1f}" for p, v in zip([0.1, 0.25, 0.5, 0.75, 0.9], q)))
    for k in range(10):
        print(f"  {k / 10:.1f} s  {np.mean(np.isclose(lead, k / 10)):6.1%}")


def clear_of(anchors, others, s):
    """Anchors with no coda from the other list within s seconds (exploratory, added after scoring)."""
    if s is None:
        return anchors
    o = np.sort(np.asarray(others, float))
    return [c for c in anchors if not np.any(np.abs(o - c) <= s)]


def fresh_only(anchors, every, s):
    """Anchors with no coda of any role in the s seconds before them (exploratory, added after scoring)."""
    if s is None:
        return anchors
    e = np.sort(np.asarray(every, float))
    return [c for c in anchors if not np.any((e >= c - s) & (e < c))]


def profile(inputs, stage, clear):
    """Exploratory, added after scoring: 0.25 s profile by turn time, heard and own codas."""
    edges = np.arange(-2.0, 1.0 + 1e-9, 0.25)
    acc = {r: [np.zeros(len(edges) - 1), np.zeros(len(edges) - 1)] for r in ("heard", "own")}
    for name, date, tag, d in load(inputs, stage):
        heard, own = [c[0] for c in d["other"]], [c[0] for c in d["wearer"]]
        for role, anchors in (("heard", clear_of(heard, own, clear)), ("own", clear_of(own, heard, clear))):
            for o, null in anchor_counts(tag, anchors, turn_times(tag), d["bouts"], edges):
                acc[role][0] += o
                acc[role][1] += null.mean(axis=0)
    print(f"Stage {stage}, turn time minus coda onset, 0.25 s bins" + (f", anchors clear of the other role by {clear} s" if clear else ""))
    print("bin (s)            heard obs/exp     own obs/exp")
    for k in range(len(edges) - 1):
        print(f"[{edges[k]:+5.2f}, {edges[k + 1]:+5.2f})   {acc['heard'][0][k]:4.0f}/{acc['heard'][1][k]:6.2f}     "
              f"{acc['own'][0][k]:4.0f}/{acc['own'][1][k]:6.2f}")


def score(inputs, stage, clear=None, fresh=None, s14=()):
    rng = np.random.default_rng(SEED)
    sets = defaultdict(list)   # (role, timing) -> rows
    dates = defaultdict(lambda: defaultdict(list))
    print(f"Stage {stage}" + (f", exploratory: anchors clear of the other role by {clear} s" if clear else "")
          + (f", exploratory: no coda in the {fresh} s before" if fresh else "")
          + (", exploratory: sw133a times from S14" if s14 else ""))
    print("tag      date        role   anchors   onset [-1,0) obs/exp   [0,1) obs/exp   turn [-1,0) obs/exp   [0,1) obs/exp")
    for name, date, tag, d in load(inputs, stage, s14):
        timing = {"onset": tag.onsets, "turn": turn_times(tag)}
        heard, own = [c[0] for c in d["other"]], [c[0] for c in d["wearer"]]
        for role, anchors in (("heard", clear_of(heard, own, clear)), ("own", clear_of(own, heard, clear))):
            anchors = fresh_only(anchors, heard + own, fresh)
            line, n = [], 0
            for tname, moves in timing.items():
                rows = anchor_counts(tag, anchors, moves, d["bouts"])
                sets[(role, tname)] += rows
                dates[(role, tname)][date] += rows
                o = sum((r[0] for r in rows), np.zeros(2))
                e = sum((r[1].mean(axis=0) for r in rows), np.zeros(2))
                line.append(f"{o[0]:4.0f}/{e[0]:6.2f}   {o[1]:4.0f}/{e[1]:6.2f}")
                n = len(rows)
            print(f"{name}  {date}  {role:5s}  {len(anchors):4d}/{n:<4d}  {line[0]}         {line[1]}")
    print("\nPooled, one-sided Monte Carlo p for an excess (within-bout jitter, "
          f"{REPS} draws, seed {SEED})")
    res = {}
    for (role, tname), rows in sets.items():
        for b, label in ((0, "[-1,0)"), (1, "[0,1)")):
            obs, exp, p = monte_carlo(rows, b, rng)
            res[(role, tname, b)] = (obs, exp, p)
            print(f"  {role:5s} {tname:5s} {label:7s} observed {obs:4d}  expected {exp:7.2f}  p {p:.4f}")
    print("\nBy date, heard codas: excess in [-1,0) by onset time / by turn time")
    for date in sorted(dates[("heard", "onset")]):
        ex = []
        for tname in ("onset", "turn"):
            rows = dates[("heard", tname)][date]
            ex.append(sum(int(r[0][0]) - r[1][:, 0].mean() for r in rows))
        print(f"  {date}  {len(dates[('heard', 'onset')][date]):4d} anchors  {ex[0]:+7.2f} / {ex[1]:+7.2f}")
    if clear or fresh or s14:
        return
    if stage == "untouched":
        o, e, p = res[("heard", "onset", 0)]
        rep = o > e and p <= ALPHA
        print(f"\nDecision: the cluster {'replicates' if rep else 'does not replicate'} on the untouched date "
              f"({o} vs {e:.2f}, p {p:.4f}).")
        if rep:
            o2, e2, p2 = res[("heard", "turn", 0)]
            lead = o2 > e2 and p2 <= ALPHA
            print(f"Timed by the turn itself: {o2} vs {e2:.2f}, p {p2:.4f}. "
                  + ("The turn starts before the coda." if lead else "Not a lead: the turn is not shown to start before the coda."))
    else:
        o, e, p = res[("heard", "turn", 0)]
        print(f"\nDiscovery check: timed by the turn, [-1,0) {o} vs {e:.2f}, p {p:.4f}. "
              + ("Still before the coda." if o > e and p <= ALPHA else "The 'before' reading does not survive re-timing."))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", type=Path)
    ap.add_argument("--stage", choices=["dev", "later", "untouched"])
    ap.add_argument("--calibrate", action="store_true")
    ap.add_argument("--clear", type=float, help="exploratory: drop anchors with a coda of the other role within this many s")
    ap.add_argument("--profile", action="store_true", help="exploratory: 0.25 s profile by turn time")
    ap.add_argument("--fresh", type=float, help="exploratory: keep anchors with no coda in this many s before")
    ap.add_argument("--sw133a-s14", action="store_true", help="exploratory: take sw133a coda times from S14")
    a = ap.parse_args()
    if a.calibrate:
        calibrate(a.inputs)
    elif a.stage and a.profile:
        profile(a.inputs, a.stage, a.clear)
    elif a.stage:
        score(a.inputs, a.stage, a.clear, a.fresh, {"sw133a"} if a.sw133a_s14 else ())
    else:
        ap.error("give --calibrate or --stage")


if __name__ == "__main__":
    main()
