"""Two overlapping click trains. Run with arrival_paths.py in the same folder."""

from pathlib import Path
import sys
import numpy as np
from scipy.stats import theilslopes

sys.path.insert(0, str(Path(__file__).resolve().parent))
import arrival_paths as ap

F = ap.fs
S = F // 1000
idx = ap.CENTER
groups = {5: {"a15": 12, "b19": 11}, 7: {"a15": 13, "b19": 10}}


def strongest(p, lo, hi):
    i = idx + round(lo * S)
    j = idx + round(hi * S)
    if np.isfinite(p[i : j + 1]).any():
        return i + np.nanargmax(p[i : j + 1]) - idx
    raise ValueError("all positions masked")


def fit(x, y, k, prior=False):
    take = np.arange(len(x)) < k if prior else np.arange(len(x)) != k
    if sum(take) < 3:
        return np.nan
    return np.polyval(np.polyfit(x[take] - x[k], y[take], 1), 0.0)


def series(calls, pcm):
    trials = []
    for n, mapping in groups.items():
        for tag, i in mapping.items():
            t = calls[tag][i].copy()
            if tag == "b19" and n == 5:
                a = calls["a15"][12]
                t[-1] = round(a[-1] + np.median((t - a)[:4]))
            profiles = ap.rms(pcm[tag], t)
            main = np.array([strongest(p, -2, 2) for p in profiles])
            primary = t + main
            for lo in (20, 30, 40, 50):
                second = np.array(
                    [strongest(p, m / S + lo, m / S + lo + 10) for p, m in zip(profiles, main)]
                )
                delays = (second - main) / S
                for k, p in enumerate(profiles):
                    delay = fit(primary, delays, k)
                    before = fit(primary, delays, k, True)
                    fixed = np.median(np.delete(delays, k))
                    center = main[k] / S

                    def maxrms(at):
                        d = strongest(p, at - 0.5, at + 0.5)
                        return p[idx + d]

                    trials.append(
                        dict(
                            series=n,
                            tag=tag,
                            row=i,
                            click=k + 1,
                            lo=lo,
                            label_sample=calls[tag][i][k],
                            reference=t[k],
                            direct=primary[k],
                            return_sample=t[k] + second[k],
                            delay_ms=delays[k],
                            predicted_ms=delay,
                            residual_ms=delays[k] - delay,
                            predicted_s=(primary[k] + delay * S) / F,
                            prior_ms=before,
                            prior_error_ms=delays[k] - before,
                            prior_s=(primary[k] + before * S) / F,
                            fixed_error_ms=delays[k] - fixed,
                            direct_rms=p[idx + main[k]],
                            peak_rms=p[idx + second[k]],
                            at_pred=maxrms(center + delay),
                            mirror=maxrms(center - delay),
                            clip=int(
                                np.abs(pcm[tag][t[k] - 120 : t[k] + 121].astype(float)).max()
                                >= 32736
                            ),
                        )
                    )
    return trials


def collect(trials, calls):
    pairs = []
    for lo in (20, 30, 40, 50):
        batch = [r for r in trials if r["lo"] == lo]
        print(
            "band",
            lo,
            "n",
            len(batch),
            "hits within 1 ms (LOO line, constant) and median error",
            *[
                (
                    sum(abs(r[k]) <= 1 for r in batch),
                    round(float(np.median([abs(r[k]) for r in batch])), 4),
                )
                for k in ("residual_ms", "fixed_error_ms")
            ],
            "earlier only",
            sum(abs(r["prior_error_ms"]) <= 1 for r in batch),
            "of",
            sum(np.isfinite(r["prior_ms"]) for r in batch),
            "rms at prediction over 3x mirror",
            sum(r["at_pred"] > 3 * r["mirror"] for r in batch),
        )
    for n in groups:
        a, b = (
            [r for r in trials if r["series"] == n and r["lo"] == 30 and r["tag"] == t]
            for t in ("a15", "b19")
        )
        dd = np.array([j["direct"] - i["direct"] for i, j in zip(a, b)])
        de = np.array([j["return_sample"] - i["return_sample"] for i, j in zip(a, b)])
        print(n, "primary and secondary B-A lags ms", np.round(dd / S, 4), np.round(de / S, 4))
        for k, (i, j) in enumerate(zip(a, b)):
            expected = i["direct"] + np.median(np.delete(dd, k))
            pairs.append(
                dict(
                    series=n,
                    click=k + 1,
                    direct_lag_ms=dd[k] / S,
                    return_lag_ms=de[k] / S,
                    predicted_b_s=expected / F,
                    b_error_ms=(j["direct"] - expected) / S,
                    published_error_ms=(j["label_sample"] - expected) / S,
                )
            )
            if k == 4:
                print(
                    n,
                    "fifth B prediction, peak and mark difference",
                    np.round(
                        [expected / F, j["direct"] / F, (j["label_sample"] - expected) / S], 7
                    ),
                )
                for r in (i, j):
                    print(
                        n,
                        r["tag"],
                        "direct, predicted return (all other, earlier), observed return s",
                        np.round(
                            [
                                r["direct"] / F,
                                r["predicted_s"],
                                r["prior_s"],
                                r["return_sample"] / F,
                            ],
                            7,
                        ),
                    )
    return pairs


def time(tag, sample):
    return sample / F - (1.190 if tag == "b19" else 0)


def anchors(calls, pcm, credit):
    anchors = []
    for tag in ("a15", "b19"):
        for i, t in calls[tag].items():
            if not credit[tag, i] or i in [m[tag] for m in groups.values()]:
                continue
            comps = np.concatenate([q for j, q in calls[tag].items() if j != i])
            for k, (s, p) in enumerate(zip(t, ap.rms(pcm[tag], t))):
                x = time(tag, s)
                if not 120 <= x <= 150:
                    continue
                q = p.copy()
                for comp in comps:
                    j = idx + comp - s
                    if j + 900 >= 0 and j - 120 < len(q):
                        q[max(j - 120, 0) : j + 901] = np.nan
                pick = strongest(q, 10, 65)
                anchors.append(
                    dict(
                        tag=tag,
                        row=i,
                        click=k + 1,
                        common_time=x,
                        delay=pick / S,
                        level=q[idx + pick],
                        floor=pick <= 12 * S,
                    )
                )
    return anchors


def interpolate(trials, anchors, pcm):
    results = []
    for strict in (False, True):
        for tag in ("a15", "b19"):
            train = [r for r in anchors if r["tag"] != tag and (not strict or not r["floor"])]
            x, y = np.array([[r["common_time"], r["delay"]] for r in train]).T
            slope, bias, _, _ = theilslopes(y, x, method="joint")
            split = [x < 132, x > 136]
            xp = [np.median(x[q]) if np.any(q) else np.nan for q in split]
            yp = [np.median(y[q]) if np.any(q) else np.nan for q in split]
            test = [r for r in trials if r["tag"] == tag and r["lo"] == 30]
            profiles = ap.rms(pcm[tag], np.array([r["direct"] for r in test]))
            rows = []
            for r, p in zip(test, profiles):
                t = time(tag, r["direct"])
                estimate = slope * t + bias
                obs = r["delay_ms"]
                line = np.interp(t, xp, yp) if np.isfinite(xp).all() else np.nan
                offsets = [0, -10, -5, 5, 10]
                levels = [
                    p[idx + strongest(p, estimate + d - 2, estimate + d + 2)] for d in offsets
                ]
                rows.append(
                    dict(
                        test=tag,
                        omit_floor=strict,
                        series=r["series"],
                        click=r["click"],
                        time=t,
                        train_n=len(train),
                        slope=slope,
                        estimate=estimate,
                        observed=obs,
                        error=estimate - obs,
                        fixed_error=np.median(y) - obs,
                        block_error=line - obs,
                        rms=levels[0],
                        flank_max=max(levels[1:]),
                        **{f"level{d}": v for d, v in zip(offsets, levels)},
                    )
                )
            results.extend(rows)
            print(
                "other-tag reference for",
                tag,
                "omit floor",
                strict,
                "n, slope",
                len(train),
                round(slope, 4),
                "hits vs shifts 0,-10,-5,5,10",
                *[sum(abs(r["error"] + d) <= 2 for r in rows) for d in offsets],
                "mae, flat, block",
                np.round(
                    [
                        np.mean([abs(r[k]) for r in rows])
                        for k in ("error", "fixed_error", "block_error")
                    ],
                    3,
                ),
                "rms win",
                sum(r["rms"] > r["flank_max"] for r in rows),
            )
    return results


def main(root, out):
    calls, credit, pcm = ap.load(root)
    rows = series(calls, pcm)
    ap.save(out, "scene.csv", rows)
    ap.save(out, "paired.csv", collect(rows, calls))
    training = anchors(calls, pcm, credit)
    ap.save(out, "anchors.csv", training)
    ap.save(out, "other_tag.csv", interpolate(rows, training, pcm))
    return rows


if __name__ == "__main__":
    root, out = map(Path, sys.argv[1:])
    out.mkdir(exist_ok=True, parents=True)
    main(root, out)
