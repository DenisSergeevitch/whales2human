"""Issue an alarm at a scheduled minute end, then compare to offline tracks."""

from collections import Counter, defaultdict
from pathlib import Path
import math
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reference import SITE, inputs, listen, np, rebuild, score, tables

NEAR, APART = np.cos(np.radians([3, 6]))


def beams(d, u, start, end):
    """T-2986 beam extraction on one closed window."""
    left, right = np.searchsorted(d[:, 0], [start, end])
    v, rows = u[left:right], d[left:right]
    count = (v @ v.T > NEAR).sum(axis=1)
    result = []
    while len(v) and count.max() >= 12:
        k = count.argmax()
        g = np.median(v[v @ v[k] > NEAR], axis=0)
        g /= np.linalg.norm(g)
        own = rows[v @ g > NEAR]
        t = own[:, 0].astype(float)
        if len(t) >= 12 and listen.far.steady(t) >= 10:
            result.append((g, own[np.r_[True, np.diff(t) > .12]]))
        count[v @ g > APART] = count[k] = 0
    return result


def joins(left, right):
    if not left or not right:
        return []
    dots = np.array([[x @ y for y, _ in right] for x, _ in left])
    best = (dots == dots.max(1)[:, None]) & (dots == dots.max(0)) & (dots > NEAR)
    return [(int(i), int(j)) for i, j in zip(*np.where(best))
            if (dots[i] == dots[i, j]).sum() == (dots[:, j] == dots[i, j]).sum() == 1]


def majority(x, y):
    return 2 * len(x & y) > max(len(x), len(y))


def copies(x, y):
    return max(tables.copy_share(x, y), tables.copy_share(y, x)) >= .25


def detect(raw, stamp, a, audit=None):
    """No label arguments. Cut before echo removal or estimating any directions."""
    c = 60 * (a + 1)
    d = raw[raw[:, 0] < c]
    p = a - 2
    tracks, rows, times, _ = rebuild(d, stamp, c, a)
    residents = [k for k in tracks if score.covered(tracks, rows, k, p, a)
                 and all(float(rows[k, m]["loud"]) >= 15 for m in (p - 1, p, a))]
    cal = listen.array(SITE, stamp) | {"T": np.eye(3)}
    if not residents:
        return 0, 0, []
    clean = d[~np.isin(d[:, 0], listen.echoes(d, cal))]
    clean, u = listen.lander.directions(clean, cal)
    ok = clean[:, 8] < 4.6
    clean, u = clean[ok], u[ok].astype("f4")
    early = beams(clean, u, c - 180, c - 120)
    left = beams(clean, u, c - 60, c - 30)
    right = beams(clean, u, c - 30, c)
    links = joins(left, right)
    if audit:
        audit(left, right, links)

    def angle(g):
        az = listen.lander.azel(g / np.linalg.norm(g), cal["up"])[0]
        return float(tables.cell(tables.compass(az), 1))

    paired = []
    for i, j in links:
        g, x = left[i]
        h, y = right[j]
        both = np.concatenate((x, y))
        paired.append((angle(g + h), both[:, 0].astype(float), np.median(both[:, 1])))

    candidates = []
    for idx, (az, t, level) in enumerate(paired):
        if any(score.angular(angle(g), az) <= 15 for g, _ in early):
            continue
        gaps = tables.pace.pace(t)[0]
        if len(t) < 20 or len(gaps) < 5 or float(tables.cell(level, 1)) < 15:
            continue
        interval = float(tables.cell(np.median(gaps), 3))
        if not .35 <= interval <= 2:
            continue
        for b in residents:
            bearing = float(rows[b, a]["bearing"])
            if score.angular(az, bearing) < 30 or copies(t, np.array(sorted(times[b]))):
                continue
            if any(k != idx and not majority(set(v), times[b])
                   and min(score.angular(z, az), score.angular(z, bearing)) < 30
                   for k, (z, v, _) in enumerate(paired)):
                continue
            pace = tuple(float(rows[b, m]["interval"]) for m in (a, p, p - 1))
            candidates.append((set(t), times[b], (interval, *pace)))
    return len(residents), len(links), candidates


def forecasts(values, y):
    cue, now, earlier, preceding = values
    h = now * min(1.1, max(1 / 1.1, earlier / preceding))
    factor = min(1.25, max(.8, cue / now)) ** .25
    predictions = h, h * factor, h / factor
    losses = None if y is None else [abs(math.log(v) - y) for v in predictions]
    return predictions, losses


def variant(d, c, kind):
    out = d[d[:, 0] < c].copy()
    if kind == "gap":
        out = out[(out[:, 0] < c - 31) | (out[:, 0] >= c - 29)]
    if kind == "grid":
        out[:, 0] = np.round(out[:, 0].astype(float), 3)
    return out[out[:, 0] < c]


def compare(raw, stamp, a, x, y, kind):
    c = (a + 1) * 60
    d = variant(raw, c, kind)
    n, links, pairs = detect(d, stamp, a)
    if kind == "base":
        altered = np.zeros((1, raw.shape[1]), raw.dtype)
        altered[0, 0] = c
        assert detect(np.vstack((d, altered)), stamp, a) == detect(raw, stamp, a) == (n, links, pairs)
    if len(pairs) != 1:
        return f"{n}/{links}/{len(pairs)}", None
    t, b, values = pairs[0]

    def match(predicted, reference):
        subset = raw[np.isin(raw[:, 0], list(reference))]
        return majority(predicted, set(variant(subset, c, kind)[:, 0]))

    return ("same", values) if match(t, x) and match(b, y) else ("other", None)


def stress(d, stamp, a, rec, train, audit=None, slopes=(None, 0, .002)):
    direct = d[np.isin(d[:, 0], train)]
    up = listen.array(SITE, stamp)["up"]
    for slope in slopes:
        sample = direct
        if slope is not None:
            echo = direct[direct[:, 0] >= 60 * a].copy()
            elapsed = echo[:, 0] - 60 * a
            drift = .002 * np.maximum(0, np.minimum(elapsed, 60 - elapsed)) if slope == "bend" else slope * elapsed
            echo[:, 0] += .25 + drift
            echo[:, 2:5] = echo[:, 2:5] @ (2 * np.outer(up, up) - np.eye(3))
            sample = np.vstack((direct, echo[echo[:, 0] < int(rec["seconds"])]))
            sample = sample[np.argsort(sample[:, 0], kind="stable")]
        n, _, pairs = detect(sample, stamp, a, audit)
        tracks, rows, _, _ = rebuild(sample, stamp, int(rec["seconds"]), a)
        choice = score.extract(rec, tracks, rows, False, Counter())
        yield n, pairs, choice["a"] if choice else None


def main(path):
    gains, summary, flags = defaultdict(list), [], Counter()
    for stamp, group, cont, a, rec, d, ref, f, x, y, train in inputs(path):
        c = 60 * (a + 1)
        tracks, rows, times, _ = rebuild(d[d[:, 0] < c], stamp, c, a)
        old = score.extract(rec, tracks, {k: v for k, v in rows.items() if k[1] <= a}, cont, Counter())
        kept = bool(old and old["a"] == a and (cont or tracks[old["source"]]["first"] == f)
                    and majority(x, times[old["source"]]) and majority(y, times[old["recipient"]]))
        results = [compare(d, stamp, a, x, y, k) for k in ("base", "gap", "grid")]
        states = [r[0] for r in results]
        print(stamp, group, "continuing" if cont else "new", a, ref["status"],
              "old", int(kept), "delay", "-" if cont else f + 150 - c, *states)
        if cont:
            continue
        values = results[0][1]
        if values:
            predictions, losses = forecasts(values, ref["y"])
            target = math.exp(ref["y"]) if losses else None
            print("  ms", *(round(v * 1000) for v in values), "->",
                  *(f"{v * 1000:.3f}" for v in predictions), "target", round(target * 1000) if target else "-")
            if losses:
                gains[group].append(np.array(losses))
        summary.append((stamp[:8], group, bool(values), all(s == "same" for s in states), ref["y"] is not None))
        trials = [(n, len(pairs), m) for n, pairs, m in stress(d, stamp, a, rec, train)]
        print("  single", *(f"{n}/{k}/{m if m is not None else '-'}" for n, k, m in trials))
        for kind, (n, k, m) in zip(("alone", "fixed", "drifting"), trials):
            flags[kind, "support"] += n > 0
            flags[kind, "early"] += k == 1
            flags[kind, "offline"] += m == a
    print("new, matched / stable / matched measured / stable measured")
    for group in sorted({r[1] for r in summary}):
        rows = [r for r in summary if r[1] == group]
        print(group, len(rows), sum(r[2] for r in rows), sum(r[3] for r in rows),
              sum(r[2] and r[4] for r in rows), sum(r[3] and r[4] for r in rows))
        if gains[group]:
            h, adj, rev = np.mean(gains[group], axis=0)
            print("  mean absolute log errors and gain", *(f"{v:.6f}" for v in (h, adj, rev, h - adj)))
    for i, label in enumerate(["date", "encounter"]):
        rates = [np.mean([r[2] for r in summary if r[i] != g]) for g in {r[i] for r in summary}]
        print("omit one", label, f"{min(rates):.3f} to {max(rates):.3f}")
    print(dict(flags))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
