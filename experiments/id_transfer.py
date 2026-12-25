"""#1508. Transfer four-click ranking to merged 2015 stereo crops."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.signal import resample_poly
import soundfile as sf

m = runpy.run_path(str(Path(__file__).with_name("stereo_caller_label.py")))


def segments(root, rows):
    clips = []
    for i, row in m["join_clips"](rows):
        x, fs = sf.read(root/"S07"/f"{i}.wav", dtype="int16")
        assert fs == 120000 and x.shape[1] == 2
        assert abs(len(x)-fs*(row["duration"]+1)) <= 2.5
        clips.append((round((row["start"]-.5)*fs), i, x, row["cluster"]))
    merged = []
    shifts = Counter()
    for start, i, x, cluster in sorted(clips):
        if not merged or start >= merged[-1]["s"]+len(merged[-1]["pcm"]):
            merged.append(dict(s=start, pcm=x, clips=[i], cluster=cluster))
            continue
        r = merged[-1]
        assert cluster == r["cluster"]
        y = r["pcm"]
        p = start-r["s"]
        offsets = [k for k in range(-10, 11) if 0 <= p+k < len(y)
                   and np.array_equal(y[p+k:p+k+len(x)], x[:len(y)-p-k])]
        if len(offsets) != 1:
            raise ValueError((i, offsets))
        shifts.update(offsets)
        r["pcm"] = np.concatenate((y, x[len(y)-p-offsets[0]:]))
        r["clips"].append(i)
    for r in merged:
        x = r.pop("pcm")
        r["end"] = r["s"]+len(x)
        r["x"] = resample_poly(x[:, 0].astype(float)/32768, 4, 5)
    seconds = sum(r["end"]-r["s"] for r in merged)/fs
    assert len(merged) == 148 and round(seconds, 2) == 310.26
    print("segments, seconds, shifts, multiplicity", len(merged), seconds, shifts,
          Counter(len(r["clips"]) for r in merged))
    return merged


def windows(x, t, name, h, protected, seen, logits=None):
    for k in np.flatnonzero(t[3:]-t[:-3] <= 57600):
        a = t[k:k+4]
        if min(np.diff(a)) <= 576 or a[0] < 3168 or a[-1]+288 >= len(x):
            continue
        f = h["features"](x, a, 96)
        if f is None:
            continue
        sig = sha256(x[a[:, None]+np.arange(-288, 289)]).digest()
        if sig in protected or seen.setdefault(sig, name) != name:
            raise ValueError("Shared cuts")
        if logits is not None:
            z = logits[k:k+4]
            f = np.r_[f[:15], z, z.min(), z.mean()]
        yield dict(name=name, k=k, x=f, sig=sig)


def training(root, w, h, d, c):
    files, group, data, ref, _, train, protected = w["prepare"](root, h, d, c)
    groups = sorted(set(group.values()))
    assert len(groups) == 14
    peaks, logit = {}, {}
    for g in groups:
        use = sorted(n for n in group if group[n] != g)
        score, cutoff = w["event_fit"](data, use)
        for n in sorted(set(group)-set(use)):
            assert group[n] == g
            z = score(data[n][1])
            keep = z >= cutoff
            peaks[n], logit[n] = data[n][0][keep], z[keep]
    query = c["assemble"](files, peaks, h, protected)
    assert sum(map(len, peaks.values())) == 7922 and len(query) == 4084
    aligned, _, _ = d["audit"](files, peaks, query, ref)
    y = np.array([ref[j]["y"] if j >= 0 else 0 for j in aligned])
    assert np.count_nonzero(y) == 248
    features = []
    cuts = set(protected)
    cuts.update(h["load"](root, True)[3])
    previous = None
    for r in query:
        n, k = r["name"], r["k"]
        if n != previous:
            x = sf.read(files[n][".wav"], always_2d=True)[0][:, 0].copy()
            previous = n
        cuts.add(sha256(x[peaks[n][k:k+4, None]+np.arange(-288, 289)]).digest())
        z = logit[n][k:k+4]
        features.append(np.r_[r["x"][:15], z, z.min(), z.mean()])
    print("Remote training", np.bincount(y), flush=True)
    return train, np.stack(features), y, cuts, w["event_fit"](data, sorted(data))


def models(train, X, y, test, w):
    if not test:
        return {key: np.array([], int) for key in ("old", "TLS", "TLSQ", "pool TLS", "pool TLSQ")}
    z = np.stack([r["x"] for r in test])
    base = w["softmax"](np.stack([r["x"][:15] for r in train]),
                        np.array([r["y"] for r in train]), z[:, :15])
    old = w["decisions"](base, True)
    np.testing.assert_array_equal(w["matched"](test, old, base), old)
    out = {"old": old}
    for model, cols in (("TLS", 15), ("TLSQ", 21)):
        p = w["softmax"](X[:, :cols], y, z[:, :cols])
        out[model] = w["matched"](test, old, p)
        idx = np.argsort(-p.max(axis=1), kind="stable")[:np.count_nonzero(old)]
        pooled = np.zeros_like(old)
        pooled[idx] = 1+p[idx].argmax(axis=1)
        out["pool "+model] = pooled
    return out


def evaluate(root, rows, segments, test, preds, train, h, protected, seen):
    reference, pairs, mapped = [], {}, []
    counts = Counter()
    allmarks = sorted((t, r["line"], k) for r in rows for k, t in enumerate(r["t"]))
    index, lookup = {}, {}
    for n, seg in enumerate(segments):
        marks = [(round((t-seg["s"]/120000)*96000), i, j) for t, i, j in allmarks
                 if seg["s"] <= t*120000 < seg["end"]]
        t = np.array([a for a, _, _ in marks])
        peaks = seg["peaks"]
        candidates = []
        for j, a in enumerate(t):
            lo, hi = np.searchsorted(peaks, [a-192, a+193])
            candidates.extend((abs(a-peaks[k]), k, j) for k in range(lo, hi))
        rev = {}
        for _, k, j in sorted(candidates):
            if (n, k) not in lookup and j not in rev:
                lookup[n, k] = j
                rev[j] = k
        # Suppression makes the tolerance neighborhoods disjoint.
        if len(peaks):
            dist = abs(t[:, None]-peaks[None, :])
            assert np.all((dist <= 192).sum(axis=1) <= 1)
            assert len(rev) == sum(dist.min(axis=0) <= 192)
        counts.update(marks=len(t), matched=len(rev))
        for r in windows(seg["x"], t, n, h, protected, seen):
            k = r["k"]
            ids = [row for _, row, _ in marks[k:k+4]]
            j = len(reference)
            r["y"] = h["label"](ids)
            if r["y"]:
                pairs[j] = tuple(sorted(set(ids)))
                seq = [rev.get(i, -1) for i in range(k, k+4)]
                if min(seq) < 0:
                    counts["missing"] += 1
                elif seq != list(range(seq[0], seq[0]+4)):
                    counts["interrupted"] += 1
            index[n, k] = j
            reference.append(r)
    for r in test:
        seq = [lookup.get((r["name"], r["k"]+i), -1) for i in range(4)]
        ok = seq[0] >= 0 and seq == list(range(seq[0], seq[0]+4))
        mapped.append(index.get((r["name"], seq[0]), -1) if ok else -1)
    truth = np.array([r["y"] for r in reference])
    labels = np.array([truth[j] if j >= 0 else -1 for j in mapped], dtype=int)
    assert (counts["marks"], len(truth), len(pairs), len(set(pairs.values()))) == (1310, 635, 116, 45)
    print("reference", counts, np.bincount(truth), "intact", sum(labels > 0),
          "other losses", 116-sum(labels > 0)-counts["missing"]-counts["interrupted"])
    supplied = h["predict"](train, reference)[:, 2]
    all_hits = {"supplied": {j for j in pairs if supplied[j] == truth[j]}}
    all_alerts = {"supplied": [r["name"] for r, p in zip(reference, supplied) if p]}
    for key, pred in preds.items():
        all_hits[key] = {j for j, p, a in zip(mapped, pred, labels) if p and p == a}
        all_alerts[key] = [r["name"] for r, p in zip(test, pred) if p]
        print(key, "errors", Counter(int(a) for a, p in zip(labels, pred) if p and p != a))
    masks = {"all": set(range(len(segments))),
             "joined": {i for i, r in enumerate(segments) if len(r["clips"]) > 1}}
    for g in sorted({s["cluster"] for s in segments}):
        masks[g] = {i for i, r in enumerate(segments) if r["cluster"] == g}
    for label, use in masks.items():
        pos = {j for j in pairs if reference[j]["name"] in use}
        print(label, "segments, positives, hits/alerts by", len(use), len(pos), list(all_hits),
              [(len(s & pos), sum(n in use for n in all_alerts[k])) for k, s in all_hits.items()])
    minutes = sum(r["end"]-r["s"] for r in segments)/(60*120000)
    assert len(set(mapped)-{-1}) == sum(j >= 0 for j in mapped)
    for k, s in all_hits.items():
        n, h = len(all_alerts[k]), len(s)
        print(k, "precision recall F1 nonmatches/min", h/n if n else None,
              h/len(pairs), 2*h/(n+len(pairs)), (n-h)/minutes)
        print(k, "pairs, gained, lost", len({pairs[j] for j in s}),
              len(s-all_hits["old"]), len(all_hits["old"]-s))
    m["measure"](rows, root/"S07", Counter())
    delay = {r["line"]: r["delay"] for r in rows}
    for key in ("separated", "close", "unknown"):
        subset = set()
        for a, b in set(pairs.values()):
            typ = ("unknown" if delay[a] is None or delay[b] is None else
                   "separated" if abs(delay[a]-delay[b]) >= 4 else "close")
            if typ == key:
                subset.add((a, b))
        print(key, "pairs", len(subset), [len({pairs[j] for j in s} & subset) for s in all_hits.values()])


def main(root, first, second, third, fourth):
    if sha256(fourth.read_bytes()).hexdigest() != "68c8f2f38d6310201e8bce04a5abb6cfdca1bdba6e0984b613b8c01c013b3768":
        raise ValueError("Use #1486 at afc03b405")
    w = runpy.run_path(str(fourth))
    h = w["pinned"](first, "7efdfd5c51ec6dbacb2924e787ae886c41458bb83b144f6ea6e6fa97eaaf89e9")
    d = w["pinned"](second, "a2270427d0f65840bf4d3467a1e96924ea0c5196b41a5ad514f853806800cc59")
    c = w["pinned"](third, "1e8a70b58937834fd7fe834a30e646c0f3f6e011a170c9c4c4714c99eb9102b7")
    m["verify"](root)
    rows = m["load_rows"](root/m["S19A_NAME"])
    m["clusters"](rows)
    parts = segments(root, rows)
    train, X, y, protected, (score, cutoff) = training(root, w, h, d, c)
    test, seen, raw = [], {}, 0
    for n, part in enumerate(parts):
        x = part["x"]
        times = d["detect"](x)
        raw += len(times)
        z = score(c["describe"](x, times, d["SOS"])[0]) if len(times) else np.array([])
        part["peaks"] = times[z >= cutoff]
        test.extend(windows(x, part["peaks"], n, h, protected, seen, z[z >= cutoff]))
    print("raw retained test", raw, sum(len(r["peaks"]) for r in parts), len(test))
    preds = models(train, X, y, test, w)
    if test:
        np.testing.assert_array_equal(preds["old"], h["predict"](train, test)[:, 2])
    evaluate(root, rows, parts, test, preds, train, h, protected, seen)


if __name__ == "__main__":
    main(*(Path(v) for v in sys.argv[1:]))
