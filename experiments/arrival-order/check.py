"""Audit coda ending order from earlier shared starts. Python 3.11+, stdlib."""
import csv
import hashlib
import io
import itertools
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path
from statistics import median

TABLE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
PAIRS = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
DAYS = ("119", "078", "090", "091")
OMIT = ("", "119", "078", "090+091")
BUDGETS_MS = (0, 20, 100, 200, 500, 1000, 2500)


def load(path, digest):
    data = Path(path).read_bytes()
    if digest == PAIRS:
        data = data.replace(b"\r\n", b"\n")
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Input release changed: {path}")
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))


def number(s):
    try:
        return F(s)
    except (ValueError, ZeroDivisionError):
        return None


def marks(row):
    n, start = number(row["nClicks"]), number(row["TsTo"])
    if not n or n.denominator != 1 or not 3 <= n <= 41 or start is None:
        return ()
    gaps = [number(row[f"ICI{i}"]) for i in range(1, int(n))]
    if any(g is None or g < F(15, 1000) for g in gaps):
        return ()
    return tuple(itertools.accumulate(gaps, initial=start))


def panel(day, data, links):
    """Disposition of every link in the specified pair. R=a, S=b."""
    local, remote = "sw" + day + "a", "sw" + day + "b"
    candidates = [l for l in links if l["table"] == "S19A" and
                  (l["tag"], l["other_tag"]) == (local, remote)]
    degrees = Counter(int(l[k]) for l in candidates for k in ("line", "other_line"))
    start, rec = {}, defaultdict(list)
    for i, row in data.items():
        if row["Tag"] != local:
            continue
        t = number(row["TsTo"])
        if t is None or (day == "091" and t >= 6432):
            continue
        start[i] = t
        if row["REC"].strip():
            rec[row["REC"]].append(i)
    next_line, occupancy = {}, Counter()
    for indices in rec.values():
        order = sorted(indices, key=lambda i: (start[i], i))
        next_line.update(zip(order, order[1:]))
        occupancy.update((data[i]["REC"], start[i]) for i in order)

    losses = Counter()
    valid = []
    for l in candidates:
        i, j = int(l["line"]), int(l["other_line"])
        assert (data[i]["Tag"], data[j]["Tag"]) == (local, remote)
        x, y = marks(data[i]), marks(data[j])
        if day == "091" and x and x[-1] >= 6432:
            losses["clock-break"] += 1
        elif degrees[i] != 1 or degrees[j] != 1 or int(l["part"]):
            losses["ambiguous"] += 1
        elif not x or not y:
            losses["bad-marks"] += 1
        elif len(x) != len(y) or len(x) != int(l["together"]):
            losses["incomplete-match"] += 1
        else:
            valid.append((i, x, y))
    valid.sort(key=lambda a: (a[1][0], a[0]))
    anchors = valid[:4]
    losses["anchors"] += len(anchors)
    targets, local_checks = [], []
    for i, x, y in valid[4:]:
        b = next_line.get(i)
        if any(x[0] <= xx[-1] or y[0] <= yy[-1] for _, xx, yy in anchors):
            losses["anchor-overlap"] += 1
        elif b is None:
            losses["no-next"] += 1
        elif any(occupancy[data[t]["REC"], start[t]] > 1 for t in (i, b)):
            losses["tie"] += 1
        elif not 0 < start[b] - x[0] <= 5:
            losses["long-gap"] += 1
        else:
            roles = [number(data[t]["Whale"]) for t in (i, b)]
            if any(r is None or r <= 0 or r.denominator != 1 for r in roles):
                losses["invalid-role"] += 1
            elif roles[0] == roles[1]:
                losses["same-role"] += 1
            elif min(abs(t - start[b]) for t in x) <= F(1, 1000):
                losses["shared-mark"] += 1
            else:
                targets.append((y[-1], start[b], x[-1]))
                # Post hoc. Use the local onset and the remote click span.
                guess = x[0] + y[-1] - y[0]
                local_checks.append((abs(guess - x[-1]), abs(guess - start[b]),
                                     (guess - start[b]) * (x[-1] - start[b]) > 0))
    assert sum(losses.values()) + len(targets) == len(candidates)
    print(day, "links", len(candidates), "eligible", len(targets),
          "calibration=" + ("available" if len(anchors) == 4 else "too-few-anchors"),
          " ".join(f"{k}={n}" for k, n in sorted(losses.items())))
    return [(y[0], x[0] - y[0]) for _, x, y in anchors], targets, local_checks


def vertices(obs, width, rate):
    """Intersections of b = delta +/- width - k*t and the two rate caps."""
    edges = [(t, d + sign * width) for t, d in obs for sign in (-1, 1)]
    possible = [(k, v - k*t) for k in (-rate, rate) for t, v in edges]
    for (t, v), (s, u) in itertools.combinations(edges, 2):
        if t != s:
            k = (v - u) / (t - s)
            possible.append((k, v - k*t))
    return {(k, b) for k, b in possible if abs(k) <= rate and
            all(abs(b + k*t - d) <= width for t, d in obs)}


def eliminate(obs, width, rate):
    """All lower offset limits must be <= all upper limits."""
    lo, hi = -rate, rate
    for (t, d), (s, u) in itertools.product(obs, repeat=2):
        rhs = u - d + 2*width
        if s > t:
            hi = min(hi, rhs / (s - t))
        elif s < t:
            lo = max(lo, rhs / (s - t))
        elif rhs < 0:
            return None
    if lo > hi:
        return None
    # For extrapolation, both extrema of the predicted time are
    # nondecreasing in rate, since target time exceeds every anchor.
    return lo, hi


def score(anchors, targets, ms, ppm):
    out = Counter(n=len(targets))
    if len(anchors) < 4:
        assert not targets
        return out
    zero = anchors[0][0]
    obs = [(t-zero, d) for t, d in anchors]
    w, rate = F(ms+5, 1000), F(ppm, 1_000_000)
    corners = vertices(obs, w, rate)
    rates = eliminate(obs, w, rate)
    assert bool(corners) == (rates is not None)
    mid = median(d for _, d in anchors)
    for remote_end, onset, hidden in targets:
        assert hidden != onset
        out["direct-early"] += hidden < onset
        point = remote_end + mid
        out["point-ties"] += point == onset
        out["point-wrong"] += (point-onset)*(hidden-onset) < 0
        if not corners:
            out["infeasible"] += 1
            continue
        z = remote_end - zero
        assert z > max(t for t, _ in obs)
        times = [remote_end + b + k*z for k, b in corners]
        low, high = min(times)-w, max(times)+w
        r, s = rates
        assert low == remote_end + max(d + r*(z-t) for t, d in obs) - 2*w
        assert high == remote_end + min(d + s*(z-t) for t, d in obs) + 2*w
        out["early"] += high < onset
        out["late"] += low > onset
        out["overlap"] += low <= onset <= high
        out["wrong"] += high < onset < hidden or low > onset > hidden
        out["miss"] += not low <= hidden <= high
        out["max-miss"] = max(out["max-miss"], hidden - high, low - hidden)
    assert out["n"] == sum(out[k] for k in ("early", "late", "overlap", "infeasible"))
    return out


def main():
    rows = dict(enumerate(load(sys.argv[1], TABLE), 2))
    links = load(sys.argv[2], PAIRS)
    print("Disposition (first failing check)")
    all_panels = {d: panel(d, rows, links) for d in DAYS}
    panels = {day: values[:2] for day, values in all_panels.items()}
    if "--audit" in sys.argv:
        rows = [test for _, _, tests in all_panels.values() for test in tests]
        errors, gaps, correct = zip(*rows)
        print("post hoc local onset + remote span: n, decided at 10ms, right among decided, median and max error ms",
              len(rows), sum(d > F(1, 100) for d in gaps),
              sum(c and d > F(1, 100) for _, d, c in rows),
              float(median(errors)*1000), float(max(errors)*1000))
    print("Each extremum agrees with independent elimination of the offset.")
    print("d_ms ppm panel N certified early late overlap infeasible wrong miss max_miss_ms direct_early point_wrong point_ties")
    for budget, rate in itertools.product(BUDGETS_MS, (0, 20)):
        scores = {day: score(*panel_data, budget, rate) for day, panel_data in panels.items()}
        for label, subset in ([(d, [d]) for d in DAYS] +
                              [("omit-"+o if o else "pool", [d for d in DAYS if d not in o.split("+")]) for o in OMIT]):
            tally = sum((scores[d] for d in subset), Counter())
            worst = max(scores[d]["max-miss"] for d in subset)
            print(budget, rate, label, tally["n"], tally["early"]+tally["late"],
                  *(tally[k] for k in ("early", "late", "overlap", "infeasible", "wrong", "miss")),
                  f"{float(worst*1000):.6f}", tally["direct-early"], tally["point-wrong"], tally["point-ties"])


if __name__ == "__main__":
    main()
