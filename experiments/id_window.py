"""#1486. Nested peak filtering and exact four-mark partition training."""
from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.optimize import minimize
from scipy.special import expit, log_softmax
import soundfile as sf


def pinned(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)
    return runpy.run_path(str(path))


def prepare(root, h, d, c):
    train, _, audio, cuts, _ = h["load"](root, False)
    ref, blocks, other, signals, lost = h["load"](root, True)
    assert not (audio & other or cuts & signals or lost)
    files = h["paths"](root, True)
    group = {name: min(blocks[name]) for name in files}
    data, minutes = {}, 0
    for name, pair in sorted(files.items()):
        x, fs = sf.read(pair[".wav"], always_2d=True)
        assert fs == 96000
        x = np.ascontiguousarray(x[:, 0])
        minutes += len(x)/(fs*60)
        t = d["detect"](x)
        features = c["describe"](x, t, d["SOS"])[0]
        _, links, _ = d["align"](pair[".xls"], t)
        labels = np.isin(np.arange(len(t)), list(links))
        # Matches cannot change on deleting a peak: separation >6 ms,
        # versus disjoint ±2 ms matching neighborhoods.
        assert np.all(np.diff(t) > 576)
        pulses = {}
        for k, j in enumerate(t):
            if j < 3168 or j+288 >= len(x):
                continue
            cur = h["pulse"](x, j, 96)
            if cur is not None and h["pulse"](x, j-2880, 96) is not None:
                pulses[k] = (*cur, sha256(x[j-288:j+289]).digest())
        data[name] = t, features, labels, links, pulses
    assert sum(len(v[0]) for v in data.values()) == 45026
    assert sum(len(v[3]) for v in data.values()) == 5409
    return files, group, data, ref, minutes, train, cuts


def event_fit(data, names):
    # #1480 fit with scores exposed for the second model.
    train = np.concatenate([data[n][1] for n in names])
    y = np.concatenate([data[n][2] for n in names])
    center, sd = train.mean(axis=0), train.std(axis=0)
    sd[sd == 0] = 1
    x = np.c_[np.ones(len(train)), (train-center)/sd]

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
    positives = (x @ ans.x)[y]
    cutoff = np.sort(positives)[-int(np.ceil(.8*len(positives)))]

    def score(query):
        z = np.c_[np.ones(len(query)), (query-center)/sd]
        return z @ ans.x

    return score, cutoff


def nested(data, group):
    groups = sorted(set(group.values()))
    assert len(groups) == 14
    cache, seen, signature_group = {}, {}, {}
    for omit in [(g,) for g in groups] + list(combinations(groups, 2)):
        names = sorted(n for n in data if group[n] not in omit)
        assert {group[n] for n in names} == set(groups)-set(omit)
        score, cutoff = event_fit(data, names)
        for dest in omit:
            outer = dest if len(omit) == 1 else next(g for g in omit if g != dest)
            assert outer in omit and dest in omit
            windows, peaks, unique = [], {}, set()
            for n in sorted(n for n in data if group[n] == dest):
                t, features, _, _, pulses = data[n]
                logits = score(features)
                kept = np.flatnonzero(logits >= cutoff)
                q = peaks[n] = t[kept]
                for k in np.flatnonzero(q[3:]-q[:-3] <= 57600):
                    ids = tuple(kept[k:k+4])
                    if not all(j in pulses for j in ids):
                        continue
                    key = n, ids
                    if key not in seen:
                        heights, shapes, signature = zip(*(pulses[j] for j in ids))
                        gaps = np.log(np.diff(t[list(ids)])/96000)
                        level = [abs(a-b) for a, b in combinations(heights, 2)]
                        sim = [abs(np.correlate(a, b, "full")[168:217]).max()
                               for a, b in combinations(shapes, 2)]
                        seen[key] = signature, np.r_[gaps, level, sim]
                    sig, tls = seen[key]
                    if signature_group.setdefault(sig, dest) != dest:
                        raise ValueError("Shared cuts across groups")
                    if sig in unique:
                        continue
                    unique.add(sig)
                    z = logits[list(ids)]
                    windows.append(dict(name=n, k=k, ids=ids, x=np.r_[tls, z, z.min(), z.mean()]))
            cache[outer, dest] = windows, peaks, frozenset(omit)
    assert len(cache) == 196
    return groups, cache


def align(rows, data, index):
    refs = []
    for r in rows:
        n = r["name"]
        seq = [data[n][3].get(j, -1) for j in r["ids"]]
        ok = seq[0] >= 0 and seq == list(range(seq[0], seq[0]+4))
        refs.append(index.get((n, seq[0]), -1) if ok else -1)
    return np.array(refs, dtype=int)


def softmax(train, y, test):
    center, sd = train.mean(axis=0), train.std(axis=0)
    sd[sd == 0] = 1
    fit = np.c_[np.ones(len(train)), (train-center)/sd]
    query = np.c_[np.ones(len(test)), (test-center)/sd]
    labels = np.eye(3)[y]

    def objective(theta):
        w = theta.reshape(-1, 3)
        logp = log_softmax(fit @ w, axis=1)
        loss = -(labels*logp).sum() + .5*(w[1:]**2).sum()
        grad = fit.T @ (np.exp(logp)-labels)
        grad[1:] += w[1:]
        return loss, grad.ravel()

    result = minimize(objective, np.zeros(3*fit.shape[1]), jac=True,
                      method="L-BFGS-B", options={"maxiter": 1000, "ftol": 1e-12})
    if not result.success:
        raise RuntimeError(result.message)
    p = np.exp(log_softmax(query @ result.x.reshape(-1, 3), axis=1))
    return p[:, 1:]


def decisions(p, high=False):
    keep = p.max(axis=1) >= .80 if high else p.max(axis=1) > .50
    return np.where(keep, p.argmax(axis=1)+1, 0)


def matched(test, baseline, p):
    # Post hoc: use only the completed file's original number of alerts.
    answer = np.zeros(len(test), dtype=int)
    names = np.array([r["name"] for r in test])
    for name in sorted(set(names)):
        idx = np.flatnonzero(names == name)
        assert np.all(np.diff([test[i]["k"] for i in idx]) > 0)
        n = np.count_nonzero(baseline[idx])
        chosen = idx[np.argsort(-p[idx].max(axis=1), kind="stable")[:n]]
        answer[chosen] = p[chosen].argmax(axis=1)+1
    return answer


def classify(data, group, groups, cache, ref):
    tests, peaks, outputs = [], {}, []
    for g in groups:
        rows, retained, excluded = cache[g, g]
        assert excluded == {g}
        pool = []
        for dest in groups:
            if dest != g:
                inner, _, excluded = cache[g, dest]
                assert excluded == {g, dest} and all(group[w["name"]] == dest for w in inner)
                pool.extend(inner)
        index = {(r["name"], r["k"]): r["y"] for r in ref if group[r["name"]] != g}
        y = np.maximum(align(pool, data, index), 0)
        x = np.stack([r["x"] for r in pool])
        z = np.stack([r["x"] for r in rows])
        print("training for", g, len(pool), np.bincount(y), "test", len(z))
        outputs.append(np.stack([softmax(x[:, :width], y, z[:, :width]) for width in (15, 21)]))
        tests.extend(rows)
        peaks.update(retained)
    return tests, peaks, np.concatenate(outputs, axis=1)


def report(preds, truth, aligned, rg, qg, shared, minutes):
    base = None
    for name, p in preds.items():
        labels = np.where(aligned >= 0, truth[aligned], -1)
        emit = p > 0
        correct = emit & (p == labels)
        baseline = correct if base is None else base
        base = baseline
        print("model", name, "abstain unsupported other wrong gained lost",
              sum(~emit), sum(emit & (labels < 0)), sum(emit & (labels == 0)),
              sum(emit & (labels > 0) & ~correct), sum(correct & ~baseline), sum(baseline & ~correct))
        print("groups emitting", len(set(qg[emit])), "nonmatches/min", sum(emit & ~correct)/minutes)

        def stats(r, q):
            n, m, c = int(sum((truth > 0) & r)), int(sum(emit & q)), int(sum(correct & q))
            return n, m, c, c/max(m, 1), c/max(n, 1), 2*c/max(n+m, 1)

        print("all", stats(True, True))
        print("unshared", stats(~shared, ~((aligned >= 0) & shared[aligned])))
        for g in sorted(set(qg)):
            print(g, *stats(rg == g, qg == g)[:3], "omit", stats(rg != g, qg != g)[3:])


def distinct_pairs(ref, aligned, baseline, matched_tlsq, group):
    """Post hoc recount of distinct file-local row pairs at the original quota."""
    key = {j: (r["name"], *sorted(set(r["rows"]))) for j, r in enumerate(ref) if r["y"]}
    assert all(len(k) == 3 for k in key.values())

    def recovered(p):
        return {key[j] for i, j in enumerate(aligned) if j in key and p[i] == ref[j]["y"]}

    available = set(key.values())
    old, new = recovered(baseline), recovered(matched_tlsq)
    print("distinct pairs: available old new added lost", len(available), len(old), len(new),
          len(new-old), len(old-new))
    for g in sorted(set(group.values())):
        omitted = {k for k in available if group[k[0]] == g}
        print("pair omission", g, len(available-omitted), len(old-omitted), len(new-omitted),
              "gain", len(new-omitted)-len(old-omitted))


def main(root, first, second, third):
    h = pinned(first, "7efdfd5c51ec6dbacb2924e787ae886c41458bb83b144f6ea6e6fa97eaaf89e9")
    d = pinned(second, "a2270427d0f65840bf4d3467a1e96924ea0c5196b41a5ad514f853806800cc59")
    c = pinned(third, "1e8a70b58937834fd7fe834a30e646c0f3f6e011a170c9c4c4714c99eb9102b7")
    files, group, data, ref, minutes, train, cuts = prepare(root, h, d, c)
    groups, cache = nested(data, group)
    tests, peaks, new = classify(data, group, groups, cache, ref)
    assert sum(map(len, peaks.values())) == 7922 and len(tests) == 4084
    old = c["assemble"](files, peaks, h, cuts)
    lookup = {(r["name"], r["k"]): r["x"][:15] for r in old}
    assert len(lookup) == len(tests)
    for r in tests:
        np.testing.assert_array_equal(r["x"][:15], lookup[r["name"], r["k"]])
    baseline = h["predict"](train, tests)[:, 2]
    truth = np.array([r["y"] for r in ref])
    aligned, reasons, paired = d["audit"](files, peaks, tests, ref)
    index = {(r["name"], r["k"]): i for i, r in enumerate(ref)}
    np.testing.assert_array_equal(align(tests, data, index), aligned)
    print("losses", Counter(reasons.values()), "intact", len(paired), "minutes", minutes)
    assert (sum(truth > 0), sum(baseline > 0),
            sum(baseline[i] == truth[j] for j, i in paired.items())) == (592, 426, 131)
    rg, qg = [np.array([group[r["name"]] for r in rows]) for rows in (ref, tests)]
    shared = (truth > 0) & np.array([r["shared"] for r in ref])
    old_p = softmax(np.stack([r["x"][:15] for r in train]), np.array([r["y"] for r in train]),
                    np.stack([r["x"][:15] for r in tests]))
    np.testing.assert_array_equal(decisions(old_p, True), baseline)
    np.testing.assert_array_equal(matched(tests, baseline, old_p), baseline)
    tls, tlsq = new
    distinct_pairs(ref, aligned, baseline, matched(tests, baseline, tlsq), group)
    report(dict(old=baseline, tls=decisions(tls), tlsq=decisions(tlsq),
                tls80=decisions(tls, True), tlsq80=decisions(tlsq, True),
                matchedTLS=matched(tests, baseline, tls),
                matchedTLSQ=matched(tests, baseline, tlsq)),
           truth, aligned, rg, qg, shared, minutes)


if __name__ == "__main__":
    main(*(Path(v) for v in sys.argv[1:]))
