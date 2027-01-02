"""Check whether an apparent lag step is a swap of two coherent arrivals.

All cut positions and public delays are in milliseconds. Use mono 60 kHz
samples. The caller supplies only the ordinary two-tag fit and waveforms.
"""
import numpy as np

RATE = 60000
MS = RATE // 1000
MIN_LAG = 18 * MS
MAX_LAG = 200 * MS


def frames(wave, cut_ms, side):
    """Complete frames 4 to 16 seconds from the split, nearest first."""
    for k in range(12):
        start = cut_ms * MS + (4 + k if side == 1 else -5 - k) * RATE
        if start < 0 or start + RATE > len(wave):
            break
        yield np.diff(wave[start:start + RATE].astype(np.float64))


def correlations(x):
    """Linear autocorrelation at candidate lags, normalized by total energy."""
    energy = np.sum(x * x)
    if not energy:
        return np.zeros(MAX_LAG - MIN_LAG + 1)
    # Pad beyond one frame + maximum lag to exclude wrapped products.
    spectrum = np.fft.rfft(x, n=131072)
    ac = np.fft.irfft(spectrum * spectrum.conj(), n=131072)
    return ac[MIN_LAG:MAX_LAG + 1] / energy


def dominance(frame, lag, polarity):
    """Signed asymmetry of the earlier and later copies at the fitted delay."""
    x, y = frame[:-lag], frame[lag:]
    xy = x * y
    xx, yy = x * x, y * y
    den = np.sum(np.abs(xy) * (xx + yy))
    return float(polarity * np.sum(xy * (xx - yy)) / den) if den else 0.0


def inspect_channel(wave, before_ms, after_ms, moving=True):
    sides = [list(frames(wave, cut, sign))
             for cut, sign in ((before_ms, -1), (after_ms, 1))]
    return inspect_frames(sides, moving)


def inspect_frames(sides, moving):
    counts = [len(side) for side in sides]
    if min(counts) < 6:
        return dict(state="unavailable", frames=counts)
    curves = [np.stack([correlations(x) for x in side]) for side in sides]
    training = np.concatenate([c[::2] for c in curves]).mean(axis=0)
    k = int(np.argmax(np.abs(training)))
    lag = MIN_LAG + k
    polarity = 1 if training[k] >= 0 else -1
    train, test, support, orient = [], [], [], []
    for side, c in zip(sides, curves):
        ac = polarity * c[:, k]
        train.append(float(ac[::2].mean()))
        test.append(float(ac[1::2].mean()))
        support.append(float(np.mean(ac[1::2] >= .025)))
        orient.append(float(np.median([dominance(x, lag, polarity) for x in side[1::2]])))
    state, shift = "none", 0
    if max(map(abs, test)) >= .035:
        state = "uncertain"
        if min(train + test) >= .035 and min(support) >= .5 and min(map(abs, orient)) >= .15:
            state = "stable"
            if orient[0] * orient[1] < 0:
                state = "switch"
                shift = lag if orient[0] > 0 else -lag
    if moving and state in ("none", "uncertain"):
        local = track(sides, curves)
        if local is not None:
            return local
    return dict(state=state, frames=counts, candidate_samples=lag, polarity=polarity,
                train_corr=train, test_corr=test, supported_fraction=support,
                dominance=orient, shift_samples=shift)


def track(sides, curves):
    """Validate a narrow local track when one pooled delay is inadequate."""
    centers, signs, train, test, support, orient = [], [], [], [], [], []
    for side, c in zip(sides, curves):
        k = np.abs(c[::2]).argmax(axis=1)
        values = c[::2][np.arange(len(k)), k]
        sign = 1 if np.median(values) >= 0 else -1
        center = int(np.rint(np.median(k)))
        close = np.abs(k - center) <= 15
        if np.mean(close & (sign * values >= .06)) < 2/3:
            return None
        centers.append(center + MIN_LAG)
        signs.append(sign)
        train.append(float(np.mean(sign*values)))
        strength, asym = [], []
        for j, frame in enumerate(side[1::2]):
            pred = int(k[j]) if close[j] else center
            lo, hi = max(0, pred-4), min(c.shape[1], pred+5)
            curve = sign * c[2*j+1]
            peak = lo + int(curve[lo:hi].argmax())
            strength.append(curve[peak])
            asym.append(dominance(frame, peak + MIN_LAG, sign))
        if np.mean(strength) < .035 or np.mean(np.array(strength) >= .035) < 2/3:
            return None
        test.append(float(np.mean(strength)))
        support.append(float(np.mean(np.array(strength) >= .035)))
        orient.append(float(np.median(asym)))
    if signs[0] != signs[1] or not 2 <= abs(centers[0]-centers[1]) <= 180:
        return None
    state, shift = "uncertain", 0
    if min(map(abs, orient)) >= .15:
        state = "stable"
        if orient[0] * orient[1] < 0:
            state = "switch"
            shift = centers[1] if orient[0] > 0 else -centers[0]
    return dict(state=state, frames=list(map(len, sides)), track_samples=centers,
                polarity=signs[0], train_corr=train, test_corr=test,
                supported_fraction=support, dominance=orient, shift_samples=shift)


def review(a, b, fit, version="track"):
    """Retain the original lag fit and separate it from a possible clock change."""
    if version not in ("fit", "edges", "track"):
        raise ValueError("Invalid echo check")
    moving = version == "track"
    if fit["status"] not in ("step", "ambiguous"):
        if version == "fit":
            return dict(fit, echo_check="not_triggered")
        ca, cb = channel_edges(a, moving), channel_edges(b, moving)
        out = dict(fit, echo_check="channel_edges", echo_a=ca, echo_b=cb)
        if "switch" in (ca["state"], cb["state"]):
            out.update(baseline_status=fit["status"], baseline_reason=fit["reason"],
                       status="echo_unresolved", reason="channel_switch_only",
                       lag_ms=None, b_drift_ms=None, step_ms=None, time_a_ms=None)
        return out
    cut = fit["trial_cut_ms"]
    ca = inspect_channel(a, cut, cut, moving)
    cb = inspect_channel(b, cut - fit["trial_left_ms"], cut - fit["trial_right_ms"], moving)
    out = dict(fit, baseline_status=fit["status"], baseline_reason=fit["reason"],
               arrival_time_a_ms=fit["time_a_ms"], echo_a=ca, echo_b=cb)
    states = {ca["state"], cb["state"]}
    if "unavailable" in states or "uncertain" in states:
        check = "unavailable" if "unavailable" in states else "uncertain"
        out.update(echo_check=check, status="ambiguous", reason="echo_" + check,
                   step_ms=None, time_a_ms=None)
        return out

    net = cb["shift_samples"] - ca["shift_samples"]
    out["echo_effect_ms"] = net / MS
    if not net:
        out["echo_check"] = "no_net_switch" if "switch" in states else "no_switch"
        return out
    # Positive jump means a later B arrival. An A switch enters with opposite sign.
    residual = fit["lag_change_b_ms"] * MS - net
    out.update(echo_check="switch", residual_ms=residual / MS)
    if abs(residual) <= 12 * MS:
        out.update(status="echo_switch", reason="lag_explained_by_switch",
                   step_ms=None, time_a_ms=None)
    elif abs(residual) >= 20 * MS and fit["status"] == "step":
        out.update(status="step_with_echo", reason="residual_after_switch",
                   step_ms=round(residual / MS))
    else:
        out.update(status="ambiguous", reason="unresolved_after_switch",
                   step_ms=None, time_a_ms=None)
    return out


def channel_edges(wave, moving=True):
    """Use only the ends of one channel. This cannot measure clock offsets."""
    whole = len(wave) // RATE
    count = min(12, (whole - 8) // 2)
    if count < 6:
        return dict(state="unavailable", frames=[0, 0])
    # Count from the two outer edges towards the middle.
    sides = [[np.diff(wave[i*RATE:(i+1)*RATE].astype(np.float64)) for i in indices]
             for indices in (range(count), range(whole-1, whole-count-1, -1))]
    return inspect_frames(sides, moving)
