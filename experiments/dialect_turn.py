"""T-329. Does regional gap order predict more turning? See dialect-turn-plan.md."""

import argparse
import csv
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal as D
from hashlib import file_digest
from itertools import accumulate, product
from pathlib import Path
from statistics import mean, median

import numpy as np
from openpyxl import load_workbook
from scipy.io import loadmat

HERE = Path(__file__).parent
DOM, PAC = "S01/DominicaCodas.csv", "S02/pacific_coda_data.csv"
CAR, GAL = "rsos211737_si_002.xlsx", "S03/codasp.galapagos.20260423.csv"
DIALOG, RETAG = "S01/sperm-whale-dialogues.csv", "dswp-2014-2016-retagged-maor-2025.csv"
PINS = {k: h for h, k in (s.split() for s in (HERE / "inputs.sha256").read_text().splitlines())}
for line in (HERE / "lead-runs/motion.tsv").read_text().splitlines():
    name, digest, *_ = line.split()
    PINS["S06/" + name] = digest
PINS[RETAG] = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
PINS[CAR] = "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8"
PINS["S06/sw16_115bprh10.mat"] = "e15234d27247d4f55229e7116210c88b654761db105df60cff16fb31ef0fe274"
DEV = {"106a": 30655, "114b": 23390, "119b": 31620, "061b": 26830,
       "078a": 35600, "085a": 34260, "090b": 32485}
EXTRA = "103a"
SPENT = ["091b", "097a", "100b", "115b", "133b", "134a"]
TOL = D(".002")
PAIRS = ["12", "13", "14", "23", "24", "34"]


def checked(root, name):
    path = root / name
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != PINS[name]:
            raise ValueError(f"Wrong version of {name}")
    return path


def rows(root, name):
    with checked(root, name).open(encoding="utf-8-sig", newline="") as f:
        yield from enumerate(csv.DictReader(f), 2)


def eligible(g):
    return len(g) == 4 and min(g) >= D(".015") and max(g) <= 1


def order(g):
    a, b, c, d = sorted(g)
    if c - b < TOL or 5 * (c + d) < 7 * (a + b):
        return "-"
    return "".join(str(i) for i, x in enumerate(g, 1) if x >= c)


def archive(root, name):
    """Date, length and first four gaps. Never use a tag date as a reference."""
    if name == CAR:
        book = load_workbook(checked(root, CAR), read_only=True, data_only=True)
        for r in book["FULL"].iter_rows(min_row=2, values_only=True):
            if r[6] in (2019, 2020):
                day = "%04d-%02d-%02d" % r[6:9]
                yield day, int(r[12]), tuple(D(str(v or 0)) for v in r[14:18])
        book.close()
        return
    for _, r in rows(root, name):
        if name == DOM:
            if not 1 <= int(r["codaNUM2018"]) <= 4930:
                continue
            day, n = r["Date"], int(r["nClicks"])
        elif name == PAC:
            if int(r["year"]) >= 2014:
                continue
            day, n = r["date"], int(r["nclicks"])
        else:
            day = r["date"]
            n = 1 + max(i for i in range(1, 26) if r[f"ICI{i}"])
        yield day, n, tuple(D(r[f"ICI{i}"] or 0) for i in range(1, 5))


def catalogue(sample, label, five=False):
    days = defaultdict(Counter)
    seen, totals = set(), Counter()
    for day, n, g in sample:
        if five and n != 5:
            continue
        totals["rows"] += 1
        totals["clicks"] += n
        if n < 5 or not eligible(g):
            totals["short" if n < 5 else "invalid"] += 1
        elif (day, g) in seen:
            totals["duplicate"] += 1
        else:
            seen.add((day, g))
            days[day][order(g)] += 1
    counts = sum(days.values(), Counter())
    print(label, "dates", len(days), "kept", len(seen), dict(totals), dict(counts))
    return days


def regional(root, details):
    ref = [catalogue(archive(root, name), name) for name in (DOM, PAC)]
    scores = {"-": 0.}
    for p in PAIRS:
        d, v = [mean(c[p] / c.total() for c in by_day.values()) for by_day in ref]
        scores[p] = d - v
        print(f"order {p} Dominica {d:.7f} Pacific {v:.7f} score {d-v:+.7f}")
    check = [list(archive(root, name)) for name in (CAR, GAL)]
    for five in (False, True):
        results = []
        for name, sample in zip(("Caribbean", "Galapagos"), check):
            days = catalogue(sample, name, five)
            values = []
            for date, c in sorted(days.items()):
                values.append(sum(scores[p] * n for p, n in c.items()) / c.total())
                if details:
                    print("check-date", name, "five" if five else "all", date,
                          c.total(), c["12"], f"{values[-1]:.8f}")
            results.append(np.array(values))
        a, b = results
        omit = np.r_[((a.sum() - a) / (len(a) - 1)) - b.mean(),
                     a.mean() - ((b.sum() - b) / (len(b) - 1))]
        print("five only" if five else "all lengths", "means, difference, delete one",
              np.round([a.mean(), b.mean(), a.mean()-b.mean(), omit.min(), omit.max()], 7))
    return scores


@dataclass
class Call:
    row: int
    tag: str
    rec: str
    role: int
    marks: tuple
    gaps: tuple
    pulse: float | None

    @property
    def start(self):
        return self.marks[0]


def calls(root, name, days):
    by_tag = defaultdict(list)
    for i, r in rows(root, name):
        tag = r["REC"][2:6]
        if tag[:3] not in days:
            continue
        role = int(r["Whale"])
        pulse = None
        n = int(r["nClicks"])
        if name == RETAG:
            if not r["Focal"]:
                role = 0
            elif (r["Focal"] == "1.0") != (role == 1):
                raise ValueError(f"Conflicting labels at {i}")
            v = [float(r[f"IPI{j}"] or 0) for j in range(1, min(n, 5) + 1)]
            v = [x for x in v if 0 < x < 10]
            pulse = median(v) if len(v) >= 3 else None
        gaps = []
        for j in range(1, min(n, 41)):
            g = D(r[f"ICI{j}"] or 0)
            if g <= 0:
                break  # an incomplete vector is never padded with inferred clicks
            gaps.append(g)
        marks = tuple(accumulate(gaps, initial=D(r["TsTo"])))
        by_tag[tag].append(Call(i, tag, r["REC"], role, marks, tuple(gaps), pulse))
    return by_tag


def same(a, b, size, tol=TOL):
    return (min(len(a.gaps), len(b.gaps)) >= size and
            all(abs(a.gaps[j] - b.gaps[j]) <= tol for j in range(size)))


def disputed(by_tag, retag):
    """Retrospective credit audit across all devices, never extra trials."""
    bad = set() if retag else {2100, 2152}
    for tag, group in by_tag.items():
        for other, peers in by_tag.items():
            if other <= tag or other[:3] != tag[:3]:
                continue
            for a in group:
                for b in peers:
                    if not retag and (a.row in (2100, 2152) or b.row in (2100, 2152)):
                        if same(a, b, 3, D(".001")):
                            bad.update([a.row, b.row])
                    if a.role != 1 or b.role != 1:
                        continue
                    n = len(a.gaps)
                    if (same(a, b, 4) if retag else n and n == len(b.gaps) and same(a, b, n)):
                        bad.update([a.row, b.row])
    return bad


def sensors(root, tag):
    year = "14" if tag in ("106a", "114b", "119b") else "15"
    if tag in ("103a", "115b", "133b", "134a"):
        year = "16"
    suffix = "13" if tag in ("133b", "134a") else "10"
    path = checked(root, f"S06/sw{year}_{tag}prh{suffix}.mat")
    data = loadmat(path, squeeze_me=True, variable_names=["fs", "p", "pitch", "head"])
    fs = D(str(data["fs"]))
    if fs not in (10, D("12.5")):
        raise ValueError(tag)
    stop = int((DEV[tag] - 30) * fs) if tag in DEV else None
    return fs, np.column_stack([data[k] for k in ("p", "pitch", "head")])[:stop]


def motion(x, fs, t):
    """Endpoints at whole seconds relative to t. No centered smoothing."""
    ix = [int((t + s) * fs) for s in range(-10, 6)]
    depth, pitch, head = x[ix].T
    axis = np.column_stack((np.cos(pitch)*np.cos(head), np.cos(pitch)*np.sin(head),
                            np.sin(pitch)))
    dot = np.sum(axis[1:] * axis[:-1], axis=1)
    step = np.degrees(np.arccos(np.clip(dot, -1, 1)))
    y, last, prev = np.log1p(step.reshape(3, 5).sum(axis=1))[::-1]
    return (y, np.log1p(step[9]), last, prev, depth[10], pitch[10],
            depth[10] - depth[5], pitch[10] - pitch[5])


@dataclass
class Event:
    call: Call
    match: int
    at: dict
    context: tuple
    key: str
    reverse: str
    quiet: bool
    isolated: bool
    pulse: bool | None
    prior_free: bool


def select(root, tags, details):
    days = {tag[:3] for tag in tags}
    original = calls(root, DIALOG, days)
    retag = calls(root, RETAG, days)
    bad, suspect = disputed(original, False), disputed(retag, True)
    events = []
    total = Counter()
    for tag in tags:
        fs, x = sensors(root, tag)
        series = retag[tag] if tag == EXTRA else original[tag]
        blocked = suspect if tag == EXTRA else bad
        count = Counter(calls=len(series), marks=sum(len(c.marks) for c in series),
                        recordings=len({c.rec for c in series}))
        pulses = [b for b in retag[tag] if b.role == 1 and b.row not in suspect
                  and len(b.gaps) >= 4 and b.pulse is not None]
        timeline = sorted((t, c.row) for c in series for t in c.marks)

        def other(a, lo, hi):
            left = bisect_left(timeline, (lo,))
            right = bisect_right(timeline, (hi, float("inf")))
            return any(i != a.row for _, i in timeline[left:right])

        ready = 0
        for a in sorted(series, key=lambda c: (c.marks[min(4, len(c.gaps))], c.row)):
            g = a.gaps[:4]
            if a.role <= 1:
                reason = "wearer" if a.role else "unknown"
            elif not eligible(g):
                reason = "short" if len(g) < 4 else "invalid"
            elif a.row in blocked:
                reason = "disputed"
            else:
                t = a.marks[4]
                matches = [c for c in retag[tag] if abs(c.start-a.start) <= TOL and same(a, c, 4)]
                if len(matches) != 1 or matches[0].role <= 1:
                    reason = "unverified"
                elif any(other(a, u-TOL, min(t, u+TOL)) for u in a.marks[:5]):
                    reason = "collision"
                elif any(c.row != a.row and abs(a.start-c.start) <= 1 and same(a, c, 4)
                         and c.marks[4] <= t for c in series):
                    reason = "copy"
                elif (t < 20 or int((t+5)*fs) >= len(x) or
                      not np.isfinite(x[int((t-20)*fs):int((t+5)*fs)+1]).all()):
                    reason = "coverage"
                elif t < ready:
                    reason = "spacing"
                else:
                    # Screen disputed histories after reserving the slot. A veto
                    # must not make room for a replacement forecast.
                    ready = t+6
                    h = [c for c in series if t-10 <= c.start < t]
                    if any(c.row in blocked or not c.role for c in h):
                        count["history"] += 1
                        if details:
                            print("exclude", tag, a.row, "history")
                        continue
                    reason = "kept"
                    counts = Counter(c.role == 1 for c in h)
                    context = (counts[True], counts[False], *np.log(sorted(map(float, g))),
                               np.log(float(sum(g))), int(order(g) != "-"))
                    at = {s: motion(x, fs, t+s) for s in (0, -10, -1, 1)
                          if int((t+s+5)*fs) < len(x) and np.isfinite(x[int((t+s+5)*fs)]).all()}
                    b = matches[0]
                    prior = [c.pulse for c in pulses if c.marks[4] < a.start]
                    distinct = None
                    if len(prior) >= 3 and b.pulse is not None:
                        distinct = abs(b.pulse - median(prior)) > .10
                    quiet = max(motion(x, fs, a.start)[1], at[0][1]) <= np.log1p(5.)
                    events.append(Event(a, b.row, at, context, order(g), order(g[::-1]),
                                        quiet, not other(a, a.start, t), distinct,
                                        not any(c.start <= t-5 for c in h)))
            count[reason] += 1
            if details and reason != "kept":
                print("exclude", tag, a.row, reason)
        print("inventory", tag, "Hz", fs, dict(count))
        total.update(count)
    print("total", dict(total))
    return events


def ridge(x, y, train, test):
    """Training-only centering and unit population variance. Free intercept."""
    sd = x[train].std(0)
    z = (x - x[train].mean(0)) / np.where(sd > 1e-12, sd, 1)
    a = z[train]
    mu = y[train].mean()
    beta = np.linalg.solve(a.T @ a + 10*np.eye(a.shape[1]), a.T @ (y[train] - mu))
    return mu + z[test] @ beta, beta[-1]


def transfer_check(x, y, dev, test, rec, cue, error, saved):
    """Post hoc. Hold training fixed and erase or rotate only 103a's score."""
    def gain(values):
        z = np.column_stack((x, cue))
        z[test, -1] = values
        forecast, _ = ridge(z, y, dev, test)
        return (error[test] - (forecast - y[test])**2).mean()

    v = cue[test]
    ids = rec[test]
    actual = saved[test]
    print("103a unresolved gain / total, zero-score gain",
          np.round([actual[v == 0].sum(), actual.sum(), gain(0)], 8))
    drop = [actual[ids != r].mean() for r in np.unique(ids)]
    print("103a omit one REC", np.round([min(drop), max(drop)], 8))
    for preserve in (False, True):
        groups = [np.flatnonzero((ids == r) & ((v != 0) if preserve else True))
                  for r in np.unique(ids)]
        mixed = [g for g in groups if len(set(v[g])) > 1]
        scores = []
        for shifts in product(*(range(len(g)) for g in mixed)):
            new = v.copy()
            for g, shift in zip(mixed, shifts):
                new[g] = np.roll(v[g], shift)
            scores.append(gain(new))
        print("103a fixed", "resolved" if preserve else "all", np.round(scores, 8))


def evaluate(events, weights, later=False, details=False):
    tags = np.array([e.call.tag for e in events])
    days = list(dict.fromkeys(tags))
    dev = np.isin(tags, list(DEV))
    cue = np.array([weights[e.key] for e in events])
    pop = {"dev": dev}
    if later:
        pop.update(transfer=tags == EXTRA, spent=np.isin(tags, SPENT))

    def folds(x, y, extra=None, drop=None):
        z = x if extra is None else np.column_stack((x, extra))
        pred = np.full(len(y), np.nan)
        slope = {}
        for tag in days:
            if tag != drop:
                train = dev & (tags != tag) & (tags != drop)
                pred[tags == tag], slope[tag] = ridge(z, y, train, tags == tag)
        return pred, slope

    def average(values, keep):
        return np.mean([values[keep & (tags == tag)].mean() for tag in days
                        if np.any(keep & (tags == tag))]) if keep.any() else np.nan

    def inputs(offset):
        data = np.array([e.at.get(offset, (np.nan,)*8) + e.context for e in events])
        return data[:, 1:], data[:, 0]

    x, y = inputs(0)
    ref, _ = folds(x, y)
    pred, slope = folds(x, y, cue)
    _, fit = ridge(np.column_stack((x, cue)), y, dev, ~dev)
    error = (ref-y)**2
    saved = error - (pred-y)**2
    last = (x[:, 1]-y)**2
    print("fitted development slope", round(fit, 8))
    print("tag n REC order12 n_scores wins ties repeat context cue saved slope")
    for tag in days:
        k = tags == tag
        part = [e for e in events if e.call.tag == tag]
        print(tag, k.sum(), len({e.call.rec for e in part}), sum(e.key == "12" for e in part),
              len(set(cue[k])), sum(saved[k] > 0), sum(saved[k] == 0),
              *(f"{m:.8f}" for m in (last[k].mean(), error[k].mean(), (error-saved)[k].mean(),
                                     saved[k].mean(), slope[tag])))
    if details:
        print("case tag row retag key observed baseline updated loss0 loss1 quiet isolated ipi")
        for i, e in enumerate(events):
            print("case", e.call.tag, e.call.row, e.match, e.key,
                  *(f"{v:.10f}" for v in (np.expm1(y[i]), np.expm1(ref[i]), np.expm1(pred[i]),
                                         error[i], error[i]-saved[i])),
                  int(e.quiet), int(e.isolated), e.pulse)

    for label, k in pop.items():
        if not k.any():
            print(label, "no forecasts")
            continue
        base, delta = average(error, k), average(saved, k)
        print(label, "n", k.sum(), "REC", len({e.call.rec for i,e in enumerate(events) if k[i]}),
              "orders", dict(Counter(e.key for i,e in enumerate(events) if k[i])),
              "wins", (saved[k]>0).sum(), "ties", (saved[k]==0).sum())
        print(label, "repeat, baseline, cue, saving, %", np.round(
            [average(last, k), base, base-delta, delta, 100*delta/base], 8))
        print(label, "MAE degrees", np.round([average(abs(np.expm1(z)-np.expm1(y)), k)
                                               for z in (ref, pred)], 6))
        d = [saved[tags == day].mean() for day in days if (k & (tags == day)).any()]
        flips = np.array(list(product([-1, 1], repeat=len(d)))) @ d
        print(label, "sign flips >= observed", sum(flips >= sum(d)-1e-12), "/", len(flips))

    def gains(title, gain, mask=None):
        for group, take in pop.items():
            k = take if mask is None else take & mask
            print(title, group, k.sum(), len(set(tags[k])), f"{average(gain, k):+.8f}")

    for name in ("isolated", "quiet", "pulse"):
        gains(name, saved, np.array([bool(getattr(e, name)) for e in events]))
    gains("pulse-available", saved, np.array([e.pulse is not None for e in events]))
    for tag in days:
        if tag in DEV:
            b, _ = folds(x, y, drop=tag)
            u, _ = folds(x, y, cue, drop=tag)
            gains("omit " + tag, (b-y)**2 - (u-y)**2, tags != tag)
    reverse = np.array([weights[e.reverse] for e in events])
    rev, _ = folds(x, y, reverse)
    gains("reverse", error - (rev-y)**2)
    for s in (-1, 1):
        h, v = inputs(s)
        valid = np.isfinite(v)
        if not valid[dev].all():
            raise ValueError("Incomplete shifted training windows")
        b, _ = folds(h, v)
        u, _ = folds(h, v, cue)
        gains(f"clock {s}", (b-v)**2 - (u-v)**2, valid)

    # Negative time control. Keep the acoustic inputs fixed and move only
    # the sensor histories and outcome, just as in the other clock checks.
    early_x, early_y = inputs(-10)
    early_base, _ = folds(early_x, early_y)
    early_cue, _ = folds(early_x, early_y, cue)
    early_error = (early_base-early_y)**2
    before = early_error - (early_cue-early_y)**2
    gains("clock -10", before)
    _, coef = ridge(np.column_stack((early_x, cue)), early_y, dev, ~dev)
    print("earlier slope", round(coef, 8))
    for tag in days:
        k = tags == tag
        print("earlier", tag, "context, cue, saving",
              np.round([early_error[k].mean(), (early_error-before)[k].mean(), before[k].mean()], 8))
    for stratified in (False, True):
        groups = defaultdict(list)
        for i, e in enumerate(events):
            groups[e.call.tag, e.call.rec, stratified and e.key != "-"].append(i)
        blocks = [ii for ii in groups.values() if len(set(cue[ii])) > 1]
        rng = np.random.default_rng(329)
        null = defaultdict(list)
        shifts = [rng.integers(len(ii), size=999) for ii in blocks]
        for j in range(999):
            shuffled = cue.copy()
            for ii, shifts_i in zip(blocks, shifts):
                shuffled[ii] = np.roll(cue[ii], shifts_i[j])
            u, _ = folds(x, y, shuffled)
            z, _ = folds(early_x, early_y, shuffled)
            for label, k in pop.items():
                null[label].append(average(error-(u-y)**2, k))
                null["prior "+label].append(average(early_error-(z-early_y)**2, k))
        for label, k in pop.items():
            moved = [i for ii in blocks for i in ii if k[i]]
            for key, gain in ((label, saved), ("prior "+label, before)):
                ge = sum(np.array(null[key]) >= average(gain, k)-1e-12)
                print("rotate", "resolved" if stratified else "all", key, "movable", len(moved),
                      "mean", round(np.mean(null[key]), 8), "upper", (1+ge)/1000)

    # Development diagnostics only. No choices here affect the later forecasts.
    for multiplier in (1.5, 1.2):
        artificial = y + dev * (cue == max(weights.values())) * np.log(multiplier)
        b, _ = folds(x, artificial)
        u, _ = folds(x, artificial, cue)
        base = average((b-artificial)**2, dev)
        print("injected", multiplier, "dev", np.round([base, average((u-artificial)**2, dev)], 8))

    unusual = dev & np.array([e.key not in ("12", "-") for e in events])
    print("other resolved orders", unusual.sum(), "wins", sum(saved[unusual] > 0),
          "gain", round(average(saved, unusual), 8))
    resolved = x[:, -1]
    for name, feature in [("duplicate", resolved), ("contrast", cue - weights["12"] * resolved)]:
        u, _ = folds(x, y, feature)
        print(name, "dev", round(average(error-(u-y)**2, dev), 8))

    h, v = early_x, early_y
    for tag in DEV:
        k = dev & (tags != tag)
        b, _ = folds(h, v, drop=tag)
        u, _ = folds(h, v, cue, drop=tag)
        print("earlier refit without", tag, round(average((b-v)**2 - (u-v)**2, k), 8))
    # Contribution to the original mean. Do not refit or reweight until deletion.
    rec = np.array([e.call.rec for e in events])
    totals = Counter(tags)
    contribution = Counter()
    for i in np.flatnonzero(dev):
        contribution[rec[i]] += before[i]/(len(DEV)*totals[tags[i]])
    leader, amount = contribution.most_common(1)[0]
    clear = dev & np.array([e.prior_free for e in events])
    print("earlier top REC, contribution and gain without", leader, round(amount, 8),
          round(average(before, dev & (rec != leader)), 8))
    print("earlier no marked start", clear.sum(), len(set(tags[clear])), round(average(before, clear), 8))
    if later:
        transfer_check(x, y, dev, pop["transfer"], rec, cue, error, saved)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true", help="print inputs' row locators and errors")
    parser.add_argument("--later", action="store_true", help="include separate transfer and spent checks")
    parser.add_argument("--regional-only", action="store_true", help="use only the four regional tables")
    args = parser.parse_args()
    weights = regional(args.root, args.details)
    if not args.regional_only:
        tags = list(DEV) + ([EXTRA] + SPENT if args.later else [])
        evaluate(select(args.root, tags, args.details), weights, args.later, args.details)


if __name__ == "__main__":
    main()
