"""Usage: python3 -I experiments/miscredit_check.py DATA_DIR [--direction | --worlds N --procs N]."""

import argparse
import csv
import os
import sys
from bisect import bisect_left, bisect_right
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from pathlib import Path
from statistics import median

os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")

import numpy as np
from scipy.optimize import minimize
from scipy.sparse import csr_matrix
from scipy.stats import chi2

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catch_up as cu

S = 10**9
PUBLISHED = {"S19A": (1002, 959, 0.776), "S04": (244, 234, 0.676)}


JOINS = (0, 0.15, 0.30, 0.45)
LABELS = tuple(np.linspace(0, 0.30, 11))
HELD = tuple(np.linspace(0, 0.60, 7))
SEED = 1232


def ns(t, unit):
    return (int(t) * S + unit // 2) // unit


@dataclass
class Risk:
    time: np.ndarray
    ptr: np.ndarray
    case: np.ndarray
    own: np.ndarray


def make_risk(origin, length, event, own_ends):
    events = np.flatnonzero(event)
    elapsed = length[events]
    row, col = np.nonzero(length[None, :] >= elapsed[:, None])
    t = origin[col] + elapsed[row]
    ptr = np.r_[0, np.cumsum(np.bincount(row, minlength=len(events)))].astype(np.int32)
    case = np.flatnonzero(col == events[row])
    own = in_window(own_ends, t - 60 * S, t)
    return Risk(t, ptr, case, own)


def in_window(times, lo, hi):
    return times.searchsorted(hi, side="right") - times.searchsorted(lo, side="right")


def design(risk, start, end, near=None):
    t = risk.time
    end_order = end.argsort()
    ends = end[end_order]
    after_2 = ends.searchsorted(t - 2 * S, side="right")
    a = after_2 - ends.searchsorted(t - 60 * S, side="right")
    if near is None:
        cue = (ends.searchsorted(t, side="right") > after_2).astype(np.int32)
    else:
        close = near[end_order]
        finished = ends.searchsorted(t, side="right")
        prefix = np.r_[0, np.cumsum(close)]
        nnear = prefix[finished] - prefix[after_2]
        cue = (nnear > 0) + 2 * (finished - after_2 > nnear)
        starts = np.sort(start)
        recent_start = np.r_[np.iinfo(np.int64).min, starts][starts.searchsorted(t, side="right")]
        cue += 4 * (recent_start > t - S)
    return cue, a, risk.own


def fit(parts, bits):
    data = np.concatenate([x for _, x in parts], axis=1)
    offsets = np.cumsum([0] + [len(r.time) for r, _ in parts[:-1]])
    ptr = np.r_[np.concatenate([r.ptr[:-1] + o for (r, _), o in zip(parts, offsets)]), data.shape[1]]
    cases = np.concatenate([r.case + o for (r, _), o in zip(parts, offsets)])
    na, nw = data[1:].max(axis=1) + 1
    code = ((data[0] * na + data[1]) * nw + data[2]).astype(np.int32)
    n = (1 << bits) * na * nw
    levels, a, w = np.unravel_index(np.arange(n), (1 << bits, na, nw))
    x = np.column_stack([*((levels >> k) & 1 for k in range(bits)), np.log1p(a), np.log1p(w)])
    case_sum = np.bincount(code[cases], minlength=n) @ x
    hist = csr_matrix((np.ones(len(code)), code, ptr), shape=(len(cases), n))
    hist.sum_duplicates()
    transposed = hist.T.tocsr()

    def objective(beta):
        scores = x @ beta
        shift = scores.max()
        weight = np.exp(scores - shift)
        total = hist @ weight
        value = np.log(total).sum() + len(total) * shift - case_sum @ beta + 0.5 * (beta @ beta)
        grad = (weight * (transposed @ (1 / total))) @ x - case_sum + beta
        return value, grad

    opt = minimize(objective, np.zeros(bits + 2), jac=True, method="BFGS", options={"gtol": 1e-6})
    if np.max(np.abs(opt.jac)) > 1e-4:
        raise RuntimeError(f"Hazard fit did not converge: {opt.message}, gradient {opt.jac}")
    return opt.x[:bits]


def gate(groups, unit):
    for name, (_, flagged, intervals, _, ctx) in groups.items():
        parts = []
        for tag, c in ctx.items():
            v = [v for v in intervals if v["tag"] == tag]
            if not any(r["event"] for r in v):
                continue
            origin = np.array([ns(r["E"], unit) for r in v])
            length = np.array([ns(r["E"] + r["L"], unit) for r in v]) - origin
            own = np.sort(
                [
                    ns(r["end"], unit)
                    for r in c["group"]
                    if r["focal"] == 1 and r["complete"] and r["line"] not in flagged
                ]
            )
            other = [r for r in c["group"] if r["focal"] == 0 and r["complete"]]
            risk = make_risk(origin, length, np.array([r["event"] for r in v]), own)
            parts.append((risk, design(risk, None, np.array([ns(r["end"], unit) for r in other]))))
        hr = np.exp(fit(parts, 1)[0])
        silences, starts, published = PUBLISHED[name]
        print(f"{name} gate: {len(intervals)} silences, {sum(v['event'] for v in intervals)} starts; HR {hr:.6f}")
        assert (len(intervals), sum(v["event"] for v in intervals), round(hr, 3)) == (silences, starts, published)


@dataclass
class Tape:
    wearer: np.ndarray  # start, last click, bout
    other: np.ndarray
    frozen_w: np.ndarray
    frozen_o: np.ndarray
    complete_w: np.ndarray
    stop: np.ndarray
    flags: np.ndarray
    blocks: np.ndarray
    ipi_w: np.ndarray  # signed distance is unnecessary; missing signature = nan
    ipi_o: np.ndarray
    missing_w: np.ndarray
    missing_o: np.ndarray
    movable: list


def tapes(name, ctx, flagged, clip_of, sigs, unit):
    out = []
    for tag, c in ctx.items():
        rows_w, rows_o, flag_rows = [], [], []
        wear_ipi = [r["ipi"] for r in c["group"] if r["focal"] == 1 and r["ipi"] is not None]
        fallback = median(wear_ipi) if len(wear_ipi) >= 10 else None
        for bout, (_, _, members) in enumerate(c["clusters"]):
            for r in members:
                start, reach = ns(r["start"], unit), ns(r["end"] if r["complete"] else r["last"], unit)
                flag = r["line"] in flagged
                if flag:
                    flag_rows.append((start, reach))
                if r["focal"] != 1 and not (r["focal"] == 0 and r["complete"]):
                    continue
                key = (tag, "cl", bout) if name == "S19A" else (tag, "clip", clip_of[r["line"]])
                sig = sigs.get(key, fallback)
                ipi = r["ipi"]
                distance = float(abs(ipi - sig)) if ipi is not None and sig is not None else np.nan
                # Preserve the inclusive cut even if conversion rounds a just-above value down.
                for edge in (Fraction(1, 10), Fraction(3, 10)):
                    if distance == float(edge) and abs(ipi - sig) > edge:
                        distance = np.nextafter(distance, np.inf)
                (rows_w if r["focal"] == 1 else rows_o).append(
                    (start, reach, bout, r["line"], r["complete"], flag, distance, ipi is None)
                )
        w, o = [sorted(rows, key=lambda x: (x[0], x[3])) for rows in (rows_w, rows_o)]
        wearer, other = (np.array([r[:3] for r in rows], dtype=np.int64).reshape(-1, 3) for rows in (w, o))
        frozen_w, frozen_o = (np.array([r[5] for r in rows], dtype=bool) for rows in (w, o))
        stop = np.array([ns(b, unit) for _, b, _ in c["clusters"]])
        blocks = [(ns(a, unit), ns(b, unit)) for a, b in c["blocks"]]
        out.append(
            Tape(
                wearer,
                other,
                frozen_w,
                frozen_o,
                np.array([r[4] for r in w], dtype=bool),
                stop,
                np.asarray(sorted(flag_rows), dtype=np.int64).reshape(-1, 2),
                np.asarray(blocks, dtype=np.int64).reshape(-1, 2),
                np.array([r[6] for r in w]),
                np.array([r[6] for r in o]),
                np.array([r[7] for r in w], dtype=bool),
                np.array([r[7] for r in o], dtype=bool),
                [np.flatnonzero((other[:, 2] == k) & ~frozen_o) for k in range(len(stop))],
            )
        )
    return out


def near(distance, missing, cut, missing_far):
    result = np.isnan(distance) | (distance <= cut)
    if missing_far:
        result &= ~missing
    return result


def censor(window, origin, stop, event, history):
    starts, ends = window.T
    if not len(starts):
        return np.ones(len(origin), dtype=bool)
    i = starts.searchsorted(origin, side="right")
    reach = np.r_[np.iinfo(np.int64).min, np.maximum.accumulate(ends)][i]
    keep = reach < origin - history if history else reach <= origin
    following = np.r_[starts, np.iinfo(np.int64).max][i]
    hit = following <= stop if history else following < stop
    stop[hit] = following[hit]
    event[hit] = False
    return keep


def recorded_risk(tape, wearer, keep):
    order = np.flatnonzero(keep)
    order = order[np.argsort(wearer[order, 0], kind="stable")]
    start, end, bout = wearer[order].T
    next_start = np.r_[start, np.iinfo(np.int64).max][1:]
    next_bout = np.r_[bout, -1][1:]
    cap = np.minimum(end + 60 * S, tape.stop[bout])
    event = (next_bout == bout) & (next_start > end) & (next_start <= cap)
    stop = np.where(event, next_start, cap)
    good = tape.complete_w[order] & ~tape.frozen_w[order] & (next_start > end)
    good &= censor(tape.blocks, end, stop, event, 0)
    good &= censor(tape.flags, end, stop, event, 60 * S)
    good &= stop > end
    own = np.sort(end[tape.complete_w[order] & ~tape.frozen_w[order]])
    return make_risk(end[good], (stop - end)[good], event[good], own), good.sum()


def base_recording(data, cut, missing_far):
    parts, sizes, overlap = [], np.zeros(2, dtype=int), []
    for tape in data:
        start, end, bout = tape.other.T
        nw = near(tape.ipi_w, tape.missing_w, cut, missing_far)
        no = near(tape.ipi_o, tape.missing_o, cut, missing_far)
        risk, silences = recorded_risk(tape, tape.wearer, np.ones(len(nw), dtype=bool))
        sizes += silences, len(risk.case)
        if len(risk.case):
            parts.append((risk, design(risk, start, end, no)))
        ws, we, _ = tape.wearer[tape.complete_w].T
        active = np.r_[np.iinfo(np.int64).min, np.maximum.accumulate(we)][ws.searchsorted(end)]
        hit = (active > start) & (end > start)
        wb = tape.wearer[:, 2]
        overlap.append(
            np.column_stack(
                [
                    np.bincount(b, weights=v, minlength=len(tape.stop))
                    for b, v in (
                        (bout, no),
                        (bout, ~no),
                        (bout, no & hit),
                        (bout, ~no & hit),
                        (wb, ~nw),
                        (wb, np.ones(len(nw))),
                    )
                ]
            )
        )
    return fit(parts, 3), sizes, overlap


def shift_and_join(tape, rng, joining, random_join):
    other = tape.other.copy()
    offset = rng.integers(3 * S, 10 * S + 1, len(tape.stop)) * rng.choice((-1, 1), len(tape.stop))
    move = ~tape.frozen_o
    other[move, :2] += offset[other[move, 2], None]
    wearers = np.flatnonzero(tape.complete_w & ~tape.frozen_w)
    planted = 0
    if joining and len(wearers):
        used = tape.frozen_o.copy()
        targets = rng.permutation(wearers)[: round(joining * len(wearers))]
        for w in targets:
            start, _, bout = tape.wearer[w]
            ix = tape.movable[bout]
            ix = ix[~used[ix]]
            if len(ix):
                pick = rng.choice(ix) if random_join else ix[np.argmin(np.abs(other[ix, 0] - start))]
                other[pick, :2] += start - rng.integers(1, S + 1) - other[pick, 0]
                used[pick] = True
                planted += 1
    return other, wearers, planted


def replace_labels(tape, other, no, nw, eligible, rng, rate, runs, forced_far):
    budget = min(round(rate * len(other)), len(tape.wearer) // 2, len(eligible))
    destinations = [rng.permutation(np.flatnonzero(~tape.frozen_o & (no == cls))) for cls in (False, True)]
    if runs:
        e = eligible
        valid = (e[2:] == e[:-2] + 2) & (tape.wearer[e[2:], 2] == tape.wearer[e[:-2], 2])
        starts = rng.permutation(e[:-2][valid])
        used = np.zeros(len(nw), dtype=bool)
        used_slots = np.zeros(2, dtype=int)
        wear = []
        for start in starts:
            if len(wear) + 3 > budget:
                break
            ix = np.arange(start, start + 3)
            n = int(nw[ix].sum())
            if not used[ix].any() and np.all(used_slots + [3 - n, n] <= [len(d) for d in destinations]):
                wear.extend(ix)
                used[ix] = True
                used_slots += [3 - n, n]
        wear = np.asarray(wear, dtype=int)
    else:
        wear = rng.choice(eligible, budget, replace=False)
    classification = nw[wear] if forced_far is None else np.arange(len(wear)) >= round(len(wear) * forced_far)
    keep = np.ones(len(nw), dtype=bool)
    for cls, slots in enumerate(destinations):
        picks = wear[classification == cls][: len(slots)]
        other[slots[: len(picks)]] = tape.wearer[picks]
        keep[picks] = False
    return keep


def hold_starts(tape, other, eligible, rng, rate, returning):
    wearer = tape.wearer
    keep = np.ones(len(wearer), dtype=bool)
    ends = np.r_[np.iinfo(np.int64).min // 2, np.sort(other[:, 1])]
    starts = wearer[eligible, 0]
    last = ends[ends.searchsorted(starts, side="right") - 1]
    withheld = (starts - last < 2 * S) & (rng.random(len(eligible)) < rate)
    picked = eligible[withheld]
    if not len(picked):
        return wearer, keep
    keep[picked] = False
    if returning:
        begin = last[withheld] + rng.integers(2 * S + 1, 4 * S + 1, len(picked))
        end = begin + wearer[picked, 1] - wearer[picked, 0]
        unchanged = wearer[keep]
        previous = np.r_[np.iinfo(np.int64).min, np.maximum.accumulate(unchanged[:, 1])]
        free = previous[unchanged[:, 0].searchsorted(end, side="right")] < begin
        fits = free & (end <= tape.stop[wearer[picked, 2]])
        wearer = wearer.copy()
        last_end = np.iinfo(np.int64).min
        for i in np.argsort(begin):
            if fits[i] and begin[i] > last_end:
                w = picked[i]
                wearer[w, :2] = begin[i], end[i]
                keep[w] = True
                last_end = end[i]
    return wearer, keep


def world(data, seed, kind, rate, joining, returning, random_join, forced_far, silence):
    rng = np.random.default_rng(seed)
    parts, plain, wrong, all_other, joined, all_eligible = [], [], 0, 0, 0, 0
    for tape, nw, no, base_risk in data:
        other, eligible, planted = shift_and_join(tape, rng, joining, random_join)
        all_other += len(other)
        joined += planted
        all_eligible += len(eligible)
        risk = base_risk
        if rate and len(eligible):
            wearer = tape.wearer
            if kind in ("labels", "runs"):
                keep = replace_labels(tape, other, no, nw, eligible, rng, rate, kind == "runs", forced_far)
                wrong += (~keep).sum()
            else:
                wearer, keep = hold_starts(tape, other, eligible, rng, rate, returning)
            if not keep.all() or wearer is not tape.wearer:
                risk, _ = recorded_risk(tape, wearer, keep)
        if len(risk.case):
            style = design(risk, other[:, 0], other[:, 1], no)
            parts.append((risk, style))
            if silence:
                cue, a, w = style
                plain.append((risk, ((cue & 3) != 0, a, w)))
    b = fit(parts, 3) if kind != "runs" else np.zeros(3)
    return *b, fit(plain, 1)[0] if silence else np.nan, wrong / all_other, joined / all_eligible


def cell(job):
    data, tag_seed, kind, rate_id, rate, join_id, count, random_join, forced_far, silence = job
    return np.array(
        [
            world(
                data,
                [SEED, tag_seed, kind == "hold", rate_id, join_id, k],
                kind,
                rate,
                JOINS[join_id],
                k % 2,
                random_join,
                forced_far,
                silence,
            )
            for k in range(count)
        ]
    )


def grid(executor, data, tag_seed, count, kind, *, random_join=False, forced_far=None, rates=None, silence=False):
    rates = rates if rates is not None else HELD if kind == "hold" else LABELS
    jobs = [
        (data, tag_seed, kind, i, rate, j, count, random_join, forced_far, silence)
        for (i, rate), j in product(enumerate(rates), range(len(JOINS)))
    ]
    cells = map(cell, jobs) if executor is None else executor.map(cell, jobs)
    return np.array(list(cells)).reshape(len(rates), len(JOINS), count, 6)


def p_value(observed, worlds, tail, divisor):
    b = worlds.reshape(-1, 6)[:, :3]
    match = [1 - tail, 2]
    scale = b[:, match].std(axis=0)
    distance = np.sum(((b[:, match] - observed[match]) / np.where(scale > 0, scale, 1)) ** 2, axis=1)
    n = max(1, len(b) // divisor)
    picked = np.argsort(distance, kind="stable")[:n]
    hits = np.count_nonzero(b[picked, tail] <= observed[tail])
    return (hits + 1) / (n + 1), hits, n


def reading(pl, ph):
    return {
        (True, True): "not separable",
        (True, False): "only wrong labels fit",
        (False, True): "only holding back fits",
        (False, False): "neither fits",
    }[(pl > 0.05, ph > 0.05)]


def primary(label, real, mislabels, holding, divisor=40):
    l, lh, ln = p_value(real, mislabels, 1, divisor)
    h, hh, hn = p_value(real, holding, 0, divisor)
    print(f"{label}: p(labels)={l:.5f} ({lh}/{ln}), p(holding)={h:.5f} ({hh}/{hn}); {reading(l, h)}")
    return l, h


def threshold(rates, reached, target):
    for i, v in enumerate(reached):
        if v >= target:
            if i == 0:
                return f"≤{rates[i]:.2%}"
            p = (target - reached[i - 1]) / (v - reached[i - 1])
            return f"{rates[i - 1] + p * (rates[i] - rates[i - 1]):.2%}"
    return f">{rates[-1]:.2%}"


def reach_curve(label, worlds, published):
    share = worlds[..., 4].mean(axis=(1, 2))
    reached = (worlds[..., 3] <= np.log(published)).mean(axis=(1, 2))
    print(
        f"{label}: nominal grid × (mean achieved, reach) "
        + ", ".join(f"{r:.0%}:({a:.2%},{b:.2%})" for r, a, b in zip(LABELS, share, reached))
    )
    for name, rates in (("nominal", LABELS), ("mean achieved", share)):
        print(
            f"  thresholds ({name}): half {threshold(rates, reached, 0.50)}, "
            f"one in twenty {threshold(rates, reached, 0.05)}"
        )


def overlap_share(counts):
    n, f, on, of, wf, w = np.moveaxis(counts, -1, 0)
    qf = wf / w
    denom = (1 - qf) * of - qf * on
    # Equal genuine overlap gives two mixture equations in the common rate and the number of wrong labels.
    raw = np.divide(n * of - f * on, denom * (n + f), out=np.zeros_like(denom), where=denom != 0)
    return np.clip(raw, 0, 1)


def overlap_limit(overlap, seed):
    totals = np.sum([a.sum(axis=0) for a in overlap], axis=0)
    n, f, on, of, wf, w = totals.astype(int)
    rng = np.random.default_rng([SEED, seed])
    boot = np.zeros((10_000, 6))
    for bouts in overlap:
        boot += bouts[rng.integers(len(bouts), size=(len(boot), len(bouts)))].sum(axis=1)
    point, limit = overlap_share(totals), np.quantile(overlap_share(boot), 0.975)
    print(
        f"overlap: near {on}/{n}, far {of}/{f}; far-looking wearer {wf}/{w}; "
        f"estimated wrong labels {point:.2%}, upper 97.5% limit {limit:.2%}"
    )
    return limit


def real_and_grid(
    label, tapes_, name, seed, cut, count, executor, *, missing_far=False, random_join=False, silence=False
):
    real, sizes, overlap = base_recording(tapes_, cut, missing_far)
    assert tuple(sizes) == PUBLISHED[name][:2], (name, sizes)
    print(f"{label}: real HR near/far/joining " + "/".join(f"{v:.6f}" for v in np.exp(real)))
    data = [
        (
            t,
            near(t.ipi_w, t.missing_w, cut, missing_far),
            near(t.ipi_o, t.missing_o, cut, missing_far),
            recorded_risk(t, t.wearer, np.ones(len(t.wearer), dtype=bool))[0],
        )
        for t in tapes_
    ]
    mislabels = grid(executor, data, seed, count, "labels", random_join=random_join, silence=silence)
    holding = grid(executor, data, seed, (count + 1) // 2, "hold", random_join=random_join)
    print(
        f"  worlds: labels {mislabels.shape[2]}/cell ({np.prod(mislabels.shape[:3])}), "
        f"holding {holding.shape[2]}/cell ({np.prod(holding.shape[:3])}); "
        f"mean planted/eligible by join target: {np.mean(mislabels[..., 5], axis=(0, 2)).round(4)}"
    )
    return real, data, overlap, mislabels, holding


def analyze(name, data, seed, count, executor):
    print(f"\n== {name} ==", flush=True)
    real, prepared, overlap, labels, holding = real_and_grid(
        "0.10 ms", data, name, seed, 0.10, count, executor, silence=True
    )
    main_p = primary("Primary", real, labels, holding)
    published = PUBLISHED[name][2]
    reach_curve("Individual labels", labels, published)
    extra = max(1, count // 2)
    clustered = grid(executor, prepared, seed, extra, "runs", silence=True)
    reach_curve(f"Runs of three ({extra}/cell)", clustered, published)
    cap = overlap_limit(overlap, seed)
    cap_worlds = grid(executor, prepared, seed + 100, count, "labels", rates=(cap,), silence=True)
    hits = (cap_worlds[..., 3] <= np.log(published)).sum()
    rate = hits / np.prod(cap_worlds.shape[:3])
    cap_reading = "too few" if rate <= 0.025 else "enough" if rate >= 0.10 else "near tie"
    print(
        f"at cap: achieved {cap_worlds[..., 4].mean():.2%}; reach {rate:.2%} "
        f"({hits}/{np.prod(cap_worlds.shape[:3])}); {cap_reading}"
    )
    wide, _, _, wl, wh = real_and_grid("0.30 ms", data, name, seed, 0.30, count, executor)
    wide_p = primary("0.30 ms primary", wide, wl, wh)
    for divisor in (20, 80):
        primary(f"Variant 1/{divisor} match", real, labels, holding, divisor)
    for label, kwargs in (("missing IPI is far", {"missing_far": True}), ("random join", {"random_join": True})):
        if label == "missing IPI is far" and not any(t.missing_o.any() or t.missing_w.any() for t in data):
            primary(f"Variant {label} (no missing intervals)", real, labels, holding)
        else:
            altered, _, _, al, ah = real_and_grid(f"Variant {label}", data, name, seed, 0.10, count, executor, **kwargs)
            primary(f"Variant {label}", altered, al, ah)
    for far in (0.25, 0.50, 0.75):
        alternative = grid(executor, prepared, seed, extra, "labels", forced_far=far)
        p, h, n = p_value(real, alternative, 1, 40)
        print(f"Variant {far:.0%} wrong labels look far ({extra}/cell): p(labels)={p:.5f} ({h}/{n})")
    return main_p, wide_p


def fisher(results):
    for cut, per_set in zip((0.10, 0.30), zip(*results)):
        l, h = chi2.sf(-2 * np.log(per_set).sum(axis=0), df=4)
        read = reading(l, h)
        individual = {reading(*a) for a in per_set}
        if individual == {"only wrong labels fit", "only holding back fits"}:
            read = f"opposite set readings; no joint conclusion (Fisher alone: {read})"
        print(f"Fisher at {cut:.2f} ms: p(labels)={l:.5f}, p(holding)={h:.5f}; {read}")


def direction_rows(path, oc):
    rows = []
    with (path / oc.S19A).open(encoding="utf-8-sig", newline="") as handle:
        for line, raw in enumerate(csv.DictReader(handle), 2):
            if raw["Tag"] != "sw061b":
                continue
            row = oc.make_row(
                line,
                raw["Tag"],
                int(raw["nClicks"]),
                [raw[f"ICI{i}"] for i in range(1, 41)],
                raw["TsTo"],
                {"1.0": 1, "0.0": 0}.get(raw["Focal"].strip()),
                ipi=oc.coda_ipi([raw[f"IPI{i}"] for i in range(1, 41)]),
            )
            row.update(rec=raw["REC"], whale=raw["Whale"], duration=float(raw["Duration"]), delay=None)
            rows.append(row)
    wearers = [r for r in rows if r["focal"] == 1]
    all_ipi = [r["ipi"] for r in wearers if r["ipi"] is not None]
    for _, _, bout in oc.clusters(rows):
        excluded = {r["line"] for r in bout}
        ipis = [r["ipi"] for r in wearers if r["line"] not in excluded and r["ipi"] is not None]
        signature = median(ipis if len(ipis) >= 10 else all_ipi)
        for r in bout:
            is_near = r["ipi"] is None or abs(r["ipi"] - signature) <= Fraction(1, 10)
            r["kind"] = "wearer" if r["focal"] == 1 else "near" if is_near else "far"
    subset = [r for r in rows if 2 <= r["line"] <= 219]
    rec_order = {rec: i for i, rec in enumerate(dict.fromkeys(r["rec"] for r in subset))}
    assert len(subset) == 218 and all(r["focal"] in (0, 1) for r in subset)
    return rows, sorted(subset, key=lambda r: (rec_order[r["rec"]], int(r["whale"]), r["line"]))


def click_lag(window, resample):
    fs, up = 120_000, 16
    wave = resample(window, up, 1, axis=0)
    middle = len(wave) // 2
    half = 60 * up
    radius = int(np.ceil(40e-6 * fs * up))
    a = wave[middle - half : middle + half, 0]
    shifts = np.lib.stride_tricks.sliding_window_view(
        wave[middle - half - radius : middle + half + radius, 1],
        2 * half,
    )
    weight = np.hanning(2 * half)
    scores = (shifts @ (weight * a)) / np.sqrt((a @ (weight * a)) * (shifts**2 @ weight))
    i = int(np.argmax(scores))
    if not 0 < i < len(scores) - 1 or scores[i] < 0.7:
        return None
    l, c, r = scores[i - 1 : i + 2]
    curve = l - 2 * c + r
    delay = (i - radius + (0.5 * (l - r) / curve if curve < 0 else 0)) * 1e6 / (fs * up)
    return delay if abs(delay) < 40 else None


def stereo_measure(path, rows, subset, unit):
    import soundfile as sf
    from scipy.signal import butter, resample_poly, sosfiltfilt

    fs = 120_000
    chips = sorted((t, r["line"]) for r in rows for t in r["clicks"])
    times, lines = zip(*chips)

    margin = 3 * unit // 1000
    band = butter(4, (2000, 45000), fs=fs, btype="bandpass", output="sos")
    numbers = [n for n in range(1204, 1423) if n != 1390]
    accepted = 0
    for clip, row in zip(numbers, subset, strict=True):
        raw, sr = sf.read(path / "S07" / f"{clip}.wav", always_2d=True)
        assert sr == fs and raw.shape[1] == 2 and abs(len(raw) - round(fs * (row["duration"] + 1))) <= 2, (
            clip,
            row["line"],
        )
        audio = sosfiltfilt(band, raw, axis=0)
        floor = 10 * np.median(np.abs(audio), axis=0)
        delays = []
        for t in row["clicks"]:
            a, b = bisect_left(times, t - margin), bisect_right(times, t + margin)
            if any(line != row["line"] for line in lines[a:b]):
                continue
            sample = round((0.5 + (t - row["start"]) / unit) * fs)
            peak = sample - 240 + np.abs(audio[sample - 240 : sample + 241]).sum(axis=1).argmax()
            if np.abs(raw[peak - 60 : peak + 61]).max() >= 0.999:
                continue
            if np.any(np.abs(audio[peak - 3 : peak + 4]).max(axis=0) < floor):
                continue
            estimate = click_lag(audio[peak - 120 : peak + 120], resample_poly)
            if estimate is not None:
                delays.append(estimate)
        accepted += len(delays)
        if len(delays) >= 3:
            row["delay"] = median(delays)
    print(f"Stereo: {len(subset)} joined clips (1390 skipped); {accepted} accepted clicks")


def direction_estimate(pairs, n_eligible):
    # Inversion of p(near) = f p(wearer) + (1 - f) p(far).
    k = np.array([sum(pair[-1] for pair in pairs[k]) for k in ("wearer", "near", "far")])
    n = np.array([len(pairs[k]) for k in ("wearer", "near", "far")])
    w, p, f = k / n
    if w <= f:
        raise ValueError("Wearer direction does not calibrate above the far-coda match rate")
    point = n_eligible * np.clip((p - f) / (w - f), 0, 1)
    rng = np.random.default_rng(SEED)
    w, p, f = rng.beta(k + 0.5, n - k + 0.5, size=(100_000, 3)).T
    valid = w > f
    lower, upper = n_eligible * np.quantile(
        np.clip((p[valid] - f[valid]) / (w[valid] - f[valid]), 0, 1), [0.025, 0.975]
    )
    return point, lower, upper


def coda_gap(a, b):
    return max(0, a["start"] - b["last"], b["start"] - a["last"])


def direction(path, oc):
    rows, subset = direction_rows(path, oc)
    stereo_measure(path, rows, subset, oc.U)
    wearers = [r for r in rows if r["focal"] == 1]
    pairs = {k: [] for k in ("wearer", "near", "far")}
    for kind, group in pairs.items():
        codas = [r for r in subset if r["kind"] == kind]
        eligible = measured = overlapping = 0
        for r in codas:
            anchor = min(
                (w for w in wearers if w is not r),
                key=lambda w: (coda_gap(r, w), abs(w["start"] - r["start"])),
            )
            overlapping += r["start"] < anchor["last"] and anchor["start"] < r["last"]
            separation = coda_gap(r, anchor) / oc.U
            if separation < 1:
                continue
            eligible += 1
            if r["delay"] is None:
                continue
            measured += 1
            if anchor["delay"] is None:
                continue
            diff = abs(r["delay"] - anchor["delay"])
            group.append((r, anchor, separation, diff, diff <= 4))
        total_measured = sum(r["delay"] is not None for r in codas)
        hits = sum(pair[-1] for pair in group)
        print(
            f"{kind}: {len(codas)} codas, {total_measured} measured, {overlapping} overlap another wearer coda; "
            f"gap ≥1 s: {eligible}, {measured} measured, {len(group)} with measured anchor, {hits} match"
        )
        if kind == "near":
            n_eligible = eligible
            for r, anchor, separation, diff, match in sorted(group, key=lambda pair: pair[0]["line"]):
                print(
                    f"  near line {r['line']}: gap {separation:.3f} s to wearer {anchor['line']}, "
                    f"|Δ| {diff:.3f} µs ({'match' if match else 'different'})"
                )
    point, lower, upper = direction_estimate(pairs, n_eligible)
    verdict = (
        "too few wrong labels here" if upper < 5.4 else "enough wrong labels here" if lower >= 5.4 else "undecided"
    )
    print(
        f"Wrong labels among {sum(r['kind'] == 'near' for r in subset)} near codas: {point:.2f} "
        f"(95% limits {lower:.2f}–{upper:.2f}, independent Jeffreys rate draws); {verdict}. "
        "Unpaired eligible near codas assumed to have the same match rate as paired ones."
    )
    print("Additional: consecutive eligible paired codas within each kind and REC; gap <30 s; ties do not match.")
    for kind in ("near", "far"):
        episodes = []
        last = None
        for r, _, _, _, match in sorted(pairs[kind], key=lambda pair: (pair[0]["rec"], pair[0]["start"])):
            if last is None or r["rec"] != last["rec"] or coda_gap(r, last) >= 30 * oc.U:
                episodes.append([])
            episodes[-1].append(match)
            last = r
        hits = sum(2 * sum(ep) > len(ep) for ep in episodes)
        print(f"  {kind}: {hits}/{len(episodes)} episodes match; sizes " + ",".join(str(len(ep)) for ep in episodes))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_dir", type=Path)
    parser.add_argument("--worlds", type=int, default=64)
    parser.add_argument("--procs", type=int, choices=(1, 2), default=1)
    parser.add_argument("--direction", action="store_true")
    args = parser.parse_args()
    if args.worlds < 1:
        parser.error("--worlds must be positive")
    path = args.data_dir.expanduser()
    m, oc = cu.load(path)
    if args.direction:
        return direction(path, oc)
    groups, _, clip_of = cu.cohorts(m, oc, path)
    gate(groups, oc.U)
    signatures = cu.signatures(groups, clip_of)
    todo = [
        (name, tapes(name, ctx, flagged, clip_of, signatures, oc.U), i, args.worlds)
        for i, (name, (_, flagged, _, _, ctx)) in enumerate(groups.items())
    ]
    print(
        "Cox ridge=1; 1 ns times. Signed 3–10 s shifts; unique within-bout joins, uniform 0–1 s lead. "
        "Fixed bout, duplicate and unknown-end boundaries; flagged rows are not changed. "
        "Hold worlds alternate loss and 2–4 s return if room. "
        "Standardized log-HR Euclidean matching, floor pool size, plus-one p-values. "
        "Overlap bootstrap: 10,000 within-tag bout resamples.",
        flush=True,
    )
    if args.procs == 1:
        result = [analyze(*run, None) for run in todo]
    else:
        with ProcessPoolExecutor(max_workers=args.procs) as executor:
            result = [analyze(*run, executor) for run in todo]
    fisher(result)


if __name__ == "__main__":
    main()
