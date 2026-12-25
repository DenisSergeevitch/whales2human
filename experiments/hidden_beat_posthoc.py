"""Usage: python3 -I experiments/hidden_beat_posthoc.py DATA_DIR [--companions | --runs | --runs-test | --yardsticks | --figure]
       [--procs N]

Descriptions added to T-1315 after its plan was frozen: near codas on the beat by tag, by date and for other windows;
whether the silence remains without them. DATA_DIR is the one of miscredit.py. --figure draws hidden-beat.svg: where
hidden codas of the wearer, far codas and near codas lie between two codas of the wearer. --companions implements the
plan's amendment: how often the readings mislead if other whales fall onto the wearer's beat more often than by chance.
--runs repeats the count so that wrong labels in a row are found too: the neighbours of a coda are then taken from the
codas of the wearer and of its own kind (near or far) together. --runs-test applies the plan's rule to that count, with
wrong labels in runs of one, two and three. --yardsticks simulates what the checks added after scoring show without wrong
labels, and with as many as the silence needs.
"""

import argparse
import copy
import multiprocessing
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hidden_beat as hb
import miscredit as mc

COMPANIONS = (0, 0.1, 0.2, 0.3, 0.45)  # share of the wearer's double gaps with a coda of another whale on the beat
_JOB = {}


def accompany(tag, rng, share):
    """In this share of the wearer's double gaps, the closest coda of another whale, near or far, moves onto the beat."""
    t = copy.copy(tag)
    s, b, o, (low, high) = t.start, t.bout, t.others.copy(), hb.BEAT
    if len(s) < 2 or not len(o):
        return t
    beat, long = hb.usual(s, b), np.diff(s)
    double = np.flatnonzero((b[1:] == b[:-1]) & (long > 2 * low * beat) & (long < 2 * high * beat))
    for i in double[rng.random(len(double)) < share]:
        first, last = max(low * beat[i], long[i] - high * beat[i]), min(high * beat[i], long[i] - low * beat[i])
        at = s[i] + rng.uniform(first, last)
        k = np.abs(o[:, 0] - at).argmin()
        o[k] += at - o[k, 0]
    t.others = o
    return t


def one(job):
    name, share, kind, kept, joins, number = job
    rng = np.random.default_rng(
        (mc.SEED, 5, number, *(round(1000 * x) for x in (share, kept, joins)), *kind.encode(), *name.encode())
    )
    tags = [accompany(t, rng, share) for t in mc.world(_JOB[name], rng, joins=joins)[0]]
    tags = [hb.hold(t, rng, kept, kind == "returns") for t in tags]
    n, hit = hb.share(tags, True)
    return *hb.statistics(tags), hit / max(n, 1)


def companions(cohorts, procs):
    made = hb.worlds(cohorts, procs)
    _JOB.update(cohorts)
    print(
        f"== The wearer holds back after near codas, others sit on its beat. Far and near codas on the beat; {'; '.join(mc.READINGS.values())}"
    )
    for name in cohorts:
        for kept in (0.65, 0.5, 0.35):
            for share in COMPANIONS:
                jobs = [
                    (name, share, kind, kept, j, i) for kind in mc.ANSWERS for j in (0.31, 0.39) for i in range(100)
                ]
                with multiprocessing.get_context("fork").Pool(procs) as pool:
                    w = np.array(pool.map(one, jobs, chunksize=10))
                got = [mc.reading(hb.verdict(made, name, x)) for x in w]
                rate = "; ".join(f"{got.count(x) / len(got):.2f}" for x in mc.READINGS.values())
                print(
                    f"  {name}, makes {kept}, {100 * share:2.0f}% of the double gaps filled: far {100 * w[:, 3].mean():.1f}%, near {100 * w[:, 0].mean():.1f}%; {rate}"
                )


def places(tag):
    """Every clear coda with a known beat: far or not, time since the wearer's last start and to its next, in usual
    intervals, and its number among the codas labelled another whale."""
    s, e, b, o = tag.start, tag.end, tag.bout, tag.others
    if len(s) < 2 or not len(o):
        return np.empty((0, 4))
    i = np.searchsorted(s, o[:, 0], "right") - 1
    k = np.flatnonzero((i >= 0) & (i < len(s) - 1))
    i = i[k]
    beat = hb.usual(s, b)[i]
    clear = (b[i] == b[i + 1]) & (e[i] < o[k, 0]) & (o[k, 1] < s[i + 1]) & ~np.isnan(beat)
    i, k, beat = i[clear], k[clear], beat[clear]
    return np.column_stack((tag.far[k], (o[k, 0] - s[i]) / beat, (s[i + 1] - o[k, 0]) / beat, k))


def own_places(tag):
    """The same for the wearer's own codas, each hidden in turn."""
    s, b, out = tag.start, tag.bout, []
    for i in range(1, len(s) - 1):
        if b[i - 1] == b[i] == b[i + 1]:
            keep = np.arange(len(s)) != i
            beat = hb.usual(s[keep], b[keep])[i - 1]
            if not np.isnan(beat):
                out.append(((s[i] - s[i - 1]) / beat, (s[i + 1] - s[i]) / beat))
    return np.array(out).reshape(-1, 2)


def in_line(tag, far):
    """Clear codas of one kind with a known beat, and how many of them are one usual interval away from both neighbours,
    if the wearer's codas and the codas of this kind are taken together."""
    s, e, b, o = tag.start, tag.end, tag.bout, tag.others[tag.far == far]
    if len(s) < 2 or not len(o):
        return 0, 0
    i = np.searchsorted(s, o[:, 0], "right") - 1
    k = np.flatnonzero((i >= 0) & (i < len(s) - 1))
    i = i[k]
    beat = hb.usual(s, b)[i]
    clear = (b[i] == b[i + 1]) & (e[i] < o[k, 0]) & (o[k, 1] < s[i + 1]) & ~np.isnan(beat)
    every, x, beat = np.sort(np.concatenate((s, o[:, 0]))), o[k[clear], 0], beat[clear]
    n = np.searchsorted(every, x)
    parts = (
        np.column_stack((x - every[np.maximum(n - 1, 0)], every[np.minimum(n + 1, len(every) - 1)] - x)) / beat[:, None]
    )
    return len(x), int(on(parts).sum())


def runs(cohorts):
    print("== Codas one usual interval away from both neighbours, among the wearer's and their own kind together")
    rng = np.random.default_rng((mc.SEED, 9))
    total = lambda tags, far: np.sum([in_line(t, far) for t in tags], 0)
    words = lambda x: f"{x[1]} of {x[0]} ({100 * x[1] / max(x[0], 1):.1f}%)"
    for name, tags in cohorts.items():
        print(f"  {name}, real: near {words(total(tags, False))}, far {words(total(tags, True))}")
        for run in (1, 2, 3):
            for share in (0, 0.05, 0.1, 0.2) if run == 1 else (0.05, 0.1, 0.2):
                some = [mc.world(tags, rng, share=share, joins=0.39, run=run)[0] for _ in range(100)]
                a = [100 * np.divide(*total(w, False)[::-1]) for w in some]
                b = [100 * np.divide(*hb.share(w, False)[::-1]) for w in some]
                print(
                    f"  {name}, {100 * share:.0f}% wrong labels in runs of {run}: near {np.median(a):.0f}% ({np.percentile(a, 5):.0f}-{np.percentile(a, 95):.0f}); by the plan's measure {np.median(b):.0f}% ({np.percentile(b, 5):.0f}-{np.percentile(b, 95):.0f})"
                )


def in_a_row(job):
    name, kind, level, joins, run, number = job
    rng = np.random.default_rng(
        (mc.SEED, 11, number, run, *(round(1000 * x) for x in (level, joins)), *kind.encode(), *name.encode())
    )
    tags, got = mc.world(_JOB[name], rng, joins=joins, share=level if kind == "mistakes" else 0, run=run)
    if kind != "mistakes":
        tags = [hb.hold(t, rng, level, kind == "returns") for t in tags]
    n, hit = np.sum([in_line(t, False) for t in tags], 0)
    return hit / max(n, 1), *hb.statistics(tags)[1:], got


def runs_test(cohorts, procs, each=200):
    print("== The plan's rule with the count that finds mistakes in a row")
    _JOB.update(cohorts)
    for name, tags in cohorts.items():
        n, hit = np.sum([in_line(t, False) for t in tags], 0)
        seen = np.array([hit / n, *hb.statistics(tags)[1:]])
        made = {}
        cells = [("mistakes", f, j, run) for run in (1, 2, 3) for f in mc.SHARES for j in mc.JOINS]
        cells += [(a, k, j, 1) for a in mc.ANSWERS for k in hb.KEPT for j in mc.JOINS]
        with multiprocessing.get_context("fork").Pool(procs) as pool:
            got = iter(pool.map(in_a_row, [(name, *c, i) for c in cells for i in range(each)], chunksize=20))
        for kind, level, j, run in cells:
            made[name, kind if kind != "mistakes" else f"runs of {run}", level, j, 0] = np.array(
                [next(got) for _ in range(each)]
            )
        print(
            f"  {name}, real: {100 * seen[0]:.1f}% of the near codas in line; starts after near codas {np.exp(seen[1]):.2f}"
        )
        for run in (1, 2, 3):
            w = hb.alike(made, name, (f"runs of {run}",), seen, hb.BEATS)
            p = (1 + (w[:, hb.SILENCE] <= seen[hb.SILENCE]).sum()) / (1 + len(w))
            mid, low, high = np.exp(np.percentile(w[:, hb.SILENCE], (50, 5, 95)))
            a, b = 100 * np.percentile(w[:, hb.SHARE], (5, 95))
            deep = np.concatenate([x for k, x in made.items() if k[1] == f"runs of {run}"])
            deep = deep[np.argsort(np.abs(deep[:, hb.SILENCE] - seen[hb.SILENCE]))[: len(deep) // mc.MATCHED]]
            print(
                f"    wrong labels in runs of {run}: with as many in line, {a:.1f} to {b:.1f}% wrong labels and starts of {mid:.2f} ({low:.2f}-{high:.2f}), p {p:.4f}; "
                + "with as deep a silence, {:.0f}% ({:.0f}-{:.0f}) in line".format(
                    *(100 * np.percentile(deep[:, hb.BEATS], (50, 5, 95)))
                )
            )
        w = hb.alike(made, name, mc.ANSWERS, seen, hb.SILENCE)
        p = (1 + (w[:, hb.BEATS] >= seen[hb.BEATS]).sum()) / (1 + len(w))
        print(
            "    holding back after near codas, with as deep a silence: {:.0f}% ({:.0f}-{:.0f}) in line, ".format(
                *(100 * np.percentile(w[:, hb.BEATS], (50, 5, 95)))
            )
            + f"p {p:.4f}"
        )


def on(x, window=hb.BEAT):
    return (x.min(1) > window[0]) & (x.max(1) < window[1]) if len(x) else np.zeros(0, bool)


def without(tag, drop):
    """The tag with some codas labelled another whale taken out."""
    t, keep = copy.copy(tag), np.ones(len(tag.others), bool)
    keep[drop] = False
    t.others, t.far, t.their_bout = tag.others[keep], tag.far[keep], tag.their_bout[keep]
    return t


def coverage(tags):
    """Where the near codas lie: over a coda of the wearer; between two of its codas in a bout, with a known beat or
    not; in a bout of the wearer but before its first or after its last coda; in a bout without the wearer."""
    out = np.zeros(5, int)
    for t in tags:
        full, beat = ~np.isnan(t.end), hb.usual(t.start, t.bout) if len(t.start) > 1 else np.zeros(0)
        for (x, y), bout in zip(t.others[~t.far], t.their_bout[~t.far], strict=True):
            i = np.searchsorted(t.start, x, "right") - 1
            inside = 0 <= i < len(t.start) - 1 and t.bout[i] == t.bout[i + 1] == bout
            if ((t.start[full] <= y) & (t.end[full] >= x)).any():
                out[0] += 1
            elif inside:
                out[2 if np.isnan(beat[i]) else 1] += 1
            else:
                out[3 if (t.bout == bout).any() else 4] += 1
    return out


def edges(tags):
    """At the edges of the wearer's bouts, a hidden coda has the wearer on one side only. For every bout with a known
    beat at that edge: is the first coda of this kind beyond it one usual interval away? Counts for the wearer's own
    outermost codas, hidden in turn, and for far and near codas: bouts with such a coda, and how many fit."""
    out = np.zeros((3, 2), int)
    for t in tags:
        for bout in np.unique(t.bout):
            s = t.start[t.bout == bout]
            for way in (1, -1):  # after the last coda, before the first
                x = np.sort(way * s)
                if len(x) > hb.LEAST + 1:
                    out[0] += 1, hb.BEAT[0] < (x[-1] - x[-2]) / np.median(np.diff(x[:-1])[-hb.AROUND :]) < hb.BEAT[1]
                if len(x) > hb.LEAST:
                    beat = np.median(np.diff(x)[-hb.AROUND :])
                    for row, far in ((1, True), (2, False)):
                        y = way * t.others[(t.far == far) & (t.their_bout == bout), 0]
                        y = y[y > x[-1] + 1]
                        if len(y):
                            out[row] += 1, hb.BEAT[0] < (y.min() - x[-1]) / beat < hb.BEAT[1]
    return out


def rebout(tag, real):
    """The nearest bout in time for every coda labelled another whale: miscredit.world reorders them, not their bouts."""
    t, first = copy.copy(tag), np.full(len(real.close), np.inf)
    np.minimum.at(first, real.bout, real.start)
    np.minimum.at(first, real.their_bout, real.others[:, 0])
    x = t.others[:, :1]
    t.their_bout = np.maximum(np.maximum(first - x, x - real.close), 0).argmin(1) if len(x) else np.zeros(0, int)
    return t


def tested(tag):
    """The tag with only those codas marked near that the frozen count looks at."""
    t, p = copy.copy(tag), places(tag)
    t.far = np.ones(len(tag.others), bool)
    t.far[p[p[:, 0] == 0, 3].astype(int)] = False
    return t


def looks(tags):
    """Near codas in line, far codas in line and the difference; bouts whose first near coda beyond the wearer's codas is
    one beat away (all in percent); the wearer's starts after the near codas that the frozen count looks at, and after
    all near codas."""
    near, far = (100 * np.divide(*np.sum([in_line(t, kind) for t in tags], 0)[::-1]) for kind in (False, True))
    n, hit = edges(tags)[2]
    ratios = [np.exp(mc.measure(x)[mc.CLOSE]) for x in ([tested(t) for t in tags], tags)]
    return near, far, near - far, 100 * hit / max(n, 1), *ratios


# share of wrong labels and part of the starts made that give the silence seen; joins that give the joining seen,
# without and with wrong labels
SAME = {"S19A": (0.08, 0.55, 0.22, 0.39), "S04": (0.04, 0.9, 0.15, 0.2)}


def look(job):
    name, wrong, run, kept, joins, number = job
    rng = np.random.default_rng(
        (mc.SEED, 13, number, run, *(round(1000 * x) for x in (wrong, kept, joins)), *name.encode())
    )
    real = _JOB[name]
    tags = mc.world(real, rng, joins=joins, share=wrong, run=run)[0]
    if kept < 1:
        tags = [hb.hold(t, rng, kept, number % 2 == 1) for t in tags]
    return looks([rebout(t, r) for t, r in zip(tags, real, strict=True)])


def yardsticks(cohorts, procs, each=400):
    _JOB.update(cohorts)
    print(
        "== In line, %: near codas; far codas; near minus far. Bouts whose first near coda beyond the wearer's codas is one beat away, %. Starts after the near codas that the frozen count looks at; after all near codas"
    )
    for name, tags in cohorts.items():
        assert all((rebout(t, t).their_bout == t.their_bout).all() for t in tags)
        seen, (wrong, kept, none, some) = np.array(looks(tags)), SAME[name]
        print(
            f"  {name}, real: " + "; ".join(f"{x:.{0 if k == 3 else 2 if k > 3 else 1}f}" for k, x in enumerate(seen))
        )
        cases = {"no wrong labels, nobody responds": (0, 1, 1, none)}
        cases |= {f"{100 * wrong:.0f}% wrong labels in runs of {r}": (wrong, r, 1, some) for r in (1, 2, 3)}
        cases[f"makes {kept} of its starts after near codas"] = (0, 1, kept, none)
        for words, case in cases.items():
            with multiprocessing.get_context("fork").Pool(procs) as pool:
                w = np.array(pool.map(look, [(name, *case, i) for i in range(each)], chunksize=10))
            mid, low, high = np.percentile(w, (50, 5, 95), axis=0)
            print(
                f"  {name}, {words}: "
                + "; ".join(
                    "{:.{d}f} ({:.{d}f} to {:.{d}f})".format(*x, d=0 if k < 4 else 2)
                    for k, x in enumerate(zip(mid, low, high, strict=True))
                )
                + f". As low as here: near minus far {(w[:, 2] <= seen[2]).sum()}, bouts {(w[:, 3] <= seen[3]).sum()}, starts after those near codas {(w[:, 4] <= seen[4]).sum()} of {each}"
            )


def six(data):
    """The six near codas of sw061b that T-1232 found in the wearer's direction, by their line in the table of S19A."""
    import catch_up as cu

    m, oc = cu.load(data)
    cohorts, _, clip_of = cu.cohorts(m, oc, data)
    _, flagged, _, _, ctx = cohorts["S19A"]
    c = ctx["sw061b"]
    far = mc.distant("S19A", "sw061b", c, cu.signatures(cohorts, clip_of), clip_of)
    line = [r["line"] for r in c["group"] if r["focal"] == 0 and r["complete"]]
    known = {
        line[int(k)]: (x, y)
        for _, x, y, k in places(mc.Tag(oc.U, c["group"], c["clusters"], c["blocks"], flagged, far))
    }
    print("== sw061b, near codas from the wearer's direction: beats since its last coda and to its next")
    for n in (105, 106, 152, 153, 154, 155):
        print(
            f"  line {n}: "
            + (
                "not between two of its codas with a known beat"
                if n not in known
                else "{:.2f} and {:.2f}".format(*known[n])
            )
        )


def describe(cohorts):
    for name, tags in cohorts.items():
        near = [p[p[:, 0] == 0] for p in map(places, tags)]
        far = np.concatenate([p[p[:, 0] == 1, 1:3] for p in map(places, tags)])
        own = np.concatenate([own_places(t) for t in tags])
        every = np.concatenate([p[:, 1:3] for p in near])
        print(f"== {name}: on the beat, for other windows: hidden codas of the wearer; far codas; near codas")
        for w in ((0.8, 1.25), hb.BEAT, (2 / 3, 1.5)):
            shares = "; ".join(
                f"{on(x, w).sum()} of {len(x)} ({100 * on(x, w).mean():.1f}%)" for x in (own, far, every)
            )
            print(f"  {w[0]:.2f} to {w[1]:.2f}: {shares}")
        print(
            "  the whole silence around the coda, in usual intervals, quartiles: "
            + "; ".join(
                "{:.2f} {:.2f} {:.2f}".format(*np.percentile(x.sum(1), (25, 50, 75))) for x in (own, far, every)
            )
        )
        steady = [
            np.where(t.bout[1:] == t.bout[:-1], np.diff(t.start), np.nan) / hb.usual(t.start, t.bout) for t in tags
        ]
        steady = np.concatenate(steady)
        steady = steady[~np.isnan(steady)]
        print(
            f"  intervals of the wearer within 10% of its usual one: {100 * (abs(steady - 1) < 0.1).mean():.0f}% of {len(steady)}"
        )
        ends = "; ".join(f"{hit} of {n} ({100 * hit / max(n, 1):.0f}%)" for n, hit in edges(tags))
        print(f"  one beat beyond the wearer's bout: its own outermost codas, hidden; far codas; near codas: {ends}")
        where = coverage(tags)
        print(
            f"  near codas: {where[0]} overlap the wearer; between two of its codas {where[1]} with a known beat, {where[2]} without; {where[3]} before its first or after its last coda of a bout; {where[4]} in bouts without it"
        )
        print(
            "  by tag, near codas on the beat (tags with 5 or more): "
            + ", ".join(f"{on(p[:, 1:3]).sum()} of {len(p)}" for p in near if len(p) >= 5)
        )
        alone = [without(t, p[on(p[:, 1:3]), 3].astype(int)) for t, p in zip(tags, near, strict=True)]
        a, b = mc.measure(tags), mc.measure(alone)
        print(
            f"  starts after near codas {np.exp(a[mc.CLOSE]):.2f}; without the near codas on the beat {np.exp(b[mc.CLOSE]):.2f} (this drops codas by what follows them, so it is no test)"
        )


def figure(tags):
    side, gap, left, top, most = 250, 34, 62, 34, 2.6
    at = lambda v: min(v, most) / most * side
    sets = (
        ("the wearer's own, hidden in turn", np.concatenate([own_places(t) for t in tags]), "#8a8a8a"),
        (
            "another whale, unlike the wearer",
            np.concatenate([p[p[:, 0] == 1, 1:3] for p in map(places, tags)]),
            "#1f5f8b",
        ),
        (
            "another whale, like the wearer",
            np.concatenate([p[p[:, 0] == 0, 1:3] for p in map(places, tags)]),
            "#c0392b",
        ),
    )
    wide = left + 3 * side + 2 * gap + 14
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {wide} {top + side + 58}" font-family="sans-serif" font-size="14">',
        f'<rect width="{wide}" height="{top + side + 58}" fill="#fff"/>',
    ]
    for c, (words, x, color) in enumerate(sets):
        x0, y0 = left + c * (side + gap), top + side
        out.append(
            f'<text x="{x0 + side / 2}" y="20" text-anchor="middle" fill="{color}" font-weight="bold">{words}</text>'
        )
        out.append(f'<rect x="{x0}" y="{top}" width="{side}" height="{side}" fill="none" stroke="#ccc"/>')
        a, b = at(hb.BEAT[0]), at(hb.BEAT[1])
        out.append(
            f'<rect x="{x0 + a:.1f}" y="{y0 - b:.1f}" width="{b - a:.1f}" height="{b - a:.1f}" fill="#f4c430" opacity="0.35"/>'
        )
        for v in (0, 1, 2):
            out.append(f'<text x="{x0 + at(v):.1f}" y="{y0 + 18}" text-anchor="middle" fill="#555">{v}</text>')
            if not c:
                out.append(f'<text x="{x0 - 8}" y="{y0 - at(v) + 5:.1f}" text-anchor="end" fill="#555">{v}</text>')
        dots = "".join(f'<circle cx="{x0 + at(p):.1f}" cy="{y0 - at(q):.1f}" r="2.4"/>' for p, q in x)
        out.append(f'<g fill="{color}" opacity="0.5">{dots}</g>')
        out.append(
            f'<text x="{x0 + side - 6}" y="{top + 18}" text-anchor="end" fill="#222">{100 * on(x).mean():.0f}% on the beat</text>'
        )
    out.append(
        f'<text x="{left + (3 * side + 2 * gap) / 2}" y="{top + side + 42}" text-anchor="middle" fill="#555">beats since the wearer\'s last coda</text>'
    )
    out.append(
        f'<text transform="translate(20 {top + side / 2}) rotate(-90)" text-anchor="middle" fill="#555">beats to its next coda</text></svg>'
    )
    Path(__file__).with_name("hidden-beat.svg").write_text("\n".join(out) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path)
    ap.add_argument("--figure", action="store_true")
    ap.add_argument("--companions", action="store_true")
    ap.add_argument("--runs", action="store_true")
    ap.add_argument("--runs-test", action="store_true")
    ap.add_argument("--yardsticks", action="store_true")
    ap.add_argument("--procs", type=int, default=1)
    args = ap.parse_args()
    cohorts = mc.load(args.data)
    if args.figure:
        return figure(cohorts["S19A"])
    if args.runs_test:
        return runs_test(cohorts, args.procs)
    if args.yardsticks:
        return yardsticks(cohorts, args.procs)
    if args.runs:
        return runs(cohorts)
    if args.companions:
        return companions(cohorts, args.procs)
    describe(cohorts)
    six(args.data)


if __name__ == "__main__":
    main()
