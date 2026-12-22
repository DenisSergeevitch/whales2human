"""T-392. Reconstruct the published comparison, then forecast on a different clock."""

import argparse
import csv
import hashlib
import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate, groupby
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.special import expit

DEV = "106a 114b 119b 061b 078a 085a 090b".split()
SPENT = "091a 097a 100a 115b 133b 134a".split()
EXTRA = ["103a"]
S = 10_000_000  # ticks per second in S01
DIALOGUE = "S01/sperm-whale-dialogues.csv"
RETAG = "S14/dswp-2014-2016-retagged-maor-2025.csv"
FLAGS = "S01/ornaments.p"
HASH = {FLAGS: "8e37ba3e6ee9938286cc255be0a5fd07067fd8aa4b0393c8978e9968c1655f1d"}
for manifest in ("inputs.sha256", "recipient-pace.sha256"):
    for line in (Path(__file__).resolve().parents[1] / manifest).read_text().splitlines():
        digest, name = line.split()
        HASH[name] = digest


def checked(root, name):
    path = root / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASH[name]:
        raise ValueError(f"Unexpected bytes in {name}")
    return path


@dataclass(frozen=True)
class Call:
    row: int
    rec: str
    role: int
    t: int
    gaps: tuple

    @property
    def tag(self):
        return self.rec[2:6]

    @property
    def clicks(self):
        return tuple(accumulate(self.gaps, initial=self.t))

    @property
    def n(self):
        return len(self.gaps) + 1


def ticks(value):
    return round(Decimal(value) * S)


def read_calls(path):
    unavailable = Counter()
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            gaps = tuple(ticks(r.get(f"ICI{k}") or "0") for k in range(1, int(r["nClicks"])))
            if any(g <= 0 for g in gaps) or r.get("Focal") == "":
                # Only optional corroboration rows may be unavailable.
                if "Focal" not in r or r["REC"][2:6] in EXTRA:
                    raise ValueError(f"Invalid gap or missing assignment at row {i}")
                unavailable["focal" if not r["Focal"] else "gaps"] += 1
                continue
            role = int(r["Whale"])
            if r.get("Focal") and (float(r["Focal"]) == 1) != (role == 1):
                raise ValueError(f"Conflicting focal assignment at row {i}")
            yield Call(i, r["REC"], role, ticks(r["TsTo"]), gaps)
    if unavailable:
        print("S19A unavailable for corroboration", dict(unavailable))


def flags_from_bytes(path):
    # Only literal 0/1 bytes in four batches in this exact pinned file.
    # No deserialization and no notebook execution.
    raw = path.read_bytes()
    if not re.fullmatch(rb"\x80\x03\x5dq\x00(?:\((?:K[\x00\x01]){1000}e){3}"
                        rb"\((?:K[\x00\x01]){840}e\.", raw):
        raise ValueError("Unexpected flag format")
    return [int(b[0]) for b in re.findall(rb"K([\x00\x01])", raw)]


def reference(a, book, nearest=False, same_rec=False, any_role=False):
    """Does a one-shorter reference exist? P = past, F = future, PF = both."""
    others = [x for x in book if (any_role or x.role == a.role)
              and (not same_rec or x.rec == a.rec) and 0 < abs(x.t - a.t) <= 10*S]
    found = ""
    for direction, mark in [(-1, "P"), (1, "F")]:
        side = [x for x in others if direction * (x.t - a.t) > 0]
        if nearest and side:
            side = [min(side, key=lambda x: abs(x.t - a.t))]
        if any(x.n == a.n - 1 for x in side):
            found += mark
    return found or "-"


def replay(calls, flags, rows):
    """Sharma et al. notebook cells 32–37, including their end-exclusive slices."""
    assert len(calls) == len(flags)
    books = defaultdict(list)
    blocks = []
    for a in calls:
        books[a.tag].append(a)
        if not blocks or a.tag != last.tag or a.t - last.t >= 12*S:
            blocks.append([])
        blocks[-1].append(a)
        last = a

    counts = defaultdict(Counter)
    print("replay", len(calls), "codas", sum(a.n for a in calls), "clicks",
          len(books), "tags", len(blocks), "blocks", sum(flags), "flags")
    for block in blocks:
        size = len(block)
        paired = [False] * size
        for j in range(1, size):
            if not paired[j-1] and block[j].t - block[j-1].t < 2*S:
                paired[j-1] = paired[j] = True
        mask = [flags[a.row-2] for a in block]
        for j, a in enumerate(block):
            nearby = mask[max(0, j-4):min(size-1, j+4)]
            if block[-1].t == block[0].t or (not mask[j] and (not nearby or any(nearby))):
                continue
            k = next((i for i in range(j+1, min(size-1, j+5))
                      if paired[i] != paired[j]), None)
            changed = block[k] if k is not None else None
            event = "end" if j == size-1 else "none"
            if changed:
                event = "same" if changed.role == a.role else "other"
            keys = ["flag" if mask[j] else "comparison"]
            if mask[j]:
                book = books[a.tag]
                refs = [reference(a, book, **kw) for kw in
                        ({}, {"nearest": True}, {"same_rec": True}, {"any_role": True})]
                keys += [f"{name} {value}" for name, value in
                         zip(("any", "nearest", "REC", "pooled"), refs)]
                keys.append(a.tag)
                if rows:
                    print("flag", a.row, a.tag, *refs, event, changed.row if changed else "-",
                          (changed.t - a.clicks[-1])/S if changed else "-")
            for key in keys:
                counts[key][event] += 1
                if changed and event == "other":
                    counts[key]["early"] += changed.t <= a.clicks[-1]
                    counts[key]["wearer"] += changed.role == 1 and changed.t > a.clicks[-1]
    print("group | changes total end same other other_by_final wearer_after")
    for key, c in counts.items():
        changes = c["end"] + c["same"] + c["other"]
        print(key, "|", changes, changes + c["none"], c["end"], c["same"],
              c["other"], c["early"], c["wearer"])
    assert [(counts[k]["none"], sum(counts[k][s] for s in ("end", "same", "other")))
            for k in ("flag", "comparison")] == [(57, 93), (1461, 1524)]


# Selection is local to one receiver. Other views only veto disputed credits.
RELEASE = dict(zip(DEV, (30655, 23390, 31620, 26830, 35600, 34260, 32485)))
WAIT = 4*S//10
DELTA = math.log(1.56)


def conflicts(calls):
    by_key = defaultdict(list)
    for c in calls:
        if c.role == 1:
            by_key[c.tag[:3], c.n].append(c)
    return {a.row for group in by_key.values() for a in group
            if any(a.tag != b.tag and all(abs(x-y) <= S//500
                   for x, y in zip(a.gaps, b.gaps)) for b in group)}


def sensors(root, tag):
    name, = [s for s in HASH if s.startswith("S06/") and f"_{tag}prh" in s]
    data = loadmat(checked(root, name), variable_names=["fs", "p", "pitch", "A"],
                   squeeze_me=True)
    hz2 = int(2 * data["fs"])
    assert hz2 in (20, 25) and data["A"].shape == (len(data["p"]), 3)
    x = np.column_stack((data["p"], data["pitch"], data["A"])).astype(float)
    if tag in RELEASE:
        x = x[:(RELEASE[tag]-30)*hz2//2]

    def before(t):
        first, last = ((t-lag*S)*hz2//(2*S) for lag in (6, 1))
        width = hz2//4
        if first < width or last >= len(x) or not np.isfinite(x[first+1-width:last+1]).all():
            return None
        old, now = (np.median(x[i+1-width:i+1, :2], axis=0) for i in (first, last))
        diff = np.diff(x[first:last+1, 2:], axis=0)
        activity = np.sqrt(np.mean(np.sum(diff**2, axis=1)))
        return [*now, *(now-old), math.log(max(1e-8, activity))]

    return before


@dataclass
class Trial:
    a: Call
    previous: Call
    b: Call
    cutoff: int
    prior: int
    extended: int
    flip: int
    own: list
    context: list
    checks: tuple


def decide(a, series, before):
    """Use only the prefix through click n + WAIT. No label or next start enters."""
    past = [x for x in series if a.t-10*S <= x.t < a.t]
    prev = [x for x in past if x.role == a.role]
    if not prev or prev[-1].t > a.t-2*S:
        return "reference"
    p = prev[-1]
    ref = [s for s in p.clicks if s < a.t]
    n = len(ref)
    if n < 3 or a.t-ref[-1] < WAIT:
        return "short_or_close"
    b = [x for x in past if x.role == 1]
    if not b:
        return "no_prior_B"
    opening = [s for s in a.clicks if s <= a.t+135*S//100]
    if len(opening) < n:
        return "no_landmark"
    nth = opening[n-1]
    cutoff = nth + WAIT
    onsets = [x for x in series if x != a and a.t <= x.t <= cutoff]
    if any(x.role == 1 and x.t <= nth for x in onsets):
        return "B_by_n"
    if any(x.role == 1 for x in onsets):
        return "B_wait"
    if any(x.role == a.role for x in onsets):
        return "new_A"
    marks = [s for s in a.clicks if s <= cutoff]
    if any(abs(u-v) <= S//500 for x in series if x != a and x.t <= cutoff
           for u in x.clicks if a.t-S//500 <= u <= cutoff for v in marks):
        return "collision"
    motion = before(a.t)
    if motion is None:
        return "motion"
    prior = int(any(p.t <= x.t < p.t+2*S for x in b))
    gap = (b[-1].t-b[-2].t)/S if len(b) >= 2 else 10
    span = (nth-a.t)/S
    own = motion + [len(b), (a.t-b[-1].t)/S, gap, int(len(b) == 1), prior, span]
    more = [len(past)-len(b), len(prev), (a.t-p.t)/S, n, a.gaps[0]/S,
            a.gaps[n-2]/S, span - (ref[-1]-p.t)/S]
    return p, b, cutoff, prior, int(len(marks) > n), own, own + more


def check_clock(a, series, before, result):
    """Rebuild the decision after erasing all clicks and onsets after the cutoff."""
    end = result[2]
    censored = [Call(c.row, c.rec, c.role, c.t,
                     tuple(g for g, t in zip(c.gaps, c.clicks[1:]) if t <= end))
                for c in series if c.t <= end]
    cue = next(c for c in censored if c.row == a.row)
    repeat = decide(cue, censored, before)

    def signature(r):
        if isinstance(r, str):
            return r
        p, receivers, *features = r
        return p.row, [c.row for c in receivers], features

    if signature(repeat) != signature(result):
        raise ValueError(f"Decision changed after censoring at row {a.row}")


def select(calls, disputed, corroborated, before, rows):
    trials, count = [], Counter()
    for rec, block in groupby(sorted(calls, key=lambda a: (a.rec, a.t)), key=lambda a: a.rec):
        series = list(block)
        lock = -1
        for a in series:
            if a.role == 1:
                continue
            if a.t < lock:
                count["locked"] += 1
                continue
            result = decide(a, series, before)
            if isinstance(result, str):
                count[result] += 1
                continue
            check_clock(a, series, before, result)
            p, history, t, prior, ext, own, context = result
            b = next((x for x in series if x.role == 1 and t < x.t <= a.t+10*S), None)
            lock = b.t if b else a.t+10*S
            if b is None or any(x.row in disputed for x in history + [b]):
                reason = "unknown" if b is None else "disputed"
                count[reason] += 1
                if rows:
                    print("withhold", a.tag, p.row, a.row, b.row if b else "-", ext, reason)
                continue
            flip = int((b.t < a.t+2*S) != prior)
            checks = (history[-1].t >= p.t,
                      all(x.row in corroborated for x in [a, p, *history, b]),
                      b.t-t >= S//10, any(x.clicks[-1] >= t for x in history))
            trials.append(Trial(a, p, b, t, prior, ext, flip, own, context, checks))
            count["scored"] += 1
    assert sum(count.values()) == sum(a.role != 1 for a in calls)
    assert len({r.b.row for r in trials}) == len(trials)
    print("screen", calls[0].tag, "REC", len({a.rec for a in calls}), "calls", len(calls),
          "clicks", sum(a.n for a in calls), "A", sum(count.values()), dict(count))
    return sorted(trials, key=lambda r: r.a.t)


def fit(train, test, features, outcome):
    """Newton iteration on train only, one unit of ridge on slopes."""
    x = np.asarray([getattr(t, features) for t in train])
    y = np.array([getattr(t, outcome) for t in train])
    if len(set(y)) != 2:
        raise ValueError(f"No training contrast for {outcome}")
    scale = x.std(axis=0)
    active = scale > 1e-10
    mean, std = x.mean(axis=0)[active], scale[active]

    def design(z):
        return np.column_stack((np.ones(len(z)), (z[:, active]-mean)/std))

    X = design(x)
    w = np.zeros(X.shape[1])
    ridge = np.eye(len(w))
    ridge[0, 0] = 0
    for _ in range(80):
        p = expit(X @ w)
        h = (X.T * (p*(1-p))) @ X + ridge
        step = np.linalg.solve(h, X.T @ (p-y) + ridge @ w)
        w -= step
        if np.max(abs(step)) < 1e-10:
            return design(np.asarray([getattr(t, features) for t in test])) @ w
    raise ArithmeticError("Fit did not converge")


def forecast(train, test):
    own = fit(train, test, "own", "flip")
    both = fit(train, test, "context", "flip")
    expected = expit(fit(train, test, "context", "extended"))
    return np.column_stack((own, both, expected))


def held_out(days, training, tests):
    out = {}
    for tag in tests:
        if days[tag]:
            train = [r for t in training if t != tag for r in days[t]]
            out[tag] = forecast(train, days[tag])
    return out


def loss(logit, y):
    return np.logaddexp(0, logit) - y*logit


def evaluate(days, predictions, rows=False, verbose=True):
    results = []
    rng = np.random.default_rng(392)
    shifts = []
    sensitivity = defaultdict(list)
    for tag, fit_values in predictions.items():
        samples = days[tag]
        own, base, q = fit_values.T
        cue = np.array([t.extended for t in samples])
        y = np.array([t.flip for t in samples])
        residual = cue - q
        changed = base + DELTA*residual
        savings = loss(base, y) - loss(changed, y)
        totals = [np.mean(loss(m, y)) for m in (own, base, changed)]
        results.append([*totals, np.mean(savings), np.mean((y-expit(base))*residual)])
        if not verbose:
            continue
        print("score", tag, len(samples), "REC", len({t.a.rec for t in samples}),
              "flips/extended", sum(y*cue), sum(cue), "flips/plain", sum(y*(1-cue)),
              len(cue)-sum(cue), "wins", sum(savings > 0),
              "own/context/update/gain/slope", fmt(results[-1]))
        if rows:
            for i, t in enumerate(samples):
                print("trial", tag, t.previous.row, t.a.row, t.b.row, t.cutoff/S,
                      (t.b.t-t.a.t)/S, t.prior, t.extended, t.flip,
                      *(f"{v:.16g}" for v in (expit(own[i]), expit(base[i]), q[i],
                                              expit(changed[i]), savings[i])),
                      "".join(str(int(v)) for v in t.checks))

        # Rotate residuals, preserving REC, specific A role and their cyclic order.
        groups = defaultdict(list)
        for i, t in enumerate(samples):
            groups[t.a.rec, t.a.role].append(i)
        rotated = np.empty((999, len(samples)))
        for ids in groups.values():
            k = rng.integers(len(ids), size=(999, 1))
            rotated[:, ids] = residual[ids][(np.arange(len(ids)) - k) % len(ids)]
        shifts.append(np.mean(loss(base, y) - loss(base + DELTA*rotated, y), axis=1))
        print("movable", tag, sum(len(v) for v in groups.values() if len(v)>1),
              "both cues", sum(len(v) for v in groups.values() if len(set(cue[v]))>1))
        past, source, margin, ongoing = np.asarray([t.checks for t in samples]).T
        for key, ok in {"past": past, "source": source, "margin": margin,
                        "ongoing": ongoing, "clear": ~ongoing, "all": past & source & margin & ~ongoing,
                        "prior prompt": np.array([bool(t.prior) for t in samples]),
                        "extensions": cue == 1}.items():
            if ok.any():
                sensitivity[key].append((sum(ok), sum(cue[ok]), np.mean(savings[ok])))
    if not results:
        print("no scores")
        return
    total = np.mean(results, axis=0)
    if not verbose:
        return total
    print("equal-date", fmt(total))
    if len(results) > 1:
        boot = rng.choice(np.array(results)[:, 3], (10000, len(results))).mean(axis=1)
        print("95% date range", fmt(np.quantile(boot, [.025, .975])))
    null = np.mean(shifts, axis=0)
    print("rotations >= gain", sum(null >= total[3] - 1e-13), "/999",
          "mean", fmt([np.mean(null)]))
    for k, v in sensitivity.items():
        n, e, gains = np.array(v).T
        print("check", k, len(v), int(sum(n)), int(sum(e)), fmt([np.mean(gains)]))


def fmt(values):
    return " ".join(f"{z:.9f}" for z in values)


def run(args, source):
    secondary = list(read_calls(checked(args.inputs, RETAG)))
    # S19A is an alternative annotation of the same recordings. Do not double-count.
    lookup = defaultdict(list)
    for x in secondary:
        lookup[x.rec, x.role == 1, x.n].append(x)
    agree = set()
    for a in source:
        if sum(abs(x.t-a.t) <= S//10000 and all(abs(u-v) <= S//10000
               for u, v in zip(x.gaps, a.gaps))
               for x in lookup[a.rec, a.role == 1, a.n]) == 1:
            agree.add(a.row)
    disputed = conflicts(source)
    days = {}
    for tag in DEV + ([] if args.development else SPENT + EXTRA):
        new = tag in EXTRA
        calls = [x for x in (secondary if new else source) if x.tag == tag]
        days[tag] = select(calls, set() if new else disputed, set() if new else agree,
                           sensors(args.inputs, tag), args.rows)
    print("DEVELOPMENT")
    evaluate(days, held_out(days, DEV, DEV), args.rows)
    for tag in DEV:
        keep = [t for t in DEV if t != tag]
        values = evaluate(days, held_out(days, keep, keep), verbose=False)
        print("drop", tag, fmt(values))
    if not args.development:
        for sample in [SPENT, EXTRA]:
            print("REPLAY", *sample)
            evaluate(days, held_out(days, DEV, sample), args.rows)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("inputs", type=Path)
    cli.add_argument("--rows", action="store_true")
    cli.add_argument("--labels-only", action="store_true")
    cli.add_argument("--development", action="store_true")
    args = cli.parse_args()
    source = list(read_calls(checked(args.inputs, DIALOGUE)))
    replay(source, flags_from_bytes(checked(args.inputs, FLAGS)), args.rows)
    if not args.labels_only:
        run(args, source)
