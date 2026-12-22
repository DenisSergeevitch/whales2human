"""Prefix-defined opportunities. Outcome labelling is a separate pass."""

import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from acoustic import FRAME, FS, LOOK
from calibration import select
from fetch import inputs
from inventory import put, read_rows


def ready(t):
    return ((np.rint(t * FS) // FRAME + 1) * FRAME + LOOK) / FS


def heading(u):
    v = u[-5:].sum(axis=0)
    return v / np.linalg.norm(v)


def separate(a):
    # Sequential routing, no revision of previous assignments.
    tracks = []
    active = {}
    for row in a:
        t = row[0] / FS
        u = row[1:4] / row[4]
        active = {i: v for i, v in active.items() if t - tracks[i][-1][0] <= 3}
        q, i = max(((u @ v, i) for i, v in active.items()), default=(-1, None))
        if q < np.cos(np.deg2rad(6.5)):
            i = len(tracks)
            tracks.append([])
        elif t - tracks[i][-1][0] < 0.045:
            continue
        tracks[i].append((t, *u, row[8], row[9], row[7]))
        active[i] = heading(np.array(tracks[i][-5:])[:, 1:4])
    return {i: np.array(v) for i, v in enumerate(tracks) if len(v) >= 10}


def regular(d):
    m = np.median(d, axis=1)
    q = np.percentile(d, [25, 75], axis=1)
    return (
        (m >= 0.4)
        & (m <= 1.5)
        & (q[1] - q[0] <= 0.35 * m)
        & (d.min(axis=1) >= 0.55 * m)
        & (d.max(axis=1) <= 1.65 * m)
    ), m


def states(tr):
    t = tr[:, 0]
    d = np.lib.stride_tricks.sliding_window_view(np.diff(t), 9)
    prior, m = regular(d[:, :6])
    cur = d[:, 6:]
    accel = (
        prior
        & (cur.min(axis=1) >= 0.06)
        & (cur.max(axis=1) <= 0.85 * m)
        & (cur.mean(axis=1) <= 0.72 * m)
    )
    stable, pace = regular(d[:, 3:])
    stable &= d[:, -1] > 0.85 * pace
    # Fixed ten-click spectral veto, not file-level classification.
    mid = np.lib.stride_tricks.sliding_window_view(tr[:, 4], 10)
    low = np.lib.stride_tricks.sliding_window_view(tr[:, 5], 10)
    clean = (np.median(mid, axis=1) > 5) & (np.median(low, axis=1) < 12)
    flags = np.zeros(len(t), int)
    flags[9:][stable & clean] = 1
    last = -100
    for j in np.flatnonzero(accel & clean) + 9:
        if ready(t[j]) - last >= 15:
            flags[j] = 2
            last = ready(t[j])
    return flags


def copy_lock(x, y):
    # Any repeated offset, either sign, before decision. Also veto reflection-like azimuth.
    lag = x[-32:, None] - y[None, -32:]
    v = np.sort(lag[abs(lag) < 1.20])
    return bool(len(v) >= 5 and (np.searchsorted(v, v + 0.025) - np.arange(len(v))).max() >= 5)


def ghost(v, t, i, tracks):
    # Search all previously observed trains for an earlier copy, even if the
    # competing track would not itself qualify as a sender or recipient.
    x = v[-10:, 0]
    for h, w in tracks.items():
        if h == i or w[0, 0] >= x[-1]:
            continue
        n = w[:, 0].searchsorted(round((t - 0.016) * FS) / FS, "left")
        if n < 10:
            continue
        y = w[:n, 0]
        lags = x[:, None] - y[None, y.searchsorted(x[0] - 1.2) :]
        a = np.sort(lags[(lags > 0.012) & (lags < 1.20)])
        if len(a) >= 6 and (np.searchsorted(a, a + 0.024) - np.arange(len(a))).max() >= 6:
            return True
    return False


def eligible(tracks, flags, stats):
    # Use latest history available at close of the frame. One control per B / 15s,
    # separately one cue per B / 15s. Controls never suppress a future exposure.
    cache = {}
    for i, tr in tracks.items():
        v = ready(tr[:, 0])
        cache[i] = (v, v[flags[i] == 2])
    events = sorted(
        (t, -flags[i][j], i, j)
        for i, (v, _) in cache.items()
        for j, t in enumerate(v)
        if flags[i][j]
    )
    lock = defaultdict(lambda: -100)
    rows = []
    for t, neg, i, j in events:
        cue = int(neg == -2)
        if t < 20:
            continue
        if not cue and np.any((cache[i][1] <= t) & (cache[i][1] > t - 15)):
            continue
        x = tracks[i][: j + 1]
        for k in tracks:
            if i == k:
                continue
            v, starts = cache[k]
            n = v.searchsorted(t, "right")
            if n < 10 or t - tracks[k][n - 1, 0] > 1.5:
                continue
            if cue:
                stats["active_pairs"] += 1
            if flags[k][n - 1] != 1:
                if cue:
                    stats["unstable_B"] += 1
                continue
            z = tracks[k][:n]
            b = z[:, 0]
            gaps = np.diff(b[-7:])
            m = np.median(gaps)
            age = t - b[-1]
            if age > 1.35 * m or t - lock[k, cue] < 15:
                if cue:
                    stats["old_or_locked"] += 1
                continue
            u, w = heading(x[:, 1:4]), heading(z[:, 1:4])
            angle = np.degrees(np.arccos(np.clip(u @ w, -1, 1)))
            if angle < 15:
                if cue:
                    stats["close"] += 1
                continue
            az = np.degrees(
                np.arccos(
                    np.clip(
                        (u[:2] @ w[:2]) / (np.linalg.norm(u[:2]) * np.linalg.norm(w[:2]) + 1e-12),
                        -1,
                        1,
                    )
                )
            )
            if az < 10 or copy_lock(x[:, 0], b):
                if cue:
                    stats["echo_risk"] += 1
                continue
            past = starts[starts <= t]
            recent = sum(
                int(h.searchsorted(t, "right") - h.searchsorted(t - 10, "right"))
                for h, _ in cache.values()
                if h[9] <= t
            )
            if ghost(x, t, i, tracks) or ghost(z, t, k, tracks):
                if cue:
                    stats["leading_copy"] += 1
                continue
            lock[k, cue] = t
            rows.append(
                {
                    "t": t,
                    "A": i,
                    "B": k,
                    "ia": j,
                    "ib": n - 1,
                    "cue": cue,
                    "angle": angle,
                    "m": m,
                    "trend": (gaps[-2:].mean() - gaps[:4].mean()) / m,
                    "cv": gaps.std() / m,
                    "age": age,
                    "since": min(t - past[-1], 60.0) if len(past) else 60.0,
                    "rate": sum(b > t - 10),
                    "activity": np.log1p(recent),
                }
            )
    return rows


def outcome(r, tr, flags, duration):
    t, j, m = r["t"], r["ib"], r["m"]
    times = tr[:, 0]
    # Define the endpoint on the detector clock. Require coverage through last
    # processed frame, or through the first confirmed competing event.
    last = times[j]
    for n in range(j + 1, len(times)):
        if ready(times[n]) > t + 13:
            break
        if times[n] - last > min(2.5, 1.70 * m):
            return "?", "gap", -1
        if flags[n] == 2:
            ok = times[n - 3] >= t + 3
            return int(ok), "hit" if ok else "early", n
        last = times[n]
    if t + 13 > duration:
        return "?", "edge", -1
    if t + 13 - last > 1.35 * m:
        return "?", "lost", -1
    return 0, "observed", -1


def analyze(a, duration):
    tr = separate(a)
    states_by_id = {i: states(v) for i, v in tr.items()}
    counts = Counter(trains=len(tr), starts=sum(int((v == 2).sum()) for v in states_by_id.values()))
    rows = eligible(tr, states_by_id, counts)
    for r in rows:
        k = r["B"]
        y, why, n = outcome(r, tr[k], states_by_id[k], duration)
        if n >= 0 and ghost(tr[k][: n + 1], ready(tr[k][n, 0]), k, tr):
            y, why = "?", "copy_at_outcome"
        r.update(y=y, reason=why, end=n)
        # Placebo exposures, never used in eligibility or M0/M1.
        h = ready(tr[r["A"]][states_by_id[r["A"]] == 2, 0]) - r["t"]
        for col, offset in [("lag", -30), ("future", 20)]:
            r[col] = int(np.any((h >= offset) & (h < offset + 10)))
    return rows, tr, counts


def run(root, split, out):
    ok = {(r["site"], r["dep"]) for r in read_rows(out / "calibration.csv") if r["ok"] == "1"}
    results, summary, examples = [], [], []
    for f in inputs(split):
        name = Path(f["path"]).name
        a = np.load(root / (name + ".npz"))
        info = dict(
            file=name,
            **{k: f[k] for k in ("date", "site", "dep", "split", "group")},
            calibrated=int((f["site"], f["dep"]) in ok),
            deep=int(f["site"] in ("BLE", "SAV")),
        )
        b = select(a["0"])
        rows, tr, counts = analyze(b, int(a["frames"]) / FS)
        summary.append(
            dict(
                **info,
                seconds=int(a["frames"]) / FS,
                physical=len(b),
                **{
                    k: counts[k]
                    for k in [
                        "trains",
                        "starts",
                        "active_pairs",
                        "unstable_B",
                        "old_or_locked",
                        "close",
                        "echo_risk",
                        "leading_copy",
                    ]
                },
                opportunities=len(rows),
                exposed=sum(r["cue"] for r in rows),
                shifted=sum(
                    len(analyze(select(a[str(i)]), int(a["frames"]) / FS)[0]) for i in (1, 2)
                )
                if split == "train"
                else "",
            )
        )
        for r in rows:
            event = name.split(".")[1] + "-" + str(len(results))
            results.append(dict(event=event, **info, **r))
            if r["cue"] or r["end"] >= 0:
                for role, end in [("A", r["ia"]), ("B", r["end"] if r["end"] >= 0 else r["ib"])]:
                    for j, t in enumerate(tr[r[role]][end - 9 : end + 1, 0]):
                        examples.append(
                            {
                                "file": name,
                                "event": event,
                                "role": role,
                                "track": r[role],
                                "order": j,
                                "t": t,
                            }
                        )
        print(
            name, counts["starts"], len(rows), Counter((r["cue"], r["y"]) for r in rows), flush=True
        )
    put(out / (split + "-clips.csv"), summary)
    if results:
        put(out / (split + "-rows.csv"), results)
    if examples:
        put(out / (split + "-examples.csv"), examples)


if __name__ == "__main__":
    run(Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]))
