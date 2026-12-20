"""T03. Decompose the W01 ending rule by annotation batch and clan.

The analysis is exploratory: these annotations were already scored in W01/F03.
Only the Python standard library is used. Source CSVs stay outside this
repository and are checked against the launch SHA-256 values before reading.
"""
import argparse
import csv
import hashlib
import math
import random
from collections import defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from itertools import accumulate, pairwise
from pathlib import Path
from statistics import mean, median

# Frozen verbatim from experiments/closing.py so this script also runs under python3 -I.
DATES = {
    "sw106a": "2014-04-16", "sw106b": "2014-04-16",
    "sw114a": "2014-04-24", "sw114b": "2014-04-24",
    "sw119a": "2014-04-29", "sw119b": "2014-04-29",
    "sw061b": "2015-03-02",
    "sw078a": "2015-03-19", "sw078b": "2015-03-19", "sw078c": "2015-03-19",
    "sw085a": "2015-03-26",
    "sw090a": "2015-03-31", "sw090b": "2015-03-31",
}
HASHES = {
    "dominica": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
    "pacific": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
    "galapagos": "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d",
    "birth": "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7",
}


def opening(gaps):
    """Eligibility uses only the first eight gaps, through click nine."""
    q = gaps[:8]
    if len(q) < 8 or min(q) < .015 - 1e-8 or max(q[:2]) > .23 + 1e-7:
        return None
    k = 1 if q[1] > q[0] else 0
    pace = median(q[k+1:k+7] if q[k] >= .1 - 1e-10 else q[:6])
    return pace if .030 <= pace <= .060 else None

MISSING_CLAN = "MISSING_CLAN"
NA_VALUES = {"", "#N/A", "NA", "N/A", "nan", "NaN"}
TWO_SIDED = "two-sided empirical tail"
UPPER = "upper tail"


@dataclass
class Call:
    source: str
    locator: str
    line: int
    date: str
    batch: str
    clan: str
    loc: str
    year: str
    coda_type: str
    gaps: list
    pace: float
    trigger: int | None = None  # zero-based index of the click closing the trigger gap
    rem: int | None = None
    yimm: int | None = None
    yw01: int | None = None
    peer_n: int = 0
    peer_expected: float | None = None

    @property
    def forecast(self):
        return self.trigger is not None

    @property
    def matched(self):
        return self.peer_expected is not None

    @property
    def delta(self):
        return None if self.peer_expected is None else self.yw01 - self.peer_expected


@dataclass
class Collection:
    source: str
    path: Path
    total_rows: int
    rows_with_8: int
    eligible: list
    duplicate_rows: int
    duplicate_with8: int
    duplicate_eligible: int
    launch_near_duplicates: int = 0


@dataclass
class DateInfo:
    date: str
    loc: str
    year: str
    batch: str
    clan: str
    eligible: int
    forecasts: int
    imm_hits: int
    w01_hits: int
    matched: int
    matched_hits: int
    peer_expected: float
    internal: list

    @property
    def yimm(self):
        return self.imm_hits / self.forecasts

    @property
    def yw01(self):
        return self.w01_hits / self.forecasts

    @property
    def p95(self):
        return percentile_nearest(self.internal, 0.95)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_hash(source, path):
    digest = sha256(path)
    if digest != HASHES[source]:
        raise ValueError(f"{path} differs from the {source} release in SOURCES.md")
    return digest


def clean_clan(value):
    value = (value or "").strip()
    return MISSING_CLAN if value in NA_VALUES else value


def ici_values(row, maximum=None):
    keys = [k for k in row if k.startswith("ICI")]
    keys.sort(key=lambda k: int(k[3:]))
    if maximum is not None:
        keys = keys[:maximum]
    gaps = [float(row[k] or 0) for k in keys]
    while gaps and gaps[-1] == 0:
        gaps.pop()
    return gaps


def parse_pacific(path):
    check_hash("pacific", path)
    eligible, total, with8 = [], 0, 0
    duplicate_rows = duplicate_with8 = duplicate_eligible = 0
    seen_all, seen_with8, seen_eligible = set(), set(), set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), start=2):
            total += 1
            gaps = ici_values(row)
            key = (row["date"], tuple(gaps))
            if key in seen_all:
                duplicate_rows += 1
            seen_all.add(key)
            if len(gaps) < 8:
                continue
            with8 += 1
            if key in seen_with8:
                duplicate_with8 += 1
            seen_with8.add(key)
            pace = opening(gaps)
            if pace is None:
                continue
            if key in seen_eligible:
                duplicate_eligible += 1
            seen_eligible.add(key)
            batch = f"{row['loc']}-{row['year']}"
            eligible.append(Call("S02", f"line {line}, coda_number {row.get('coda_number', '')}", line,
                                 row["date"], batch, clean_clan(row.get("clan_name")), row["loc"], row["year"],
                                 row.get("coda_type", ""), gaps, pace))
    return Collection("S02", path, total, with8, eligible, duplicate_rows, duplicate_with8, duplicate_eligible)


def parse_galapagos(path):
    check_hash("galapagos", path)
    eligible, total, with8 = [], 0, 0
    duplicate_rows = duplicate_with8 = duplicate_eligible = 0
    seen_all, seen_with8, seen_eligible = set(), set(), set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), start=2):
            total += 1
            gaps = ici_values(row)
            raw_date = row["date"]
            key = (raw_date, tuple(gaps))
            if key in seen_all:
                duplicate_rows += 1
            seen_all.add(key)
            if len(gaps) < 8:
                continue
            with8 += 1
            if key in seen_with8:
                duplicate_with8 += 1
            seen_with8.add(key)
            pace = opening(gaps)
            if pace is None:
                continue
            if key in seen_eligible:
                duplicate_eligible += 1
            seen_eligible.add(key)
            date = raw_date
            if len(raw_date) == 8 and raw_date.isdigit():
                date = f"{raw_date[:4]}-{raw_date[4:6]}-{raw_date[6:]}"
            eligible.append(Call("S03", f"line {line}, codanum {row.get('codanum', '')}", line,
                                 date, "S03-Galapagos", "UNASSIGNED_S03", "GAL", date[:4],
                                 row.get("autovbycoda", ""), gaps, pace))
    return Collection("S03", path, total, with8, eligible, duplicate_rows, duplicate_with8, duplicate_eligible)


def parse_dominica(path):
    """Parse only the seven development dates with the launch rounding and deduplication."""
    check_hash("dominica", path)
    raw, total = [], 0
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), start=2):
            total += 1
            tag = row["REC"][:6]
            if tag not in DATES or int(row["nClicks"]) < 9:
                continue
            original = [float(row[f"ICI{i}"]) for i in range(1, int(row["nClicks"]))]
            times = [float(row["TsTo"]) + t for t in accumulate(original, initial=0)]
            raw.append((line, row["REC"], DATES[tag], tag, [b - a for a, b in pairwise(times)]))
    eligible = []
    seen = defaultdict(list)
    duplicate_rows = 0
    exact_rows = exact_with8 = 0
    seen_exact, seen_exact_with8 = set(), set()
    for line, rec, day, tag, gaps in raw:
        exact_key = (day, tuple(gaps))
        if exact_key in seen_exact:
            exact_rows += 1
        seen_exact.add(exact_key)
        if len(gaps) >= 8:
            if exact_key in seen_exact_with8:
                exact_with8 += 1
            seen_exact_with8.add(exact_key)
        previous = seen[day, len(gaps)]
        if any(tag != other and max(abs(a - b) for a, b in zip(gaps, old)) < .002
               for other, old in previous):
            duplicate_rows += 1
            continue
        previous.append((tag, gaps))
        if opening(gaps) is None or max(gaps[:2]) > .23 + 1e-10:
            continue
        gaps = [round(x, 7) for x in gaps]
        pace = opening(gaps)
        if pace is not None:
            eligible.append(Call("S01", f"line {line}, REC {rec}", line, day, "S01-Dominica-dev",
                                 "CARIBBEAN_DESCRIPTIVE", "DOM", "", "", gaps, pace))
    return Collection("S01", path, total, len(raw), eligible, exact_rows, exact_with8, 0, duplicate_rows)


def parse_birth(path):
    check_hash("birth", path)
    eligible, total, with8 = [], 0, 0
    duplicate_rows = duplicate_with8 = duplicate_eligible = 0
    seen_all, seen_with8, seen_eligible = set(), set(), set()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), start=2):
            total += 1
            gaps = [round(Decimal(row[f"ICI{i}"]) * 10**9) / 10**9 for i in range(1, 40)]
            while gaps and gaps[-1] == 0:
                gaps.pop()
            key = ("2023-07-08", tuple(gaps))
            if key in seen_all:
                duplicate_rows += 1
            seen_all.add(key)
            if len(gaps) < 8:
                continue
            with8 += 1
            if key in seen_with8:
                duplicate_with8 += 1
            seen_with8.add(key)
            if opening(gaps) is None or max(gaps[:2]) > .23 + 1e-10:
                continue
            gaps = [round(x, 7) for x in gaps]
            pace = opening(gaps)
            if pace is None:
                continue
            if key in seen_eligible:
                duplicate_eligible += 1
            seen_eligible.add(key)
            loc = f"line {line}, {row.get('Recording', '')}/{row.get('Coda', '')}"
            eligible.append(Call("S05", loc, line, "2023-07-08", "S05-birth", "CARIBBEAN_DESCRIPTIVE",
                                 "DOM", "2023", "", gaps, pace))
    return Collection("S05", path, total, with8, eligible, duplicate_rows, duplicate_with8, duplicate_eligible)


def score_calls(calls):
    """Apply the frozen launch stopping time and same-date matching rule."""
    by_day = defaultdict(list)
    for call in calls:
        call.trigger = call.rem = call.yimm = call.yw01 = call.peer_expected = None
        call.peer_n = 0
        by_day[call.date].append(call)
    remaining = [0, 0, 0, 0]
    exact_hits = exact_matched = 0
    exact_expected = 0.0
    for day in sorted(by_day):
        group = by_day[day]
        for call in group:
            g = call.gaps
            k = next((i + 1 for i in range(7, len(g)) if g[i] >= .100), None)
            if k is None:
                continue
            call.trigger = k
            call.rem = len(g) - k
            call.yimm = int(call.rem == 0)
            call.yw01 = int(call.rem <= 2)
            remaining[min(3, call.rem)] += 1
            elapsed = sum(g[:k])
            peers = []
            for other in group:
                h = other.gaps
                if len(h) < k or max(h[7:k]) >= .100:
                    continue
                dt = abs(sum(h[:k]) - elapsed)
                dp = abs(other.pace - call.pace)
                if dt <= .100 and dp <= .010:
                    peers.append((dt + 4 * dp, len(h) - k))
            if peers:
                near = sorted(peers, key=lambda x: x[0])[:3]
                call.peer_n = len(near)
                call.peer_expected = mean(left <= 2 for _, left in near)
                exact_matched += 1
                exact_hits += call.rem == 1
                exact_expected += mean(left == 1 for _, left in near)
    forecasts = [c for c in calls if c.forecast]
    matched = [c for c in forecasts if c.matched]
    return {
        "forecasts": forecasts,
        "matched": matched,
        "remaining": remaining,
        "hits": sum(c.yw01 for c in forecasts),
        "imm_hits": sum(c.yimm for c in forecasts),
        "successes": sum(c.yw01 for c in matched),
        "expected": sum(c.peer_expected for c in matched),
        "exact_hits": exact_hits,
        "exact_expected": exact_expected,
        "forecast_dates": len({c.date for c in forecasts}),
        "matched_dates": len({c.date for c in matched}),
    }


def percentile_nearest(values, q):
    if not values:
        return float("nan")
    ordered = sorted(values)
    return ordered[max(0, min(len(ordered) - 1, math.ceil(q * len(ordered)) - 1))]


def percentile_linear(values, q):
    if not values:
        return float("nan")
    ordered = sorted(values)
    pos = (len(ordered) - 1) * q
    lo = math.floor(pos)
    hi = math.ceil(pos)
    if lo == hi:
        return ordered[lo]
    return ordered[lo] * (hi - pos) + ordered[hi] * (pos - lo)


def deduplicated(calls):
    seen, out = set(), []
    for call in calls:
        key = (call.date, tuple(call.gaps))
        if key not in seen:
            seen.add(key)
            out.append(call)
    return out


def cholesky_solve_multi(matrix, columns):
    """Solve A beta=c for several c, with a tiny fallback only for singular designs."""
    n = len(matrix)
    scale = max(1.0, max(matrix[i][i] for i in range(n)))
    last_error = None
    for ridge in (0.0, 1e-12, 1e-10, 1e-8):
        try:
            a = [row[:] for row in matrix]
            if ridge:
                add = ridge * scale
                for i in range(n):
                    a[i][i] += add
            lower = [[0.0] * n for _ in range(n)]
            tol = 1e-13 * max(1.0, max(a[i][i] for i in range(n)))
            for i in range(n):
                for j in range(i + 1):
                    value = a[i][j]
                    for k in range(j):
                        value -= lower[i][k] * lower[j][k]
                    if i == j:
                        if value <= tol:
                            raise ArithmeticError("singular normal equations")
                        lower[i][j] = math.sqrt(value)
                    else:
                        lower[i][j] = value / lower[j][j]
            answers = []
            for c in columns:
                z = [0.0] * n
                for i in range(n):
                    value = c[i]
                    for k in range(i):
                        value -= lower[i][k] * z[k]
                    z[i] = value / lower[i][i]
                beta = [0.0] * n
                for i in range(n - 1, -1, -1):
                    value = z[i]
                    for k in range(i + 1, n):
                        value -= lower[k][i] * beta[k]
                    beta[i] = value / lower[i][i]
                answers.append(beta)
            return answers
        except ArithmeticError as exc:
            last_error = exc
    raise ArithmeticError(f"could not solve categorical design: {last_error}")


def categorical_sse_multi(ys, factors, weights):
    """Weighted residual sums of squares for additive categorical factors.

    `factors` is a row sequence of tuples. Only normal equations are formed;
    each row has at most one nonzero dummy per factor, so the construction is sparse.
    """
    if not ys:
        raise ValueError("no outcomes")
    nrows = len(factors)
    nfac = len(factors[0])
    levels = []
    maps = []
    offsets = []
    offset = 1
    for f in range(nfac):
        lev = sorted({row[f] for row in factors})
        levels.append(lev)
        maps.append({v: i for i, v in enumerate(lev)})
        offsets.append(offset)
        offset += max(0, len(lev) - 1)
    p = offset
    active = []
    for row in factors:
        cols = [0]
        for f, value in enumerate(row):
            index = maps[f][value]
            if index:
                cols.append(offsets[f] + index - 1)
        active.append(cols)
    a = [[0.0] * p for _ in range(p)]
    cs = [[0.0] * p for _ in ys]
    yty = [0.0] * len(ys)
    for i, cols in enumerate(active):
        w = weights[i]
        for x in cols:
            for z in cols:
                a[x][z] += w
            for m, y in enumerate(ys):
                cs[m][x] += w * y[i]
        for m, y in enumerate(ys):
            yty[m] += w * y[i] * y[i]
    betas = cholesky_solve_multi(a, cs)
    out = []
    for beta, c, total in zip(betas, cs, yty):
        sse = total - sum(b * cc for b, cc in zip(beta, c))
        if sse < 0 and sse > -1e-8 * max(1.0, total):
            sse = 0.0
        out.append(max(0.0, sse))
    return out


def one_factor_sse_multi(ys, values, weights):
    """Exact weighted residual sum of squares for a single categorical factor."""
    totals = defaultdict(float)
    numerators = [defaultdict(float) for _ in ys]
    yty = [0.0] * len(ys)
    for value, w in zip(values, weights):
        totals[value] += w
    for i, value in enumerate(values):
        w = weights[i]
        for m, y in enumerate(ys):
            numerators[m][value] += w * y[i]
            yty[m] += w * y[i] * y[i]
    out = []
    for m in range(len(ys)):
        fitted = sum(numerators[m][value] ** 2 / totals[value] for value in totals)
        sse = yty[m] - fitted
        if sse < 0 and sse > -1e-10 * max(1.0, yty[m]):
            sse = 0.0
        out.append(max(0.0, sse))
    return out


def two_factor_sse_multi(ys, clans, batches, weights):
    """Weighted SSE for clan + batch by absorbing batch group means.

    This is the Frisch-Waugh form of the same additive least-squares fit, but
    the remaining dense system has only clan-count-minus-one columns.
    """
    clan_levels = sorted(set(clans))
    q = max(0, len(clan_levels) - 1)
    totals = defaultdict(float)
    sum_y = [defaultdict(float) for _ in ys]
    sum_x = [defaultdict(float) for _ in range(q)]
    for i, batch in enumerate(batches):
        w = weights[i]
        totals[batch] += w
        for m, y in enumerate(ys):
            sum_y[m][batch] += w * y[i]
        clan = clans[i]
        for j, level in enumerate(clan_levels[1:]):
            if clan == level:
                sum_x[j][batch] += w
    mean_y = [{b: sum_y[m][b] / totals[b] for b in totals} for m in range(len(ys))]
    mean_x = [{b: sum_x[j][b] / totals[b] for b in totals} for j in range(q)]
    if q == 0:
        return [sum(weights[i] * (y[i] - mean_y[m][batches[i]]) ** 2
                    for i in range(len(weights))) for m, y in enumerate(ys)]
    a = [[0.0] * q for _ in range(q)]
    cs = [[0.0] * q for _ in ys]
    yty = [0.0] * len(ys)
    for i, batch in enumerate(batches):
        w = weights[i]
        x = [(1.0 if clans[i] == clan_levels[j + 1] else 0.0) - mean_x[j][batch] for j in range(q)]
        for u in range(q):
            for v in range(q):
                a[u][v] += w * x[u] * x[v]
        for m, y in enumerate(ys):
            yr = y[i] - mean_y[m][batch]
            yty[m] += w * yr * yr
            for u in range(q):
                cs[m][u] += w * x[u] * yr
    betas = cholesky_solve_multi(a, cs)
    out = []
    for beta, c, total in zip(betas, cs, yty):
        sse = total - sum(b * cc for b, cc in zip(beta, c))
        if sse < 0 and sse > -1e-8 * max(1.0, total):
            sse = 0.0
        out.append(max(0.0, sse))
    return out


def model_sse(stats, outcomes, weights, clans, batches, model):
    if model == "full":
        return two_factor_sse_multi(outcomes, clans, batches, weights)
    elif model == "clan":
        return one_factor_sse_multi(outcomes, clans, weights)
    elif model == "batch":
        return one_factor_sse_multi(outcomes, batches, weights)
    else:
        raise ValueError(model)
    return categorical_sse_multi(outcomes, factors, weights)


def decomposition_from_sse(sse_full, sse_clan, sse_batch):
    def partial(reduced, full):
        if reduced <= 1e-14:
            return 0.0
        return max(0.0, (reduced - full) / reduced)
    result = []
    for full, clan, batch in zip(sse_full, sse_clan, sse_batch):
        rb = partial(clan, full)
        rc = partial(batch, full)
        result.append({"r2_batch": rb, "r2_clan": rc, "tvar": rb - rc})
    return result


def decomposition(stats, weight_mode="forecast", batches=None, clans=None):
    rows = [s for s in stats if s.forecasts]
    weights = [s.forecasts if weight_mode == "forecast" else 1.0 for s in rows]
    outcomes = [[s.yimm for s in rows], [s.yw01 for s in rows]]
    clans = clans or [s.clan for s in rows]
    batches = batches or [s.batch for s in rows]
    full = model_sse(rows, outcomes, weights, clans, batches, "full")
    clan = model_sse(rows, outcomes, weights, clans, batches, "clan")
    batch = model_sse(rows, outcomes, weights, clans, batches, "batch")
    return decomposition_from_sse(full, clan, batch)


def decomposition_fast(stats, weight_mode, clans, batches, fixed_model, fixed_sse):
    rows = [s for s in stats if s.forecasts]
    weights = [s.forecasts if weight_mode == "forecast" else 1.0 for s in rows]
    outcomes = [[s.yimm for s in rows], [s.yw01 for s in rows]]
    full = model_sse(rows, outcomes, weights, clans, batches, "full")
    if fixed_model == "clan":
        clan = fixed_sse
        batch = model_sse(rows, outcomes, weights, clans, batches, "batch")
    else:
        batch = fixed_sse
        clan = model_sse(rows, outcomes, weights, clans, batches, "clan")
    return decomposition_from_sse(full, clan, batch)


def reduced_sse(stats, weight_mode, model):
    rows = [s for s in stats if s.forecasts]
    weights = [s.forecasts if weight_mode == "forecast" else 1.0 for s in rows]
    outcomes = [[s.yimm for s in rows], [s.yw01 for s in rows]]
    return model_sse(rows, outcomes, weights, [s.clan for s in rows], [s.batch for s in rows], model)


def permute_within(stats, fixed_factor, permuted_factor, rng):
    groups = defaultdict(list)
    for i, row in enumerate(stats):
        groups[getattr(row, fixed_factor)].append(i)
    out = [getattr(row, permuted_factor) for row in stats]
    for indices in groups.values():
        values = [getattr(stats[i], permuted_factor) for i in indices]
        rng.shuffle(values)
        for i, value in zip(indices, values):
            out[i] = value
    return out


def upper_tail(null, observed):
    return (1 + sum(x >= observed - 1e-12 for x in null)) / (len(null) + 1)


def two_sided_tail(null, observed):
    ge = sum(x >= observed - 1e-12 for x in null)
    le = sum(x <= observed + 1e-12 for x in null)
    n = len(null) + 1
    return min(1.0, 2 * min((1 + ge) / n, (1 + le) / n))


def permutation_analysis(stats, iterations, seed, weight_mode="forecast", schemes=("batch", "clan")):
    observed = decomposition(stats, weight_mode)
    rng = random.Random(seed)
    nulls = {scheme: {"r2_batch": [[], []], "r2_clan": [[], []], "tvar": [[], []]} for scheme in schemes}
    fixed = {}
    if "batch" in schemes:
        fixed["batch"] = reduced_sse(stats, weight_mode, "clan")
    if "clan" in schemes:
        fixed["clan"] = reduced_sse(stats, weight_mode, "batch")
    for _ in range(iterations):
        if "batch" in schemes:
            bp = permute_within(stats, "clan", "batch", rng)
            dec = decomposition_fast(stats, weight_mode, [s.clan for s in stats], bp, "clan", fixed["batch"])
            for j in range(2):
                for key in nulls["batch"]:
                    nulls["batch"][key][j].append(dec[j][key])
        if "clan" in schemes:
            cp = permute_within(stats, "batch", "clan", rng)
            dec = decomposition_fast(stats, weight_mode, cp, [s.batch for s in stats], "batch", fixed["clan"])
            for j in range(2):
                for key in nulls["clan"]:
                    nulls["clan"][key][j].append(dec[j][key])
    tables = []
    for j, endpoint in enumerate(("Y_imm", "Y_w01")):
        row = {"endpoint": endpoint, "observed": observed[j]}
        for scheme in schemes:
            row[scheme] = {
                "p_r2_batch": upper_tail(nulls[scheme]["r2_batch"][j], observed[j]["r2_batch"]),
                "p_r2_clan": upper_tail(nulls[scheme]["r2_clan"][j], observed[j]["r2_clan"]),
                "p_tvar": two_sided_tail(nulls[scheme]["tvar"][j], observed[j]["tvar"]),
                "null_tvar_mean": mean(nulls[scheme]["tvar"][j]),
            }
        tables.append(row)
    return tables


def bootstrap_decomposition(stats, iterations, seed, weight_mode="forecast"):
    rng = random.Random(seed)
    values = [[], []]
    rows = list(stats)
    for _ in range(iterations):
        sample = [rows[rng.randrange(len(rows))] for _ in rows]
        dec = decomposition(sample, weight_mode)
        for j in range(2):
            values[j].append(dec[j]["tvar"])
    return [(percentile_linear(v, .025), percentile_linear(v, .975)) for v in values]


def bootstrap_simple(groups, statistic, iterations, seed):
    if not groups:
        return (float("nan"), float("nan"), [])
    rng = random.Random(seed)
    values = []
    for _ in range(iterations):
        sample = [groups[rng.randrange(len(groups))] for _ in groups]
        values.append(statistic(sample))
    valid = [x for x in values if not math.isnan(x)]
    if len(valid) < max(2, iterations // 2):
        return float("nan"), float("nan"), values
    return percentile_linear(valid, .025), percentile_linear(valid, .975), values


def build_date_info(calls):
    by_date = defaultdict(list)
    for call in calls:
        by_date[call.date].append(call)
    out = []
    for date in sorted(by_date):
        group = by_date[date]
        meta = {(c.loc, c.year, c.batch, c.clan) for c in group}
        if len(meta) != 1:
            raise ValueError(f"date {date} has mixed batch/clan metadata: {sorted(meta)}")
        loc, year, batch, clan = next(iter(meta))
        forecasts = [c for c in group if c.forecast]
        matched = [c for c in forecasts if c.matched]
        internal = [x for c in group for x in c.gaps[7:]]
        out.append(DateInfo(date, loc, year, batch, clan, len(group), len(forecasts),
                            sum(c.yimm for c in forecasts), sum(c.yw01 for c in forecasts),
                            len(matched), sum(c.yw01 for c in matched),
                            sum(c.peer_expected for c in matched), internal))
    return out


def collection_summary(name, coll):
    scored = score_calls(coll.eligible)
    eligible = len(coll.eligible)
    issued = len(scored["forecasts"])
    print(f"{name}: {coll.total_rows} rows; {coll.rows_with_8} with at least 8 gaps; "
          f"{eligible} eligible; {eligible - issued} no forecast; {issued} forecasts")
    print(f"  launch control: {scored['hits']}/{issued} within two on {scored['forecast_dates']} date(s); "
          f"remaining [0,1,2,3+] = {scored['remaining']}")
    if scored["matched"]:
        print(f"  matched {scored['successes']}/{len(scored['matched'])} vs "
              f"{scored['expected']:.2f} expected; exactly one {scored['exact_hits']}/"
              f"{len(scored['matched'])} vs {scored['exact_expected']:.2f}")
    else:
        print("  no within-date matches")
    print(f"  levels: {coll.total_rows} total -> {coll.rows_with_8} with >=8 gaps -> {eligible} eligible -> "
          f"{issued} forecasts -> {len(scored['matched'])} matched; eligible dates/batches/clans = "
          f"{len({c.date for c in coll.eligible})}/{len({c.batch for c in coll.eligible})}/{len({c.clan for c in coll.eligible})}; "
          f"forecast dates/batches/clans = {len({c.date for c in scored['forecasts']})}/"
          f"{len({c.batch for c in scored['forecasts']})}/{len({c.clan for c in scored['forecasts']})}")
    print(f"  exact duplicate (date,gaps): {coll.duplicate_rows} extra rows of any length, "
          f"{coll.duplicate_with8} extra rows with >=8 gaps, {coll.duplicate_eligible} extra eligible rows")
    if coll.launch_near_duplicates:
        print(f"  launch near-duplicate cross-tag views excluded before scoring: {coll.launch_near_duplicates}")
    return scored


def weighted_binary_ci(dates, hits_key, denom_key, iterations, seed):
    groups = [(getattr(d, hits_key), getattr(d, denom_key)) for d in dates if getattr(d, denom_key)]
    def stat(sample):
        hits = sum(x[0] for x in sample)
        den = sum(x[1] for x in sample)
        return hits / den if den else float("nan")
    lo, hi, _ = bootstrap_simple(groups, stat, iterations, seed)
    return lo, hi


def delta_ci(dates, iterations, seed):
    groups = [(d.matched_hits, d.peer_expected, d.matched) for d in dates if d.matched]
    def stat(sample):
        matched = sum(x[2] for x in sample)
        return (sum(x[0] - x[1] for x in sample) / matched) if matched else float("nan")
    lo, hi, _ = bootstrap_simple(groups, stat, iterations, seed)
    return lo, hi


def fmt_p(p):
    return "nan" if math.isnan(p) else (f"{p:.4f}" if p >= .0001 else "<0.0001")


def fmt_ci(lo, hi):
    if math.isnan(lo):
        return "undefined"
    return f"[{lo:.3f}, {hi:.3f}]"


def group_rows_by_cell(calls):
    cells = defaultdict(list)
    for call in calls:
        cells[call.batch, call.clan].append(call)
    return cells


def cell_bootstrap(calls, iterations, seed):
    bydate = defaultdict(list)
    for call in calls:
        bydate[call.date].append(call)
    groups = list(bydate.values())
    def binary_stat(field):
        def stat(sample):
            subset = [c for day in sample for c in day if c.forecast]
            den = len(subset)
            return sum(getattr(c, field) for c in subset) / den if den else float("nan")
        return stat
    def delta_stat(sample):
        subset = [c for day in sample for c in day if c.matched]
        den = len(subset)
        return sum(c.delta for c in subset) / den if den else float("nan")
    ci_imm = bootstrap_simple(groups, binary_stat("yimm"), iterations, seed)[:2]
    ci_w01 = bootstrap_simple(groups, binary_stat("yw01"), iterations, seed + 1)[:2]
    ci_delta = bootstrap_simple(groups, delta_stat, iterations, seed + 2)[:2]
    return ci_imm, ci_w01, ci_delta


def print_cell_table(calls, iterations, seed):
    print("\n(batch, clan) cells in S02. Proportions are forecast-count weighted; intervals use date-cluster bootstrap. One-date cells have degenerate intervals by construction.")
    print("batch | clan | dates | eligible | forecasts | Y_imm [95% CI] | Y_w01 [95% CI] | matched Delta_w01 [95% CI] | internal gaps median/P95/max ms")
    cells = group_rows_by_cell(calls)
    for index, ((batch, clan), group) in enumerate(sorted(cells.items())):
        forecasts = [c for c in group if c.forecast]
        matched = [c for c in forecasts if c.matched]
        internal = [x for c in group for x in c.gaps[7:]]
        ci_imm, ci_w01, ci_delta = cell_bootstrap(group, iterations, seed + 1000 + 31 * index)
        if forecasts:
            yimm = f"{sum(c.yimm for c in forecasts)}/{len(forecasts)}={mean(c.yimm for c in forecasts):.3f} {fmt_ci(*ci_imm)}"
            yw01 = f"{sum(c.yw01 for c in forecasts)}/{len(forecasts)}={mean(c.yw01 for c in forecasts):.3f} {fmt_ci(*ci_w01)}"
        else:
            yimm = yw01 = "no forecasts"
        if matched:
            delta = f"{sum(c.delta for c in matched) / len(matched):+.3f} on {len(matched)} {fmt_ci(*ci_delta)}"
        else:
            delta = "no matches"
        tail = f"{1000 * median(internal):.1f}/{1000 * percentile_nearest(internal, .95):.1f}/{1000 * max(internal):.1f}"
        print(f"{batch} | {clan} | {len({c.date for c in group})} | {len(group)} | {len(forecasts)} | "
              f"{yimm} | {yw01} | {delta} | {tail}")


def exact_duplicate_sensitivity(collections):
    print("\nExact-duplicate sensitivity (descriptive; primary analysis preserves launch inclusion rules):")
    for name, coll in collections.items():
        unique = [replace(c) for c in deduplicated(coll.eligible)]
        if len(unique) == len(coll.eligible):
            print(f"  {name}: no exact duplicate eligible rows removed")
            continue
        scored = score_calls(unique)
        print(f"  {name}: removing {len(coll.eligible) - len(unique)} exact duplicate eligible rows gives "
              f"{len(unique)} eligible, {scored['hits']}/{len(scored['forecasts'])} within two")


def contrast_stat(rows, assignments, endpoint, label_a, label_b):
    def weighted_mean(label):
        subset = [r for r, a in zip(rows, assignments) if a == label]
        if endpoint in ("Y_imm", "Y_w01"):
            subset = [r for r in subset if r.forecasts]
            den = sum(r.forecasts for r in subset)
            if not den:
                return float("nan")
            hits = sum(r.imm_hits if endpoint == "Y_imm" else r.w01_hits for r in subset)
            return hits / den
        subset = [r for r in subset if r.internal]
        den = sum(len(r.internal) for r in subset)
        if not den:
            return float("nan")
        return sum(r.p95 * len(r.internal) for r in subset) / den
    return weighted_mean(label_a) - weighted_mean(label_b)


def run_contrast(name, rows, group_of, label_a, label_b, iterations, seed):
    selected = [r for r in rows if group_of(r) in (label_a, label_b)]
    actual = [group_of(r) for r in selected]
    counts = {}
    for label in (label_a, label_b):
        subset = [r for r, a in zip(selected, actual) if a == label]
        scored = [r for r in subset if r.forecasts]
        counts[label] = (len(scored), sum(r.forecasts for r in subset), len(subset))
    print(f"\nContrast {name}: {label_a} vs {label_b}")
    for label in (label_a, label_b):
        nd, nf, ne = counts[label]
        print(f"  {label}: {nd} scored dates, {nf} forecasts, {ne} eligible dates")
    if min(v[0] for v in counts.values()) < 2 or min(v[1] for v in counts.values()) < 10:
        print("  excluded from inference: a cell has fewer than 2 scored dates or 10 forecasts")
        return None
    endpoints = ("Y_imm", "Y_w01", "G_cliff")
    observed = {e: contrast_stat(selected, actual, e, label_a, label_b) for e in endpoints}
    null = {e: [] for e in endpoints}
    rng = random.Random(seed)
    for _ in range(iterations):
        shuffled = actual[:]
        rng.shuffle(shuffled)
        for e in endpoints:
            null[e].append(contrast_stat(selected, shuffled, e, label_a, label_b))
    for e in endpoints:
        p = two_sided_tail(null[e], observed[e])
        unit = "" if e != "G_cliff" else " s"
        print(f"  {e}: difference {observed[e]:+.4f}{unit}; {TWO_SIDED} p={fmt_p(p)}")
    return {"name": name, "observed": observed, "p": {e: two_sided_tail(null[e], observed[e]) for e in endpoints},
            "counts": counts}


def print_contrasts(date_info, iterations, seed):
    print("\nPre-registered within-clan and within-batch contrasts. Positive differences are first group minus second.")
    results = []
    def pali_group(r):
        return r.batch if r.batch in {"ESP-2000", "GAL-2013", "GAL-2014"} else None
    pali = [r for r in date_info if r.clan == "PALI"]
    for i, (a, b) in enumerate((("ESP-2000", "GAL-2013"), ("ESP-2000", "GAL-2014"))):
        res = run_contrast("PALI batch", pali, pali_group, a, b, iterations, seed + 100 + i)
        if res: results.append(("PALI", res))

    def sh_group(r):
        if r.batch in {"JPN_Og-2007", "JPN_Og-2008"}: return "JPN_Og-2007-08"
        if r.batch in {"GAL-2013", "GAL-2014"}: return "GAL-2013-14"
        if r.batch == "MID-2013": return "MID-2013"
        return None
    sh = [r for r in date_info if r.clan == "SH"]
    for i, (a, b) in enumerate((("JPN_Og-2007-08", "GAL-2013-14"),
                                ("JPN_Og-2007-08", "MID-2013"),
                                ("GAL-2013-14", "MID-2013"))):
        res = run_contrast("SH batch", sh, sh_group, a, b, iterations, seed + 110 + i)
        if res: results.append(("SH", res))

    def ri_group(r):
        if r.batch in {"JPN_Ku-2007", "JPN_Ku-2008"}: return "JPN_Ku-2007-08"
        if r.batch in {"GAL-1985", "SOC-1999"}: return r.batch
        return None
    ri = [r for r in date_info if r.clan == "RI"]
    for i, (a, b) in enumerate((("JPN_Ku-2007-08", "GAL-1985"),
                                ("JPN_Ku-2007-08", "SOC-1999"),
                                ("GAL-1985", "SOC-1999"))):
        res = run_contrast("RI batch", ri, ri_group, a, b, iterations, seed + 120 + i)
        if res: results.append(("RI", res))

    gal = [r for r in date_info if r.batch == "GAL-2013" and r.clan != MISSING_CLAN]
    def clan_group(r):
        return "PALI" if r.clan == "PALI" else "non-PALI"
    res = run_contrast("within GAL-2013 clan", gal, clan_group, "PALI", "non-PALI", iterations, seed + 130)
    if res: results.append(("GAL-2013 clan", res))
    return results


def print_cross_team(pacific_calls, galapagos_calls):
    print("\nCross-team Galapagos diagnostic (descriptive, not an independent population replication):")
    for label, calls in (("S02 all GAL rows", [c for c in pacific_calls if c.loc == "GAL"]),
                         ("S03 separate team", galapagos_calls)):
        forecasts = [c for c in calls if c.forecast]
        internal = [x for c in calls for x in c.gaps[7:]]
        if forecasts:
            print(f"  {label}: {len(calls)} eligible/{len(forecasts)} forecasts on {len({c.date for c in forecasts})} dates; "
                  f"Y_imm {sum(c.yimm for c in forecasts)}/{len(forecasts)}={mean(c.yimm for c in forecasts):.3f}; "
                  f"Y_w01 {sum(c.yw01 for c in forecasts)}/{len(forecasts)}={mean(c.yw01 for c in forecasts):.3f}; "
                  f"internal median/P95/max {1000*median(internal):.1f}/{1000*percentile_nearest(internal,.95):.1f}/{1000*max(internal):.1f} ms")
        else:
            print(f"  {label}: no forecasts")


def vector_text(gaps):
    return "[" + ", ".join(f"{1000*x:.1f}" for x in gaps) + "] ms"


def print_misses(collections):
    print("\nAll misses with rem >= 3 (trigger_click is one-based; ICI vectors in counterexamples are milliseconds):")
    rows = []
    for source, coll in collections.items():
        for c in coll.eligible:
            if c.forecast and c.rem >= 3:
                rows.append(c)
    for c in sorted(rows, key=lambda x: (x.source, x.line)):
        print(f"  {c.source} {c.locator} | date {c.date} | batch {c.batch} | clan {c.clan} | "
              f"type {c.coda_type or '-'} | trigger_click {c.trigger + 1} | trigger_gap "
              f"{1000*c.gaps[c.trigger - 1]:.1f} ms | rem {c.rem}")
    long_rows = sorted(rows, key=lambda c: (-c.rem, c.source, c.line))[:5]
    print("\nLongest continuation counterexamples:")
    for c in long_rows:
        print(f"  {c.source} {c.locator}: rem {c.rem}, trigger_click {c.trigger + 1}, vector {vector_text(c.gaps)}")


def print_gcliff_examples(calls):
    cells = defaultdict(list)
    for call in calls:
        cells[call.batch].append(call)
    summaries = []
    for batch, group in cells.items():
        if len(group) < 10:
            continue
        internal = [x for c in group for x in c.gaps[7:]]
        summaries.append((percentile_nearest(internal, .95), batch, group))
    if len(summaries) < 2:
        return
    low = min(summaries)
    high = max(summaries)
    print("\nG_cliff contrast examples (batches with at least 10 eligible calls; full vectors in ms):")
    for label, item in (("lowest batch P95", low), ("highest batch P95", high)):
        p95, batch, group = item
        call = max(group, key=lambda c: max(c.gaps[7:]))
        print(f"  {label}: {batch}, P95 {1000*p95:.1f} ms; max-row {call.locator}, date {call.date}, "
              f"clan {call.clan}, vector {vector_text(call.gaps)}")


def design_matrix(factors):
    nfac = len(factors[0])
    levels, maps, offsets = [], [], []
    offset = 1
    for f in range(nfac):
        lev = sorted({row[f] for row in factors})
        levels.append(lev)
        maps.append({v: i for i, v in enumerate(lev)})
        offsets.append(offset)
        offset += max(0, len(lev) - 1)
    x = []
    for row in factors:
        vals = [0.0] * offset
        vals[0] = 1.0
        for f, value in enumerate(row):
            index = maps[f][value]
            if index:
                vals[offsets[f] + index - 1] = 1.0
        x.append(vals)
    return x


def qr_projection_sse(y, x, weights):
    """Independent dense Gram-Schmidt cross-check of one weighted least-squares fit."""
    sw = [math.sqrt(w) for w in weights]
    columns = [[sw[i] * x[i][j] for i in range(len(x))] for j in range(len(x[0]))]
    residual = [sw[i] * y[i] for i in range(len(x))]
    qs = []
    remaining = list(range(len(columns)))
    while remaining:
        best = max(remaining, key=lambda j: sum(v * v for v in columns[j]))
        remaining.remove(best)
        v = columns[best][:]
        for q in qs:
            proj = sum(a * b for a, b in zip(v, q))
            v = [a - proj * b for a, b in zip(v, q)]
        norm = math.sqrt(sum(a * a for a in v))
        if norm <= 1e-10:
            continue
        q = [a / norm for a in v]
        qs.append(q)
        proj = sum(a * b for a, b in zip(residual, q))
        residual = [a - proj * b for a, b in zip(residual, q)]
    return sum(a * a for a in residual)


def linear_algebra_crosscheck(stats):
    rows = [s for s in stats if s.forecasts]
    weights = [s.forecasts for s in rows]
    outcomes = [[s.yimm for s in rows], [s.yw01 for s in rows]]
    clans = [s.clan for s in rows]
    batches = [s.batch for s in rows]
    maxdiff = 0.0
    for model in ("full", "clan", "batch"):
        normal = model_sse(rows, outcomes, weights, clans, batches, model)
        if model == "full":
            factors = list(zip(clans, batches))
        elif model == "clan":
            factors = [(x,) for x in clans]
        else:
            factors = [(x,) for x in batches]
        x = design_matrix(factors)
        qr = [qr_projection_sse(y, x, weights) for y in outcomes]
        maxdiff = max(maxdiff, max(abs(a - b) for a, b in zip(normal, qr)))
    return maxdiff


def print_sensitivity(primary_stats, all_stats, pacific_calls, iterations, seed):
    print("\nDominant-group and weighting sensitivity (batch-cluster permutation, forecast-weighted unless stated):")
    largest_date = max((s for s in primary_stats if s.forecasts), key=lambda s: (s.forecasts, s.date))
    batch_totals = defaultdict(int)
    clan_totals = defaultdict(int)
    for s in primary_stats:
        batch_totals[s.batch] += s.forecasts
        clan_totals[s.clan] += s.forecasts
    largest_batch = max(batch_totals, key=lambda x: (batch_totals[x], x))
    largest_clan = max(clan_totals, key=lambda x: (clan_totals[x], x))

    scenarios = []
    scenarios.append((f"without largest date {largest_date.date} ({largest_date.forecasts} forecasts)",
                      [s for s in primary_stats if s.date != largest_date.date], "forecast"))
    scenarios.append((f"without largest batch {largest_batch} ({batch_totals[largest_batch]} forecasts)",
                      [s for s in primary_stats if s.batch != largest_batch], "forecast"))
    scenarios.append((f"without largest clan {largest_clan} ({clan_totals[largest_clan]} forecasts)",
                      [s for s in primary_stats if s.clan != largest_clan], "forecast"))
    scenarios.append(("equal weight per date", list(primary_stats), "equal"))
    scenarios.append((f"missing clan coded as {MISSING_CLAN}", list(all_stats), "forecast"))

    decision_rows = []
    for index, (name, stats, weight_mode) in enumerate(scenarios):
        stats = [s for s in stats if s.forecasts]
        if len({s.clan for s in stats}) < 2 or len({s.batch for s in stats}) < 2:
            print(f"  {name}: not enough factor variation")
            continue
        perm = permutation_analysis(stats, iterations, seed + 500 + index, weight_mode, schemes=("batch",))
        for endpoint, row in zip(("Y_imm", "Y_w01"), perm):
            decision_rows.append((name, endpoint, row))
            print(f"  {name} / {endpoint}: R2(batch|clan)={row['observed']['r2_batch']:.3f}, "
                  f"R2(clan|batch)={row['observed']['r2_clan']:.3f}, "
                  f"T_var={row['observed']['tvar']:+.3f}, batch-null p={fmt_p(row['batch']['p_r2_batch'])}")
    print("\nMatched-peer Delta_w01 under the same exclusions:")
    for name, subset in (("without largest date", [c for c in pacific_calls if c.date != largest_date.date]),
                         ("without largest batch", [c for c in pacific_calls if c.batch != largest_batch]),
                         ("without largest clan", [c for c in pacific_calls if c.clan != largest_clan]),
                         ("missing clan included", list(pacific_calls))):
        matched = [c for c in subset if c.clan != MISSING_CLAN and c.matched] if name != "missing clan included" else [c for c in subset if c.matched]
        if matched:
            print(f"  {name}: mean Delta {sum(c.delta for c in matched)/len(matched):+.3f} "
                  f"on {len(matched)} matched forecasts")
        else:
            print(f"  {name}: no matched forecasts")

    print("\nLeave-one-date-out T_var range (weighted, known-clan primary population):")
    lodo = []
    for s in primary_stats:
        subset = [x for x in primary_stats if x.date != s.date]
        if len(subset) >= 2:
            dec = decomposition(subset, "forecast")
            lodo.append((s.date, dec[0]["tvar"], dec[1]["tvar"]))
    for j, endpoint in enumerate(("Y_imm", "Y_w01")):
        vals = [(x[0], x[j + 1]) for x in lodo]
        lo = min(vals, key=lambda x: x[1])
        hi = max(vals, key=lambda x: x[1])
        base = decomposition(primary_stats, "forecast")[j]["tvar"]
        flips = sum((v < 0) != (base < 0) for _, v in vals)
        print(f"  {endpoint}: min {lo[1]:+.3f} without {lo[0]}; max {hi[1]:+.3f} without {hi[0]}; "
              f"sign flips {flips}/{len(vals)}")


def print_overall_uncertainty(date_info, iterations, bootstrap, seed):
    print("\nOverall S02 uncertainty (all forecast dates, including rows with missing clan):")
    scored_dates = [d for d in date_info if d.forecasts]
    for label, hits in (("Y_imm", "imm_hits"), ("Y_w01", "w01_hits")):
        hitsum = sum(getattr(d, hits) for d in scored_dates)
        den = sum(d.forecasts for d in scored_dates)
        lo, hi = weighted_binary_ci(scored_dates, hits, "forecasts", bootstrap, seed + (0 if label == "Y_imm" else 7))
        print(f"  {label}: {hitsum}/{den}={hitsum/den:.3f}, date-cluster bootstrap 95% CI {fmt_ci(lo, hi)}")
    matched_dates = [d for d in scored_dates if d.matched]
    if matched_dates:
        hits = sum(d.matched_hits for d in matched_dates)
        exp = sum(d.peer_expected for d in matched_dates)
        den = sum(d.matched for d in matched_dates)
        lo, hi = delta_ci(scored_dates, bootstrap, seed + 13)
        print(f"  Delta_w01: observed {hits}/{den} vs {exp:.2f} expected; mean difference "
              f"{(hits-exp)/den:+.3f}, bootstrap 95% CI {fmt_ci(lo, hi)}")


def print_lodo_batch_table(date_info):
    print("\nDate-level audit table for scored S02 dates (primary marks dates used in the known-clan decomposition):")
    print("date | batch | clan | primary | forecasts | Y_imm | Y_w01 | internal P95 ms")
    for d in date_info:
        if not d.forecasts:
            continue
        primary = "yes" if d.clan != MISSING_CLAN else "no"
        print(f"{d.date} | {d.batch} | {d.clan} | {primary} | {d.forecasts} | {d.imm_hits}/{d.forecasts} | "
              f"{d.w01_hits}/{d.forecasts} | {1000*d.p95:.1f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pacific", type=Path, required=True, metavar="CSV")
    parser.add_argument("--galapagos", type=Path, metavar="CSV")
    parser.add_argument("--dominica", type=Path, metavar="CSV")
    parser.add_argument("--birth", type=Path, metavar="CSV")
    parser.add_argument("--permutations", type=int, default=10000)
    parser.add_argument("--bootstrap", type=int, default=10000)
    parser.add_argument("--seed", type=int, default=20261220)
    args = parser.parse_args()

    parsers = {"S02": (parse_pacific, args.pacific), "S03": (parse_galapagos, args.galapagos),
               "S01": (parse_dominica, args.dominica), "S05": (parse_birth, args.birth)}
    collections = {}
    print("Input SHA-256 verification:")
    for name, (func, path) in parsers.items():
        if path is None:
            continue
        collections[name] = func(path)
        print(f"  {name}: OK {HASHES[{'S02':'pacific','S03':'galapagos','S01':'dominica','S05':'birth'}[name]]}")

    print("\nLaunch control and attrition:")
    scores = {name: collection_summary(name, coll) for name, coll in collections.items()}
    exact_duplicate_sensitivity(collections)

    pacific = collections["S02"]
    date_info = build_date_info(pacific.eligible)
    print_overall_uncertainty(date_info, args.permutations, args.bootstrap, args.seed + 2000)

    all_stats = [d for d in date_info if d.forecasts]
    primary_stats = [d for d in all_stats if d.clan != MISSING_CLAN]
    print("\nPrimary S02 decomposition population:")
    print(f"  {sum(d.forecasts for d in primary_stats)} forecasts on {len(primary_stats)} dates; "
          f"{len({d.batch for d in primary_stats})} batches; {len({d.clan for d in primary_stats})} clans")
    missing = sum(d.forecasts for d in all_stats if d.clan == MISSING_CLAN)
    missing_dates = len({d.date for d in all_stats if d.clan == MISSING_CLAN})
    print(f"  excluded from primary factor decomposition only because clan is missing: "
          f"{missing} forecasts on {missing_dates} dates")

    print("\nObserved partial variance decomposition (forecast-count weighted / equal date weights):")
    for mode in ("forecast", "equal"):
        dec = decomposition(primary_stats, mode)
        for endpoint, row in zip(("Y_imm", "Y_w01"), dec):
            print(f"  {endpoint} [{mode}]: R2(batch|clan)={row['r2_batch']:.3f}, "
                  f"R2(clan|batch)={row['r2_clan']:.3f}, T_var={row['tvar']:+.3f}")

    print(f"\nDate-cluster permutation nulls ({args.permutations} iterations; batch labels permuted within clan, clan labels within batch):")
    perm = permutation_analysis(primary_stats, args.permutations, args.seed, "forecast")
    for row in perm:
        print(f"  {row['endpoint']}: observed T_var={row['observed']['tvar']:+.3f}")
        for scheme in ("batch", "clan"):
            r = row[scheme]
            print(f"    {scheme}-null: p[R2 batch]={fmt_p(r['p_r2_batch'])} ({UPPER}), "
                  f"p[R2 clan]={fmt_p(r['p_r2_clan'])} ({UPPER}), "
                  f"p[T_var]={fmt_p(r['p_tvar'])} ({TWO_SIDED}), null T_var mean {r['null_tvar_mean']:+.3f}")

    boot = bootstrap_decomposition(primary_stats, args.bootstrap, args.seed + 3000, "forecast")
    print(f"\nT_var date-cluster bootstrap percentile intervals ({args.bootstrap} iterations):")
    for endpoint, interval in zip(("Y_imm", "Y_w01"), boot):
        print(f"  {endpoint}: {fmt_ci(*interval)}")

    check = linear_algebra_crosscheck(primary_stats)
    print(f"\nIndependent dense-QR linear algebra cross-check: maximum absolute SSE difference {check:.3g}")

    print_sensitivity(primary_stats, all_stats, pacific.eligible, args.permutations, args.seed)
    print_lodo_batch_table(date_info)
    print_cell_table(pacific.eligible, args.bootstrap, args.seed)
    contrast_results = print_contrasts(date_info, args.permutations, args.seed)
    if "S03" in collections:
        print_cross_team(pacific.eligible, collections["S03"].eligible)
    print_misses(collections)
    print_gcliff_examples(pacific.eligible)

    qualified = defaultdict(lambda: {"dates": set(), "matched": 0, "delta_num": 0.0})
    for c in pacific.eligible:
        if c.clan == MISSING_CLAN or not c.matched:
            continue
        q = qualified[c.batch]
        q["dates"].add(c.date)
        q["matched"] += 1
        q["delta_num"] += c.delta
    good = []
    for batch, q in sorted(qualified.items()):
        if len(q["dates"]) >= 3 and q["matched"] >= 10:
            good.append((batch, q["delta_num"] / q["matched"], len(q["dates"]), q["matched"]))
    positive = sum(x[1] > 0 for x in good)
    print("\nQualified-batch matched-peer criterion (at least 3 dates and 10 matched forecasts):")
    for batch, delta, nd, nm in good:
        print(f"  {batch}: Delta_w01 {delta:+.3f} on {nm} matched forecasts across {nd} dates")
    print(f"  positive in {positive}/{len(good)} qualified batches"
          + (f" ({positive/len(good):.1%})" if good else ""))

    within_families = {"PALI", "SH", "RI"}
    qualified_families = {family for family, _ in contrast_results if family in within_families}
    significant = defaultdict(int)
    for family, result in contrast_results:
        if family in within_families and (result["p"].get("Y_imm", 1) < .05 or result["p"].get("G_cliff", 1) < .05):
            significant[family] += 1
    print("\nDecision aids (not a substitute for reading the preregistered thresholds):")
    print(f"  qualified within-clan contrast families: {len(qualified_families)}/3 ({sorted(qualified_families)})")
    print(f"  qualified families with at least one significant Y_imm/G_cliff shift: {sorted(significant)}")
    print("  The within-GAL-2013 clan contrast is reported separately and is not counted as one of the three batch-contrast families.")
    print("  S03 is descriptive only; no outcome threshold was changed after scoring.")


if __name__ == "__main__":
    main()
