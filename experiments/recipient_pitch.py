"""T01. Forecast five-second pitch change from S01 and S06 v2. See recipient-pitch-plan.md."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate, product
from pathlib import Path

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
# Integer 100 ns ticks preserve the CSV precision at the cutoffs.
SEC = 10_000_000
MS = SEC // 1000
# Suspected release times in seconds from W02 (dive.py).
FLAGS = {"sw061b": 26830, "sw078a": 35600, "sw085a": 34260, "sw090b": 32485,
         "sw106a": 30655, "sw106b": 32175, "sw114b": 23390,
         "sw119a": 33470, "sw119b": 31620}
DATES = {"106": "2014-04-16", "114": "2014-04-24", "119": "2014-04-29",
         "061": "2015-03-02", "078": "2015-03-19", "085": "2015-03-26",
         "090": "2015-03-31"}


def verified(root):
    files = {}
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        if name != "S01/sperm-whale-dialogues.csv" and not name.startswith("S06/"):
            continue
        path = root / name
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(f"Checksum mismatch for {name}")
        files["csv" if name.startswith("S01/") else "sw" + path.name[5:9]] = path
    if len(files) != 13:
        raise ValueError("Expected the launch dialogue CSV and 12 sensor files")
    return files


@dataclass(frozen=True)
class Call:
    row: int
    wearer: bool
    start: int
    gaps: tuple

    @property
    def marks(self):
        return tuple(accumulate(self.gaps, initial=self.start))


def ticks(s):
    x = Decimal(s) * SEC
    if x != int(x):
        raise ValueError("Timing precision changed")
    return int(x)


def dialogues(files):
    tags = defaultdict(list)
    with files["csv"].open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            tag = r["REC"][:6]
            if tag not in files:
                continue
            gaps = tuple(ticks(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"])))
            if any(g <= 0 for g in gaps):
                raise ValueError(f"Non-increasing marks at row {i}")
            tags[tag].append(Call(i, r["Whale"] == "1", ticks(r["TsTo"]), gaps))
    return {k: sorted(v, key=lambda c: (c.start, c.row)) for k, v in tags.items()}


def ambiguity(c, nearby):
    """Inspect only marks through the decision. Include collisions within a row."""
    end = c.start + SEC
    others = [a for a in nearby if a.row != c.row and a.start <= end]
    if any(abs(a.start - c.start) <= 100 * MS for a in others):
        return "start", False
    if any(c.start - SEC <= a.start < c.start and len(a.gaps) >= 4
           and a.marks[4] <= end and all(abs(x-y) <= 2 * MS
                                       for x, y in zip(a.gaps[:4], c.gaps[:4]))
           for a in others):
        return "echo", False
    other_marks = [m for a in others for m in a.marks if c.start - 2 * MS <= m <= end]
    own = [m for m in c.marks if m <= end]
    if (any(g <= 2 * MS for g in c.gaps[:min(5, len(own)-1)])
            or any(abs(m-t) <= 2 * MS for m in other_marks for t in own[:5])):
        return "collision", False
    return None, any(m >= c.start for m in other_marks)


def sensors(tag, file):
    raw = loadmat(file, squeeze_me=True, variable_names=["fs", "pitch", "p"])
    if raw["fs"] != 10 or raw["pitch"].shape != raw["p"].shape or raw["p"].ndim != 1:
        raise ValueError(f"Unexpected sensor layout for {tag}")
    stop = (FLAGS[tag] - 30) * 10 if tag in FLAGS else len(raw["p"])
    return np.column_stack((raw["p"], np.degrees(raw["pitch"])))[:stop]


def example(window, calls, start, shift):
    """Matrices are depth in m, pitch in degrees. Offset zero is window[200]."""
    j = 200 + 10 * shift
    med = np.median(window[j-99:j+1].reshape(10, 10, 2), axis=1)
    d, p = med[-1]
    dd, dp = med[-1] - med[-6]
    past = [c for c in calls if start + (shift-10)*SEC <= c.start < start + shift*SEC]
    own = sum(c.wearer for c in past)
    x = (d, p, dd, dp, min(med[-6:, 1]), np.mean(med[:, 0] <= 10), own, len(past)-own)
    return x, p - np.median(window[j+41:j+51, 1])


@dataclass(frozen=True)
class Event:
    date: str
    tag: str
    row: int
    when: int
    fast: bool
    interleaved: bool
    now: tuple
    earlier: tuple


def screen(tag, calls, trace, offset=0, skip_interleaved=False):
    events, counts = [], Counter()
    last = -6 * SEC
    if any(sum(c.gaps) >= 19*SEC for c in calls):
        raise ValueError("Check the 20-second lookback")
    for c in calls:
        if c.wearer:
            continue
        decision = c.start + SEC
        if len(c.gaps) < 4 or c.marks[4] > decision:
            counts["prefix"] += 1
            continue
        # Do not truncate a long earlier call that extends into this opening.
        nearby = [a for a in calls if a.start <= decision and
                  a.start >= c.start - 20 * SEC]
        reason, interleaved = ambiguity(c, nearby)
        if reason:
            counts[reason] += 1
            continue
        if interleaved and skip_interleaved:
            counts["interleaved"] += 1
            continue
        i = decision * 10 // SEC + offset
        if i < 200 or i+50 >= len(trace):
            counts["coverage"] += 1
            continue
        w = trace[i-200:i+51]
        if not np.isfinite(w).all():
            counts["nonfinite"] += 1
            continue
        now = example(w, nearby, c.start, 0)
        depth, _, dd, dp, low = now[0][:5]
        if not 0 <= depth <= 20:
            counts["depth"] += 1
        elif low <= -10 or dd >= 1.5 or dp <= -5:
            counts["moving"] += 1
        elif decision - last < 6 * SEC:
            counts["spacing"] += 1
        else:
            last = decision
            events.append(Event(DATES[tag[2:5]], tag, c.row, decision,
                                sum(c.gaps[:4]) < SEC // 2, interleaved,
                                now, example(w, nearby, c.start, -10)))
            counts["kept"] += 1
    return events, counts


def select(data, alternate=False):
    events, total = [], Counter()
    print("tag starts clicks wearer nonfocal prefix start echo collision coverage "
          "nonfinite depth moving spacing kept")
    for day in DATES:
        tag = sorted(k for k in data if k[2:5] == day)[-1 if alternate else 0]
        calls, selected, counts = data[tag]
        n = sum(c.wearer for c in calls)
        print(tag, len(calls), sum(len(c.gaps)+1 for c in calls), n, len(calls)-n,
              *(counts[k] for k in ("prefix", "start", "echo", "collision", "coverage",
                                    "nonfinite", "depth", "moving", "spacing", "kept")))
        assert counts.total() == len(calls) - n
        events.extend(selected)
        total.update(counts)
    print("nonfocal", total.total(), dict(total))
    return events


def predict(x, y, train):
    avg, sd = x[train].mean(0), x[train].std(0)
    sd[sd == 0] = 1
    z = (x - avg) / sd
    a = z[train]
    intercept = y[train].mean()
    beta = np.linalg.solve(a.T @ a + 10 * np.eye(a.shape[1]), a.T @ (y[train]-intercept))
    return intercept + z[~train] @ beta, beta[-1] / sd[-1]


def score(x, y, dates, fast):
    pred = np.zeros((len(y), 3))  # first column predicts no change
    by_day = {}
    for day in np.unique(dates):
        test = dates == day
        pred[test, 1], _ = predict(x, y, ~test)
        pred[test, 2], slope = predict(np.column_stack((x, fast)), y, ~test)
        by_day[day] = (np.abs(pred[test]-y[test, None]).mean(0), slope)
    return np.mean([s for s, _ in by_day.values()], axis=0), by_day, pred


def rotations(events, x, y, dates, fast, gain):
    bins = defaultdict(list)
    for i, e in enumerate(events):
        bins[e.tag, e.when // (120 * SEC)].append(i)
    groups = [v for v in bins.values() if np.ptp(fast[v])]
    rng = np.random.default_rng(20261220)
    null, changed = [], []

    def shifted(steps):
        f = fast.copy()
        for g, n in zip(groups, steps):
            f[g] = np.roll(fast[g], n)
        err, _, _ = score(x, y, dates, f)
        return err[1] - err[2], np.sum(f != fast)

    for _ in range(999):
        value, n = shifted(rng.integers(len(g)) for g in groups)
        null.append(value)
        changed.append(n)
    tail = (1 + sum(v >= gain-1e-12 for v in null)) / 1000
    print(f"mixed bins {len(groups)}/{len(bins)} movable {sum(map(len, groups))} "
          f"mean changed {np.mean(changed):.2f} null gain {np.mean(null):+.6f} tail {tail:.3f}")

    # Post-hoc arithmetic check on the same bins. Include the observed assignment.
    exact = [shifted(steps)[0] for steps in product(*(range(len(g)) for g in groups))]
    print(f"all shifts {sum(v >= gain-1e-12 for v in exact)}/{len(exact)} "
          f"mean gain {np.mean(exact):+.6f}")


def report(label, events, backwards=False, details=False):
    print("\n" + label, "n", len(events), "interleaved", sum(e.interleaved for e in events))
    dates = np.array([e.date for e in events])
    fast = np.array([int(e.fast) for e in events])
    if len(set(dates)) < 3:
        print("Insufficient dates for refitted checks")
        return
    x, y = map(np.asarray, zip(*(e.earlier if backwards else e.now for e in events)))
    err, parts, pred = score(x, y, dates, fast)
    diff = np.abs(pred[:, 1]-y) - np.abs(pred[:, 2]-y)

    def down(index, tempo):
        values = y[index & (fast == tempo)]
        return f"{sum(values > 0)}/{len(values)}"

    print("date fast_down slower_down zero_MAE history_MAE tempo_MAE gain fast_coef delete_gain")
    for d, (s, beta) in parts.items():
        keep = dates != d
        leave = score(x[keep], y[keep], dates[keep], fast[keep])[0]
        print(d, down(~keep, 1), down(~keep, 0), *(f"{v:.6f}" for v in s),
              f"{s[1]-s[2]:+.6f} {beta:+.6f} {leave[1]-leave[2]:+.6f}")
    gain = err[1]-err[2]
    print("all", down(True, 1), down(True, 0), *(f"{v:.6f}" for v in err),
          f"{gain:+.6f} worse {sum(diff < 0)} better {sum(diff > 0)}")
    if label == "primary" or label.startswith("sample offset"):
        rotations(events, x, y, dates, fast, gain)
    if label == "primary":
        before, after = x[:, 1], x[:, 1]-y
        print("of lower endpoints: initially down", sum((y > 0) & (before < 0)),
              "still up", sum((y > 0) & (after > 0)),
              "up to down", sum((before >= 0) & (after < 0)))
    if details:
        print("tag,row,fast,interleaved,rotation,history,tempo,history_error,tempo_error,"
              "miss,pitch_at_start,pitch_at_end")
        for i, e in enumerate(events):
            a, b = pred[i, 1:]
            print(f"{e.tag},{e.row},{int(e.fast)},{int(e.interleaved)},{y[i]:.8f},"
                  f"{a:.8f},{b:.8f},{abs(y[i]-a):.8f},{abs(y[i]-b):.8f},{int(diff[i]<0)},"
                  f"{x[i, 1]:.8f},{x[i, 1]-y[i]:.8f}")


def audit(events, by_tag, roles, details):
    """Annotation diagnostics only. Never use another tag's future for eligibility."""
    calls = {a.row: a for rows in by_tag.values() for a in rows}
    wearer_overlap = []
    for e in events:
        c = calls[e.row]
        if any(a.wearer and any(c.start <= t <= e.when for t in a.marks)
               for a in by_tag[e.tag]):
            wearer_overlap.append(e.row)
        for tag, rows in by_tag.items():
            if tag == e.tag or tag[2:5] != e.tag[2:5]:
                continue
            for a in rows:
                if len(a.gaps) >= 4 and all(abs(x-y) <= 2*MS
                                             for x, y in zip(c.gaps[:4], a.gaps[:4])):
                    print("cross-tag prefix", e.row, a.row, "other wearer", a.wearer,
                          "start offset (s)", (a.start-c.start)/SEC)
    print("overlap with wearer", len(wearer_overlap), wearer_overlap)
    if roles is None:
        return
    expected = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    if hashlib.sha256(roles.read_bytes()).hexdigest() != expected:
        raise ValueError("Expected the pinned Assayag table")
    with roles.open(encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["Tag"] in by_tag]
    groups = defaultdict(list)
    for e in events:
        c = calls[e.row]
        matches = [r for r in rows if r["Tag"] == e.tag
                   and abs(float(r["TsTo"]) - c.start/SEC) <= .002
                   and float(r["nClicks"]) >= 5
                   and all(abs(float(r[f"ICI{k}"])-g/SEC) <= .002
                           for k, g in enumerate(c.gaps[:4], 1))]
        if len(matches) != 1:
            label = "multiple" if matches else "absent"
        else:
            flag = matches[0]["Focal"]
            label = {"0.0": "nonfocal", "1.0": "wearer"}.get(flag, "unclear")
        groups[label].append(e)
    for name in ("nonfocal", "wearer", "absent", "multiple", "unclear"):
        print("role check", name, len(groups[name]), [e.row for e in groups[name]])
    if 0 < len(groups["nonfocal"]) < len(events):
        report("nonfocal match only", groups["nonfocal"], details=details)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="parent of S01/ and S06/")
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--roles", type=Path, help="optional Assayag CSV for the role check")
    args = parser.parse_args()
    files = verified(args.root)
    data = {}
    checks = defaultdict(list)
    calls_by_tag = dialogues(files)
    for day in DATES:
        tags = sorted(k for k in calls_by_tag if k[2:5] == day)
        for tag in tags:
            calls = calls_by_tag[tag]
            trace = sensors(tag, files[tag])
            data[tag] = (calls, *screen(tag, calls, trace))
            if tag == tags[0]:
                for shift in (-1, 1):
                    checks[f"sample offset {shift:+d}"].extend(screen(tag, calls, trace, shift)[0])
                clean, _ = screen(tag, calls, trace, skip_interleaved=True)
                checks["no interleaving before spacing"].extend(clean)
    primary = select(data)
    report("primary", primary, details=args.details)
    report("no interleaving", [e for e in primary if not e.interleaved], details=args.details)
    report("backwards", primary, backwards=True, details=args.details)
    print("\nAlternate tag screen")
    report("alternate", select(data, True), details=args.details)
    for label, subset in checks.items():
        report(label, subset, details=args.details)
    audit(primary, calls_by_tag, args.roles, args.details)


if __name__ == "__main__":
    main()
