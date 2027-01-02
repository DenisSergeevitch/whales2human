"""Paired design comparison. Only synthetic outcomes are used here."""

import numpy as np
from scipy.stats import norm, t

RATES = [0, 0.02, 0.05, 0.10, 0.20]
COSTS = [0, 3, 6, 12, 24]
BATCH = 100
N = 5000
STRATA = (0.25, 0.75)


def draws(i):
    rng = np.random.Generator(np.random.PCG64(196000 + i))
    return (
        *(rng.random((240, k)) for k in (12, 12, 4, 12, 12, 4)),
        rng.permutation(2880),
        rng.permutation(240),
    )


def designs(mark, scene):
    for unit, order, n in [("mark", mark, 360)] + [
        ("scene", scene, 720 // (12 + c)) for c in COSTS
    ]:
        yield (unit, n, "uniform"), [(1.0, order[:, :n], order.shape[1])]
        size = order.shape[1] // 4
        low = order[order < size].reshape(len(order), size)[:, : n // 2]
        high = order[order >= size].reshape(len(order), 3 * size)[:, : n // 2]
        yield (unit, n, "strata"), [(STRATA[0], low, size), (STRATA[1], high, 3 * size)]


def frame(offset):
    truth, single, triple, a, b, joint, marks, scene = map(
        np.stack, zip(*(draws(offset + i) for i in range(BATCH)))
    )
    exposed = np.arange(12) >= 6
    truth = truth < (0.5 + 0.05 * exposed)
    p = np.where(np.arange(240) < 60, 0.30, 0.05)[None, :, None]
    signs = 2 * np.where(exposed, 1, -1)
    first = np.where(
        np.stack([single, np.repeat(triple, 3, axis=-1)]) < p, exposed, truth
    )
    diff = (signs * (first.astype(float) - truth)).mean((2, 3))
    reader1 = truth ^ (a < 0.02)
    reader2 = truth ^ (b < 0.02)
    shared = (
        np.repeat(joint, 3, axis=-1)[None, :, :, :]
        < np.array(RATES)[:, None, None, None]
    )
    review = np.where(shared, exposed, (reader1.astype(float) + reader2) / 2)
    disagree = ((reader1 != reader2) & ~shared).mean((2, 3))
    errors = {}
    correction = (review[None] - first[:, None]) * signs
    if offset == 0:
        # A perfect census corrects the initial estimate exactly.
        assert np.allclose(
            diff + ((truth.astype(float) - first) * signs).mean((2, 3)), 0
        )
        assert np.allclose(
            (truth * signs).mean((1, 2)),
            truth[:, :, 6:].mean((1, 2)) - truth[:, :, :6].mean((1, 2)),
        )
    for design, sampling in designs(marks, scene):
        unit, n, _ = design
        pop = (
            correction.mean(-1)
            if unit == "scene"
            else correction.reshape(2, len(RATES), BATCH, 2880)
        )
        err = diff[:, None].copy()
        variance = 0
        direct = 0
        for weight, idx, total in sampling:
            size = idx.shape[1]
            v = np.take_along_axis(pop, idx[None, None, :, :], axis=-1)
            err = err + weight * v.mean(-1)
            variance += weight**2 * v.var(-1, ddof=1) * (1 - size / total) / size
            if offset == 0:
                # Check raw selected marks with inclusion probability size / total.
                indices = idx[0]
                if unit == "scene":
                    indices = (indices[:, None] * 12 + np.arange(12)).ravel()
                values = correction[:, :, 0].reshape(2, len(RATES), 2880)
                direct = direct + values[:, :, indices].sum(-1) / (size / total) / 2880
        if offset == 0:
            assert np.allclose(
                err[:, :, 0], diff[:, 0, None] + direct, atol=1e-14, rtol=0
            )
        critical = t.ppf(0.975, min(i.shape[1] for w, i, tot in sampling) - 1)
        errors[design] = (err, np.abs(err) <= np.sqrt(variance) * critical)
    return errors, disagree


def upper(p):
    z = norm.ppf(0.975)
    return (
        p + z * z / (2 * N) + z * np.sqrt(p * (1 - p) / N + z * z / (4 * N * N))
    ) / (1 + z * z / N)


def main():
    simulations, d = zip(*(frame(i) for i in range(0, N, BATCH)))
    disagreement = np.hstack(d)
    all_scores = {
        k: tuple(np.concatenate(x, axis=2) for x in zip(*(s[k] for s in simulations)))
        for k in simulations[0]
    }
    print("blind reader_disagreement se")
    for rate, x in zip(RATES, disagreement):
        print(rate, f"{x.mean():.7f}", f"{x.std(ddof=1) / np.sqrt(N):.7f}")
    print(
        "initial blind design population_units sample bias rmse coverage wilson_upper eligible"
    )
    summaries = []
    for j, initial in enumerate(("mark", "triple")):
        for k, blind in enumerate(RATES):
            eligible = {}
            for (unit, n, scheme), (err, cover) in all_scores.items():
                key = unit + "_" + scheme
                x = err[j, k]
                cov = cover[j, k].mean()
                good = upper(cov) >= 0.95
                loss = x * x
                if good:
                    eligible[key, n] = loss
                print(
                    initial,
                    blind,
                    key,
                    2880 if unit == "mark" else 240,
                    n,
                    f"{x.mean():+.8f}",
                    f"{np.sqrt(loss.mean()):.8f}",
                    f"{cov:.5f}",
                    f"{upper(cov):.6f}",
                    int(good),
                )
            for cost in COSTS:
                options = sorted(
                    (loss.mean(), key)
                    for key, loss in eligible.items()
                    if key[1] in (360, 720 // (12 + cost))
                )
                summary = [initial, blind, cost, len(options)]
                if len(options) < 2:
                    summary.extend(
                        [
                            "lone" if options else "none",
                            options[0][1][0] if options else "-",
                            "-",
                            "-",
                            "-",
                        ]
                    )
                else:
                    best, second = options[0][1], options[1][1]
                    delta = eligible[second] - eligible[best]
                    se = delta.std(ddof=1) / np.sqrt(N)
                    summary.extend(
                        [
                            "win" if delta.mean() > 2 * se else "tie",
                            best[0],
                            second[0],
                            f"{delta.mean():.10f}",
                            f"{se:.10f}",
                        ]
                    )
                summaries.append(summary)
    print(
        "initial blind search_cost eligible verdict ranked_first runner_up MSE_lead paired_SE"
    )
    for row in summaries:
        print(*row)


if __name__ == "__main__":
    main()
