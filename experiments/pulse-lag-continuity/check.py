"""Paired synthetic pulse windows. Run with python3 -I -B check.py.

The reference channel defines the windows. A delay change is only a proxy
for turnover under the stipulated separation, motion and clock assumptions.
"""
import numpy as np
from scipy.stats import beta, binom


SD = (0.10, 0.50)
SE = np.sqrt(2 * 1.2**2 + 2 * 6**2 / 20)  # nominal, in 10-microsecond samples
ALPHA = 0.05 / 4
SAME, BREAK, UNKNOWN = range(3)


def pulse(center):
    u = (np.arange(128) - np.asarray(center)[..., None]) / 2
    return (1 - u**2) * np.exp(-u**2 / 2)


def render(lag, noise):
    samples = noise.copy()
    samples[..., 0, :] += pulse(52)
    samples[..., 1, :] += pulse(52 + lag)
    return samples


def classify(samples, gap):
    peaks = np.argmax(np.abs(samples), axis=-1)
    lag = peaks[..., 1] - peaks[..., 0]
    means = lag.mean(axis=-1)
    z = np.abs(means[:, 1] - means[:, 0]) / SE
    decision = np.where(z >= 2.58, BREAK,
                        np.where((z <= 2) & (gap >= 4 * SE), SAME, UNKNOWN))

    # Independent integer boundaries. 20**2 times the nominal variance is 2592.
    total = lag.astype(np.int64).sum(axis=-1)
    square = (total[:, 1] - total[:, 0])**2
    check = np.full(len(lag), UNKNOWN)
    check[(square <= 4 * 2592) & (100 * gap**2 >= 16 * 648)] = SAME
    check[square * 10000 >= 258**2 * 2592] = BREAK
    np.testing.assert_array_equal(decision, check)
    return lag, np.bincount(decision, minlength=3)


def audit_peaks(samples, lag):
    # Scalar peak search, with the first index winning any tie.
    def peak(channel):
        return max(range(128), key=lambda i: abs(channel[i]))

    pairs = samples.reshape(-1, 2, 128)
    manual = [peak(b) - peak(a) for a, b in pairs]
    np.testing.assert_array_equal(manual, lag.ravel())


def rebuild(samples, nuisance, noise, shift):
    # Rebuild each block separately. With shift zero a replacement has
    # the same projection. With shift 12 a single emitter moves between
    # windows, or one receiver's clock steps by 12 samples.
    other = np.empty_like(samples)
    for side, offset in enumerate((0, shift)):
        other[:, side, :, 0] = pulse(52) + noise[:, side, :, 0]
        center = 52 + (nuisance[:, side] + offset)
        other[:, side, :, 1] = pulse(center) + noise[:, side, :, 1]
    if other.tobytes() != samples.tobytes():
        raise ValueError("Alternative history produced different samples")


def simulate():
    # At 100 kHz these integer sample times give exactly the same windows.
    pre = 75000 * np.arange(-20, 0)
    post = 10000 + 77250 * np.arange(20)
    slower = np.concatenate((pre, post))
    two_trains = np.r_[-1500000:0:75000, 10000:1555000:77250]
    np.testing.assert_array_equal(slower, two_trains)

    rng = np.random.Generator(np.random.PCG64(627601))
    counts = np.zeros((2, 2, 2, 3), dtype=np.int64)
    for batch in range(64):
        block = 1.2 * rng.standard_normal((64, 2, 1))
        jitter = 6 * rng.standard_normal((64, 2, 20))
        unit = rng.standard_normal((64, 2, 20, 2, 128))
        nuisance = block + jitter
        for i, sd in enumerate(SD):
            noise = sd * unit
            for j, shift in enumerate((0, 12)):
                delay = nuisance.copy()
                delay[:, 1] += shift
                samples = render(delay, noise)
                for k, gap in enumerate((12, 0)):
                    lag, n = classify(samples, gap)
                    counts[i, j, k] += n
                if batch == 0:
                    audit_peaks(samples, lag)
                rebuild(samples, nuisance, noise, shift)
    np.testing.assert_array_equal(counts.sum(axis=-1), 4096)
    return counts


def primary(row, truth):
    n = int(row.sum())
    good, bad = int(row[truth]), int(row[1 - truth])
    lower = beta.ppf(ALPHA, good, n - good + 1) if good else 0.0
    upper = beta.ppf(1 - ALPHA, bad + 1, n - bad) if bad < n else 1.0
    passed = lower >= 0.80 and upper <= 0.05
    # Verify the decision using binomial tails at the two target rates.
    if passed != (binom.sf(good - 1, n, 0.80) <= ALPHA and
                  binom.cdf(bad, n, 0.05) <= ALPHA):
        raise ValueError("Confidence limits disagree with the exact tests")
    print(f"  correct={good/n:.6f} lower={lower:.6f} "
          f"wrong={bad/n:.6f} upper={upper:.6f} pass={bool(passed)}")
    return bool(passed)


def report(counts):
    print("4096 paired episodes per condition. Decision order: same, break, abstain.")
    passed = []
    for i, sd in enumerate(SD):
        for j, label in enumerate(("one source slows", "source switches")):
            row = counts[i, j, 0]
            rates = ", ".join(f"{x/4096:.6f}" for x in row)
            print(f"noise={sd:.2f} {label}: {row.tolist()} ({rates})")
            if i == 0:
                passed.append(primary(row, j))
        for k, gap in enumerate((12, 0)):
            a, b = counts[i, :, k]
            print(f"  assumed gap={gap}: coincident switch {a.tolist()} "
                  f"false same={a[SAME]}/4096, clock jump or motion {b.tolist()} "
                  f"false break={b[BREAK]}/4096")
    print("Primary, noise 0.10 only:", "PASS" if all(passed) else "FAIL")


if __name__ == "__main__":
    report(simulate())
