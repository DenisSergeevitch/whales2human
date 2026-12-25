"""10 ms acoustic features and nested, date-held-out start estimation."""

import subprocess

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import rankdata


def decode(path):
    cmd = ["ffmpeg", "-v", "error", "-xerror", "-i", str(path), "-f", "f64le", "-"]
    return np.frombuffer(subprocess.check_output(cmd), dtype="<f8")


def db(x):
    return 10 * np.log10(x + 1e-14)


def features(samples):
    # S04 mono 60 kHz. No centering across frames or zero-phase filtering.
    a = samples[: len(samples) // 600 * 600].reshape(-1, 600)
    power = abs(np.fft.rfft(a, axis=1) / 600) ** 2
    bands = np.column_stack(
        [
            db(power[:, lo:hi].sum(1))
            for lo, hi in [(1, 20), (20, 50), (50, 100), (100, 180), (180, 300)]
        ]
    )
    hp = np.diff(a, axis=1)
    peak = db((hp**2).max(1))
    level = db((hp**2).mean(1))
    # Median and max over the previous second. Exclude first second from detector.
    past = np.lib.stride_tricks.sliding_window_view(np.pad(peak, (100, 0)), 100)[:-1]
    noise = np.median(past, axis=1)
    recent = past[:, -20:].max(1)
    x = np.column_stack(
        (
            bands,
            peak,
            peak - level,
            noise,
            peak - noise,
            peak - recent,
            peak - past.max(1),
            (past > noise[:, None] + 12).sum(1),
        )
    )
    return x, np.column_stack([peak, noise, bands[:, 0]])


def logistic(x, y, ridge):
    """Standardize on training rows. No intercept penalty."""
    mu, sd = x.mean(0), x.std(0)

    def design(a):
        return np.column_stack([np.ones(len(a)), np.clip((a - mu) / np.maximum(sd, 1e-6), -10, 10)])

    z = design(x)

    def objective(b):
        v = z @ b
        reg = ridge * b
        reg[0] = 0
        return np.sum(np.logaddexp(0, v) - y * v) + 0.5 * b @ reg, z.T @ (expit(v) - y) + reg

    fit = minimize(
        objective,
        np.zeros(z.shape[1]),
        method="L-BFGS-B",
        jac=True,
        options={"ftol": 1e-12, "gtol": 1e-8, "maxiter": 500},
    )
    assert fit.success and np.max(np.abs(fit.jac)) < 0.01
    return lambda a: design(a) @ fit.x


def learn(data, names):
    x = np.vstack([data[f][0][100:] for f in names])
    y = np.concatenate([data[f][2][100:] for f in names])
    assert 0 < sum(y) < len(y)
    return logistic(x, y, 5)


def detector(data, train, test):
    scores = {}
    external = learn(data, train)
    for f in train + test:
        # Never fit the detector on a file whose predictions feed the forecast.
        model = external if f in test else learn(data, [g for g in train if g != f])
        scores[f] = expit(model(data[f][0]))
        scores[f][:100] = 0
    return scores


def rank_check(data, scores, names):
    y = np.concatenate([data[f][2][100:] for f in names]).astype(bool)
    z = np.concatenate([scores[f][100:] for f in names])
    n = y.sum()
    auc = (rankdata(z)[y].sum() - n * (n + 1) / 2) / (n * (len(y) - n))
    hits = y[np.argsort(-z)[:n]].sum()
    print("detector frames %d openings %d AUC %.6f top-%d hits %d" % (len(z), n, auc, n, hits))
    return auc


def waveform_check(samples, rows):
    # Offline only. Compare the first-click neighborhood with flanks on the
    # same recorder. Require both flanks, away from any other marked click.
    t = np.array([round(c * 60000) for r in rows for c in r.clicks])
    results = []
    for r in rows:
        center = round(r.a * 60000)
        if center < 3120 or center + 3120 >= len(samples):
            continue
        if any(np.min(abs(t - center - k)) <= 240 for k in (-3000, 3000)):
            continue
        peaks = [
            np.max(abs(np.diff(samples[center + k - 120 : center + k + 120])))
            for k in (0, -3000, 3000)
        ]
        results.append((r.role, peaks[0] > max(peaks[1:])))
    return results
