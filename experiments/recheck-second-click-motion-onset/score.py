"""Replay T-3135 using local pinned inputs only."""
import argparse
import ast
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from io import StringIO
import json
import math
import os
from pathlib import Path
import subprocess
import sys
from types import ModuleType

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

import numpy as np
from scipy.io import loadmat
from scipy.special import expit

ROOT = Path(__file__).resolve().parents[2]
PIN = "8d2b836245a5619f098f2ba48526efda2dee8cf8"
LABELS = "experiments/behaviour-labels/"
FIELD_HASH = "2fcfc70f362ac79f4e83a015c0fa4e9fee5834455fca724be5344268a523160c"
PAIR_OFFSETS = (("078a", "078c", -2466.838), ("090a", "090b", -1449.715),
                ("091a", "091b", -2000.202))
LN2 = math.log(2)


def pinned(path):
    return subprocess.check_output(["git", "show", f"{PIN}:{path}"], cwd=ROOT)


def load_parent():
    raw = pinned("experiments/shared-tempo-audit/field.py")
    if sha256(raw).hexdigest() != FIELD_HASH:
        raise ValueError("T-2712 scheduler hash differs from the plan")
    module = ModuleType("t2712_field")
    module.__file__ = str(ROOT / "experiments/shared-tempo-audit/field.py")
    sys.modules[module.__name__] = module
    exec(compile(raw, module.__file__, "exec"), module.__dict__)
    return module


def csv_rows(raw):
    return list(csv.DictReader(StringIO(raw.decode("utf-8-sig"))))


def resources():
    bounds = {r["tag"][5:]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
              for r in csv_rows(pinned(LABELS + "deployments.csv"))}
    moved = defaultdict(list)
    for r in csv_rows(pinned(LABELS + "bouts.csv")):
        if r["tag_position"] == "moved":
            moved[r["tag"][5:]].append((int(r["start_s"]), int(r["end_s"])))
    parsed = ast.parse(pinned("tools/s06.py"))
    faults = next(ast.literal_eval(node.value) for node in parsed.body
                  if isinstance(node, ast.Assign) and any(
                      isinstance(key, ast.Name) and key.id == "FAULTS" for key in node.targets))
    faults = {tag[5:]: [(a - 1, b + 1) for a, b in spans] for tag, spans in faults.items()}
    hashes = {name[5:9]: (digest, name)
              for digest, name in (line.split() for line in
                                   pinned(LABELS + "inputs.sha256").decode().splitlines())}
    return bounds, moved, faults, hashes


def sensor(folders, digest, name):
    path = next((folder / name for folder in folders if (folder / name).is_file()), None)
    if path is None:
        raise FileNotFoundError(name)
    with path.open("rb") as stream:
        if sha256(stream.read()).hexdigest() != digest:
            raise ValueError(f"S06 v2 digest differs: {name}")
    m = loadmat(path, variable_names=["A", "p", "fs"], squeeze_me=True)
    p, a, fs = m["p"], m["A"], float(m["fs"])
    if a.shape != (len(p), 3) or fs != (12.5 if "134a" in name else 10):
        raise ValueError(f"unexpected S06 shape or frequency: {name}")
    return np.arange(len(p)) / fs, p, a


def interval(time, start, end, inclusive=False):
    return slice(np.searchsorted(time, start), np.searchsorted(
        time, end, side="right" if inclusive else "left"))


def energy(time, accel):
    """RMS distance to trailing mean of native vectors."""
    values = []
    for i, t in enumerate(time):
        window = accel[np.searchsorted(time, t - 1, side="right"):i + 1]
        values.append(math.sqrt(float(np.mean(np.sum(
            (window - window.mean(axis=0)) ** 2, axis=1)))) if len(window) >= 2 else math.nan)
    return np.array(values)


def onset(time, energy_values, threshold, d):
    high = energy_values >= threshold
    edges = np.flatnonzero(np.diff(np.r_[False, high, False]))
    for start, end in zip(edges[::2], edges[1::2]):
        start = max(start, int(np.searchsorted(time, d)))
        if start >= end or time[start] > d + 10:
            continue
        if end >= np.searchsorted(time, time[start] + 1):
            return float(time[start])
    return None


def curve(call):
    a, b = call.gaps[:2]
    return float((b - a) / (a + b))


def sign(call):
    a, b = call.gaps[:2]
    return int(a > b) - int(a < b)


@dataclass
class Case:
    q: object
    features: tuple
    time: np.ndarray
    e: np.ndarray
    threshold: float
    d: float

    @property
    def z(self):
        return sign(self.q.cue)

    @property
    def block(self):
        return self.q.cue.block

    @property
    def line(self):
        return self.q.cue.line

    @property
    def tag(self):
        return self.q.tag


def quality(trace, bounds, faults, moved, left, right):
    time, p, a = trace
    if left < max(bounds[0], time[0]) or right > min(bounds[1], time[-1]):
        return "extent"
    if any(l <= right and r >= left for l, r in faults):
        return "pressure_fault"
    if any(l <= right and r > left for l, r in moved):
        return "moved"
    cut = interval(time, left, right, True)
    if not (np.isfinite(a[cut]).all() and np.isfinite(p[cut]).all()
            and ((p[cut] >= -5) & (p[cut] <= 1300)).all()):
        return "sensor_values"
    return None


def past_features(calls, q, s, on):
    prior = next((c for c in reversed(calls) if c.focal == "1.0" and c.start < s), None)
    if prior is None or prior.block != q.cue.block or prior.start < max(s - 60, on) or not prior.opened(s):
        return None
    older = [c for c in calls if c.block == q.cue.block and c.start < s]
    recent = [c for c in older if c.focal and c.start >= max(s - 30, on)]
    paces = [c.pace() for c in recent if c.opened(s)]
    h = (prior.pace(), math.log1p(s - prior.start), math.log1p(sum(c.focal == "1.0" for c in recent)),
         math.log1p(sum(c.focal == "0.0" for c in recent)),
         math.fsum(paces) / len(paces) if paces else prior.pace())
    return prior, h, older[0].start if older else s


def movement(trace, s):
    time, p, a = trace
    bins = [interval(time, s - 11 + i, s - 10 + i) for i in range(10)]
    if any(b.start == b.stop for b in bins):
        return None
    v = np.array([a[b].mean(axis=0) for b in bins])
    norms = np.linalg.norm(v, axis=1)
    if np.any((norms < 0.5) | (norms > 1.5) | ~np.isfinite(norms)):
        return None
    v /= norms[:, None]
    angles = np.arccos(np.clip(np.sum(v[1:] * v[:-1], axis=1), -1, 1))
    first, last = p[bins[0]].mean(), p[bins[-1]].mean()
    return math.asinh(last / 10), (last - first) / 9, math.log1p(float(np.sum(angles)))


def make_case(q, calls, trace, bounds, moved, faults, shift=0, measure=energy):
    s = q.cue.start + shift
    d = s + 1
    lead = shift == -12
    # Apply past and later coverage separately for an auditable abstention count.
    left = s - 22
    for side, lo, hi in (("past", left, d), ("future", d, s + 13 if not lead else q.cue.start)):
        failure = quality(trace, bounds, faults, moved, lo, hi)
        if failure:
            return None, f"{side}_{failure}"
    a_window = interval(trace[0], s - 13, d + 12, True)
    time = trace[0][a_window]
    e = measure(time, trace[2][a_window])
    history = e[interval(time, s - 11, s - 1)]
    preceding = e[interval(time, s - 2, s - 1)]
    risk = e[interval(time, d - 1, d)]
    threshold = max(0.04, 2 * float(np.median(history)))
    if any(len(v) == 0 or not np.isfinite(v).all() for v in (history, preceding, risk)):
        raise ValueError("valid native risk samples missing")
    if np.any(risk >= threshold):
        return None, "already_high"
    if lead:
        shadows = past_features(calls, q, s, bounds[0])
        m = movement(trace, s)
        if shadows is None or m is None:
            return None, "lead_history"
        prior, h, block_start = shadows
    else:
        prior, h = q.prior, q.history
        # Clock sensitivity moves only the motion clock, not the acoustic history.
        block_start = next(c.start for c in calls if c.block == q.cue.block)
        m = q.motion[0] if shift == 0 else movement(trace, s)
        if m is None:
            return None, "shift_history"
    h_mean, p_mean, risk_mean = (v.mean() for v in (history, preceding, risk))
    marks = [t for t in q.cue.marks if t < q.cue.start + 1]
    features = h + m + (curve(prior), q.cue.pace(), abs(curve(q.cue)), len(marks),
                        marks[-1] - q.cue.start, h_mean, p_mean, risk_mean,
                        risk_mean - p_mean, np.mean(history >= threshold), threshold,
                        math.log1p(max(0, (s if lead else q.cue.start) - block_start)))
    return Case(q, features, time, e, threshold, d), "risk"


def locked_schedule(issues):
    last_d = -math.inf
    for q in issues:
        d = q.cue.start + 1
        keep = d - last_d >= 11.5
        if keep:
            last_d = d
        yield q, keep


def collect(csv_path, folders, measure=energy, scheduler=locked_schedule):
    field = load_parent()
    tags = field.read(csv_path)
    bounds, moved, faults, hashes = resources()
    parent_counts = Counter()
    tallies = defaultdict(Counter)
    cases = defaultdict(list)
    checks = {}
    for tag in field.TAGS:
        trace = sensor(folders, *hashes[tag])
        calls = tags[tag]
        stats = Counter()
        issues = field.issue(calls, trace, *bounds[tag], stats)
        parent_counts.update(stats)
        checks[tag] = 0
        for q, keep in scheduler(issues):
            z = sign(q.cue)
            if not keep:
                tallies[("main", tag)][(z, "motion_lock")] += 1
                continue
            for label, shift in (("main", 0), ("earlier_clock", -.5), ("later_clock", .5), ("lead", -12)):
                case, reason = make_case(q, calls, trace, bounds[tag], moved[tag],
                                         faults.get(tag, ()), shift, measure)
                tallies[(label, tag)][z, reason] += 1
                if case is not None:
                    cases[label].append(case)
                    if label == "main" and checks[tag] == 0:
                        verify_prefix(field, calls, trace, bounds[tag], moved[tag],
                                      faults.get(tag, ()), case)
                        checks[tag] = 1
    expected = dict(candidates=1878, not_open=18, collision=907, no_prior=512,
                    attachment=13, locked=141, issued=287)
    if dict(parent_counts) != expected:
        raise ValueError(f"parent schedule differs: {dict(parent_counts)}")
    return field, tags, cases, tallies, parent_counts, checks


def groups(field, tags, by_wearer=False):
    result = {tag: i for i, tag in enumerate(field.TAGS)}
    anchors = {tag[:3]: tag for tag in result}
    edges = [("090a", "091b"), ("097a", "100b")]
    if by_wearer:
        owners = defaultdict(set)
        for tag, calls in tags.items():
            if tag[:3] not in anchors:
                continue
            for call in calls:
                try:
                    key = Decimal(call.wearer)
                except InvalidOperation:
                    continue
                if call.focal == "1.0" and key.is_finite() and key > 0 and key == key.to_integral_value() and key != 9999:
                    owners[key].add(anchors[tag[:3]])
        for seen in owners.values():
            order = sorted(seen)
            edges.extend(zip(order, order[1:]))
    for a, b in edges:
        old = {result[a], result[b]}
        result = {tag: min(old) if g in old else g for tag, g in result.items()}
    return result


def block_indices(cases):
    by_block = defaultdict(list)
    for i, case in enumerate(cases):
        by_block[case.block].append(i)
    return [np.array(sorted(index, key=lambda i: (cases[i].q.cue.start, cases[i].line)))
            for _, index in sorted(by_block.items())]


def fit(x, y, test):
    if not len(y):
        return np.zeros(len(test)), 0.
    mean, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd < 1e-10] = 1.
    x = np.column_stack((np.ones(len(x)), (x - mean) / sd))
    w = np.zeros(x.shape[1])
    regularization = np.full_like(w, 10.)
    regularization[0] = .1
    for _ in range(60):
        p = expit(x @ w)
        gradient = x.T @ (p - y) + regularization * w
        if np.max(np.abs(gradient)) < 1e-9:
            break
        hessian = (x.T * (p * (1 - p))) @ x + np.diag(regularization)
        w -= np.linalg.solve(hessian, gradient)
    else:
        raise ArithmeticError("ridge logistic regression did not converge")
    return (test - mean) / sd @ w[1:] + w[0], float(w[-1])


def held(x, y, labels, fitting=fit):
    logits = np.empty(len(y))
    slopes = {}
    for group in sorted(set(labels)):
        keep = labels == group
        logits[keep], slopes[int(group)] = fitting(x[~keep], y[~keep], x[keep])
    return logits, slopes


def losses(logits, y, blocks):
    total = np.logaddexp(0., (1 - 2 * y) * logits) / LN2
    parts = np.zeros((len(y), 3))
    for ids in blocks:
        k = int(np.sum(y[ids]))
        coeff = np.r_[0., np.full(k, -np.inf)]
        for v in logits[ids]:
            no = -np.logaddexp(0., v)
            yes = -np.logaddexp(0., -v)
            coeff = np.logaddexp(coeff + no, np.r_[-np.inf, coeff[:-1] + yes])
        count = -coeff[k] / LN2
        ordinary = total[ids].sum()
        parts[ids] = (count / len(ids), (ordinary - count) / len(ids), ordinary / len(ids))
    return parts


def compare(cases, y, group_map, *, z=None, scoring=losses, fitting=fit):
    if not cases:
        return {"n": 0}
    x = np.array([c.features for c in cases])
    g = np.array([group_map[c.tag] for c in cases])
    z = np.array([c.z for c in cases]) if z is None else z
    blocks = block_indices(cases)
    base, _ = held(x, y, g, fitting)
    cue, slopes = held(np.column_stack((x, z)), y, g, fitting)
    rows = [scoring(p, y, blocks) for p in (base, cue)]
    by_group = {int(k): [v[g == k].mean(axis=0).tolist() for v in rows] for k in sorted(set(g))}
    average = np.array(list(by_group.values())).mean(axis=0)
    mixed = np.concatenate([ids for ids in blocks if np.ptp(y[ids]) and np.ptp(z[ids])]
                           + [np.array([], dtype=int)])
    mixed_groups = sorted(set(g[mixed]))
    summary = dict(n=len(cases), positives=int(y.sum()), groups=len(by_group),
                   mixed_n=len(mixed), mixed_groups=len(mixed_groups), scores=average.tolist(),
                   gain=(average[0] - average[1]).tolist(), slopes=slopes,
                   by_group=by_group,
                   mixed_scores=[v[mixed].mean(axis=0).tolist() for v in rows] if len(mixed) else [],
                   mixed_wins=int(sum(by_group[k][0][1] > by_group[k][1][1] for k in mixed_groups)),
                   majority_slope=2 * sum(v > 0 for v in slopes.values()) > len(slopes))
    return summary


def omitted(cases, y, group_map):
    group = np.array([group_map[q.tag] for q in cases])
    gains = {}
    for k in sorted(set(group)):
        keep = group != k
        if np.any(keep):
            gains[int(k)] = compare([c for c, b in zip(cases, keep) if b],
                                    y[keep], group_map)["gain"][1]
    return gains


def capacity(cases, group_map):
    if not cases:
        return []
    group = np.array([group_map[c.tag] for c in cases])
    z = np.array([c.z for c in cases])
    groups_sorted = sorted(set(group))
    biggest = min(groups_sorted, key=lambda k: (-sum(group == k), k))
    keep = group != biggest
    rng = np.random.Generator(np.random.PCG64(291500))
    results = []
    for theta in (0., math.log(1.5), math.log(2)):
        tallies = [Counter(), Counter()]
        for _ in range(100):
            shifts = dict(zip(groups_sorted, rng.normal(0, .5, len(groups_sorted))))
            y = (rng.random(len(z)) < expit(math.log(.15 / .85) + theta * z
                                            + np.array([shifts[k] for k in group]))).astype(int)
            for i, mask in enumerate((np.ones(len(z), dtype=bool), keep)):
                sub = [c for c, b in zip(cases, mask) if b]
                try:
                    result = compare(sub, y[mask], group_map)
                    if result["n"] == 0 or result["groups"] < 6 or result["mixed_n"] < 20 \
                            or result["mixed_groups"] < 3:
                        tallies[i]["insufficient"] += 1
                    elif result["gain"][1] >= .01 and result["majority_slope"] \
                            and 2 * result["mixed_wins"] > result["mixed_groups"] \
                            and min(omitted(sub, y[mask], group_map).values()) > 0:
                        tallies[i]["passes"] += 1
                    else:
                        tallies[i]["misses"] += 1
                except (ArithmeticError, np.linalg.LinAlgError):
                    tallies[i]["errors"] += 1
        results.append([theta, *[dict(t) for t in tallies]])
    return results


def get_y(cases, finder=onset):
    starts = [finder(c.time, c.e, c.threshold, c.d) for c in cases]
    early = np.array([v is not None and v <= c.d + 1 for c, v in zip(cases, starts)], dtype=bool)
    y = np.array([v is not None and v > c.d + 1 for c, v in zip(cases, starts)], dtype=int)
    return y, early, starts


def rotate(cases, y, group_map, observed):
    if not cases:
        return {}
    z = np.array([c.z for c in cases])
    blocks = block_indices(cases)
    movable = int(sum(len(ids) for ids in blocks if np.ptp(z[ids])))
    rng = np.random.Generator(np.random.PCG64(291499))
    gains = []
    for _ in range(199):
        shuffled = z.copy()
        for ids in blocks:
            shuffled[ids] = np.roll(z[ids], rng.integers(len(ids)))
        gains.append(compare(cases, y, group_map, z=shuffled)["gain"][1])
    return dict(movable=movable, median=float(np.median(gains)),
                p95=float(np.quantile(gains, .95)), at_least=int(sum(v >= observed for v in gains)))


def corroborate(csv_path, cases, tags):
    rows = csv_rows(csv_path.read_bytes())
    results = Counter()
    pair_by_tag = {t: (a, b, offset) for a, b, offset in PAIR_OFFSETS for t in (a, b)}
    tolerance = Decimal("0.002")
    for c in cases:
        if c.tag not in pair_by_tag:
            continue
        x, y, offset = pair_by_tag[c.tag]
        other, delta = (y, offset) if c.tag == x else (x, -offset)
        receiver = [q for q in tags[c.tag] if q.opened(c.d)]
        alternate = [q for q in tags[other] if q.opened(c.d + delta)]

        def linked(u, v):
            return abs(v.start - u.start - delta) <= .5 and all(
                abs(a - b) <= tolerance for a, b in zip(u.gaps[:2], v.gaps[:2]))

        choices = [q for q in alternate if linked(c.q.cue, q)]
        if not choices:
            status = "unmatched"
        elif len(choices) > 1 or sum(linked(q, choices[0]) for q in receiver) != 1:
            status = "ambiguous"
        elif choices[0].focal != "1.0" or rows[choices[0].line - 2]["Whale"] != "1":
            status = "incompatible"
        else:
            status = "corroborated"
        results[c.z, status] += 1
    return [[z, status, n] for (z, status), n in sorted(results.items())]


def evaluate(csv_path, folders):
    field, tags, cases, tallies, parent, checks = collect(csv_path, folders)
    group_map = groups(field, tags)
    result = {"parent": dict(parent), "simulation": capacity(cases["main"], group_map)}
    labels = {k: get_y(cases[k]) for k in ("main", "earlier_clock", "later_clock", "lead")}
    main = cases["main"]
    y, early, starts = labels["main"]
    primary = compare(main, y, group_map)
    result.update(primary=primary, early=int(early.sum()), early_positive=compare(main, y | early, group_map),
                  omit=omitted(main, y, group_map),
                  rotations=rotate(main, y, group_map, primary["gain"][1]) if main else {},
                  merged_idn=compare(main, y, groups(field, tags, True)))
    result["tally"] = {label: [[tag, z, reason, n] for (kind, tag), counter in sorted(tallies.items())
                               if kind == label for (z, reason), n in sorted(counter.items())]
                       for label in ("main", "earlier_clock", "later_clock", "lead")}
    for label in ("earlier_clock", "later_clock", "lead"):
        other_cases = cases[label]
        indexes = {c.line: i for i, c in enumerate(other_cases)}
        j = [i for i, c in enumerate(main) if c.line in indexes]
        other_y = labels[label][0]
        result[label] = dict(all=compare(other_cases, other_y, group_map),
                             nominal_shared=compare([main[i] for i in j], y[j], group_map),
                             control_shared=compare([other_cases[indexes[main[i].line]] for i in j],
                                                    other_y[[indexes[main[i].line] for i in j]], group_map))
    marks = [any(q.focal == "1.0" and c.d <= q.start <= c.d + 10 for q in tags[c.tag])
             for c in main]
    result["by_tag"] = [[tag, sum(c.tag == tag for c in main),
                         sum(int(k) for c, k in zip(main, y) if c.tag == tag),
                         sum(int(k) for c, k in zip(main, early) if c.tag == tag)]
                        for tag in field.TAGS]
    result["marked"] = [[bool(m), int(yy), int(e), k]
                        for (m, yy, e), k in sorted(Counter(zip(marks, y.tolist(), early.tolist())).items())]
    result["by_sign"] = [[z, status, n] for (z, status), n in sorted(Counter(
        (c.z, "later" if yy else "early" if e else "none") for c, yy, e in zip(main, y, early)).items())]
    result["paired_annotation"] = corroborate(csv_path, main, tags)
    result["prefix_checks"] = checks
    if main and os.environ.get("W2H3135_CASES"):
        write_cases(Path(os.environ["W2H3135_CASES"]), main, y, early, starts, group_map)
    return result


def verify_prefix(field, calls, trace, bounds, moved, faults, case):
    q, d = case.q, case.d
    time, depth, a = trace
    altered = a.copy(order="K")
    altered[time >= d] += (1., -.5, .25)
    prefix = [c for c in calls if c.start < d]
    mark = field.Call(-1, q.cue.block, "1.0", (d,), (), True, "")
    shadow = field.issue(prefix + [mark], (time, depth, altered), *bounds, Counter())
    current = next((i for i in shadow if i.cue.line == q.cue.line), None)
    if current is None:
        raise AssertionError("a future change removed an already issued forecast")
    observed, reason = make_case(current, prefix + [mark], (time, depth, altered), bounds, moved, faults)
    if reason != "risk" or observed.z != case.z:
        raise AssertionError("a future change affected the motion predictor")
    np.testing.assert_allclose(observed.features, case.features, atol=1e-12, rtol=0)

def write_cases(path, cases, y, early, starts, group_map):
    g = np.array([group_map[c.tag] for c in cases])
    x = np.array([c.features for c in cases])
    z = np.array([c.z for c in cases])
    base, _ = held(x, y, g)
    cue, _ = held(np.column_stack((x, z)), y, g)
    with path.open("w", newline="", encoding="utf8") as stream:
        writ = csv.writer(stream)
        writ.writerow(("line", "tag", "rec", "bout", "decision", "sign", "onset", "early", "y",
                       "baseline_logit", "cue_logit"))
        for c, yy, e, start, p0, p1 in zip(cases, y, early, starts, base, cue):
            writ.writerow((c.line, *c.block, c.d, c.z, start, int(e), yy, p0, p1))


def args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("s06", type=Path, nargs="+")
    return parser.parse_args()


if __name__ == "__main__":
    parsed = args()
    print(json.dumps(evaluate(parsed.retag, parsed.s06), indent=2))
