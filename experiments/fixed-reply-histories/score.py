"""Audit whether tempo controls can keep the same reply and self-history values."""
from collections import defaultdict
import csv
from fractions import Fraction
from hashlib import sha256
from itertools import permutations, product
from math import prod
from pathlib import Path
from runpy import run_path
from statistics import mean
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
W = run_path(str(ROOT / "recheck-cue-tempo-window/score.py"))
F = run_path(str(ROOT / "recheck-reply-target-weighting/score.py"))
DEV, LATER = F["DEV"], F["LATER"]
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def split_names(source, other):
    if sha256(other.read_bytes()).hexdigest() != S19A:
        raise ValueError("Expected the pinned S19A table")
    with TemporaryDirectory() as work:
        subprocess.run([sys.executable, "-IB", str(ROOT / "conversation-borders/make.py"),
                        other, source, work, "both"], check=True, stdout=subprocess.DEVNULL)
        with (Path(work) / "dialogues.csv").open(encoding="utf-8-sig", newline="") as f:
            return {i: r["REC"] for i, r in enumerate(csv.DictReader(f), 2)}


def roster(recordings, names=None):
    # Within each split REC the renumbering in #5313 preserves role equality.
    streams = defaultdict(list)
    for rec, marks in recordings.items():
        for mark in marks:
            streams[names[mark.row] if names else rec].append(mark)
    rows, histories = defaultdict(list), {}
    for rec, marks in sorted(streams.items()):
        for cue in marks:
            _, case = F["select"](marks, cue)
            if case is None:
                continue
            reply = next(m for m in marks if m.row == case.reply)
            past = next(m for m in reversed(marks) if m.role == reply.role
                        and cue.start - 60 <= m.start < cue.start)
            if past.tempo != case.base[0]:
                raise ValueError("Different prior tempo")
            histories[cue.row] = past.row
            rows[rec[:6]].append((rec, cue, reply, case))
    return rows, histories


def projected_end(cue, donor):
    span = (sum(donor.gaps) if len(donor.gaps) == len(cue.gaps)
            else len(cue.gaps) * (sum(donor.gaps) / len(donor.gaps)))
    return cue.start + span


def allowed(cue, reply, donor):
    end = projected_end(cue, donor)
    return end < reply.start <= end + 10


def graphs(rows, control, locked):
    blocks = defaultdict(list)
    for rec, cue, reply, _ in rows:
        kind = sum(len(cue.gaps) + 1 > limit for limit in (3, 4, 5, 9))
        blocks[rec, cue.role, kind if control == "C" else None].append((cue, reply, kind))
    for block in blocks.values():
        values = [cue.tempo for cue, _, _ in block]
        edges = [{j for j, (donor, _, k) in enumerate(block)
                  if k == kind and (cue.row not in locked or values[i] == values[j])
                  and allowed(cue, reply, donor)}
                 for i, (cue, reply, kind) in enumerate(block)]
        yield block, values, edges


def support(rows, control, locked):
    mobile, fixed = set(), Fraction(1)
    for block, values, edges in graphs(rows, control, locked):
        n = len(block)
        if control == "I":
            shifts = [s for s in range(n) if all((i-s) % n in e for i, e in enumerate(edges))]
            fixed *= Fraction(sum(all(v == values[i-s] for i, v in enumerate(values))
                                  for s in shifts), len(shifts))
            moves = [any(v != values[i-s] for s in shifts) for i, v in enumerate(values)]
        else:
            labels = W["components"](edges)
            moves = [any(labels[i] == labels[j] and values[i] != values[j] for j in e)
                     for i, e in enumerate(edges)]
        mobile.update(cue.row for (cue, _, _), move in zip(block, moves) if move)
    return mobile, fixed


def panel(rows, histories, tag):
    cases = rows[tag]
    answers = {reply.row for _, _, reply, _ in cases}
    prior = {histories[cue.row] for _, cue, _, _ in cases}
    locks = [set(), answers, prior, answers | prior]
    counts = [len(cases)]
    for control in ("I", "C"):
        options = [support(cases, control, keys) for keys in locks]
        window, answer, history, both = [pair[0] for pair in options]
        direct = window & locks[-1]
        assert both <= (answer & history) <= window and not (both & direct)
        counts += [len(x) for x in (window, answer, history, both, direct, window - both - direct)]
        if control == "I":
            floor = options[-1][1]
    return counts, floor, both


def parts(rows, tag, mobile, shared):
    train = [case for t in DEV if t != tag for *_, case in rows[t]]
    base, full = [F["fit"](train, add, shared) for add in (False, True)]
    gain = [0., 0.]
    for *_, case in rows[tag]:
        diff = (base(case) - case.outcome)**2 - (full(case) - case.outcome)**2
        gain[int(case.cue not in mobile)] += diff / len(rows[tag])
    return gain


def report(rows, histories, split=False):
    results = {t: panel(rows, histories, t) for t in DEV + LATER}
    groups = {"dev": DEV, "omit061b": [t for t in DEV if t != "sw061b"], "later": LATER}
    print("split" if split else "original", "N  I: window reply history both direct indirect  C: same  I-floor")
    for label, tags in [*((t, [t]) for t in DEV + LATER), *groups.items()]:
        print(label, *map(sum, zip(*(results[t][0] for t in tags))), prod(results[t][1] for t in tags))
    if split:
        return
    print("gain: C-movable remaining total, then same with shared tempo")
    scores = {}
    for tag in DEV + LATER:
        scores[tag] = []
        for shared in (False, True):
            gain = parts(rows, tag, results[tag][2], shared)
            scores[tag].extend([*gain, sum(gain)])
    for name in ("dev", "later"):
        scores[name] = list(map(mean, zip(*(scores[t] for t in groups[name]))))
    for label, values in scores.items():
        print(label, *(f"{v:+.7f}" for v in values))


def choices(rows, locked):
    """Enumerate all supported C assignments on one later date, identity first."""
    for block, _, edges in graphs(rows, "C", locked):
        labels = W["components"](edges)
        for label in sorted(set(labels.values())):
            nodes = [i for i in range(len(block)) if labels[i] == label]
            if len(nodes) > 1:
                yield [[(block[i][0], block[j][0]) for i, j in zip(nodes, perm)]
                       for perm in permutations(nodes)
                       if all(j in edges[i] for i, j in zip(nodes, perm))]


def projections(rows, recordings, histories):
    locked = {b.row for _, _, b, _ in rows} | set(histories.values())
    pools = list(choices(rows, locked))
    records = {rec: recordings[rec] for rec, *_ in rows}
    expected = {a.row: case for _, a, _, case in rows}
    for draw in product(*pools):
        changes = {a.row: SimpleNamespace(row=a.row, role=a.role, start=a.start, valid=True,
                                          end=projected_end(a, d), tempo=d.tempo)
                   for pairs in draw for a, d in pairs if a.row != d.row}
        cases = {}
        for marks in records.values():
            timeline = [changes.get(m.row, m) for m in marks]
            for cue in timeline:
                _, case = F["select"](timeline, cue)
                if case is not None:
                    cases[cue.row] = case
        assert cases.keys() == expected.keys()
        for key, case in cases.items():
            ref = expected[key]
            assert (case.reply, case.outcome, case.base[:-1]) == (ref.reply, ref.outcome, ref.base[:-1])
        if not changes:
            assert cases == expected
        yield cases


def ranks(rows, recordings, histories, split_rows):
    # Refit two post hoc training sensitivities on the same later test cases.
    train = [c for t in DEV for *_, c in rows[t]]
    cutoff = [c for t in DEV for _, cue, reply, c in rows[t]
              if t != "sw106a" or max(cue.end, reply.end) <= 30625]
    split = [c for t in DEV for *_, c in split_rows[t]]
    fits = [[F["fit"](data, add, shared) for add in (False, True)]
            for data in (train, cutoff, split) for shared in (False, True)]
    scores = {}
    mobile = set()
    for t in LATER:
        mobile.update(panel(rows, histories, t)[2])
        scores[t] = []
        cache = {}
        for cases in projections(rows[t], recordings, histories):
            # Score a case only once per distinct set of predictors.
            for c in cases.values():
                if c not in cache:
                    cache[c] = [(base(c) - c.outcome)**2 - (full(c) - c.outcome)**2
                                for base, full in fits]
            scores[t].append([sum(col)/len(cases) for col in zip(*(cache[c] for c in cases.values()))])
    print("later assignments by date", *(len(scores[t]) for t in LATER))
    for k, (base, full) in enumerate(fits):
        deltas = []
        for tag in LATER:
            deltas.extend(abs(base(c) - c.outcome) - abs(full(c) - c.outcome)
                          for *_, c in rows[tag] if c.cue in mobile)
        print(("original", "tag-cutoff", "split-train")[k//2], "shared" if k%2 else "primary", "wins ties losses:",
              sum(d > 1e-12 for d in deltas), sum(abs(d) <= 1e-12 for d in deltas),
              sum(d < -1e-12 for d in deltas))
        print("omit true-gain assignments above tied below min max")
        for omit in (["none", *LATER] if k < 2 else ["none"]):
            arrays = [[s[k] for s in scores[t]] for t in LATER if t != omit]
            real = mean(a[0] for a in arrays)
            values = [sum(x)/len(x) for x in product(*arrays)]
            above = sum(v > real + 1e-12 for v in values)
            below = sum(v < real - 1e-12 for v in values)
            print(omit, f"{real:+.7f}", len(values), above, len(values)-above-below, below,
                  f"{min(values):+.7f}", f"{max(values):+.7f}")


def main(source, other):
    recordings = F["read"](source)
    rows, histories = roster(recordings)
    parent, _ = W["read_cases"](source)
    for t, cases in parent.items():
        assert [(a.row, b.row) for _, a, b in cases] == [(a.row, b.row) for _, a, b, _ in rows[t]]
    report(rows, histories)
    split, past = roster(recordings, split_names(source, other))
    ranks(rows, recordings, histories, split)
    report(split, past, split=True)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: score.py dialogues.csv S19A.csv")
    main(*map(Path, sys.argv[1:]))
