"""T-314. Does the first whale's preceding coda sequence predict the
second whale's next coda on held-out recording dates?

Reanalysis of the S19A retagged table and the public Assayag et al. notebook.
The frozen design is in experiments/sequence-heldout-plan.md.
"""
import argparse
import ast
import csv
import hashlib
import math
import re
from collections import defaultdict
from datetime import date, timedelta
from itertools import product
from pathlib import Path

import numpy as np

HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = {date(2014, 4, 16), date(2014, 4, 24), date(2014, 4, 29),
       date(2015, 3, 2), date(2015, 3, 19), date(2015, 3, 26),
       date(2015, 3, 31)}
TARGETS = ("ICI1", "Duration", "ICI2", "CB")
ALPHA = 1.0
SEED = 20261220
MAX_LAG = 9
WINDOW = 7.0
ACTIVITY_WINDOW = 10.0


def fnum(value):
    if value is None:
        return math.nan
    text = str(value).strip()
    if not text or text.lower() == "nan":
        return math.nan
    try:
        return float(text)
    except ValueError:
        return math.nan


def inum(value):
    x = fnum(value)
    return None if math.isnan(x) else int(round(x))


def parse_indices(value):
    if value is None:
        return []
    text = str(value).strip()
    if not text or text.lower() == "nan":
        return []
    parsed = ast.literal_eval(text)
    if not isinstance(parsed, list):
        raise ValueError(f"Not a list: {value!r}")
    return [int(x) for x in parsed]


def recording_date(tag, text):
    year = int(re.search(r"(\d{4})\s*$", str(text)).group(1))
    day_of_year = int(str(tag)[2:5])
    return date(year, 1, 1) + timedelta(days=day_of_year - 1)


class Row:
    __slots__ = ("i", "tag", "start", "duration", "end", "nclicks", "ici1",
                 "ici2", "ci", "focal", "whale", "date", "pair_category",
                 "pair_index", "past_codas", "raw")

    def __init__(self, i, raw):
        self.i = i
        self.raw = raw
        self.tag = raw["Tag"].strip()
        self.start = fnum(raw["TsTo"])
        self.duration = fnum(raw["Duration"])
        self.end = self.start + self.duration
        self.nclicks = inum(raw["nClicks"])
        self.ici1 = fnum(raw["ICI1"])
        self.ici2 = fnum(raw["ICI2"])
        self.ci = fnum(raw["CI"])
        focal = fnum(raw["Focal"])
        self.focal = None if math.isnan(focal) else focal
        self.whale = inum(raw["Whale"])
        self.date = recording_date(self.tag, raw["Date"])
        self.pair_category = (raw.get("pair_category") or "").strip() or None
        self.pair_index = {}
        for category in ("overlap_pair", "non_overlap_pair",
                         "reverse_overlap_pair", "reverse_non_overlap_pair"):
            value = inum(raw.get(category))
            if value is not None:
                self.pair_index[category] = value
        self.past_codas = parse_indices(raw.get("past_codas"))


def load(path):
    path = Path(path)
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != HASH:
        raise ValueError(f"Unexpected SHA-256 for {path}: {digest}")
    with path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        rows = [Row(i, raw) for i, raw in enumerate(reader)]
    return rows


def date_checks(rows):
    ok = bad = 0
    for row in rows:
        match = re.match(r"^(\d{1,2})-(\d{1,2})-(\d{4})$", row.raw["Date"].strip())
        if match:
            source = date(int(match.group(3)), int(match.group(2)),
                          int(match.group(1)))
            if source == row.date:
                ok += 1
            else:
                bad += 1
    return ok, bad


def focal_feature(row, name):
    return {"Duration": row.duration, "ICI1": row.ici1, "ICI2": row.ici2,
            "CI": row.ci}[name]


def make_lag_columns(prefix, fields):
    columns = []
    for lag in range(1, MAX_LAG + 1):
        for field in fields:
            columns.append(f"{prefix}_{field}_{lag}")
    return columns


M1_B = make_lag_columns("b_lag", ("Duration", "ICI1", "ICI2"))
M1_COLS = (["a_duration", "a_nclicks", "a_ici1", "a_ici2", "a_prev_gap",
            "n_past_a"] + M1_B +
           ["n_past_b", "b_prev_pause", "b_prev_cb", "a_activity10",
            "b_activity10"])
M2_ADD = make_lag_columns("a_lag", ("Duration", "ICI1", "ICI2", "CI"))
M2F_ADD = make_lag_columns("a_future", ("Duration", "ICI1", "ICI2", "gap"))
M2_COLS = M1_COLS + M2_ADD
M2F_COLS = M1_COLS + M2F_ADD


def build_groups(rows):
    focal_by_tag = defaultdict(list)
    other_by_tag_whale = defaultdict(list)
    for row in rows:
        if row.focal == 1.0:
            focal_by_tag[row.tag].append(row)
        elif row.focal == 0.0 and row.whale is not None:
            other_by_tag_whale[(row.tag, row.whale)].append(row)
    for group in focal_by_tag.values():
        group.sort(key=lambda r: (r.start, r.i))
    for group in other_by_tag_whale.values():
        group.sort(key=lambda r: (r.start, r.i))
    return focal_by_tag, other_by_tag_whale


def next_focal_gap(rows_by_tag, row):
    later = [r for r in rows_by_tag[row.tag] if r.start > row.start]
    if not later:
        return math.nan
    nxt = min(later, key=lambda r: (r.start, r.i))
    return nxt.start - row.end


def previous_focal(rows_by_tag, row):
    earlier = [r for r in rows_by_tag[row.tag] if r.start < row.start]
    return max(earlier, key=lambda r: (r.start, r.i)) if earlier else None


def forward_pairs(rows):
    result = []
    for row in rows:
        if row.focal != 1.0 or row.pair_category not in (
                "overlap_pair", "non_overlap_pair"):
            continue
        target_index = row.pair_index.get(row.pair_category)
        if target_index is None or not 0 <= target_index < len(rows):
            continue
        target = rows[target_index]
        result.append((row, target, target_index))
    return result


def eligible_pair(pair):
    row, target, target_index = pair
    if target_index != row.i + 1:
        return False
    if target.tag != row.tag or target.focal != 0.0:
        return False
    if target.date != row.date:
        return False
    if row.nclicks is None or target.nclicks is None:
        return False
    if row.nclicks < 3 or target.nclicks < 3:
        return False
    for value in (row.duration, row.ici1, row.ici2,
                  target.duration, target.ici1, target.ici2):
        if not math.isfinite(value) or value <= 0:
            return False
    return True


def build_exchange(pair, rows, focal_by_tag, other_by_tag_whale,
                   prior_forward):
    row, target, target_index = pair
    aend = row.end
    m1 = {name: math.nan for name in M1_COLS}
    m2 = {name: math.nan for name in M2_ADD}
    mf = {name: math.nan for name in M2F_ADD}

    m1["a_duration"] = row.duration
    m1["a_nclicks"] = row.nclicks
    m1["a_ici1"] = row.ici1
    m1["a_ici2"] = row.ici2
    prev = previous_focal(focal_by_tag, row)
    if prev is not None:
        m1["a_prev_gap"] = row.start - prev.end
    m1["n_past_a"] = len(row.past_codas)
    focal_rows = focal_by_tag[row.tag]
    m1["a_activity10"] = sum(
        1 for r in focal_rows if aend - ACTIVITY_WINDOW < r.start <= aend)

    past = row.past_codas[:MAX_LAG]
    for lag, index in enumerate(past, 1):
        if not 0 <= index < len(rows):
            continue
        source = rows[index]
        for field in ("Duration", "ICI1", "ICI2", "CI"):
            m2[f"a_lag_{field}_{lag}"] = focal_feature(source, field)

    b_whale = target.whale
    b_rows = other_by_tag_whale.get((row.tag, b_whale), [])
    known_b = [r for r in b_rows if r.i < row.i and r.end <= aend]
    chain = []
    for source in reversed(known_b):
        if chain and chain[-1].start - source.start > WINDOW:
            break
        chain.append(source)
        if len(chain) == MAX_LAG:
            break
    for lag, source in enumerate(chain, 1):
        for field in ("Duration", "ICI1", "ICI2"):
            m1[f"b_lag_{field}_{lag}"] = focal_feature(source, field)
    m1["n_past_b"] = len(chain)
    if len(known_b) >= 2:
        m1["b_prev_pause"] = known_b[-1].start - known_b[-2].end
    previous = prior_forward.get((row.tag, b_whale), [])
    prior = [cb for target_i, cb in previous if target_i < row.i]
    if prior:
        m1["b_prev_cb"] = prior[-1]
    m1["b_activity10"] = sum(
        1 for r in b_rows
        if r.i < row.i and aend - ACTIVITY_WINDOW < r.start <= aend)

    future = [r for r in focal_rows if r.start > target.start][:MAX_LAG]
    for lag, source in enumerate(future, 1):
        for field in ("Duration", "ICI1", "ICI2"):
            mf[f"a_future_{field}_{lag}"] = focal_feature(source, field)
        mf[f"a_future_gap_{lag}"] = next_focal_gap(focal_by_tag, source)

    return {
        "row": row, "target": target, "date": row.date,
        "M1": np.array([m1[name] for name in M1_COLS], dtype=float),
        "M2": np.array([m1[name] for name in M1_COLS] +
                       [m2[name] for name in M2_ADD], dtype=float),
        "M2F": np.array([m1[name] for name in M1_COLS] +
                        [mf[name] for name in M2F_ADD], dtype=float),
        "targets": {
            "ICI1": target.ici1,
            "Duration": target.duration,
            "ICI2": target.ici2,
            "CB": target.start - aend,
        },
    }


def fit_predict(train_x, train_y, test_x, alpha=ALPHA):
    train_x = np.asarray(train_x, dtype=float)
    test_x = np.asarray(test_x, dtype=float)
    train_y = np.asarray(train_y, dtype=float)
    keep = []
    for j in range(train_x.shape[1]):
        col = train_x[:, j]
        if np.all(np.isnan(col)):
            continue
        mean = np.nanmean(col)
        values = np.where(np.isnan(col), mean, col)
        if np.nanstd(values) == 0:
            continue
        keep.append(j)
    if not keep:
        return np.full(test_x.shape[0], train_y.mean())
    train_x = train_x[:, keep]
    test_x = test_x[:, keep]
    mean = np.nanmean(train_x, axis=0)
    train = np.where(np.isnan(train_x), mean, train_x)
    test = np.where(np.isnan(test_x), mean, test_x)
    std = train.std(axis=0)
    std[std == 0] = 1.0
    train = (train - mean) / std
    test = (test - mean) / std
    y_mean = train_y.mean()
    x_center = train - train.mean(axis=0)
    y_center = train_y - y_mean
    gram = x_center.T @ x_center + alpha * np.eye(x_center.shape[1])
    rhs = x_center.T @ y_center
    try:
        coef = np.linalg.solve(gram, rhs)
    except np.linalg.LinAlgError:
        coef = np.linalg.lstsq(gram, rhs, rcond=None)[0]
    return y_mean + test @ coef


def date_metrics(exchanges, predictions, target):
    by_date = defaultdict(list)
    for exchange, prediction in zip(exchanges, predictions):
        y = exchange["targets"][target]
        by_date[exchange["date"]].append((y, prediction))
    mae = {}
    mse = {}
    for day, pairs in by_date.items():
        errors = np.array([y - p for y, p in pairs])
        mae[day] = float(np.mean(np.abs(errors)))
        mse[day] = float(np.mean(errors ** 2))
    return mae, mse


def evaluate(exchanges, target, models=("M0", "M1", "M2", "M2F")):
    """Leave-one-date-out predictions and per-date metrics."""
    all_x = {name: np.stack([e[name] for e in exchanges]) for name in models
             if name != "M0"}
    y = np.array([e["targets"][target] for e in exchanges], dtype=float)
    dates = np.array([e["date"] for e in exchanges], dtype=object)
    predictions = {}
    for model in models:
        predictions[model] = np.empty(len(exchanges))
    for day in sorted(set(dates)):
        train_idx = np.where(dates != day)[0]
        test_idx = np.where(dates == day)[0]
        predictions["M0"][test_idx] = y[train_idx].mean()
        for model in models:
            if model == "M0":
                continue
            predictions[model][test_idx] = fit_predict(
                all_x[model][train_idx], y[train_idx], all_x[model][test_idx])
    result = {}
    for model in models:
        result[model] = date_metrics(exchanges, predictions[model], target)
    return result, predictions, dates


def summary(result, model):
    days = sorted(result[model][0])
    return (float(np.mean([result[model][0][d] for d in days])),
            float(np.mean([result[model][1][d] for d in days])))


def pooled(exchanges, predictions, target):
    y = np.array([e["targets"][target] for e in exchanges])
    errors = y - predictions
    return float(np.mean(np.abs(errors))), float(np.mean(errors ** 2))


def sign_flip(deltas):
    deltas = np.asarray(deltas, dtype=float)
    observed = abs(float(deltas.mean()))
    total = 0
    extreme = 0
    n = len(deltas)
    for bits in product((1, -1), repeat=n):
        total += 1
        mean = float(np.mean(np.array(bits) * deltas))
        if abs(mean) >= observed - 1e-15:
            extreme += 1
    return observed, extreme / total


def bootstrap_ci(deltas, draws=10000):
    deltas = np.asarray(deltas, dtype=float)
    rng = np.random.default_rng(SEED)
    samples = rng.choice(deltas, size=(draws, len(deltas)), replace=True)
    means = samples.mean(axis=1)
    return (float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5)))


def compare_models(result, model_a, model_b, exchanges):
    """Date-equal MAE difference model_b - model_a (negative favors model_b)."""
    days = sorted(set(e["date"] for e in exchanges))
    deltas = np.array([result[model_b][0][d] - result[model_a][0][d]
                       for d in days])
    mean, p = sign_flip(deltas)
    ci = bootstrap_ci(deltas)
    omit = []
    for j in range(len(days)):
        omit.append(float(np.mean(np.delete(deltas, j))))
    wins = int(np.sum(deltas < 0))
    return {
        "mean": float(deltas.mean()),
        "wins": wins, "n_dates": len(days),
        "p_signflip": p,
        "ci": ci,
        "omit_range": (min(omit), max(omit)) if omit else (math.nan, math.nan),
        "deltas": deltas,
    }


def shuffled_cv(exchanges, target, model, seed=SEED):
    x = np.stack([e[model] for e in exchanges])
    y = np.array([e["targets"][target] for e in exchanges])
    rng = np.random.default_rng(seed)
    order = rng.permutation(len(exchanges))
    folds = np.array_split(order, 5)
    predictions = np.empty(len(exchanges))
    for test_idx in folds:
        train_idx = np.setdiff1d(np.arange(len(exchanges)), test_idx)
        predictions[test_idx] = fit_predict(x[train_idx], y[train_idx],
                                            x[test_idx])
    mae = float(np.mean(np.abs(y - predictions)))
    mse = float(np.mean((y - predictions) ** 2))
    return mae, mse


def fixed_split(exchanges, target, dev_dates=DEV):
    """Fit on development dates and score the other dates equally."""
    x = {model: np.stack([e[model] for e in exchanges])
         for model in ("M1", "M2", "M2F")}
    y = np.array([e["targets"][target] for e in exchanges])
    dates = np.array([e["date"] for e in exchanges], dtype=object)
    train = np.array([d in dev_dates for d in dates])
    test = ~train
    if train.sum() == 0 or test.sum() == 0:
        return None
    test_positions = np.where(test)[0]
    result = {}
    for model in ("M1", "M2", "M2F"):
        predictions = fit_predict(x[model][train], y[train], x[model][test])
        by_date = defaultdict(list)
        for pos, i in enumerate(test_positions):
            by_date[dates[i]].append((y[i], predictions[pos]))
        result[model] = {
            day: (float(np.mean([abs(yv - pv) for yv, pv in vals])),
                  float(np.mean([(yv - pv) ** 2 for yv, pv in vals])))
            for day, vals in by_date.items()
        }
    days = sorted(result["M1"])
    mean = {model: float(np.mean([result[model][d][0] for d in days]))
            for model in result}
    return {"mae": mean,
            "delta_M2_M1": mean["M2"] - mean["M1"],
            "delta_M2F_M1": mean["M2F"] - mean["M1"],
            "dates": len(days), "n_test": int(test.sum())}


def one_tag_per_date(exchanges):
    by_date = defaultdict(list)
    for exchange in exchanges:
        by_date[exchange["date"]].append(exchange)
    kept = []
    for day in sorted(by_date):
        tags = defaultdict(list)
        for exchange in by_date[day]:
            tags[exchange["row"].tag].append(exchange)
        best_tag = max(tags, key=lambda tag: (len(tags[tag]), -min(e["row"].i
                                                                  for e in tags[tag])))
        kept.extend(tags[best_tag])
    return kept


def audit(rows, fwd, primary, allfwd, focal_by_tag):
    ok, bad = date_checks(rows)
    print("SHA-256 OK")
    print(f"rows={len(rows)} tags={len(set(r.tag for r in rows))} "
          f"dates={len(set(r.date for r in rows))}")
    print(f"english_date_checks={ok} mismatches={bad}")
    print(f"forward_pairs={len(fwd)} non_overlap={sum(1 for p in fwd if p[0].pair_category == 'non_overlap_pair')}")
    print(f"eligible_forward={len(allfwd)} eligible_primary={len(primary)}")

    # Recomputed seven-second focal chains against the published lists.
    chain_mismatch = 0
    ci_mismatch = 0
    ci_max = 0.0
    for row in rows:
        if row.focal != 1.0:
            continue
        focal_rows = focal_by_tag[row.tag]
        earlier = [r for r in focal_rows if r.start < row.start]
        chain = []
        current = row.start
        for r in reversed(earlier):
            if current - r.start > WINDOW:
                break
            chain.append(r.i)
            current = r.start
            if len(chain) == 10:
                break
        if chain != row.past_codas:
            chain_mismatch += 1
        if math.isfinite(row.ci):
            gap = next_focal_gap(focal_by_tag, row)
            if math.isfinite(gap):
                diff = abs(row.ci - gap)
                ci_max = max(ci_max, diff)
                if diff > 1e-4:
                    ci_mismatch += 1
            else:
                ci_mismatch += 1
    print(f"past_chain_order_mismatches={chain_mismatch} "
          f"ci_mismatches={ci_mismatch} ci_max_abs_diff={ci_max:.7g}")

    reasons = defaultdict(int)
    for row, target, target_index in fwd:
        if target_index != row.i + 1:
            reasons["not_adjacent"] += 1
        if target.tag != row.tag or target.focal != 0.0:
            reasons["not_nonfocal"] += 1
        if row.nclicks is None or target.nclicks is None or min(
                row.nclicks, target.nclicks) < 3:
            reasons["fewer_than_3_clicks"] += 1
        for name, value in (("focal_duration", row.duration),
                            ("focal_ICI1", row.ici1),
                            ("focal_ICI2", row.ici2),
                            ("target_duration", target.duration),
                            ("target_ICI1", target.ici1),
                            ("target_ICI2", target.ici2)):
            if not math.isfinite(value) or value <= 0:
                reasons[name] += 1
    reasons_text = ",".join(f"{k}:{v}" for k, v in sorted(reasons.items()))
    print("exclusion_reason_counts=" + (reasons_text or "none"))
    counts = defaultdict(int)
    for row, target, target_index in primary:
        counts[row.date] += 1
    print("primary_counts_by_date=" +
          ",".join(f"{d.isoformat()}:{counts[d]}" for d in sorted(counts)))
    print("primary_tags=" +
          ",".join(f"{tag}:{sum(1 for row, _, _ in primary if row.tag == tag)}"
                   for tag in sorted(set(row.tag for row, _, _ in primary))))


def print_target(exchanges, target, exchanges_label, detail=False):
    result, predictions, dates = evaluate(exchanges, target)
    days = sorted(set(e["date"] for e in exchanges))
    print(f"\n[{exchanges_label}] target={target} n={len(exchanges)} dates={len(days)}")
    for model in ("M0", "M1", "M2", "M2F"):
        mae, mse = summary(result, model)
        pmae, pmse = pooled(exchanges, predictions[model], target)
        print(f"{model} date_MAE={mae:.8f} date_MSE={mse:.8f} "
              f"pooled_MAE={pmae:.8f} pooled_MSE={pmse:.8f}")
    comp = compare_models(result, "M1", "M2", exchanges)
    print(f"M2-M1 date_MAE={comp['mean']:.8f} wins={comp['wins']}/{comp['n_dates']} "
          f"signflip_p={comp['p_signflip']:.6g} "
          f"bootstrap95=[{comp['ci'][0]:.8f},{comp['ci'][1]:.8f}] "
          f"omit_one_date=[{comp['omit_range'][0]:.8f},{comp['omit_range'][1]:.8f}]")
    compf = compare_models(result, "M1", "M2F", exchanges)
    print(f"M2F-M1 date_MAE={compf['mean']:.8f} wins={compf['wins']}/{compf['n_dates']} "
          f"signflip_p={compf['p_signflip']:.6g}")
    if detail:
        for day in days:
            n = sum(1 for e in exchanges if e["date"] == day)
            m = {model: result[model][0][day] for model in ("M0", "M1", "M2", "M2F")}
            print(f"  {day.isoformat()} n={n} M0={m['M0']:.8f} "
                  f"M1={m['M1']:.8f} M2={m['M2']:.8f} M2F={m['M2F']:.8f}")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="S19A retagged CSV")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    rows = load(args.source)
    focal_by_tag, other_by_tag_whale = build_groups(rows)
    fwd = forward_pairs(rows)
    eligible = [(r, t, j) for r, t, j in fwd if eligible_pair((r, t, j))]
    primary_pairs = [p for p in eligible if p[0].pair_category == "non_overlap_pair"]

    # Precompute each recipient's previous forward response delay.
    prior_forward = defaultdict(list)
    for row, target, target_index in fwd:
        cb = target.start - row.end
        prior_forward[(row.tag, target.whale)].append((target_index, cb))
    for values in prior_forward.values():
        values.sort(key=lambda x: x[0])

    primary = [build_exchange(p, rows, focal_by_tag, other_by_tag_whale,
                              prior_forward) for p in primary_pairs]
    allfwd = [build_exchange(p, rows, focal_by_tag, other_by_tag_whale,
                             prior_forward) for p in eligible]
    audit(rows, fwd, primary_pairs, eligible, focal_by_tag)

    for target in TARGETS:
        print_target(primary, target, "PRIMARY NONOVERLAP", args.details)
    for target in TARGETS:
        print_target(allfwd, target, "SECONDARY ALL FORWARD")

    print("\n[PRIMARY ICI1] shuffled 5-fold diagnostic")
    for model in ("M1", "M2", "M2F"):
        mae, mse = shuffled_cv(primary, "ICI1", model)
        print(f"{model} shuffled_MAE={mae:.8f} shuffled_MSE={mse:.8f}")

    print("\n[PRIMARY ICI1] fixed development/transfer date split")
    fixed = fixed_split(primary, "ICI1")
    print(f"dates={fixed['dates']} n_test={fixed['n_test']} "
          f"MAE_M1={fixed['mae']['M1']:.8f} MAE_M2={fixed['mae']['M2']:.8f} "
          f"MAE_M2F={fixed['mae']['M2F']:.8f} "
          f"M2-M1={fixed['delta_M2_M1']:.8f} "
          f"M2F-M1={fixed['delta_M2F_M1']:.8f}")

    kept = one_tag_per_date(primary)
    print(f"\n[PRIMARY ICI1] one tag per date n={len(kept)}")
    result = print_target(kept, "ICI1", "ONE TAG PER DATE")


if __name__ == "__main__":
    main()
