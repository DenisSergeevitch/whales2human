"""T-1477. Arguments: data root and pinned #1472 script."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.signal import butter, sosfiltfilt
import soundfile as sf
import xlrd

FS = 96000
SOS = butter(4, [2000, 24000], fs=FS, btype="bandpass", output="sos")


def detect(x):
    z = sosfiltfilt(SOS, x)
    block = FS//10
    threshold = []
    for i in range(0, len(z), block):
        a = z[i:i+block]
        threshold.append(8*max(1e-12, np.median(abs(a-np.median(a)))/.67448975))
    amp = abs(z)
    idx = np.flatnonzero((amp[1:-1] > amp[:-2]) & (amp[1:-1] >= amp[2:])) + 1
    idx = idx[amp[idx] >= np.asarray(threshold)[idx//block]]
    blocked = np.zeros(len(x), bool)
    peaks = []
    for j in idx[np.argsort(-amp[idx], kind="stable")]:
        if not blocked[j]:
            peaks.append(j)
            blocked[max(j-576, 0):j+577] = True
    t = np.array(sorted(peaks), dtype=int)
    assert np.all(np.diff(t) > 576)
    return t


def proposals(root, h, protected):
    detected, query, seen, lengths = {}, [], set(), {}
    files = h["paths"](root, True)
    for name, pair in sorted(files.items()):
        x, fs = sf.read(pair[".wav"], always_2d=True)
        assert fs == FS
        x = np.ascontiguousarray(x[:, 0])
        lengths[name] = len(x)
        peaks = detected[name] = detect(x)
        for k in np.flatnonzero(peaks[3:]-peaks[:-3] <= 57600):
            t = peaks[k:k+4]
            if t[0] < 3168 or t[-1]+288 >= len(x):
                continue
            feats = h["features"](x, t, 96)
            if feats is None:
                continue
            sig = sha256(x[t[:, None]+np.arange(-288,289)]).digest()
            if sig in protected:
                raise ValueError("Shared training cuts")
            if sig in seen:
                continue
            seen.add(sig)
            query.append(dict(name=name, k=k, x=feats))
        print("search", name, len(peaks), "cumulative windows", len(query), flush=True)
    return files, detected, query, lengths


def align(sheet_path, peaks):
    sheet = xlrd.open_workbook(str(sheet_path)).sheet_by_index(0)
    rows = {}
    for i in range(sheet.nrows):
        seq = tuple(round(v*FS) for v in sheet.row_values(i) if isinstance(v, (int,float)))
        if seq:
            rows.setdefault(seq, i)
    marks = sorted((t, i, j) for seq,i in rows.items() for j,t in enumerate(seq))
    edges = []
    for j, (t, _, _) in enumerate(marks):
        lo, hi = np.searchsorted(peaks, [t-192, t+193])
        edges.extend((abs(t-peaks[k]), k, j) for k in range(lo, hi))
    forward, reverse = {}, {}
    for _, k, j in sorted(edges):
        if k not in forward and j not in reverse:
            forward[k], reverse[j] = j, k
    return len(marks), forward, reverse


def audit(files, detected, query, reference):
    annotated = matched = 0
    links, reverse = {}, {}
    for name, peaks in detected.items():
        n, links[name], reverse[name] = align(files[name][".xls"], peaks)
        annotated += n
        matched += len(links[name])
    print("worksheet, detected, matched", annotated, sum(map(len, detected.values())), matched)
    index = {(r["name"], r["k"]): i for i,r in enumerate(reference)}
    aligned = np.full(len(query), -1)
    for i,r in enumerate(query):
        name, k = r["name"], r["k"]
        seq = [links[name].get(k+j, -1) for j in range(4)]
        if seq[0] >= 0 and seq == list(range(seq[0], seq[0]+4)):
            aligned[i] = index.get((name,seq[0]), -1)
    reasons, paired = {}, {}
    usable = {(r["name"],r["k"]):i for i,r in enumerate(query)}
    for j,r in enumerate(reference):
        if not r["y"]:
            continue
        name, k = r["name"], r["k"]
        seq = [reverse[name].get(k+a,-1) for a in range(4)]
        if min(seq) < 0:
            reasons[j] = "unmatched"
        elif seq != list(range(seq[0],seq[0]+4)):
            reasons[j] = "interrupted"
        elif detected[name][seq[-1]]-detected[name][seq[0]] > 57600:
            reasons[j] = "span"
        elif (name,seq[0]) not in usable:
            reasons[j] = "coverage"
        else:
            paired[j] = usable[name,seq[0]]
            assert aligned[paired[j]] == j
    assert len(paired)+len(reasons) == 592
    return aligned, reasons, paired


def main(root, script):
    if sha256(script.read_bytes()).hexdigest() != (
            "7efdfd5c51ec6dbacb2924e787ae886c41458bb83b144f6ea6e6fa97eaaf89e9"):
        raise ValueError("Use #1472 at cb5466deb")
    h = runpy.run_path(str(script))
    train, _, audio, cuts, _ = h["load"](root, False)
    files, detected, query, lengths = proposals(root, h, cuts)
    predicted = h["predict"](train, query)
    ref, blocks, other, signals, lost = h["load"](root, True)
    assert not (audio & other or cuts & signals or lost)
    truth = np.array([r["y"] for r in ref])
    assert np.count_nonzero(truth) == 592
    old = h["predict"](train, ref)
    aligned, reasons, paired = audit(files, detected, query, ref)
    print("upstream loss", Counter(reasons.values()), "remaining", len(paired))
    summarize(ref, old, truth, query, predicted, aligned, reasons, paired, blocks, lengths)


def summarize(ref, old, truth, query, predicted, aligned, reasons, paired, blocks, lengths):
    minutes = sum(lengths.values())/(FS*60)
    print("minutes", minutes, "queries", len(query))
    groups = sorted({min(b) for b in blocks.values()})
    rg, qg = [np.array([min(blocks[r["name"]]) for r in rows]) for rows in (ref,query)]
    labels = np.where(aligned >= 0, truth[aligned], -1)
    shared = (truth > 0) & np.array([r["shared"] for r in ref])
    drop = (aligned >= 0) & shared[aligned]
    print("shared positives", shared.sum(), "aligned", drop.sum())
    for col, model in ((1,"TL"), (2,"TLS")):
        pred = predicted[:, col]
        supplied = old[:, col]
        emit, pos = pred > 0, truth > 0
        correct = emit & (pred == labels)
        baseline = (supplied == truth) & pos
        print(model, "supplied", sum(supplied > 0), sum(baseline))
        print("groups emitting", len(set(qg[emit])), "unsupported", sum(emit & (labels < 0)),
              "Other", sum(emit & (labels == 0)), "wrong", sum(emit & (labels > 0) & ~correct))
        outcomes = reasons.copy()
        for j,i in paired.items():
            outcomes[j] = "hit" if correct[i] else ("wrong" if emit[i] else "no emission")
        assert sum(correct) == sum(v == "hit" for v in outcomes.values())
        print("positive outcomes", Counter(outcomes.values()))
        print("supplied hits", Counter(v for j,v in outcomes.items() if baseline[j]),
              "rescued", sum(v == "hit" and not baseline[j] for j,v in outcomes.items()))

        def stats(r, q):
            n, m, c = int(sum(pos & r)), int(sum(emit & q)), int(sum(correct & q))
            return n, m, c, c/max(1,m), c/max(1,n), 2*c/max(1,n+m)

        print("all", stats(True, True), "nonmatching/min", sum(emit & ~correct)/minutes)
        print("unshared", stats(~shared, ~drop))
        for g in groups:
            print(g, *stats(rg == g, qg == g)[:3], "omit", stats(rg != g, qg != g)[3:])


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
