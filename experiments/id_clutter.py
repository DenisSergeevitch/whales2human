"""#1480. Held-group peak filtering before #1477 four-mark assembly."""
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.signal import sosfiltfilt
from scipy.special import expit
import soundfile as sf

FS = 96000


def pinned(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)
    return runpy.run_path(str(path))


def log(x):
    return np.log(np.maximum(x, 1e-12))


def describe(x, peaks, sos):
    z = sosfiltfilt(sos, x)
    block = FS//10
    scale = []
    for i in range(0, len(z), block):
        a = z[i:i+block]
        scale.append(max(1e-12, np.median(abs(a-np.median(a)))/.67448975))
    amp = abs(z[peaks])
    snr = amp / np.array(scale)[peaks//block]
    assert np.all(snr >= 8)
    cuts = np.pad(z, 288)[peaks[:, None]+np.arange(577)]
    energy = cuts**2
    total = energy.sum(axis=1)
    left, right = cuts[:, 192:288], cuts[:, 289:385]
    norms = np.linalg.norm(left, axis=1)*np.linalg.norm(right, axis=1)
    corr = np.divide(abs((left*right).sum(axis=1)), norms,
                     out=np.zeros_like(norms), where=norms > 0)
    power = energy.mean(axis=1)
    basic = np.column_stack((log(amp), log(snr), log(power), log(amp/np.sqrt(power)),
                             energy[:, 264:313].sum(axis=1)/total,
                             energy[:, 192:385].sum(axis=1)/total, corr))
    context = []
    for i, t in enumerate(peaks):
        lo, hi = np.searchsorted(peaks, [t-FS, t+FS+1])
        values = [log(amp[i]/np.median(amp[lo:hi]))]
        mid = []
        for idx in (np.arange(i-1, lo-1, -1), np.arange(i+1, hi)):
            gaps = abs(peaks[idx]-t)
            ok = (gaps > 2880) & (gaps <= 28800)
            mid.append(gaps[ok])
            similar = abs(20*np.log10(amp[idx]/amp[i])) <= 6
            values.extend(log(np.r_[gaps[:2], FS, FS][:2]/FS))
            values.extend([sum(gaps <= 2880), sum(ok), sum(gaps > 28800), sum(ok & similar)])
        past, future = mid
        values.append(abs(np.log(past[:, None]/future)).min() if past.size and future.size else 3.)
        context.append(values)
    return np.column_stack((basic, context)), amp, snr


def fit(train, y, test):
    center = train.mean(axis=0)
    sd = train.std(axis=0)
    sd[sd == 0] = 1
    x = np.c_[np.ones(len(train)), (train-center)/sd]
    z = np.c_[np.ones(len(test)), (test-center)/sd]

    def objective(w):
        logits = x @ w
        loss = np.sum(np.logaddexp(0., logits)-y*logits) + .5*w[1:]@w[1:]
        grad = x.T @ (expit(logits)-y)
        grad[1:] += w[1:]
        return loss, grad

    ans = minimize(objective, np.zeros(x.shape[1]), jac=True, method="L-BFGS-B",
                   options={"ftol": 1e-12, "maxiter": 1000})
    if not ans.success:
        raise RuntimeError(ans.message)
    # Logits preserve order and avoid rounding probabilities near one.
    positives = (x @ ans.x)[y]
    cutoff = np.sort(positives)[-int(np.ceil(.8*len(positives)))]
    return z @ ans.x >= cutoff


def selections(files, raw, blocks, detector):
    data, labels, simple, totals = {}, {}, {}, {}
    for name, pair in sorted(files.items()):
        x, fs = sf.read(pair[".wav"], always_2d=True)
        assert fs == FS
        data[name], amp, snr = describe(x[:, 0], raw[name], detector["SOS"])
        simple[name] = amp, snr
        totals[name], links, _ = detector["align"](pair[".xls"], raw[name])
        labels[name] = np.array([i in links for i in range(len(raw[name]))], dtype=bool)
    assert (sum(map(len, raw.values())), sum(v.sum() for v in labels.values()),
            sum(totals.values())) == (45026, 5409, 5820)
    picked = {"raw": raw, "learned": {}, "amplitude": {}, "snr": {}}
    stack = lambda d, names: np.concatenate([d[n] for n in names])
    groups = sorted({min(v) for v in blocks.values()})
    assert len(groups) == 14
    for g in groups:
        test = sorted(blocks[g])
        train = sorted(set(files)-set(test))
        keep = fit(stack(data, train), stack(labels, train), stack(data, test))
        print("held", g, len(keep), sum(keep), flush=True)
        for name, mask in zip(test, np.split(keep, np.cumsum([len(raw[n]) for n in test])[:-1])):
            peaks = raw[name]
            picked["learned"][name] = peaks[mask]
            for arm, values in zip(("amplitude", "snr"), simple[name]):
                idx = np.argsort(-values, kind="stable")[:mask.sum()]
                picked[arm][name] = peaks[np.sort(idx)]
    return picked, groups


def assemble(files, peaks, h, protected):
    # #1477 proposal loop with retained timestamps substituted before windowing.
    seen, query = set(), []
    for name, pair in sorted(files.items()):
        x, fs = sf.read(pair[".wav"], always_2d=True)
        assert fs == FS
        x = np.ascontiguousarray(x[:, 0])
        times = peaks[name]
        for k in np.flatnonzero(times[3:]-times[:-3] <= 57600):
            t = times[k:k+4]
            if t[0] < 3168 or t[-1]+288 >= len(x):
                continue
            feats = h["features"](x, t, 96)
            if feats is None:
                continue
            sig = sha256(x[t[:, None]+np.arange(-288, 289)]).digest()
            if sig in protected:
                raise ValueError("Shared training cuts")
            if sig not in seen:
                query.append(dict(name=name, k=k, x=feats))
                seen.add(sig)
    return query


def main(root, first, second):
    h = pinned(first, "7efdfd5c51ec6dbacb2924e787ae886c41458bb83b144f6ea6e6fa97eaaf89e9")
    d = pinned(second, "a2270427d0f65840bf4d3467a1e96924ea0c5196b41a5ad514f853806800cc59")
    train, _, audio, cuts, _ = h["load"](root, False)
    ref, blocks, other, signals, lost = h["load"](root, True)
    assert not (audio & other or cuts & signals or lost)
    truth = np.array([r["y"] for r in ref])
    assert np.count_nonzero(truth) == 592
    old = h["predict"](train, ref)
    files, raw, original, lengths = d["proposals"](root, h, cuts)
    arms, groups = selections(files, raw, blocks, d)
    for name, peaks in arms.items():
        print("ARM", name, flush=True)
        query = original if name == "raw" else assemble(files, peaks, h, cuts)
        predicted = h["predict"](train, query)
        aligned, reasons, paired = d["audit"](files, peaks, query, ref)
        if name == "raw":
            assert (len(paired), len(query), sum(predicted[:, 2] > 0),
                    sum(predicted[i, 2] == truth[j] for j, i in paired.items())) == (68, 41631, 3063, 32)
        from collections import Counter
        print("upstream", Counter(reasons.values()), "remaining", len(paired))
        totals = []
        for g in groups:
            hits = retained = marked = 0
            for key in sorted(blocks[g]):
                n, links, _ = d["align"](files[key][".xls"], peaks[key])
                hits += len(links)
                retained += len(peaks[key])
                marked += n
            totals.append([hits, retained, marked])
            print("events", g, hits, retained, marked)
        c, n, m = np.sum(totals, axis=0)
        print("events all", c, n, m, c/n, c/m)
        d["summarize"](ref, old, truth, query, predicted, aligned, reasons, paired, blocks, lengths)


if __name__ == "__main__":
    main(*(Path(v) for v in sys.argv[1:]))
