"""T-48. Predict a repeat in second two from a missing entry in second one."""
import argparse
import csv
import hashlib
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import accumulate, combinations, pairwise
from pathlib import Path
from typing import NamedTuple

import numpy as np
import soundfile as sf
import xlrd
from scipy.special import expit
from scipy.signal import find_peaks

HERE = Path(__file__).resolve().parent
DEV = dict(zip("106a 114b 119a 061b 078a 085a 090a".split(),
               "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31".split()))
RATE = 60000
HASH = {name: h for file in ("inputs.sha256", "overdue-audio.sha256")
        for h, name in (s.split() for s in (HERE/file).read_text().splitlines())}


def checked(root, name):
    path = root/name
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != HASH[name]:
            raise ValueError(f"Different input: {name}")
    return path


@dataclass(frozen=True)
class Call:
    row: int
    role: str
    clicks: tuple

    @property
    def t(self):
        return self.clicks[0]


def read_tables(root):
    """Return day/tag/clip -> calls. Source row 1 is always the header."""
    tables = defaultdict(list)
    wearers = defaultdict(list)
    dates = {tag[:3]: day for tag, day in DEV.items()}
    with checked(root, "S01/sperm-whale-dialogues.csv").open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            tag = r["REC"][2:6]
            if tag[:3] not in dates:
                continue
            day = dates[tag[:3]]
            role = {"1": "B", "2": "A"}.get(r["Whale"], "other")
            gaps = tuple(float(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"])))
            if role == "B":
                wearers[day, len(gaps)].append((tag, r["REC"], i, gaps))
            if tag in DEV:
                times = tuple(accumulate(gaps, initial=float(r["TsTo"])))
                tables[day, tag, r["REC"]].append(Call(i, role, times))
    for name in sorted(HASH):
        if not name.startswith("S04/") or not name.endswith(".xls"):
            continue
        path = checked(root, name)
        tag = path.stem[2:6]
        day = "2018-05-23" if tag == "143a" else "2018-05-20"
        sheet = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for i in range(1, sheet.nrows):
            values = sheet.row_values(i)
            role = {0: "A", 1: "B", "": "unknown"}[values[1]]
            times = tuple(float(v) for v in values[4:] if v != "")
            tables[day, tag, path.stem].append(Call(i+1, role, times))
            if role == "B":
                wearers[day, len(times)-1].append((tag, path.stem, i+1, np.diff(times)))
    disputed = set()
    for group in wearers.values():
        for (tag, clip, i, u), (other, rec, j, v) in combinations(group, 2):
            if tag != other and all(abs(a-b) < .002 for a, b in zip(u, v)):
                disputed.update(((clip, i), (rec, j)))
    return tables, disputed


class Sound(NamedTuple):
    reference: float
    ratio: float
    shared: bool
    quarter: bool
    half: bool
    eighth: bool
    unmasked: int
    supported: int


@dataclass
class Trial:
    day: str
    clip: str
    cue: int
    last_a: int
    last_b: int
    entries: tuple
    target: int
    x: tuple
    missing: bool
    active: bool
    sound: Sound | None
    wait: float | None
    still_a: bool

    @property
    def y(self):
        return int(self.target != 0) if self.wait is None else self.wait


def read_sound(root, clip):
    path = checked(root, f"S04/{clip}.flac")
    raw, rate = sf.read(path)
    if rate != RATE or raw.ndim != 1 or len(raw) != sf.info(path).frames:
        raise ValueError(f"Check recording {clip}")
    return np.abs(raw)


def coverage(wav, start, stop):
    if start < 0 or stop*RATE >= len(wav):
        return False
    zeros = wav[int(start*RATE):round(stop*RATE)+1] == 0
    edges = np.flatnonzero(np.diff(np.r_[False, zeros, False]))
    return not np.any(edges[1::2]-edges[::2] >= RATE//100)


def level(wav, times):
    positions = np.rint(np.asarray(times)*RATE).astype(int)
    return np.median([wav[max(0, i-120):i+121].max() for i in positions])


def triple(peaks):
    # Test every possible middle peak for both an earlier and a later neighbor.
    lo, hi = 1500, 24000
    left = peaks.searchsorted(peaks-lo, side="right") > peaks.searchsorted(peaks-hi)
    right = peaks.searchsorted(peaks+hi, side="right") > peaks.searchsorted(peaks+lo)
    return bool((left & right).any())


def listen(wav, t, prev_b, a_times, b_times, repeat, rows):
    """Post-selection checks only. Do not use sound flags to fit or predict."""
    ref = level(wav, prev_b.clicks)
    if ref <= 0:
        raise ValueError("No reference peak")
    ratio = level(wav, a_times) / ref
    start = round(t*RATE)
    segment = wav[start:start+RATE+1]
    peaks, _ = find_peaks(segment, height=ref/8)
    for click in a_times:
        peaks = peaks[abs(peaks-round((click-t)*RATE)) > 180]
    flags = [triple(peaks[segment[peaks] >= ref/k]) for k in (4, 2, 8)]
    shared = any(abs(a-b) <= .002 for a in a_times for b in b_times)
    available = sum(all(abs(b-a) > .003 for a in a_times) for b in b_times)
    confirmed = 0
    if repeat:
        b_marks = [v for r in rows if r.role == "B" for v in r.clicks]
        for v in repeat.clicks:
            if (all(abs(v-b) > .003 for b in b_marks) and v*RATE < len(wav)
                    and level(wav, [v]) >= ratio*ref/4):
                confirmed += 1
    return Sound(ref, ratio, shared, *flags, available, confirmed)


def extract(root, tables, disputed, panel, details, horizon):
    trials, counts = [], Counter()
    if panel == "dev":
        tags = set(DEV)
    else:
        tags = {"140b", "143a"} if panel == "May" else {"140a"}
    for (day, tag, clip), rows in sorted(tables.items()):
        if tag not in tags:
            continue
        rows = sorted(rows, key=lambda r: (r.t, r.row))
        counts.update(clips=1, codas=len(rows), clicks=sum(len(r.clicks) for r in rows))
        if any(r.role == "unknown" for r in rows):
            counts.update(unlabeled_clips=1, unlabeled=len(rows))
            continue
        if clip in {"sw140b_Coda_27", "sw143a_Coda_8"}:
            counts.update(disputed_clips=1, disputed_rows=len(rows))
            continue
        wav = None if panel == "dev" else read_sound(root, clip)
        counts["disputed_B"] += sum((clip, r.row) in disputed for r in rows)
        for cue in rows:
            if cue.role != "A":
                continue
            counts["A"] += 1
            t = cue.t
            past = [r for r in rows if t-8 <= r.t < t]
            first = [r for r in rows if t <= r.t <= t+1]
            a = [r for r in past if r.role == "A"]
            b = [r for r in past if r.role == "B"]
            entries = [r for r in first if r.role == "B"]
            prefix = [v for v in cue.clicks if v <= t+1]
            if not a or not b:
                reason = "history"
            elif len(prefix) < 2:
                reason = "short"
            elif any(r.role == "other" for r in past+first):
                reason = "third"
            elif any(r.role == "A" and r != cue for r in first):
                reason = "already"
            elif any((clip, r.row) in disputed for r in b+entries):
                reason = "disputed"
            elif any(t <= v <= t+1 for r in b for v in r.clicks):
                reason = "B_overlap"
            elif any(t <= v <= t+1 for r in a for v in r.clicks):
                reason = "A_overlap"
            else:
                reason = None
            if reason:
                counts[reason] += 1
                if details:
                    print("skip", clip, cue.row, reason)
                continue
            last_a, last_b = a[-1], b[-1]
            prompt = any(last_a.t <= r.t <= last_a.t+1 for r in b)
            x = (np.log(t-last_a.t), np.log(t-last_b.t), len(a), len(b),
                 len(prefix), prefix[-1]-t, prompt)
            b_times = [v for r in entries for v in r.clicks if v <= t+1]
            active = any(v >= t+.8 for v in b_times)
            # No later observations are used to construct either forecast.
            if wav is None and rows[-1].t < t+horizon:
                reason = "edge"
            elif wav is not None and not coverage(wav, min(last_a.t, last_b.t), t+horizon):
                reason = "signal_gap"
            if reason:
                counts[reason] += 1
                if details:
                    print("unscored", clip, cue.row, reason)
                continue
            repeat = next((r for r in rows if r.role == "A" and t+1 < r.t <= t+horizon), None)
            target = repeat.row if repeat else 0
            wait = (repeat.t-t-1 if repeat else 7.) if horizon == 8 else None
            sound = None if wav is None else listen(wav, t, last_b, prefix, b_times, repeat, rows)
            trials.append(Trial(day, clip, cue.row, last_a.row, last_b.row,
                                tuple(r.row for r in entries), target, x, not entries, active, sound,
                                wait, prefix[-1] >= t+.8))
    reasons = ("history", "short", "third", "already", "disputed", "B_overlap",
               "A_overlap", "edge", "signal_gap")
    assert counts["A"] == len(trials)+sum(counts[k] for k in reasons)
    assert len({(e.clip, e.target) for e in trials if e.target}) == sum(bool(e.target) for e in trials)
    print(panel, dict(counts), "scored", len(trials))
    return trials


def design(data):
    return np.array([(*e.x, e.missing) for e in data], dtype=float)


def fit(data):
    x = design(data)
    mu, sd = x.mean(0), x.std(0)
    sd[sd < 1e-12] = 1
    z = np.column_stack((np.ones(len(x)), (x-mu)/sd))
    y = np.array([e.y for e in data])
    models = []
    for features in (z[:, :-1], z):
        beta = np.zeros(features.shape[1])
        penalty = np.diag([0]+[5]*(len(beta)-1))
        if data[0].wait is not None:
            models.append(np.linalg.solve(features.T @ features+penalty, features.T @ y))
            continue
        for _ in range(60):
            p = expit(features @ beta)
            gradient = features.T @ (p-y) + penalty @ beta
            hessian = (features.T * (p*(1-p))) @ features + penalty
            if np.max(abs(gradient)) < 1e-9:
                break
            beta -= np.linalg.solve(hessian, gradient)
        else:
            raise ArithmeticError("Fit did not converge")
        models.append(beta)
    return mu, sd, *models


def predict(model, data, flag=None):
    mu, sd, base, plus = model
    x = design(data)
    if flag is not None:
        x[:, -1] = flag
    z = np.column_stack((np.ones(len(x)), (x-mu)/sd))
    values = np.column_stack((z[:, :-1] @ base, z @ plus))
    return expit(values) if data[0].wait is None else values.clip(0, 7)


def loss(data, predictions):
    y = np.array([e.y for e in data])
    diff = abs(predictions-y[:, None])
    return diff**2 if data[0].wait is None else diff


def average(data, errors):
    days = np.array([e.day for e in data])
    return np.mean([errors[days == d].mean(0) for d in sorted(set(days))], axis=0)


def report(label, data, predictions):
    if not data:
        print(label, "no cases")
        return
    y = np.array([e.y for e in data])
    missing = np.array([e.missing for e in data])
    base, plus = average(data, loss(data, predictions))
    if data[0].wait is None:
        misses = ((predictions >= .5) != y[:, None]).sum(0)
        scores = f"missing={y[missing].sum()}/{missing.sum()} entered={y[~missing].sum()}/{(~missing).sum()}"
        metric = f"misses={misses.tolist()} Brier"
    else:
        scores = " ".join(f"{k}={y[m].mean():.4f}/{m.sum()}" if m.any() else f"{k}=-/0"
                          for k, m in (("missing", missing), ("entered", ~missing)))
        metric = f"capped={sum(not e.target for e in data)} MAE"
    print(f"{label} n={len(y)} {scores} {metric}={base:.7f}->{plus:.7f} gain={base-plus:+.7f}")
    return base-plus


def show(data, predictions):
    print("clip cue last_A last_B B_entries A_repeat prompt B_active A_active y base plus "
          "B_level A/B shared pulse_1/4 pulse_1/2 pulse_1/8 unmasked_B supported_A")
    for e, (base, plus) in zip(data, predictions):
        entries = ",".join(map(str, e.entries)) or "-"
        print(e.clip, e.cue, e.last_a, e.last_b, entries, e.target, int(e.x[-1]),
              int(e.active), int(e.still_a), f"{e.y:.7f} {base:.9f} {plus:.9f}",
              *(f"{v:.5f}" if i < 2 else str(int(v)) for i, v in enumerate(e.sound or ())))


def development(data, details):
    predictions = np.zeros((len(data), 2))
    for day in sorted({e.day for e in data}):
        test = [e for e in data if e.day == day]
        model = fit([e for e in data if e.day != day])
        p = predict(model, test)
        predictions[[e.day == day for e in data]] = p
        report(day, test, p)
        print("training slope", round(model[-1][-1], 7))
    report("development", data, predictions)
    if details:
        show(data, predictions)
    model = fit(data)
    print("frozen slope", round(model[-1][-1], 7))
    return model


def rotate(model, data, observed):
    blocks = defaultdict(list)
    for i, e in enumerate(data):
        blocks[e.clip].append(i)
    movable = [ids for ids in blocks.values() if len({data[i].missing for i in ids}) > 1]
    flag = np.array([e.missing for e in data])
    rng = random.Random(0)
    null = []
    for _ in range(1999):
        shifted = flag.copy()
        for ids in blocks.values():
            shifted[ids] = np.roll(flag[ids], rng.randrange(len(ids)))
        b, p = average(data, loss(data, predict(model, data, shifted)))
        null.append(b-p)
    tail = sum(g >= observed-1e-12 for g in null)
    print(f"movable {len(movable)}/{len(blocks)} clips {sum(map(len, movable))}/{len(data)} rows "
          f"null gain={np.mean(null):+.7f} tail=({tail}+1)/2000={(tail+1)/2000:.4f}")


def evaluate(model, data, label):
    if not data:
        print(label, "no cases")
        return
    p = predict(model, data)
    gain = report(label, data, p)

    def subset(name, keep):
        mask = [keep(e) for e in data]
        report(name, [e for e, ok in zip(data, mask) if ok], p[mask])

    for day in sorted({e.day for e in data}):
        subset(day, lambda e: e.day == day)
    show(data, p)
    if label != "May":
        return
    for clip in sorted({e.clip for e in data}):
        subset("drop "+clip, lambda e: e.clip != clip)
    rotate(model, data, gain)
    subset("prior prompt", lambda e: e.x[-1])
    subset("B not active", lambda e: not e.active)
    subset("A not active", lambda e: not e.still_a)
    subset("both clear", lambda e: not e.active and not e.still_a)
    if data[0].wait is not None:
        subset("observed return", lambda e: bool(e.target))
    for i, k in enumerate((4, 2, 8), 3):
        print("peak fraction 1/"+str(k))
        for name, group in (("marked B", [e for e in data if e.entries]),
                            ("3+ unmasked B", [e for e in data if e.sound.unmasked >= 3]),
                            ("no marked B", [e for e in data if not e.entries])):
            print(name, f"{sum(e.sound[i] for e in group)}/{len(group)}")
        subset("omit suspect", lambda e: not (e.missing and e.sound[i]))
    subset("B louder and no shared click", lambda e: e.sound.ratio < 1 and not e.sound.shared)
    print("repeats with >=3 supported clicks", sum(e.sound.supported >= 3 for e in data),
          "/", sum(bool(e.target) for e in data))


def audit(root, tables, data):
    print("Retrospective sound audit")
    groups = {clip: sorted(rows, key=lambda r: (r.t, r.row))
              for (_, _, clip), rows in tables.items() if clip in {e.clip for e in data}}
    fs = RATE
    bounds = []
    for clip, rows in sorted(groups.items()):
        wav = read_sound(root, clip)
        by_row = {r.row: r for r in rows}
        subset = [e for e in data if e.clip == clip]
        for e in subset:
            cue = by_row[e.cue]
            t = cue.t
            start = round(t*fs)
            ref = e.sound.reference
            window = wav[start:start+fs+1]
            entries = [by_row[i] for i in e.entries]
            first = max((level(wav, [b.t]) for b in entries), default=0)
            bounds.append((e, window.max()/ref, first/ref))
            if e.missing and e.sound.quarter:
                peaks, _ = find_peaks(window, height=ref/4)
                lag = np.array([min(abs(i-round((u-t)*fs)) for u in cue.clicks if u <= t+1)
                                for i in peaks])
                lag = lag[lag > 180]/60
                print(clip, e.cue, "unmasked peaks", len(lag),
                      f"nearest A offsets {lag.min():.3f}..{lag.max():.3f} ms")
            if not e.target:
                continue
            repeat = by_row[e.target]
            b = next((r for r in rows if r.role == 'B' and r.t > t), None)
            print(clip, e.cue, "->", e.target, "ms from cue",
                  f"repeat={(repeat.t-t)*1000:.3f} endA={(cue.clicks[-1]-t)*1000:.3f}",
                  f"max/ref 1s={window.max()/ref:.4f}",
                  f"to repeat={wav[start:round(repeat.t*fs)-120].max()/ref:.4f}")
            if b:
                print("next B", b.row, f"from cue={(b.t-t)*1000:.3f}",
                      f"from deadline={(b.t-t-1)*1000:+.3f} from repeat={(b.t-repeat.t)*1000:+.3f}")
            for r in [cue, repeat]+([b] if b and b.t < repeat.t else []):
                print("  row", r.row, f"median={level(wav, r.clicks):.4f}",
                      f"offset={level(wav, [u+.015 for u in r.clicks]):.4f}")
        if any(e.target for e in subset):
            # In this sample only one clip contains repeats. Other shifts cannot affect this total.
            flags = np.array([e.missing for e in subset], dtype=int)
            hits = [np.dot(np.roll(flags, i), [e.y for e in subset]) for i in range(len(flags))]
            print(clip, "same-clip shifts", sorted(Counter(hits).items()),
                  f"mean={np.mean(hits):.4f} >=observed={sum(v >= hits[0] for v in hits)}/{len(hits)}")
            sheet = xlrd.open_workbook(root/"S04"/(clip+".xls")).sheet_by_index(0)

            def difference(a, b):
                return abs(sheet.cell_value(a-1, 3)-sheet.cell_value(b-1, 3))

            pairs = [(e.cue, e.target) for e in subset if e.target]
            print(clip, "IPI differences (ms)", [(a, b, round(difference(a, b), 3)) for a, b in pairs])
            for role in ("B", "A"):
                deltas = [difference(a.row, b.row) for a, b in pairwise(r for r in rows if r.role == role)
                          if b.t-a.t <= 8 and (a.row, b.row) not in pairs]
                print("other adjacent", role, "n", len(deltas), "min q1 median q3 max",
                      np.percentile(deltas, [0, 25, 50, 75, 100]))
    for k in (2, 4, 8):
        low = [e for e, peak, _ in bounds if e.missing and peak < 1/k]
        positive = [(peak, first) for e, peak, first in bounds if not e.missing]
        print("below 1/"+str(k), "no marked B", len(low), "repeats", sum(e.y for e in low),
              "marked B", sum(p < 1/k for p, _ in positive), "/", len(positive),
              "marked B onset below", sum(f < 1/k for _, f in positive))
        for day in sorted({e.day for e in low}):
            print(day, "below", [(e.clip, e.cue) for e in low if e.day == day])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="directory containing S01/ and S04/")
    parser.add_argument("--details", action="store_true", help="include development rows and exclusions")
    args = parser.parse_args()
    tables, disputed = read_tables(args.root)
    for h in (2, 8):
        print("Horizon", h)
        panels = [extract(args.root, tables, disputed, name, args.details, h)
                  for name in ("dev", "May", "alternate")]
        model = development(panels[0], args.details)
        evaluate(model, panels[1], "May")
        evaluate(model, panels[2], "alternate May 20 only")
        if h == 2:
            audit(args.root, tables, panels[1])
