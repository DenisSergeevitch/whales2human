"""What proportion of terminal ascents can even admit a warning?"""

import json
import sys
from pathlib import Path
from collections import Counter, defaultdict
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tags import days, US
from grid import merged_points
from tags import Link
from bands import cover
from windows import cheapest


U = 4 * US


def terminal(z, w):
    events = {}
    left = 0
    for i in range(len(z)):
        if z[i] >= 100:
            continue
        if i - left >= 60 and left > 0 and np.isfinite(z[left - 1]) and np.isfinite(z[i]):
            rows = np.flatnonzero(z[left : i + 1 - w] - z[left + w : i + 1] < w / 2)
            start = left if not len(rows) else left + rows[-1] + 1
            if i - start >= 60:
                events[left] = (int(start), i)
        left = i + 1
    return events


def frame(a, b, off, x, y, h):
    good = (x - 60 * US >= a.start * US) & (x + 480 * US < a.stop * US)
    i = (x // US).clip(0, len(a.z) - 1)
    good &= (x >= 0) & (x < len(a.z) * US) & a.deep[i]
    iy = y.clip(0, len(b.z) - 1)
    good &= (y >= 300) & (y < len(b.z)) & b.risk[iy] & b.follow(iy, h + 560)
    return good


def make(a, b):
    horizon = 120
    lk = Link(a, b)
    off = lk.off
    potential = np.arange(300, len(b.z), dtype=np.int64)
    valid_anchor = frame(a, b, off, potential * US - off, potential, horizon)
    potential = potential[valid_anchor]
    turn = b.turn
    ok = np.searchsorted(potential, turn - 23, "right") > np.searchsorted(
        potential, turn - horizon - 490
    )
    targets = (turn[ok] * U).tolist()
    if len(a.t) == 0:
        return [], targets
    x = a.t
    # Censor only beyond H. d=H ends at the mark and must be rejected.
    duration = np.minimum(np.diff(np.r_[x, x[-1] + 481 * US]), 481 * US)
    y = (x + off) // US
    basic = a.reg & (duration > 3 * US)
    candidate = basic & frame(a, b, off, x, y, horizon)
    anchors = []
    for k in np.flatnonzero(candidate):
        if lk.copyflag(int(k)):
            continue
        anchors.append((int(x[k] + off) * 4, int(duration[k]) * 4))
    lk.copyflag.cache_clear()
    return anchors, targets


def lists(a, b):
    off = a.offset - b.offset
    mask = np.arange(300, len(b.z))
    ap = mask[frame(a, b, off, mask * US - off, mask, 120)]

    def possible(y):
        return [int(t) for t in y if ap.searchsorted(t - 610) < ap.searchsorted(t - 23, "right")]

    base = possible(b.turn)
    groups = {}
    for s in base:
        if b.z[s] >= 100:
            groups.setdefault(b.beg[s], s)
    y = a.start * US + 185 * US
    allwear = [
        int(s) for s in b.turn if y <= s * US - off < a.stop * US and s > 0 and b.follow(s - 2, 62)
    ]
    labels = {
        "local": base,
        "joined": possible(merged_points(b.turn)),
        "twenty": possible(b.turn20),
        "first_deep": list(groups.values()),
        "wear": allwear,
    }
    counts = {}
    for w in [10, 20]:
        ep = terminal(b.z, w)
        full = [s for s, x in ep.values()]
        labels[f"terminal{w}"] = possible(full)
        counts[str(w)] = len(full)
    counts["local_terminal10"] = len(set(labels["terminal10"]) & set(base))
    counts["local_not_deep"] = int(sum(b.z[s] < 100 for s in base))
    return labels, counts


def assess(a, b, targets):
    marks = a.t.tolist()
    L = 30 * US
    times = np.arange(121, len(a.z))
    valid = a.follow(times - 121, 121)
    flag = valid & a.up[times]
    gains = a.z[:-10] - a.z[10:] >= 5
    continuous = np.convolve(gains.astype(int), np.ones(51, dtype=int), "valid") == 51
    full = valid & continuous[times - 60]
    shifted = times * US
    results = {}
    for name, series in targets.items():
        counts = Counter()
        for s in series:
            m = int(s) * US + b.offset - a.offset
            counts["n"] += 1
            for key, lft, rt in (("free", 155, 5), ("nominal", 130, 20), ("stress", 210, -20)):
                i = max(m - lft * US, a.start * US + L)
                j = min(m - rt * US, a.stop * US - 1)
                if i > j:
                    counts[key + "_missing"] += 1
                    continue
                counts[key] += int(cheapest(marks, i, j, L)[0] == 0)
                counts[key + "_clipped"] += int(i != m - lft * US or j != m - rt * US)
            for label, left in [("any", 155), ("at20", 20)]:
                right = 5 if label == "any" else 20
                v = shifted.searchsorted(((m - left * US) // US) * US)
                w = shifted.searchsorted(m - right * US, "right")
                counts[label + "_pressure"] += int(valid[v:w].any())
                counts[label + "_up"] += int(flag[v:w].any())
                counts[label + "_sustained"] += int(full[v:w].any())
                if label == "at20":
                    i = m - 20 * US
                    measured = i >= a.start * US + L and i < a.stop * US
                    counts["at20_wear"] += int(measured)
                    counts["at20_pause"] += int(measured and cheapest(marks, i, i, L)[0] == 0)
        results[name] = dict(counts)
    return results


def summarize_alerts(a, b, anchors, targets):
    """One warning per break. Hits and false alarms share the same list."""
    out = Counter()
    for name, wait, recheck in [("wait30", 30 * U, False), ("issue_guard", 203669358 * 4, True)]:
        chosen = []
        for x, d in anchors:
            when = x + wait + 10 * U
            if d <= wait or (recheck and not b.risk[when // U]):
                continue
            chosen.append(when)
            if not recheck:
                out["A_moving_at_mark"] += int(a.up[(x - 4 * (a.offset - b.offset)) // U])
                out["B_moving_at_issue"] += int(b.up[when // U])
                out["B_start_before_issue"] += int(any(x <= t * U <= when for t in b.turn))
        out[name + "_alerts"] = len(chosen)
        for shift in [0] if recheck else [-120, 0, 120]:
            links = [
                (j, y)
                for j, t in enumerate(chosen)
                for y in targets
                if 10 * U <= y - t - shift * U <= 120 * U
            ]
            out[f"{name}_hits_{shift}"] = cover(links)
    return out


def run(root):
    original = []
    # Native mark times use microseconds. Four ticks per microsecond keep endpoint ties exact.
    aggregate = Counter()
    by_day = {}
    parts = defaultdict(dict)
    total = defaultdict(Counter)
    starts = Counter()
    proof = {}
    for day, k, cl, g in days(root):
        a, b = g[:2]
        if not a.original or not b.original:
            continue
        group = []
        alarms = Counter()
        for p, q in [(b, a), (a, b)]:
            rows, ends = lists(p, q)
            anchors, targets = make(p, q)
            r = dict(A=p.name, B=q.name, anchors=anchors, targets=targets)
            final = terminal(q.z, 10)
            group.append(r)
            alarms.update(summarize_alerts(p, q, anchors, targets))
            assert [t * US * 4 for t in rows["local"]] == r["targets"]
            for x, d in r["anchors"]:
                if d <= 30 * US * 4:
                    continue

                earlier = int(q.beg[x // U])
                ends["terminal_issue_covered"] = ends.get("terminal_issue_covered", 0) + int(
                    earlier in final
                )

                def matched(y):
                    return 10 * US * 4 <= y * US * 4 - x - 40 * US * 4 <= 120 * US * 4

                for label in ("local", "terminal10", "terminal20"):
                    ends["warnings_to_" + label] = ends.get("warnings_to_" + label, 0) + int(
                        any(matched(y) for y in rows[label])
                    )
            starts.update(ends)
            proof[p.name] = rows
            z = assess(p, q, rows)
            parts[day][p.name] = z
            for mode, r in z.items():
                total[mode].update(r)
        original.append(group)
        aggregate.update(alarms)
        by_day[day] = alarms
    assert len(original) == 7
    assert aggregate["wait30_hits_0"] == starts["warnings_to_local"]
    (root / "events").mkdir()
    (root / "events/base-private.json").write_text(json.dumps(original, default=int))
    (root / "warnings.json").write_text(
        json.dumps(dict(totals=aggregate, days=by_day), indent=1) + "\n"
    )
    print("nominal", dict(aggregate))
    print(dict(starts))
    for name, v in total.items():
        print(name, {k: m for k, m in v.items() if m})
    (root / "departure.json").write_text(
        json.dumps(dict(starts=starts, total=total, parts=parts), indent=1) + "\n"
    )
    (root / "departure-private.json").write_text(json.dumps(proof) + "\n")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError()
    run(Path(sys.argv[1]))
