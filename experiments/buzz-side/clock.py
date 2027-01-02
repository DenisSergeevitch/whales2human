"""T-1286. Replay the side decision as UTC starts cross minute edges."""
import argparse
import contextlib
import copy
import gzip
import hashlib
import io
import itertools
import math
import re
import runpy
import struct
from dataclasses import replace
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SCORE = runpy.run_path(str(HERE / "score.py"))
CHECK = runpy.run_path(str(HERE / "check.py"))
PAIRS = SCORE["LATE"]
ARCHIVE = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"
MINUTE = 60_000


def read_starts(path):
    """T-2648 XDR layout. Read only deployment codes, GMTtime and labels."""
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != ARCHIVE:
            raise ValueError("Expected OSF g698z experiment_clean.RData v1")
    base, n = 527381899, 53567
    with gzip.open(path) as f:
        f.seek(base)
        data = f.read(534988661 - base)
    for offset, header in [(527381907, 781), (528025525, 782), (528882689, 16)]:
        if struct.unpack_from(">II", data, offset - base) != (header, n):
            raise ValueError("Unexpected event vector")
    names = re.findall(rb"sw\d{2}_\d{3}[abcd]", data[16 + 4*n:527596981 - base])
    if len(set(names)) != 44 or len(names) != 44:
        raise ValueError("Unexpected deployment levels")
    ids = np.frombuffer(data, ">i4", n, 16)
    utc = np.frombuffer(data, ">f8", n, 528025533 - base)
    starts = {k: [] for pair in PAIRS.values() for k in pair}
    pos = 528882697 - base
    for row, (code, t) in enumerate(zip(ids, utc), 1):
        flag, size = struct.unpack_from(">Ii", data, pos)
        if flag & 255 != 9 or size < -1 or not 1 <= code <= len(names):
            raise ValueError(f"Unexpected event at row {row}")
        pos += 8
        label = data[pos:pos + max(size, 0)]
        pos += max(size, 0)
        tag = names[code-1].decode("ascii")
        if label == b"BUZZ" and tag.startswith("sw19_") and tag[5:] in starts and np.isfinite(t):
            starts[tag[5:]].append((row, round(float(t)*1000)))
    if not all(starts.values()):
        raise ValueError("Missing event stream for a test tag")
    return starts


def rebin(tag, times):
    """A shifted event leaves one minute and enters another, once per recording."""
    indices = (np.asarray(times) - tag.t[0]*100) // MINUTE
    present = np.zeros(len(tag.t), bool)
    present[indices[(indices >= 0) & (indices < len(tag.t))]] = True
    return replace(tag, mark=np.where(np.isfinite(tag.mark), present, np.nan))


def offsets(tag, events, used):
    """Keep one representative of every distinct mask for this recorder."""
    times = np.array([t for _, t in events])
    residue = (times - tag.t[0]*100) % MINUTE
    # At equality the start already belongs to the later minute.
    crossings = np.where(residue <= 1000, -residue, MINUTE-residue)
    choices = {}
    for d in sorted({-1000, 0, 1000, *crossings[abs(crossings) <= 1000]}):
        changed = rebin(tag, times + d)
        choices[changed.mark[used].tobytes()] = changed
    return list(choices.values())


def fixed_options(tags, starts, pair):
    # Include the extra history and target rows reached by the clock controls.
    rows = [w[1] for shift in (-15, 0, 15)
            for w in SCORE["windows"](tags, pair, shift)]
    options = []
    for side, k in enumerate(pair):
        target = np.flatnonzero(np.isin(tags[k].row, np.asarray(rows)[:, side]))
        used = np.unique(target[:, None] - [0, 2, 3, 4, 5, 6])
        options.append(offsets(tags[k], starts[k], used))
    for a, b in itertools.product(*options):
        yield {**tags, pair[0]: a, pair[1]: b}


def clock_options(tags, pair):
    right = tags[pair[1]]
    nominal = [w[1] for w in SCORE["windows"](tags, pair)]
    for delta in range(-20, 21):
        changed = {**tags, pair[1]: replace(right, t=right.t + delta)}
        if [w[1] for w in SCORE["windows"](changed, pair)] != nominal:
            raise ValueError("A whole-clock shift changed the target roster")
        yield changed


def evaluate(tags, group, train, rng, writer=None):
    with contextlib.redirect_stdout(io.StringIO()):
        full, _, side, _, null, gains, support = SCORE["evaluate"](
            group, PAIRS[group], tags, train, rng, writer)
    if not support:
        raise ValueError(f"Insufficient support for {group}")
    return np.r_[side[0]-side[2], side[1]-side[2], full[1]-full[2],
                 min(gains), null-side[2]]


def bounds(label, variants, train):
    # For fixed training, each pair contributes separately to the mean.
    # Verify that the next pair always sees the same rotation generator state.
    rng = np.random.default_rng(241)
    scores = []
    for group, pair in PAIRS.items():
        result = []
        with contextlib.redirect_stdout(io.StringIO()):
            options = list(variants(pair))
        for tags in options:
            trial = copy.deepcopy(rng)
            result.append(evaluate(tags, group, train, trial))
            if len(result) > 1 and trial.bit_generator.state != after.bit_generator.state:
                raise ValueError("Rotation streams depend on earlier offsets")
            after = trial
        rng = after
        scores.append(np.array(result))
    low = np.array([r.min(axis=0) for r in scores])
    high = np.array([r.max(axis=0) for r in scores])
    h, c, joint, clock = low.mean(axis=0)[:4]
    omit = (low[:, 1].sum() - low[:, 1].max()) / 3
    # A rotation whose best possible mean loss still loses can never tie or win.
    keep = low[:, 4:].mean(axis=0) <= 1e-12
    ties = int(keep.sum())
    if ties > 1:
        # Combine pair contributions only for the remaining rotations.
        first, second, third, fourth = [r[:, 4:][:, keep] for r in scores]
        other = second[:, None, None] + third[None, :, None] + fourth[None, None, :]
        ties = max(int(((one + other) <= 4e-12).sum(axis=-1).max()) for one in first)
    sizes = [len(r) for r in scores]
    print(label, "options", *sizes, "combinations", math.prod(sizes))
    print("H-F by pair", *(f"{a:+.9f}..{b:+.9f}" for a, b in zip(low[:, 0], high[:, 0])))
    print("C-F by pair", *(f"{a:+.9f}..{b:+.9f}" for a, b in zip(low[:, 1], high[:, 1])))
    # Count simultaneous gains on the same option. This is descriptive only.
    both = [np.count_nonzero((r[:, 0] > 0) & (r[:, 1] > 0)) for r in scores]
    print("options beating both H and C",
          *(f"{group}={wins}/{n}" for group, wins, n in zip(PAIRS, both, sizes)))
    print("mean C-F range", f"{c:.9f}", f"{high[:,1].mean():.9f}",
          "min H-F, joint C-F, omission, clock", *(f"{x:.9f}" for x in (h, joint, omit, clock)))
    print("rotations tying or beating F, upper bound", ties, "of 999")
    if min(h, c) < .002 or (low[:, 1] > 0).sum() < 3 or min(joint, omit, clock) <= 0 or ties > 49:
        raise ValueError("Cannot certify all offsets as candidates")
    print("CANDIDATE on reused pairs for every offset combination")


class Rows:
    """Receive the original scorer's per-window output without writing the inputs."""

    def __init__(self):
        self.rows = []

    def writerow(self, row):
        self.rows.append(row)


def direct(name, tags, train, expected):
    rows = Rows()
    rng = np.random.default_rng(241)
    scores = np.array([evaluate(tags, group, train, rng, rows) for group in PAIRS])
    # Independent window builder, weighted least squares and forecast in check.py.
    test = CHECK["samples"](tags, CHECK["TEST"])
    keys, cues, y, _ = test
    p, contrast = CHECK["forecast"](CHECK["samples"](tags, CHECK["TRAIN"]), test)
    if keys != [tuple(r[:3]) for r in rows.rows] or len(keys) != 1121:
        raise ValueError("Different target windows")
    np.testing.assert_array_equal([r[3:7] for r in rows.rows], np.column_stack((cues, y)))
    np.testing.assert_allclose([r[7:] for r in rows.rows], p.reshape(-1, 8), rtol=0, atol=1e-9)
    h, c, joint, clock = scores.mean(axis=0)[:4]
    saved = scores[:, 1]
    omit = (saved.sum() - saved.max()) / 3
    tail = int((scores[:, 4:].mean(axis=0) <= 1e-12).sum())
    if min(h, c) < .002 or (saved > 0).sum() < 3:
        verdict = "RETIRE"
    elif min(omit, clock, joint) > 0 and tail <= 49:
        verdict = "CANDIDATE"
    else:
        verdict = "INCONCLUSIVE"
    print(name, len(keys), "singles", (y.sum(axis=1) == 1).sum(),
          "H-F, C-F", f"{h:+.9f}", f"{c:+.9f}", "rotation tail", tail, verdict)
    print("H-F by pair", *(f"{v:+.9f}" for v in scores[:, 0]))
    print("C-F by pair", *(f"{v:+.9f}" for v in saved))
    for group, row in zip(PAIRS, scores):
        use = np.array([key[0] == group for key in keys])
        losses = CHECK["scores"](y[use], p[use], contrast[use])
        np.testing.assert_allclose(row[:2], losses[:2] - losses[2], rtol=0, atol=1e-9)
        if name == "UTC":
            single = (y.sum(axis=1) == 1) & use
            wrong = (p[single, :3, 0] >= p[single, :3, 1]) != y[single, :1]
            print(group, "singles", single.sum(), "misses H C F", *wrong.sum(axis=0))
    if name == "UTC":
        boot = np.mean(list(itertools.product(saved, repeat=4)), axis=1)
        print("C-F resample 2.5/97.5%", *(f"{x:+.9f}" for x in np.quantile(boot, [.025, .975])))
    if verdict != expected:
        raise ValueError(f"Expected {expected}, got {verdict}")


def main(folder):
    if not __debug__:
        raise ValueError("Keep assertions enabled")
    original = SCORE["parent"]["source"]["read"](folder, False)
    starts = read_starts(folder / "experiment_clean.RData")
    with contextlib.redirect_stdout(io.StringIO()):
        train = SCORE["design"]([(m, SCORE["windows"](original, m)) for m in SCORE["EARLY"].values()])

    def moved(changes, default=0):
        tags = original.copy()
        for k, events in starts.items():
            times = [t + changes.get(row, default) for row, t in events]
            tags[k] = rebin(original[k], times)
        return tags

    paired = moved({})
    for k in starts:
        a, b = original[k].mark, paired[k].mark
        added = np.sum((a == 0) & (b == 1))
        print(k, "starts", len(starts[k]), "restored", added)
        if np.any((a == 1) & (b == 0)) or added != {"244a": 140, "255b": 117}.get(k, 0):
            raise ValueError(f"Unexpected repair on {k}")
    direct("original", original, train, "RETIRE")
    direct("UTC", paired, train, "CANDIDATE")
    for d in (-1000, 1000):
        direct(f"{d:+d} ms", moved({}, d), train, "CANDIDATE")

    independent = runpy.run_path(str(HERE / "clock_events.py"))["independent"]
    witness = independent(CHECK, original, starts, paired, moved)
    direct("individual moves", moved(witness), train, "RETIRE")
    bounds("fixed", lambda pair: fixed_options(paired, starts, pair), train)
    bounds("whole clock", lambda pair: clock_options(paired, pair), train)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    main(parser.parse_args().folder)
