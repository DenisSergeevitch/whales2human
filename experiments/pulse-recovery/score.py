"""Probe directional sensitivity on original backgrounds and rank B returns."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd

MS = 60  # samples
EDGE = 1100 * MS
STEP = 200 * MS
PINS = Path(__file__).with_name("files.sha256")


@dataclass(frozen=True)
class Mark:
    clip: str
    row: int
    role: object
    times: tuple

    @property
    def t(self):
        return self.times[0]

    @property
    def gaps(self):
        return tuple(b - a for a, b in zip(self.times, self.times[1:]))


def read(root):
    sheets, audio = {}, {}
    for line in PINS.read_text().splitlines():
        digest, name = line.split()
        path = root / name
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        if path.suffix == ".flac":
            audio[path.stem] = path
            continue
        tab = xlrd.open_workbook(path).sheet_by_index(0)
        calls = []
        for i in range(1, tab.nrows):
            row = tab.row_values(i)
            times = tuple(round(60000 * v) for v in row[4:] if v != "")
            assert len(times) == row[0] >= 2 and sorted(set(times)) == list(times)
            calls.append(Mark(path.stem, i + 1, row[1], times))
        sheets[path.stem] = sorted(calls, key=lambda a: a.t)

    assert len(sheets) == 30 and len(audio) == 27
    disputed = set()
    for a, b in combinations([m for sheet in sheets.values() for m in sheet], 2):
        if a.clip[:5] != b.clip[:5]:
            continue
        if a.clip == b.clip and {a.role, b.role} == {0, 1}:
            if any(abs(u - v) <= 2 * MS for u, v in product(a.times, b.times)):
                disputed.add(a.clip)
        if a.clip[:6] != b.clip[:6] and a.role == b.role == 1 and len(a.times) == len(b.times):
            if all(abs(u - v) <= 2 * MS for u, v in zip(a.gaps, b.gaps)):
                print("conflicting wearer", a.clip, a.row, b.clip, b.row)
                disputed.update([a.clip, b.clip])
    flow = Counter()
    use = {}
    for name, calls in sheets.items():
        if name not in audio:
            reason = "other view"
        elif {m.role for m in calls} != {0, 1}:
            reason = "roles"
        elif name in {"sw140b_Coda_27", "sw143a_Coda_8"}:
            reason = "prior dispute"
        elif name in disputed:
            reason = "two credits"
        else:
            reason = "use"
            use[name] = (audio[name], calls)
        flow[reason] += 1
        flow[reason + " rows"] += len(calls)
    print("selection", dict(flow))
    return use


# At sample i use |x[i] - x[i-1]|. Resolve tied maxima at the earliest sample.
def detected(x, t):
    if t < 75 * MS + 1 or t + 25 * MS >= len(x):
        return False
    d = np.abs(np.diff(x[t - 75 * MS - 1 : t + 25 * MS + 1]))
    cut = 12 * max(1, np.median(d[: 50 * MS]))
    band = d[50 * MS :]
    return bool(abs(band.argmax() - 25 * MS) <= 5 * MS and band.max() >= cut)


def pulse(x, t):
    fade = (1 - np.cos(np.linspace(0, np.pi, MS + 1))) / 2
    w = np.ones(10 * MS + 1)
    w[: MS + 1] = fade
    w[-MS - 1 :] = fade[::-1]
    return x[t - 5 * MS : t + 5 * MS + 1] * w


def insert(x, t, donors):
    """Compare each independent injection with this unmodified site."""
    h = 5 * MS
    n = len(donors)
    part = x[t - h - 1 : t + h + 1]
    mix = np.broadcast_to(part, (n, len(part))).copy()
    mix[:, 1:] += donors
    clipped = np.any((mix > 32767) | (mix < -32768), axis=1).sum()
    if detected(x, t):
        return np.zeros(n, bool), n, int(clipped)
    np.clip(mix, -32768, 32767, out=mix)
    # Taper has zero endpoints, so the outer difference samples never change.
    d = np.abs(np.diff(x[t - 75 * MS - 1 : t + 25 * MS + 1]))
    band = d[50 * MS :]
    inside = np.abs(np.diff(mix, axis=1))
    height = inside.max(axis=1)
    winner = (height > band[: 20 * MS].max()) & (height >= band[30 * MS + 1 :].max())
    aligned = (
        abs(inside.argmax(axis=1) - np.abs(np.diff(donors, axis=1)).argmax(axis=1) - 1) <= MS
    )
    return winner & aligned & (height >= 12 * max(1, np.median(d[: 50 * MS]))), 0, int(clipped)


def probes(x, center, bank, a, gain, details):
    stats = Counter(centers=1)
    for sign, side in [(-1, "before"), (1, "after")]:
        marks = [m for m in a if STEP <= sign * (m.t - center) < 1000 * MS]
        stats["all_" + side] = len(marks)
        stats["pass_" + side] = sum(detected(x, m.t) for m in marks)
        stats["early_" + side] = sum(detected(x, m.t - 100 * MS) for m in marks)
    if not bank:
        stats["no_donor"] = 1
        return stats

    donors = np.rint(np.array(bank) * gain).astype(np.int32)
    example = None
    for lag in range(225, 1000, 50):
        left, already_l, clip_l = insert(x, center - lag * MS, donors)
        right, already_r, clip_r = insert(x, center + lag * MS, donors)
        if details and example is None and not already_r and np.any(left & ~right):
            i = int(np.flatnonzero(left & ~right)[0])
            offsets = []
            for site in (center - lag * MS, center + lag * MS):
                local = x[site - 25 * MS - 1 : site + 25 * MS + 1].copy()
                local[20 * MS + 1 : 30 * MS + 2] += donors[i]
                if local.min() < -32768 or local.max() > 32767:
                    break
                offsets.append(int(abs(np.diff(local)).argmax() - 25 * MS))
            if len(offsets) == 2 and abs(offsets[1]) > 5 * MS:
                example = (lag, details[1][i], offsets)
        stats.update(
            trials=len(bank),
            pre=int(left.sum()),
            post=int(right.sum()),
            pre_only=int((left & ~right).sum()),
            post_only=int((right & ~left).sum()),
            blocked_pre=already_l,
            blocked_post=already_r,
            clip_pre=clip_l,
            clip_post=clip_r,
        )
    hits = stats["pre"] + stats["post"]
    if hits:
        stats["usable"] = 1
        stats["before"] = stats["all_before"]
        stats["after"] = stats["all_after"]
        total = stats["before"] + stats["after"]
        stats["balanced"] = total / 2
        stats["expected"] = total * stats["pre"] / hits
    else:
        stats["no_hit"] = 1
    if details:
        print(
            "probe",
            details[0],
            *(
                stats[k]
                for k in ("all_before", "all_after", "pre", "post", "trials", "expected")
            ),
        )
        if example:
            print(
                "example B row", details[0], "lag ms, A row, peak offsets in samples", example
            )
    return stats


def assay(x, calls, a, b, details):
    bank = {}
    for m in a:
        if (
            75 * MS <= m.t <= len(x) - 75 * MS
            and sum(abs(t - m.t) <= 25 * MS for c in calls for t in c.times) == 1
        ):
            bank[m.t] = pulse(x, m.t)
    print(
        "donors",
        len(bank),
        "of",
        len(a),
        "screen, earlier",
        sum(detected(x, m.t) for m in a),
        sum(detected(x, m.t - 100 * MS) for m in a),
    )
    out = defaultdict(Counter)
    for m in b:
        if not EDGE <= m.t <= len(x) - EDGE:
            continue
        eligible = {t: p for t, p in bank.items() if abs(t - m.t) > EDGE}
        out["full"].update(
            probes(
                x,
                m.t,
                list(eligible.values()),
                a,
                1,
                details and (m.row, [v.row for v in a if v.t in eligible]),
            )
        )
        out["half"].update(probes(x, m.t, list(eligible.values()), a, 0.5, False))
        shifted = m.t + 2000 * MS
        if shifted <= len(x) - EDGE:
            common = [p for t, p in eligible.items() if abs(t - shifted) > EDGE]
            out["matched"].update(probes(x, m.t, common, a, 1, False))
            out["later"].update(probes(x, shifted, common, a, 1, False))
    return out


MODELS = ("equal", "pace", "base", "screen", "mark", "older", "future")


@dataclass
class Wait:
    row: int
    hit: bool
    cue: bool
    weights: tuple


def decisions(x, a, b, shift, quiet):
    starts = [(m.t + shift, detected(x, m.t)) for m in a]
    clicks = [u + shift for m in a for u in m.times]
    flow = Counter()
    groups = defaultdict(list)
    for i, m in enumerate(b):
        nxt = b[i + 1].t if i + 1 < len(b) else len(x) + 1
        if i + 1 == len(b):
            status = "terminal"
        elif nxt - m.t <= 6 * STEP:
            status = "early"
        elif nxt - m.t > 40 * STEP:
            status = "late"
        else:
            status = "in_range"
        flow[status] += 1
        for j in range(6, 40):
            t = m.t + j * STEP
            if t >= nxt:
                break
            hit = i + 1 < len(b) and nxt <= t + STEP
            if t + EDGE > len(x):
                flow["cut_clocks"] += 1
                flow["cut_hits"] += hit
                continue
            if quiet and any(t - 250 * MS < u <= t for wearer in b for u in wearer.times):
                continue
            pace = 2 if i and abs(t - 2 * m.t + b[i - 1].t) <= 500 * MS else 1
            base = pace * (1.5 if any(0 < t - c <= 4 * STEP for c in clicks) else 1)
            cue = any(ok and STEP <= t - u < 4 * STEP for u, ok in starts)
            raw = any(STEP <= t - u < 4 * STEP for u, _ in starts)
            old = any(ok and 11 * STEP <= t - u < 14 * STEP for u, ok in starts)
            future = any(ok and 2 * STEP <= u - t < 5 * STEP for u, ok in starts)
            w = (1, pace, base) + tuple(
                base * (1.5 if z else 1) for z in (cue, raw, old, future)
            )
            groups[j].append(Wait(m.row, hit, cue, w))
    return groups, flow


def score(groups, details):
    totals = Counter()
    for step, group in groups.items():
        k = sum(w.hit for w in group)
        totals.update(
            clocks=len(group),
            hits=k,
            flags=sum(w.cue for w in group),
            warned=sum(w.cue and w.hit for w in group),
        )
        if details:
            for w in group:
                if w.cue != w.hit:
                    print("miss" if w.hit else "false flag", w.row, step)
        if not 0 < k < len(group):
            continue
        totals["sets"] += 1
        mixed = len({w.cue for w in group}) == 2
        if mixed:
            totals.update(mixed_sets=1, informative=k)
        weights = np.array([w.weights for w in group])
        # Coefficient k of the product of (1 + w z) over waits.
        poly = np.zeros((k + 1, len(MODELS)))
        poly[0] = 1
        for row in weights:
            poly[1:] += row * poly[:-1]
        actual = weights[[w.hit for w in group]].prod(axis=0)
        loss = dict(zip(MODELS, np.log(poly[k] / actual).tolist()))
        totals.update(loss)
        if details and mixed:
            print(
                "set",
                step,
                "n",
                len(group),
                "hit anchors",
                [w.row for w in group if w.hit],
                "flag anchors",
                [w.row for w in group if w.cue],
                "gain",
                loss["base"] - loss["screen"],
            )
    return totals


def analysis(path, calls, details):
    print("file", path.stem)
    x, hz = sf.read(path, dtype="int16")
    assert hz == 60000 and x.ndim == 1 and sf.info(path).subtype == "PCM_16"
    x = x.astype(np.int32)
    a = [m for m in calls if m.role == 0]
    b = [m for m in calls if m.role == 1]
    assert min(m.t for m in calls) >= 0 and max(m.times[-1] for m in calls) < len(x)
    out = assay(x, calls, a, b, details)
    for mode, shift in [("primary", 0), ("minus", -5 * MS), ("plus", 5 * MS), ("quiet", 0)]:
        sets, flow = decisions(x, a, b, shift, mode == "quiet")
        out[mode] = score(sets, details and mode == "primary")
        if mode == "primary":
            out["flow"] = flow
            print("B", len(b), "flow", dict(flow))
    return out


def show(data, mode, name):
    c = Counter()
    for results in data:
        c.update(results[mode])
    if mode in ("primary", "minus", "plus", "quiet"):
        n = c["hits"]
        numbers = [c[m] / n for m in MODELS] if n else [float("nan")] * len(MODELS)
        print(
            mode,
            name,
            *(
                c[k]
                for k in (
                    "clocks",
                    "hits",
                    "sets",
                    "mixed_sets",
                    "informative",
                    "flags",
                    "warned",
                )
            ),
            "loss",
            *(f"{value:.8f}" for value in numbers),
            "gain",
            *(f"{numbers[2] - value:.8f}" for value in numbers[3:]),
        )
    else:
        print(mode, name, {k: round(v, 6) for k, v in c.items()})


def run(root, details):
    by_day = defaultdict(dict)
    for clip, (path, calls) in read(root).items():
        day = 20 if clip.startswith("sw140") else 23
        by_day[day][clip] = analysis(path, calls, details)
    print(
        "clocks hits sets mixed_sets informative flags warned | loss", *MODELS, "| gain vs base"
    )
    for day, files in sorted(by_day.items()):
        print("date", day)
        for mode in (
            "flow",
            "full",
            "half",
            "matched",
            "later",
            "primary",
            "minus",
            "plus",
            "quiet",
        ):
            show(files.values(), mode, day)
        for clip, result in files.items():
            for mode in ("full", "half", "primary"):
                show([result], mode, clip)
                show([v for k, v in files.items() if k != clip], mode, "omit-" + clip)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    run(args.root, args.details)
