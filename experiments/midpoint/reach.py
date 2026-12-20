"""Post-score timing checks. Times in seconds, distances in metres, phones numbered from one."""

from math import inf, sqrt

import numpy as np
import soundfile as sf
from scipy import signal
from signals import geometry

BAND = signal.butter(4, [3500, 19000], "bandpass", fs=500000, output="sos")
BUDGETS = (0.25, 1, 3)  # ms per arrival
SLOW, SPEED = 1400, 10


def lower_phase(delay, period, error, animal=15):
    """Earliest possible phase at B, assuming direct paths. Times in seconds."""
    ratio = ((SLOW - SPEED) * (SLOW - animal)) / ((SLOW + animal) * (SLOW + SPEED))
    return ratio * max(0.0, delay - 2 * error) / (period + 2 * error)


def listener(row, sound, case, cue, pos):
    try:
        anchor = arrivals(sound, case.b.end, pos)
    except ValueError as exc:
        row["phase_status"] = str(exc)
        return
    gaps = {j: (cue[j] - anchor[j]) / 500000 for j in cue}
    if (gaps[3] - gaps[0]) * (gaps[5] - gaps[2]) <= 0:
        row["phase_status"] = "Check cluster"
        return
    delay = min(max(gaps[3], gaps[0]), max(gaps[5], gaps[2]))
    row.update(
        phase_status="checked",
        period=case.b.period,
        measured_phase=case.phase,
        full_history=int(all(m.corroboration is not None for m in case.a.marks + case.b.marks)),
    )
    row.update({f"anchor{j + 1}": anchor[j] for j in sorted(anchor)})
    for e in BUDGETS:
        row[f"lower_{e}"] = lower_phase(delay, case.b.period, e / 1000)


def ceiling(x, y, separation, speed=SLOW):
    """Necessary upper bound at the lower-lag receiver. See proof in the report."""
    if y - x <= 1e-12:
        return inf
    return (separation * (sqrt(y) + sqrt(x)) / (y - x)) ** 2 / (2 * speed)


def refined(x, y, d, r, s):
    """All units metres. r and s are lower bounds on absolute path differences."""
    if max(r, s) > d or y <= x:
        return inf
    a = sqrt((d * d - s * s) * y)
    b = sqrt((d * d - r * r) * x)
    return x / 2 + ((a + b) / (y - x)) ** 2 / 2


def conservative(lags, pos, error, picks=None):
    """Allow for errors in both picks and movement between arrivals."""
    ratio = SPEED / SLOW
    caps = []
    for j, k in ((3, 0), (5, 2)):
        if lags[j] > lags[k]:
            j, k = k, j
        x = (lags[j] + 2 * error) * (1 + ratio)
        y = (lags[k] - 2 * error) * (1 - ratio)
        d = (abs(pos[j] - pos[k]) + 1) / (1 - ratio)
        extra = (abs(pos[j] - pos[3]) + 1) / (1 - ratio) if j != 3 else 0
        cap = ceiling(x, y, d)
        if picks and cap < inf:
            a, b = picks
            motion = ratio * (lags[j] + lags[k] + 4 * error)
            r = SLOW * max(0, abs(a[k] - a[j]) / 500000 - 2 * error - motion)
            s = SLOW * max(0, abs(b[k] - b[j]) / 500000 - 2 * error)
            cap = min(cap, refined(SLOW * x, SLOW * y, d, r, s))
        caps.append(cap + extra)
    return max(caps)


def match(data, i, j, center, guess, width):
    """Full-rate template matching with 2 µs sample ticks."""
    pulse = data[i, center - 250 : center + 251]
    start = center - 250 + guess - width
    hay = data[j, start : start + 2 * width + 501]
    energy = np.convolve(hay**2, np.ones(501), "valid")
    corr = np.correlate(hay, pulse) / np.sqrt(np.maximum(1e-12, energy * (pulse @ pulse)))
    k = int(corr.argmax())
    peak = corr[k]
    corr[max(k - 32, 0) : k + 33] = 0
    if peak < 0.50 or peak - corr.max() < 0.06 or k in (0, len(corr) - 1):
        raise ValueError("Uncertain peak")
    return guess - width + k


def arrivals(sound, mark, pos):
    t = mark.locator
    sound.seek(t - 20000)
    # Offline diagnostic only. No full-rate data feed the forecast.
    data = signal.sosfiltfilt(BAND, sound.read(40000).T)
    cross = match(data, 3, 5, 20000, 0, 810)
    slope = 2 * cross / (pos[5] - pos[3])
    if abs(slope - mark.feature) > 12:
        raise ValueError("Different short delay")
    pick = {3: t, 5: t + cross}
    for i, j in ((3, 0), (5, 2)):
        d = pos[j] - pos[i]
        tick = match(data, i, j, 20000 + pick[i] - t, round(slope * d / 2), 1200)
        if abs(2 * tick / d - slope) > 35:
            raise ValueError("Different long delay")
        pick[j] = pick[i] + tick
    return pick


def measure(folder, intervals, cases):
    """One row per blind-subset case, including failed matches."""
    selected = [c for c in cases if c.status == "scored" and c.b.end.blind and c.a.end.blind and c.target.blind]
    if not selected:
        return []
    name = selected[0].rec.name
    pos = geometry(name, intervals)
    rows = []
    with sf.SoundFile(folder / name) as sound:
        for c in selected:
            r = {"file": name, "b": c.b.end.locator, "a": c.a.end.locator, "target": c.target.locator}
            rows.append(r)
            try:
                a, b = (arrivals(sound, m, pos) for m in (c.a.end, c.target))
            except ValueError as exc:
                r["status"] = str(exc)
                continue
            lags = {j: (b[j] - a[j]) / 500000 for j in a}
            if (lags[3] - lags[0]) * (lags[5] - lags[2]) <= 0 or min(lags.values()) < 0:
                r["status"] = "Check order"
                continue
            r["status"] = "matched"
            r.update({f"lag{j + 1}_ms": 1000 * lags[j] for j in sorted(lags)})
            for event, picks in (("cue", a), ("return", b)):
                r.update({f"{event}{j + 1}": picks[j] for j in sorted(picks)})
            for e in BUDGETS:
                r[f"cap_{e}_m"] = conservative(lags, pos, e / 1000)
                r[f"refined_{e}_m"] = conservative(lags, pos, e / 1000, (a, b))
            listener(r, sound, c, a, pos)
    return rows


def summary(rows):
    valid = [r for r in rows if r["status"] == "matched"]
    print("  order audit", len(valid), "matched of", len(rows))
    phases = [r for r in valid if r["phase_status"] == "checked"]
    print("  phase audit", len(phases), "with checked anchors")
    for e in BUDGETS:
        if not valid:
            return
        for mode in ("cap", "refined"):
            caps = np.array([r[f"{mode}_{e}_m"] for r in valid])
            best = valid[caps.argmin()]
            print(
                f"  {mode} ±{e} ms: {np.isfinite(caps).sum()} finite, {sum(caps < 500)} below 500 m,",
                f"{sum(caps < 1000)} below 1 km, min {min(caps):.3f} m",
                best["file"],
                best["b"],
            )
        for cutoff in (0.50, 0.75):
            applicable = [r for r in phases if r["measured_phase"] < cutoff]
            cross = [r for r in applicable if r[f"lower_{e}"] > cutoff]
            print(
                "  lower phase above",
                cutoff,
                "at",
                e,
                "ms",
                len(cross),
                "of",
                len(applicable),
                "full history",
                sum(r["full_history"] for r in cross),
                "of",
                sum(r["full_history"] for r in applicable),
            )
