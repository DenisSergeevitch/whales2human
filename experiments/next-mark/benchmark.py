"""Replay the S429C point and distribution scores on a single cohort."""

import argparse
import csv
import json
from bisect import bisect_right
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable, Mapping, Sequence
from importlib.util import module_from_spec, spec_from_file_location
from math import fsum, isfinite
from pathlib import Path
from statistics import median
from typing import NamedTuple, TypedDict

from cohort import (
    HASH_SCALE, HORIZONS, TICKS, BenchmarkError, Day, Series,
    coverage_passes, outcome, phase, read_inputs, require, select_days,
)

VERSION = "1.0"
MODELS = ("global", "C", "U", "H", "J", "G")
DISTRIBUTION_CONTRASTS = (("C", "H"), ("U", "H"), ("J", "H"), ("global", "G"), ("C", "J"))
POINT_CONTRASTS = (("m", "f"), ("r", "f"), ("loo_median", "f"))


class History(NamedTuple):
    """The complete input to a custom point forecast at one anchor."""
    intervals_s: tuple[float, ...]  # six measured intervals ending at t
    period_s: float
    delay_s: int
    u: float  # scheduled fractional-period shift, not an observed interval
    f: float  # reference phase forecast in periods


type Forecaster = Callable[[History], float]
type Frozen = dict[tuple[int, str], list[float]]
type CSVRow = Mapping[str, str | int | float | bool]


def freeze_points(days: Sequence[Day], predict: Forecaster) -> Frozen:
    """Run the callback on history alone, before building any target or fit."""
    result = {}
    for delay in HORIZONS:
        for day in days:
            points = []
            for anchor in day.anchors:
                _, fnum, den = phase(anchor, delay)
                history = History(tuple(v / TICKS for v in anchor.intervals), anchor.p2 / (2 * TICKS),
                                  delay, anchor.u / HASH_SCALE, fnum / den)
                try:
                    candidate = predict(history)
                    valid = not isinstance(candidate, bool) and isfinite(candidate) and 0 <= candidate <= 1
                except Exception:
                    raise BenchmarkError("forecast callback failed or did not return a real number") from None
                require(valid, "forecast callback must return a finite number in [0, 1]")
                points.append(float(candidate))
            result[delay, day.day] = points
    return result


def load_forecaster(path: Path) -> Forecaster:
    try:
        spec = spec_from_file_location("custom_forecast", path)
        if spec is None or spec.loader is None:
            raise BenchmarkError("expected a Python forecast file")
        module = module_from_spec(spec)
        spec.loader.exec_module(module)
        predict: Forecaster = module.predict
        require(callable(predict), "forecast file must define predict(history)")
    except Exception:
        raise BenchmarkError("cannot load forecast file defining predict(history)") from None
    return predict


type Bin = tuple[int, ...]
type Cells = Counter[tuple[tuple[Bin, ...], int]]
type Probabilities = tuple[float, ...]


def bins(p2: int, spread: int, u: int, fnum: int, den: int, w: int) -> tuple[Bin, ...]:
    # Lower edges are inclusive. Clamp F=1 to the last quartile.
    c = (bisect_right(tuple(k * TICKS for k in (10, 14, 18, 22)), 10 * p2),
         bisect_right((p2, 2 * p2), 20 * spread))
    f = min(3, 4 * fnum // den)
    return c, (*c, 4 * u // HASH_SCALE), (*c, f), (*c, 4 * w // HASH_SCALE), (f,)


def cdf(counts: Sequence[int], parent: Probabilities | None = None) -> Probabilities:
    n = sum(counts)
    empirical = tuple(sum(counts[:i + 1]) / n for i in range(10))
    if parent is None:
        return empirical
    # Equivalent to adding 100 pseudo-observations; preserves ties with the parent.
    return tuple(p + n / (n + 100) * (e - p) for e, p in zip(empirical, parent, strict=True))


class DistributionModel(NamedTuple):
    global_p: Probabilities
    tables: list[dict[Bin, Probabilities]]

    def predict(self, keys: tuple[Bin, ...]) -> tuple[Probabilities, ...]:
        context = self.tables[0].get(keys[0], self.global_p)
        parents = (self.global_p, context, context, context, self.global_p)
        return (self.global_p, *(table.get(key, parent) for table, key, parent in
                                 zip(self.tables, keys, parents, strict=True)))


def fit(training: Iterable[Cells]) -> DistributionModel:
    total = [0] * 11
    counts: list[defaultdict[Bin, list[int]]] = [defaultdict(lambda: [0] * 11) for _ in MODELS[1:]]
    for cells in training:
        for (keys, rank), n in cells.items():
            total[rank] += n
            for table, key in zip(counts, keys, strict=True):
                table[key][rank] += n
    global_p = cdf(total)
    contexts = {key: cdf(values, global_p) for key, values in counts[0].items()}
    tables = [contexts, *({key: cdf(values, contexts[key[:2]]) for key, values in table.items()}
                          for table in counts[1:4]),
              {key: cdf(values, global_p) for key, values in counts[4].items()}]
    return DistributionModel(global_p, tables)


def brier(p: Probabilities, rank: int) -> tuple[float, float]:
    squares = [(value - (i >= rank)) ** 2 for i, value in enumerate(p)]
    return fsum(squares) / 10, squares[-1]


class Daily(NamedTuple):
    day: str
    site: str
    n: int
    clipped: int
    sums: dict[str, float]


class PointRow(NamedTuple):
    delay: int
    half: str
    other_days_median: float
    daily: Daily


class DistributionRow(NamedTuple):
    delay: int
    daily: Daily
    terminal: dict[str, float]


class Judged(NamedTuple):
    y: float
    rank: int
    f: float
    half: str
    a: float | None


def point_rows(delay: int, days: Sequence[Day], judged: dict[str, list[Judged]]) -> list[PointRow]:
    pooled = sorted((j.y, day_id) for day_id, values in judged.items() for j in values)
    rows = []
    for day in days:
        d = median([y for y, day_id in pooled if day_id != day.day])
        values = judged[day.day]
        halves = {"all": values}
        if delay == 5:
            halves.update({half: [j for j in values if j.half == half] for half in ("lower", "upper")})
        for half, group in halves.items():
            sums = {
                "f": fsum(abs(j.f - j.y) for j in group),
                "m": fsum(abs(0.5 - j.y) for j in group),
                "r": fsum(1 - j.y for j in group),
                "loo_median": fsum(abs(d - j.y) for j in group),
            }
            pairs = [(j, j.a) for j in group if j.a is not None]
            if pairs:
                require(len(pairs) == len(group), "forecast denominator changed")
                sums["a"] = fsum(abs(a - j.y) for j, a in pairs)
                sums["a_f_gap"] = fsum(abs(a - j.f) for j, a in pairs)
                require(abs(sums["a"] - sums["f"]) <= sums["a_f_gap"] + len(group) * 1e-14,
                        "daily triangle bound failed")
            rows.append(PointRow(delay, half, d, Daily(day.day, day.site, len(group),
                                                       sum(j.rank == 10 for j in group), sums)))
    return rows


def distribution_rows(delay: int, days: Sequence[Day], cells: dict[str, Cells]) -> list[DistributionRow]:
    rows = []
    for site in sorted({d.site for d in days}):
        model = fit(cells[d.day] for d in days if d.site != site)
        for day in days:
            if day.site != site:
                continue
            parts: defaultdict[str, list[float]] = defaultdict(list)
            terminal: defaultdict[str, list[float]] = defaultdict(list)
            counts = cells[day.day]
            for (keys, rank), n in counts.items():
                for name, p in zip(MODELS, model.predict(keys), strict=True):
                    full, last = brier(p, rank)
                    parts[name].append(n * full)
                    terminal[name].append(n * last)
            daily = Daily(day.day, site, counts.total(), sum(n for (_, q), n in counts.items() if q == 10),
                          {k: fsum(v) for k, v in parts.items()})
            rows.append(DistributionRow(delay, daily, {k: fsum(v) for k, v in terminal.items()}))
    return rows


def score(days: Sequence[Day], series: Series, custom: Forecaster | None = None
          ) -> tuple[list[PointRow], list[DistributionRow]]:
    frozen = freeze_points(days, custom) if custom is not None else None
    points, dist = [], []
    for delay in HORIZONS:
        judged: dict[str, list[Judged]] = {}
        cells: dict[str, Cells] = {}
        for day in days:
            values: list[Judged] = []
            judged[day.day], cells[day.day] = values, Counter()
            for i, anchor in enumerate(day.anchors):
                off, fnum, den = phase(anchor, delay)
                y, rank = outcome(series[anchor.tag], anchor.t, off, den)
                span = max(anchor.intervals) - min(anchor.intervals)
                keys = bins(anchor.p2, span, anchor.u, fnum, den, anchor.w)
                cells[day.day][keys, rank] += 1
                values.append(Judged(y, rank, fnum / den, "lower" if 2 * fnum < den else "upper",
                                     frozen[delay, day.day][i] if frozen is not None else None))
        points.extend(point_rows(delay, days, judged))
        dist.extend(distribution_rows(delay, days, cells))
    return points, dist


def day_mean(values: Iterable[float], days: int) -> float:
    return fsum(values) / days


class Contrast(TypedDict):
    mean: float
    wins: int
    win_fraction: float
    omit_day_range: list[float] | None
    max_positive_day_share: float | None


class Group(TypedDict):
    days: int
    anchors: int
    losses: dict[str, float]
    contrasts: dict[str, Contrast]
    target1_count: int
    target1_fraction: float


def group(rows: Sequence[Daily], contrasts: Sequence[tuple[str, str]]) -> Group:
    n = len(rows)
    losses = {key: day_mean((r.sums[key] / r.n for r in rows), n) for key in rows[0].sums}
    comparisons = {}
    for a, b in contrasts:
        diffs = [(r.sums[a] - r.sums[b]) / r.n for r in rows]
        wins = [d for d in diffs if d > 0]
        total = fsum(diffs)
        omissions = [(total - d) / (n - 1) for d in diffs] if n > 1 else []
        comparisons[f"{a}-{b}"] = Contrast(mean=total/n, wins=len(wins), win_fraction=len(wins)/n,
            omit_day_range=[min(omissions), max(omissions)] if omissions else None,
            max_positive_day_share=max(wins) / fsum(wins) if wins else None)
    return Group(days=n, anchors=sum(r.n for r in rows), losses=losses, contrasts=comparisons,
                 target1_count=sum(r.clipped for r in rows),
                 target1_fraction=day_mean((r.clipped/r.n for r in rows), n))


class Comparison(TypedDict):
    overall: Group
    by_site: dict[str, Group]
    omit_site: dict[str, Group]


def compare(rows: list[Daily], contrasts: Sequence[tuple[str, str]], *, omit_sites: bool) -> Comparison:
    sites = sorted({r.site for r in rows})
    return Comparison(overall=group(rows, contrasts),
                      by_site={s: group([r for r in rows if r.site == s], contrasts) for s in sites},
                      omit_site={s: group([r for r in rows if r.site != s], contrasts)
                                 for s in sites} if omit_sites else {})


def substitution(g: Group) -> dict[str, float]:
    loss = g["losses"]
    gap = loss["a_f_gap"]
    gain = g["contrasts"]["f-a"]["mean"]
    deficit = -g["contrasts"]["m-f"]["mean"]
    residual = g["contrasts"]["a-m"]["mean"]
    require(abs(gain) <= gap + 1e-14 and residual >= deficit - gap - 1e-14,
            "weighted triangle bound failed")
    return dict(mean_abs_a_minus_f=gap, observed_mae_f_minus_a=gain,
                max_mae_gain_over_f=gap, observed_mae_a_minus_m=residual,
                min_mae_a_minus_m=deficit - gap,
                min_gap_to_gain_003_over_m=max(0.0, deficit + 0.03))


def summarize(points: list[PointRow], distributions: list[DistributionRow]) -> dict[str, object]:
    custom = "a" in points[0].daily.sums
    contrasts = (*POINT_CONTRASTS, ("f", "a"), ("a", "m")) if custom else POINT_CONTRASTS
    point = {}
    distribution: dict[str, dict[str, Comparison]] = {}
    for delay in HORIZONS:
        for half in (("all", "lower", "upper") if delay == 5 else ("all",)):
            daily = [r.daily for r in points if (r.delay, r.half) == (delay, half)]
            point[f"{delay}s_{half}"] = compare(daily, contrasts, omit_sites=False)
        full = [r.daily for r in distributions if r.delay == delay]
        terminal = [r.daily._replace(sums=r.terminal) for r in distributions if r.delay == delay]
        distribution[f"{delay}s"] = {
            name: compare(rows, DISTRIBUTION_CONTRASTS, omit_sites=True)
            for name, rows in (("brier10", full), ("before_cutoff", terminal))
        }
    mid = point["5s_all"]
    gains = mid["overall"]["contrasts"]
    omit = gains["m-f"]["omit_day_range"]
    point_checks = {
        "5s_M_minus_F_at_least_003": gains["m-f"]["mean"] >= 0.03,
        "0s_M_minus_F_at_least_008": point["0s_all"]["overall"]["contrasts"]["m-f"]["mean"] >= 0.08,
        "5s_M_minus_F_each_day_omission_positive": omit is not None and omit[0] > 0,
        "5s_M_minus_F_both_halves_positive": all(point[f"5s_{h}"]["overall"]["contrasts"]["m-f"]["mean"] > 0
                                                 for h in ("lower", "upper")),
        "5s_M_minus_F_each_site_ge6_positive": all(g["contrasts"]["m-f"]["mean"] > 0
                                                  for g in mid["by_site"].values() if g["days"] >= 6),
        "5s_R_minus_F_positive": gains["r-f"]["mean"] > 0,
        "5s_D_minus_F_positive": gains["loo_median-f"]["mean"] > 0,
    }
    mid_dist = distribution["5s"]["brier10"]
    near = distribution["0s"]["brier10"]["overall"]
    near_gain = near["contrasts"]["C-H"]["mean"] / near["losses"]["C"]
    relative = {m: mid_dist["overall"]["contrasts"][f"{m}-H"]["mean"] / mid_dist["overall"]["losses"][m]
                for m in ("C", "U")}
    dist_checks = {"0s_H_vs_C_relative_ge_10pct": near_gain >= 0.1,
                   "5s_H_better_than_J": mid_dist["overall"]["contrasts"]["J-H"]["mean"] > 0}
    for m, gain in relative.items():
        dist_checks[f"5s_H_vs_{m}_relative_ge_1pct"] = gain >= 0.01
        dist_checks[f"5s_H_vs_{m}_each_site_ge6_positive"] = all(
            g["contrasts"][f"{m}-H"]["mean"] > 0 for g in mid_dist["by_site"].values() if g["days"] >= 6)
        dist_checks[f"5s_H_vs_{m}_each_omission_positive"] = all(
            g["contrasts"][f"{m}-H"]["mean"] > 0 for g in mid_dist["omit_site"].values())
    result: dict[str, object] = {
        "point": dict(comparisons=point, criteria=point_checks, all_criteria=all(point_checks.values())),
        "distribution": dict(horizons=distribution, criteria=dist_checks, all_criteria=all(dist_checks.values()),
                             relative_gain={"5s": relative, "0s": {"C": near_gain}}),
    }
    if custom:
        result["substitution"] = {key: substitution(section["overall"]) for key, section in point.items()}
    return result


def csv_report(path: Path, rows: list[CSVRow]) -> None:
    with path.open("x", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def run(cues: Path, tags: Path, out: Path, forecast: Path | None) -> None:
    metadata, series, inputs = read_inputs(cues, tags)
    days = select_days(metadata, series)
    selected = [d for d in days if d.eligible]
    passed = coverage_passes(selected)
    out.mkdir()
    csv_report(out / "coverage.csv", [dict(day=d.day, site=d.site, n=len(d.anchors), lower=d.lower,
                                          upper=d.upper, eligible=d.eligible) for d in days])
    result: dict[str, object] = dict(version=VERSION, input_sha256=inputs, coverage=dict(
        passed=passed, all_days=len(days), eligible_days=len(selected),
        all_anchors=sum(len(d.anchors) for d in days), eligible_anchors=sum(len(d.anchors) for d in selected)))
    if passed:
        points, distributions = score(selected, series, load_forecaster(forecast) if forecast is not None else None)
        csv_report(out / "day-errors.csv", [dict(day=d.day, delay=r.delay, half=r.half, n=d.n,
            target1=d.clipped, other_days_median=r.other_days_median, **{f"abs_{k}": v for k, v in d.sums.items()})
            for r in points for d in (r.daily,)])
        csv_report(out / "day-losses.csv", [dict(day=d.day, site=d.site, delay=r.delay, n=d.n,
            before_cutoff_count=d.n-d.clipped, **{f"brier10_{m}": d.sums[m] for m in MODELS},
            **{f"before_cutoff_{m}": r.terminal[m] for m in MODELS}) for r in distributions for d in (r.daily,)])
        counts = Counter({s: sum(len(d.anchors) for d in selected if d.site == s) for s in {d.site for d in selected}})
        per_site = Counter(d.site for d in selected)
        csv_report(out / "fold-counts.csv", [dict(delay=h, held_site=s, test_rows=counts[s], test_days=per_site[s],
            train_rows=counts.total()-counts[s], train_days=len(selected)-per_site[s], train_sites=len(counts)-1)
            for h in HORIZONS for s in sorted(counts)])
        result.update(summarize(points, distributions))
    with (out / "summary.json").open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cues", type=Path, required=True)
    parser.add_argument("--tags", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True, help="new output directory")
    parser.add_argument("--forecast", type=Path, help="trusted Python file defining predict(history)")
    args = parser.parse_args()
    try:
        run(args.cues, args.tags, args.out, args.forecast)
    except BenchmarkError as exc:
        parser.exit(1, f"error: {exc}\n")
    except (OSError, ValueError, StopIteration):
        parser.exit(1, "error: cannot read the inputs or write a new output directory\n")


if __name__ == "__main__":
    main()
