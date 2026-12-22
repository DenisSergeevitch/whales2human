"""Recount T-1099 from the frozen plan and the permitted parent cohorts, without reading its scorer."""

import argparse
import bisect
import importlib.util
import math
import multiprocessing as mp
import sys
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import pairwise
from pathlib import Path

import numpy as np
from scipy import sparse
from scipy.optimize import minimize

U = 10**22
ROUND = 3 * U // 2
PAUSE = 12 * U
IPI_BAND = Fraction(1, 10)
KNOTS = np.array([-2.5, -1.6, -1, -0.55, -0.25, 0, 0.25, 0.55, 1, 1.6, 2.5])
AGE = np.array([0, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6, 7, 8, 10, 12])
SHUFFLES = 999
SEED = 1099


def parent_load(root: Path):
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("parent_coda_end", root / "t1085/coda_end.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.load(root)


def by_start(rows):
    return sorted(rows, key=lambda a: (a["start"], a["line"]))


def screen(cues, own):
    clicks = sorted(x for a in own for x in a["clicks"])
    same_n = defaultdict(list)
    for a in own:
        if a["complete"]:
            same_n[a["n"]].append(a)
    keep = []
    for a in cues:
        hit = any(
            (j := bisect.bisect_left(clicks, x - U // 1000)) < len(clicks) and clicks[j] <= x + U // 1000
            for x in a["clicks"]
        )
        n = a["n"]
        echo = any(
            abs(a["start"] - b["start"]) <= ROUND
            and all(abs(x - y) <= 3 * U // 1000 for x, y in zip(a["gaps"][: n - 1], b["gaps"][: n - 1], strict=True))
            for b in same_n[n]
        )
        if not (hit or echo):
            keep.append(a)
    return keep


def rhythm(first: int | None, second: int | None) -> int:
    if first is None:
        return 4
    if second is None:
        return 3
    d = abs(first - second)
    return 0 if d < U // 4 else 1 if d < 3 * U // 5 else 2


def neighbour(starts: list[int], t: int) -> int | None:
    i = bisect.bisect_left(starts, t)
    best = min(starts[max(0, i - 1) : i + 1], key=lambda v: (abs(t - v), v), default=None)
    return best if best is not None and abs(best - t) <= ROUND else None


@dataclass(slots=True)
class Tape:
    starts: list[int]
    clear: list[bool]
    rounds: list[int]


@dataclass(slots=True)
class Case:
    cohort: int
    date: str
    listener: int
    tape: Tape
    start: int
    end: int
    length: int
    event: bool
    event_clear: bool
    prev: tuple[int | None, int | None]
    usual: float | None
    offset: tuple[int, int, int]
    partner: bool
    other_last: int | None
    other_repeat: float
    other_class: int
    response: float
    observed: bool


@dataclass(slots=True)
class Study:
    cases: list[Case]
    offsets: np.ndarray
    blocks: list[np.ndarray]
    gaps: dict[tuple[int, str], list[float]]
    screened: int
    cue_count: int


def prepare(root: Path) -> Study:
    _, parents, _, _ = parent_load(root)
    signatures = {}
    _, _, ref, flags = parents["S19A others"]
    for tag, context in ref.items():
        values = [
            r["ipi"] for r in context["group"] if r["focal"] == 1 and r["line"] not in flags and r["ipi"] is not None
        ]
        if len(values) >= 10:
            values.sort()
            signatures[tag] = (values[(len(values) - 1) // 2] + values[len(values) // 2]) / 2

    def far(tag, r):
        return tag in signatures and r["ipi"] is not None and abs(r["ipi"] - signatures[tag]) > IPI_BAND

    cases, offsets, blocks = [], [0.0], []
    gaps = defaultdict(list)
    screened = cue_count = listener = 0
    for cohort, (_, ivs, ctx, flagged) in enumerate(parents.values()):
        grouped = defaultdict(list)
        for iv in ivs:
            grouped[iv["tag"]].append(iv)
        for tag, intervals in grouped.items():
            rows = ctx[tag]["group"]
            others = cohort == 2
            own_role = 0 if others else 1
            own = [r for r in rows if r["focal"] == own_role and r["line"] not in flagged]
            comparison = own if others else [r for r in rows if r["focal"] == own_role]
            cues = by_start(
                [
                    r
                    for r in rows
                    if r["focal"] == 1 - own_role and r["complete"] and (not others or r["line"] not in flagged)
                ]
            )
            clean = screen(cues, comparison)
            cue_count += len(cues)
            screened += len(cues) - len(clean)
            starts = [r["start"] for r in clean]
            rounds = []
            for t in starts:
                if not rounds or t > rounds[-1] + ROUND:
                    rounds.append(t)
            tape = Tape(starts, [others or cohort == 1 or far(tag, r) for r in clean], rounds)
            lookup = {r["line"]: r for r in rows}
            voices = defaultdict(list)
            for iv in intervals:
                voices[iv.get("voice")].append(iv)
            for voice, ivs_here in voices.items():
                listener += 1
                date = ivs_here[0]["date"]
                home = by_start([r for r in own if not others or r["voice"] == voice])
                timeline = [r["start"] for r in home]
                indices = {r["line"]: i for i, r in enumerate(home)}
                pair = [neighbour(starts, t) for t in timeline]
                first = len(offsets)
                offsets.extend(0.0 if t is None else (t - t0) / U for t0, t in zip(timeline, pair, strict=True))
                group = max(1, round(len(home) / 10))
                blocks.extend(v for v in np.array_split(np.arange(first, len(offsets)), group) if len(v) > 1)
                local_gaps = [b - a if 0 < b - a < PAUSE else None for a, b in pairwise(timeline)]
                gaps[cohort, date].extend(v / U for v in local_gaps if v is not None)
                usual = []
                history = []
                for i in range(len(home)):
                    if i and local_gaps[i - 1] is not None:
                        history.append(local_gaps[i - 1] / U)
                    usual.append(float(np.median(history)) if len(history) >= 5 else None)
                for iv in ivs_here:
                    k = indices[iv["line"]]
                    start, end, length = timeline[k], iv["E"], iv["L"]
                    stop = end + length
                    if stop - start <= ROUND:
                        continue
                    prev = local_gaps[k - 1] if k else None
                    prev2 = local_gaps[k - 2] if k > 1 and prev is not None else None
                    j = bisect.bisect_right(starts, start + ROUND)
                    limit = min(start + 8 * U, starts[j] if j < len(starts) else start + 8 * U)
                    observed = bool(iv["event"] and stop <= start + 8 * U and (j == len(starts) or stop < starts[j]))
                    target = lookup.get(iv["target"])
                    clear_event = bool(iv["event"] and (not others or (target is not None and far(tag, target))))
                    o = bisect.bisect_right(rounds, start + ROUND) - 1
                    dt = rounds[o] - rounds[o - 1] if o >= 1 else PAUSE
                    dt2 = rounds[o - 1] - rounds[o - 2] if o >= 2 else PAUSE
                    other_repeat = (rounds[o] + dt - start) / U if dt < PAUSE else np.nan
                    cases.append(
                        Case(
                            cohort,
                            date,
                            listener,
                            tape,
                            start,
                            end,
                            length,
                            bool(iv["event"]),
                            clear_event,
                            (prev, prev2),
                            usual[k],
                            tuple(first + k - h if k >= h else 0 for h in range(3)),
                            pair[k] is not None,
                            starts[j - 1] if j else None,
                            other_repeat,
                            rhythm(dt if dt < PAUSE else None, dt2 if dt2 < PAUSE else None),
                            (min(stop, limit) - start) / U,
                            observed,
                        )
                    )
    return Study(cases, np.array(offsets), blocks, gaps, screened, cue_count)


@dataclass(slots=True)
class Regression:
    study: Study
    usual: np.ndarray
    history: np.ndarray
    offsets: np.ndarray
    y: np.ndarray
    events: np.ndarray
    class_: np.ndarray
    strata: np.ndarray
    cohort: np.ndarray
    dates: np.ndarray

    def design(self, shuffled: np.ndarray | None = None):
        if shuffled is None:
            shuffled = self.study.offsets
        return np.column_stack((self.history, shuffled[self.offsets]))


def regression(study: Study, omit: str | None = None) -> Regression:
    typical = [
        np.median([v for (c, d), values in study.gaps.items() if c == i and d != omit for v in values])
        for i in range(3)
    ]
    usual, xs, labels, cohort, dates, shift, y, event = [], [], [], [], [], [], [], []
    for c in study.cases:
        expected = c.usual if c.usual is not None else typical[c.cohort]
        k = rhythm(*c.prev)
        row = np.zeros(8)
        if c.prev[0] is not None:
            row[k] = c.prev[0] / U - expected
        if c.prev[1] is not None:
            row[4 + k] = c.prev[1] / U - expected
        row[7] = (c.end - c.start) / U
        labels.append(k)
        xs.append(row)
        shift.append(c.offset)
        usual.append(expected)
        y.append(c.response - expected)
        event.append(c.observed)
        dates.append(c.date)
        cohort.append(c.cohort)
    return Regression(
        study,
        np.array(usual),
        np.array(xs),
        np.array(shift),
        np.array(y),
        np.array(event),
        np.array(labels),
        np.array(cohort) * 5 + np.array(labels),
        np.array(cohort),
        np.array(dates),
    )


class Gehan:
    def __init__(self, x, r: Regression, select, *, smooth=0.025):
        self.width = x.shape[1]
        self.smooth = smooth
        self.groups = []
        self.n = 0
        for k in np.unique(r.strata[select]):
            mask = select & (r.strata == k)
            g = x[mask]
            event = r.events[mask]
            if event.any():
                self.groups.append((g, r.y[mask], event, g[event], np.zeros((1, self.width))))
                self.n += event.sum() * len(g)

    def loss(self, beta, ridge=True):
        v, grad = (beta @ beta / 2, beta.copy()) if ridge else (0.0, np.zeros_like(beta))
        h = self.smooth
        for x, y, event, xe, zero in self.groups:
            r = y - x @ beta
            ix = np.argsort(r)
            s, q = r[ix], x[ix]
            e = r[event]
            low = np.searchsorted(s, e - h)
            up = np.searchsorted(s, e + h)
            r1 = np.r_[0, np.cumsum(s)]
            r2 = np.r_[0, np.cumsum(s * s)]
            x1 = np.concatenate((zero, np.cumsum(q, axis=0)))
            x2 = np.concatenate((zero, np.cumsum(s[:, None] * q, axis=0)))
            nt, nm = len(s) - up, up - low
            sm, qm = r1[up] - r1[low], r2[up] - r2[low]
            e0 = e - h
            v += (r1[-1] - r1[up] - nt * e + (qm - 2 * e0 * sm + nm * e0 * e0) / (4 * h)).sum()
            middle = (sm - e0 * nm) / (2 * h)
            grad += (nt + middle) @ xe - (x1[-1] - x1[up]).sum(axis=0)
            grad -= ((x2[up] - x2[low]) - e0[:, None] * (x1[up] - x1[low])).sum(axis=0) / (2 * h)
        return v / self.n, grad / self.n

    def fit(self, initial=None):
        if not self.n:
            raise ValueError("No Gehan comparisons")
        opt = minimize(
            self.loss,
            np.zeros(self.width) if initial is None else initial,
            jac=True,
            method="L-BFGS-B",
            options={"ftol": 1e-10, "gtol": 3e-7, "maxiter": 200},
        )
        if not opt.success:
            raise ArithmeticError(opt.message)
        return opt.x


def km_median(residual: np.ndarray, observed: np.ndarray) -> float | None:
    order = np.argsort(residual)
    values, ix = np.unique(residual[order], return_index=True)
    at_risk = len(order) - ix
    deaths = np.add.reduceat(observed[order].astype(int), ix)
    survival = np.cumprod(1 - deaths / at_risk)
    reaches = np.flatnonzero(survival <= 0.5)
    return float(values[reaches[0]]) if reaches.size else None


def forecasts(r: Regression, x, beta, train):
    estimate = x @ beta
    residual = r.y - estimate
    pooled = km_median(residual[train], r.events[train])
    if pooled is None:
        pooled = float(np.median(residual[train]))
    result = r.usual + estimate
    for k in np.unique(r.strata):
        sel = r.strata == k
        mask = sel & train
        median = km_median(residual[mask], r.events[mask]) if mask.any() else None
        if median is None:
            family = (r.cohort == k // 5) & train
            median = km_median(residual[family], r.events[family]) if family.any() else None
        result[sel] += pooled if median is None else median
    return result


def interval(value, replicas):
    n = len(replicas)
    se = np.std(replicas, axis=0) * math.sqrt(n - 1)
    return np.stack((value - 1.96 * se, value + 1.96 * se), axis=-1)


_SHUFFLE = None


def permuted(seed):
    r, bins, baseline = _SHUFFLE
    rng = np.random.default_rng(seed)
    values = r.study.offsets.copy()
    for ix in r.study.blocks:
        values[ix] = rng.permutation(values[ix])
    x = r.design(values)
    return [Gehan(x, r, sel).fit(b)[8] for sel, b in zip(bins, baseline, strict=True)]


def pull(study: Study, procs: int):
    global _SHUFFLE
    r = regression(study)
    dates = sorted(set(r.dates))
    masks = (np.ones(len(r.y), dtype=bool), r.cohort != 2, r.cohort == 2)
    x = r.design()
    coefficients = [Gehan(x, r, use).fit() for use in masks]
    base = Gehan(x[:, :8], r, masks[0]).fit()
    predictions = [(None, forecasts(r, x[:, :8], base, masks[0]), forecasts(r, x, coefficients[0], masks[0]))]
    deleted = []
    losses = np.zeros(3)
    for day in dates:
        rr = regression(study, day)
        train = rr.dates != day
        xx = rr.design()
        bs = [Gehan(xx, rr, train & use).fit(b) for use, b in zip(masks, coefficients, strict=True)]
        deleted.append([b[8] for b in bs])
        b0 = Gehan(xx[:, :8], rr, train).fit(base)
        predictions.append((day, forecasts(rr, xx[:, :8], b0, train), forecasts(rr, xx, bs[0], train)))
        fit0, fit1 = Gehan(xx[:, :8], rr, ~train), Gehan(xx, rr, ~train)
        if fit0.n:
            losses += [fit0.loss(b0, False)[0] * fit0.n, fit1.loss(bs[0], False)[0] * fit1.n, fit0.n]
    observed = np.array([b[8] for b in coefficients])
    _SHUFFLE = (r, masks, coefficients)
    seeds = np.random.SeedSequence(SEED).generate_state(SHUFFLES)
    if procs == 1:
        null = np.array([permuted(s) for s in seeds])
    else:
        with mp.get_context("fork").Pool(procs) as pool:
            null = np.array(pool.map(permuted, seeds, chunksize=4))
    p = (1 + (null >= observed).sum(axis=0)) / (1 + SHUFFLES)
    for k, (name, value, (low, high)) in enumerate(
        zip(("all", "wearer listens", "others listen"), observed, interval(observed, deleted), strict=True)
    ):
        print(
            f"Pull {name}: starts={r.events[masks[k]].sum()} pull={value:+.6f} CI=[{low:+.6f}, {high:+.6f}] p={p[k]:.4f}"
        )
    gain = (losses[0] - losses[1]) / losses[2]
    print(f"Held-out Gehan gain per comparison: {gain:+.8f}")
    reading = "No pull shown"
    if p[0] <= 0.05 and np.all(observed > 0):
        reading = "The last round pulls" + (" without a gain on held-out dates" if gain <= 0 else "")
    print(f"Reading 1: {reading}")
    return r, predictions


@dataclass(slots=True)
class Risk:
    subject: np.ndarray
    moment: np.ndarray
    lag: np.ndarray
    clear: np.ndarray
    last_age: np.ndarray
    sizes: np.ndarray
    hit: np.ndarray
    dates: np.ndarray


def risk_sets(study: Study, *, clear_test=False) -> Risk:
    listeners = defaultdict(list)
    for i, c in enumerate(study.cases):
        listeners[c.listener].append((i, c))
    subject, moment, lag, clear, last_age, sizes, hits, dates = [], [], [], [], [], [], [], []
    for records in listeners.values():
        for i, event in records:
            if not (event.event_clear if clear_test else event.event):
                continue
            first = len(subject)
            dates.append(event.date)
            for j, c in records:
                if c.length < event.length:
                    continue
                if i == j:
                    hits.append(len(subject))
                t = c.end + event.length
                k = bisect.bisect_right(c.tape.starts, t) - 1
                current = k >= 0 and c.tape.starts[k] > c.start + ROUND
                subject.append(j)
                moment.append((t - c.start) / U)
                lag.append((t - c.tape.starts[k]) / U if current else -1.0)
                clear.append(current and c.tape.clear[k])
                last_age.append((t - c.other_last) / U if c.other_last is not None else np.nan)
            sizes.append(len(subject) - first)
    return Risk(
        np.array(subject),
        np.array(moment),
        np.array(lag),
        np.array(clear),
        np.array(last_age),
        np.array(sizes),
        np.array(hits),
        np.array(dates),
    )


def indicators(values: np.ndarray, edges: tuple[float, ...], *, width=None):
    column = np.searchsorted(edges, values, side="right") - 1
    width = len(edges) if width is None else width
    selected = (column >= 0) & (column < width) & np.isfinite(values)
    rows = np.flatnonzero(selected)
    return sparse.csr_matrix((np.ones(len(rows)), (rows, column[rows])), shape=(len(values), width))


def spline(age: np.ndarray, kind: np.ndarray):
    live = np.flatnonzero(np.isfinite(age))
    x = np.clip(age[live], KNOTS[0], KNOTS[-1])
    j = np.clip(np.searchsorted(KNOTS, x) - 1, 0, len(KNOTS) - 2)
    upper = (x - KNOTS[j]) / (KNOTS[j + 1] - KNOTS[j])
    col = len(KNOTS) * kind[live] + j
    return sparse.csr_matrix(
        (np.r_[1 - upper, upper], (np.r_[live, live], np.r_[col, col + 1])), shape=(len(age), 5 * len(KNOTS))
    )


@dataclass(slots=True)
class Hazard:
    risk: Risk
    current: sparse.csr_matrix
    own_class: np.ndarray
    other_class: np.ndarray
    duration: sparse.csr_matrix
    base4: sparse.csr_matrix
    other: np.ndarray

    @classmethod
    def build(cls, risk: Risk, r: Regression, *, clear_test=False):
        cs = r.study.cases
        i = risk.subject
        if clear_test:
            clear = indicators(np.where(risk.clear, risk.lag, -1), (0, 0.15, 1, 2, 3))
            unclear = indicators(np.where(risk.clear, -1, risk.lag), (0, 0.15, 1, 2, 3))
            current = sparse.hstack((clear, unclear), format="csr")
        else:
            current = indicators(risk.lag, (0, 1, 2, 3))
        duration = sparse.csr_matrix(r.history[i, 7, None])
        partner = sparse.csr_matrix(np.array([c.partner for c in cs])[i, None])
        age = indicators(risk.last_age, tuple(AGE))
        other = np.array([c.other_repeat for c in cs])[i]
        other_class = np.array([c.other_class for c in cs])[i]
        other_spline = spline(risk.moment - other, other_class)
        fixed = sparse.hstack((partner, age, other_spline), format="csr")
        return cls(risk, current, r.class_[i], other_class, duration, fixed, other)

    def design(self, step, own):
        if step == 1:
            return self.current
        t = self.risk.moment
        own = own[self.risk.subject]
        past = spline(t - own, self.own_class)
        terms = [self.current, self.duration, past]
        if step == 4:
            agree = np.maximum(abs(t - own), abs(t - self.other))
            terms += [
                self.base4,
                spline(t - (own + self.other) / 2, self.own_class),
                sparse.csr_matrix(agree[:, None] <= np.array([0.25, 0.5, 1])),
            ]
        result = sparse.hstack(terms, format="csr")
        result.eliminate_zeros()
        return result


def fit_hazard(x, risk: Risk, day: str | None, initial=None):
    sizes, events = risk.sizes, risk.hit
    if day is not None:
        keep = risk.dates != day
        selected = np.repeat(keep, sizes)
        x = x[selected]
        events = np.cumsum(selected)[events[keep]] - 1
        sizes = sizes[keep]
    bounds = np.r_[0, sizes.cumsum()[:-1]]
    target = np.asarray(x[events].sum(axis=0)).ravel()
    xT = x.T
    n = len(sizes)

    def objective(beta):
        eta = x @ beta
        peak = np.maximum.reduceat(eta, bounds)
        weights = np.exp(eta - np.repeat(peak, sizes))
        den = np.add.reduceat(weights, bounds)
        loss = np.sum(peak + np.log(den)) - target @ beta + (beta @ beta) / 2
        score = xT @ (weights / np.repeat(den, sizes)) - target + beta
        return loss / n, score / n

    fit = minimize(
        objective,
        np.zeros(x.shape[1]) if initial is None else initial,
        jac=True,
        method="L-BFGS-B",
        options={"ftol": 1e-11, "gtol": 1e-7, "maxiter": 500},
    )
    if not fit.success:
        raise ArithmeticError(fit.message)
    return fit.x


def hazards(r: Regression, predictions):
    all_pairs = risk_sets(r.study)
    clear_pairs = risk_sets(r.study, clear_test=True)
    regular = Hazard.build(all_pairs, r)
    clear = Hazard.build(clear_pairs, r, clear_test=True)
    print(
        f"Risk rows: {len(all_pairs.subject)}; clear-test starts={len(clear_pairs.hit)} rows={len(clear_pairs.subject)}"
    )
    all_results = []
    for name, stream, step, model, indexes, labels in (
        ("Step 1", regular, 1, 1, (0, 1, 2), ("0–1", "1–2", "2–3")),
        ("Step 2", regular, 2, 1, (0, 1, 2), ("0–1", "1–2", "2–3")),
        ("Step 3", regular, 3, 2, (0, 1, 2), ("0–1", "1–2", "2–3")),
        ("Step 4", regular, 4, 2, (0, 1, 2), ("0–1", "1–2", "2–3")),
        ("Clear pairs", clear, 4, 2, (0, 1), ("0–0.15", "0.15–1")),
    ):
        full = fit_hazard(stream.design(step, predictions[0][model]), stream.risk, None)
        deleted = [
            fit_hazard(stream.design(step, prediction[model]), stream.risk, prediction[0], full)[list(indexes)]
            for prediction in predictions[1:]
        ]
        beta = full[list(indexes)]
        hrs, ci = np.exp(beta), np.exp(interval(beta, deleted))
        for label, h, (lo, hi) in zip(labels, hrs, ci, strict=True):
            print(f"{name} {label}s: HR={h:.6f} CI=[{lo:.6f}, {hi:.6f}]")
        all_results.append((hrs, ci))
    lo, hi = all_results[3][1][0]
    end = "The current round matters" if lo > 1.25 else "The last round is enough" if hi < 1.25 else "Undetermined"
    print(f"Reading 2: {end}")
    hrs, ci = all_results[4]
    lo, hi = ci[0]
    fast = (
        "Starts coincide faster than a reaction" if lo > 1.25 else "A reaction fits" if hi < hrs[1] else "Undetermined"
    )
    print(f"Reading 3: {fast}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_dir", type=Path, metavar="DATA_DIR")
    parser.add_argument("--procs", type=int, choices=range(1, 5), default=4)
    args = parser.parse_args()
    study = prepare(args.data_dir)
    starts = sum(c.event for c in study.cases)
    counts = len(study.cases), starts, study.screened
    print(
        f"Silences={counts[0]} starts={starts} screened={study.screened}/{study.cue_count} "
        f"partner={sum(c.partner for c in study.cases)} dates={len({c.date for c in study.cases})} shuffles={SHUFFLES}"
    )
    if counts != (2999, 2800, 275):
        raise SystemExit("Failed instrument: frozen cohort counts did not match")
    r, predictions = pull(study, args.procs)
    hazards(r, predictions)


if __name__ == "__main__":
    main()
