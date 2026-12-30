"""Made after the score: does "not shown" hang on a weight, a day, or the rule for the earlier whale?   python3 after.py"""
import numpy as np

import hour as H
F = H.F

short = {}


def two_minutes(c, names, curve):
    """the earlier whale told by two neighbouring minutes of its track, like the companion, and not by the whole track"""
    out = []
    for name in names:
        v, b, _, rec, site = H.flat(name, curve) if curve else H.PLAIN_TABLE("depth", name)
        with np.errstate(all="ignore"):
            import warnings
            warnings.simplefilter("ignore")
            hour = F.stamp(rec)
            v = v - F.usual(v, hour, rec, site)[:, None]
            past, nxt, whole = F.window(v, -2, -1), F.window(v, 1, 2), np.nanmean(v, 1)
            mid = np.nanmedian(b, 1)
        for s in np.unique(site):
            S = np.flatnonzero((site == s) & np.isfinite(whole))
            for i in S:
                away = abs(F.turn(mid[S] - mid[i])) >= F.APART
                here = S[(rec[S] == rec[i]) & (S != i) & away]
                before = S[F.earlier(hour[i] - hour[S]) & away]
                if not len(here) or not len(before):
                    continue
                pairs = [past[j][np.isfinite(past[j])] for j in before]
                for m in np.flatnonzero(np.isfinite(past[i]) & np.isfinite(nxt[i])):
                    J = here[np.isfinite(past[here, m])]
                    if len(J):
                        out.append((rec[i], s + rec[i].split(".")[1][:8], nxt[i, m], past[J, m], np.concatenate(pairs)))
    return out


def fit_as_scored(dev, at, how):
    """the coefficient fitted with the weights of the score, not with every recording alike"""
    if how == "forecast":
        w = np.ones(len(dev))
    else:
        g = np.unique([x[0 if how == "recording" else 1] for x in dev], return_inverse=True)[1]
        w = 1 / np.bincount(g)[g]
    return sum(k * np.mean(x[at]) * x[2] for k, x in zip(w, dev)) / sum(k * np.mean(x[at] ** 2) for k, x in zip(w, dev))


def parts(dev, test, how, refit=False):
    a, b = (fit_as_scored(dev, at, how) for at in (3, 4)) if refit else (H.fit(dev, 3), H.fit(dev, 4))
    day = np.unique([x[1] for x in test], return_inverse=True)[1]
    if how == "forecast":
        w = np.ones(len(test))
    else:
        g = np.unique([x[0 if how == "recording" else 1] for x in test], return_inverse=True)[1]
        w = 1 / np.bincount(g)[g]
    return np.stack([np.bincount(day, w * np.array([np.mean((x[2] - k * x[at]) ** 2) for x in test])) for k, at in ((0, 3), (a, 3), (b, 4))], 1)


def say(label, S):
    boot = S[np.random.default_rng(0).integers(len(S), size=(4000, len(S)))].sum(1)
    t = S.sum(0)
    q = np.percentile((boot[:, 2] - boot[:, 1]) / boot[:, 0], [2.5, 97.5])
    print(f"  {label:52s} {100 * (t[2] - t[1]) / t[0]:+5.1f}% ({100 * q[0]:+.1f} to {100 * q[1]:+.1f}), {len(S)} days")


curve = H.curves()
for label, c in (("A. depth as published", None), ("B. distance taken out", curve)):
    print(label)
    dev, test = (H.cases(F.FILES[k][0], c) for k in ("development", "test"))
    for how in ("recording", "forecast", "day"):
        say(f"companion more than earlier, every {how} alike", parts(dev, test, how))
    for how in ("forecast", "day"):
        say(f"every {how} alike, coefficients fitted the same way", parts(dev, test, how, refit=True))
    S = parts(dev, test, "recording")
    left = [100 * (t[2] - t[1]) / t[0] for t in (S.sum(0) - x for x in S)]
    print(f"  one day left out: {min(left):+.1f}% to {max(left):+.1f}%")
    for name in F.FILES["test"][0]:
        say(f"season {name}", parts(dev, H.cases([name], c), "recording"))
    say("earlier whale told by two minutes, as the companion", parts(*(two_minutes(None, F.FILES[k][0], c) for k in ("development", "test")), "recording"))
