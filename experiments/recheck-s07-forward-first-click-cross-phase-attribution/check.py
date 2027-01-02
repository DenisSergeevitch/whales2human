"""Check S07 phase replay with a separate overlap, lag, feature and fit calculation."""
from collections import defaultdict
from hashlib import sha256
import importlib.util
import json
from itertools import combinations
from pathlib import Path
from statistics import fmean

spec = importlib.util.spec_from_file_location("s07_forward_score", Path(__file__).with_name("score.py"))
score = importlib.util.module_from_spec(spec)
spec.loader.exec_module(score)

import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.optimize import minimize
from scipy.special import expit

TICKS = np.arange(-128, 129)
LAG_BASIS = np.exp(2j*np.pi*np.outer(TICKS / 32, np.arange(1, 241)) / 480)
F = np.arange(121) * 500
PHASE_BANDS = ((4000, 12000), (16000, 32000))
HANN = (1-np.cos(2*np.pi*np.arange(240) / 239)) / 2


def channel_two_components(audio):
    """#2051 independent anchors, SHA-256, exact run, disjoint sets."""
    index = defaultdict(list)
    parent = {clip: clip for clip in audio}

    def find(i):
        while i != parent[i]:
            i = parent[i]
        return i

    for clip, pcm in audio.items():
        loud = np.abs(pcm[:, 1].astype("int32"))
        anchors = np.flatnonzero((loud == maximum_filter1d(loud, 241)) & (loud > 0))
        pending = []
        for i in anchors:
            if i < 120 or i+120 >= len(pcm):
                continue
            fingerprint = sha256(pcm[i-120:i+121].tobytes()).digest()
            for other, j in index[fingerprint]:
                if find(clip) == find(other):
                    continue
                old = audio[other]
                before, after = min(i, j), min(len(pcm)-i, len(old)-j)
                equal = np.all(pcm[i-before:i+after] == old[j-before:j+after], axis=1)
                mismatch_pre = np.flatnonzero(~equal[:before])
                mismatch_post = np.flatnonzero(~equal[before:])
                pre = before-1-mismatch_pre[-1] if len(mismatch_pre) else before
                post = mismatch_post[0] if len(mismatch_post) else after
                if pre+post >= 6000 and np.unique(old[j-pre:j+post, 0]).size >= 16:
                    a, b = sorted((find(clip), find(other)))
                    parent[b] = a
            pending.append((fingerprint, (clip, i)))
        for key, element in pending:
            index[key].append(element)
    result = {clip: find(clip) for clip in audio}
    assert len(set(result.values())) == 149
    return result


def direct_lag(tapered):
    spectra = np.fft.rfft(tapered, n=480, axis=0)
    product = spectra[:, 0].conjugate() * spectra[:, 1]
    # Evaluate the interpolated real Fourier series directly, including the old
    # Nyquist coefficient as an interior bin when padding the correlation.
    corr = product[0].real + 2 * np.real(LAG_BASIS @ product[1:])
    pick = np.argmax(corr)
    if pick in (0, 256) or corr[pick] <= 0:
        return None
    return TICKS[pick] / 32


def phase_values(spectrum, lag):
    terms = []
    for lo, hi in PHASE_BANDS:
        ix = (F >= lo) & (F < hi)
        if np.any(np.abs(spectrum[ix]) == 0):
            return None
        phase = (np.angle(spectrum[ix, 1]) - np.angle(spectrum[ix, 0])
                 + (2*np.pi/120000) * F[ix] * lag)
        terms.extend([np.cos(phase).mean(), np.sin(phase).mean()])
    return np.array(terms)


def alternate_features(pcm):
    if len(pcm) <= 60179:
        return "window", {}
    lead = pcm[59940:60061].astype(float)
    center = 59940 + int(np.argmax(np.linalg.norm(lead - lead.mean(0), ord=1, axis=1)))
    raw = pcm[center-120:center+120].astype(float)
    bg = pcm[57000:59400].astype(float)
    if max(np.abs(raw).max(), np.abs(bg).max()) >= 32735:
        return "clip", {}
    raw -= raw.mean(0)
    bg -= bg.mean(0)
    level = 20 * np.log10(np.maximum(1, np.linalg.norm(raw, axis=0) / np.sqrt(len(raw))))
    snr = level - 20 * np.log10(np.maximum(1, np.linalg.norm(bg, axis=0) / np.sqrt(len(bg))))
    if min(snr) < 6:
        return "snr", {}
    tapered = raw * HANN[:, None]
    spec = np.fft.rfft(tapered, axis=0)
    bins = np.array([4, 8, 24, 32, 64, 90])
    energy = np.stack([np.linalg.norm(spec[lo:hi], axis=0)**2
                       for lo, hi in zip(bins, bins[1:])])
    if np.any(energy.sum(0) <= 0):
        return "spectrum", {}
    normalized = np.log10(np.maximum(1e-12, (energy[1:] / energy.sum(0)).T))
    d = direct_lag(tapered)
    if d is None:
        return "lag", {}
    phase = phase_values(spec, d)
    if phase is None:
        return "phase", {}
    cutoff = np.concatenate((pcm[:60180], np.full_like(pcm[60180:60190], 32767)))
    assert np.array_equal(raw + pcm[center-120:center+120].mean(0),
                          cutoff[center-120:center+120]) or np.allclose(
                              raw + pcm[center-120:center+120].mean(0),
                              cutoff[center-120:center+120], atol=1e-11)
    assert np.array_equal(lead, cutoff[59940:60061])
    assert np.array_equal(pcm[57000:59400], cutoff[57000:59400])
    check_reason, check_features = score.features(cutoff)
    assert check_reason is None and check_features["peak"] == center
    np.testing.assert_allclose(check_features["base"], np.r_[level, snr, normalized[0],
                               normalized[1], normalized[0]-normalized[1], d], atol=2e-12)
    np.testing.assert_allclose(check_features["phase"], phase, atol=2e-12)
    return None, dict(peak=center, base=np.r_[level, snr, normalized[0], normalized[1],
                                             normalized[0]-normalized[1], d],
                      phase=phase, spectra=spec)


def alternate_hybrid(target, donor):
    spec = np.column_stack((target["spectra"][:, 0],
                            np.abs(target["spectra"][:, 1])
                            * np.exp(1j*np.angle(donor["spectra"][:, 1]))))
    lag = direct_lag(np.fft.irfft(spec, n=240, axis=0))
    return None if lag is None else phase_values(spec, lag)


def independent_fit(data, y, check):
    sd = np.sqrt(np.mean((data - data.mean(0))**2, axis=0))
    sd[sd == 0] = 1
    x = np.column_stack((np.ones(len(data)), (data-data.mean(0))/sd))
    test = np.column_stack((np.ones(len(check)), (check-data.mean(0))/sd))

    def objective(b):
        logit = x @ b
        return float(np.logaddexp(0, logit).sum() - y @ logit + b @ b / 2)

    def jacobian(b):
        return x.T @ (expit(x @ b) - y) + b

    def hessian(b):
        p = expit(x @ b)
        return (x.T * (p*(1-p))) @ x + np.eye(x.shape[1])

    opt = minimize(objective, np.zeros(x.shape[1]), jac=jacobian, hess=hessian,
                   method="trust-exact", options={"gtol": 1e-9})
    if np.linalg.norm(jacobian(opt.x), np.inf) > 1e-6:
        raise RuntimeError(opt.message)
    return expit(test @ opt.x)


def independent_pairs(rows):
    pairs = []
    by_rec = defaultdict(list)
    for row in rows:
        if "panel" in row:
            by_rec[row["rec"]].append(row)
    for rec, testing in by_rec.items():
        candidates = []
        for a, b in combinations(sorted(testing, key=lambda r: r["line"]), 2):
            if a["group"] == b["group"] or a["label"] == b["label"]:
                continue
            delta = [abs(x-y) for x, y in zip(a["base"][:4], b["base"][:4])]
            gap = abs(a["time"]-b["time"])
            if gap <= 60 and max(delta[:2]) <= 3 and max(delta[2:]) <= 6:
                candidates.append((gap, sum(delta[:2]), a["line"], b["line"], a, b))
        taken = set()
        for _, _, ia, ib, a, b in sorted(candidates):
            if ia in taken or ib in taken:
                continue
            taken.update((ia, ib))
            focal, other = (a, b) if a["label"] == 1 else (b, a)
            delta = {k: focal["panel"][k]-other["panel"][k] for k in ("base", "phase", "placebo")}
            values = {k: 0.5 if abs(d) <= 1e-12 else float(d > 0) for k, d in delta.items()}
            pairs.append((rec, focal["line"], other["line"], values))
    return pairs


def verify_brier(reference, alternate, field):
    active = [r for r in alternate if field in r]
    assert reference["n"] == len(active)
    by_rec = defaultdict(lambda: defaultdict(list))
    for row in active:
        by_rec[row["rec"]][row["group"]].append(row)
    assert reference["components"] == sum(map(len, by_rec.values()))
    for key in reference["brier"]:
        def block_loss(groups):
            return fmean(fmean((r[field][key]-r["label"])**2 for r in group)
                         for group in groups.values())
        loss = fmean(block_loss(groups) for groups in by_rec.values())
        assert abs(loss-reference["brier"][key]) < 2e-6, (field, key, loss)
    return len(active)


def main():
    args = score.arguments()
    reference = json.loads(args.cases.read_text(encoding="utf-8"))
    alternate = score.run(args.wavs, args.retag, channel_two_components, alternate_features,
                          independent_fit, alternate_hybrid)
    assert alternate["summary"]["exclusions"] == reference["summary"]["exclusions"]
    assert alternate["summary"]["folds"] == reference["summary"]["folds"]
    assert alternate["donors"] == reference["donors"]
    max_difference = 0
    for a, b in zip(alternate["rows"], reference["rows"], strict=True):
        for k in ("line", "clip", "group", "exclusion", "flags", "donor", "peak"):
            assert a.get(k) == b.get(k), (k, a["clip"])
        for field in ("base", "phase", "placebo"):
            if field in a:
                np.testing.assert_allclose(a[field], b[field], atol=2e-12, rtol=1e-11)
        for field in ("natural", "panel"):
            assert (field in a) == (field in b)
            if field in a:
                max_difference = max(max_difference, *(abs(a[field][k]-b[field][k])
                                                       for k in a[field]))
    assert max_difference < 2e-6, max_difference
    event_key = lambda p: p[:3]
    observed = sorted(independent_pairs(alternate["rows"]), key=event_key)
    expected = sorted([(p["rec"], p["focal"], p["other"], p["scores"])
                       for p in reference["pairs"]], key=event_key)
    assert observed == expected
    ref = reference["summary"]
    n_natural = verify_brier(ref["natural"], alternate["rows"], "natural")
    n_panel = verify_brier(ref["panel"], alternate["rows"], "panel")
    print(f"VERIFY: PASS, 149 overlap components, {len(expected)} challenge pairs, "
          f"{n_natural} natural starts, {n_panel} placebo starts; "
          f"max probability difference {max_difference:.3g}")


if __name__ == "__main__":
    main()
