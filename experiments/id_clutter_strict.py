"""Exploratory detector sensitivity, #1480. Same arguments as id_clutter.py."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import runpy
import sys

import numpy as np
from scipy.signal import sosfiltfilt
import soundfile as sf

# Name/date cross-check documented in reply-profile-plan.md.
DATES = {"2022-07-09": ["027"], "2023-03-01": ["070"], "2023-03-02": ["086"],
         "2023-03-03": ["104"], "2023-03-04": ["109", "116"], "2023-03-07": ["157"],
         "2023-03-10": ["184", "192"], "2023-03-13": ["205", "221", "225"],
         "2023-03-15": ["232"]}
ARMS = ("original", "strict", "refit", "forward")


# Copied unchanged from #1477 id_detector_settings.py.
def stricter(x):
    z = sosfiltfilt(d["SOS"], x)
    scale = []
    for i in range(0, len(z), 9600):
        b = z[i:i+9600]
        scale.append(max(1e-12, np.median(abs(b-np.median(b)))/.67448975))
    a = abs(z)
    peaks = np.flatnonzero((a[1:-1] > a[:-2]) & (a[1:-1] >= a[2:])) + 1
    peaks = peaks[a[peaks] >= 24*np.asarray(scale)[peaks//9600]]
    blocked = np.zeros(len(x), bool)
    kept = []
    for k in peaks[np.argsort(-a[peaks], kind="stable")]:
        if not blocked[k]:
            kept.append(k)
            blocked[max(0, k-960):k+961] = True
    return np.array(sorted(kept), dtype=int)


def forward(t):
    kept = []
    for k in t:
        if not kept or k-kept[-1] > 960:
            kept.append(k)
    return np.array(kept, dtype=int)


def selections(files, group, c):
    peaks, labels, features, duration = {}, {}, {}, 0
    for name, pair in sorted(files.items()):
        x, fs = sf.read(pair[".wav"], always_2d=True)
        assert fs == 96000
        duration += len(x)/(fs*60)
        x = np.ascontiguousarray(x[:, 0])
        for kind, detect in (("old", d["detect"]), ("strict", stricter)):
            key = (kind, name)
            t = peaks[key] = detect(x)
            assert np.all(np.diff(t) > (576 if kind == "old" else 960))
            features[key] = c["describe"](x, t, d["SOS"])[0] if len(t) else np.empty((0, 21))
            links = d["align"](pair[".xls"], t)[1]
            labels[key] = np.isin(np.arange(len(t)), list(links))
    assert sum(len(peaks["old", n]) for n in files) == 45026
    assert sum(labels["old", n].sum() for n in files) == 5409
    arms = {arm: {} for arm in ARMS}
    for g in sorted(set(group.values())):
        test = sorted(n for n in files if group[n] == g)
        train = sorted(set(files)-set(test))
        assert len({group[n] for n in train}) == 13
        for kind, arm in (("old", "original"), ("strict", "refit")):
            x = np.concatenate([features[kind, n] for n in train])
            y = np.concatenate([labels[kind, n] for n in train])
            q = np.concatenate([features[kind, n] for n in test])
            keep = c["fit"](x, y, q)
            offsets = np.cumsum([len(peaks[kind, n]) for n in test])[:-1]
            for n, mask in zip(test, np.split(keep, offsets), strict=True):
                arms[arm][n] = peaks[kind, n][mask]
        for n in test:
            arms["strict"][n] = peaks["strict", n]
            arms["forward"][n] = forward(arms["original"][n])
    return arms, duration


def score(files, peaks, query, tls, ref):
    _, reasons, paired = d["audit"](files, peaks, query, ref)
    table, hits = {}, set()
    for n, pair in files.items():
        marks, links, _ = d["align"](pair[".xls"], peaks[n])
        table[n] = Counter(marks=marks, matched=len(links), peaks=len(peaks[n]))
    for r, pred in zip(query, tls, strict=True):
        table[r["name"]].update(windows=1, alerts=int(pred != 0))
    for j, r in enumerate(ref):
        if not r["y"]:
            continue
        row = table[r["name"]]
        row["positive"] += 1
        if j in reasons:
            row[reasons[j]] += 1
        else:
            row["intact"] += 1
            pred = tls[paired[j]]
            if pred == r["y"]:
                hits.add(j)
                row["hits"] += 1
            else:
                row["wrong" if pred else "withheld"] += 1
    for row in table.values():
        assert row["positive"] == sum(row[k] for k in
            ("unmatched", "interrupted", "span", "coverage", "withheld", "wrong", "hits"))
    return table, hits


def total(table, names):
    return sum((table[n] for n in names), Counter())


def f1(r):
    return 2*r["hits"]/(r["alerts"]+r["positive"])


def report(tables, group, minutes):
    files = sorted(group)
    print("minutes", minutes)
    for arm, table in tables.items():
        r = total(table, files)
        assert r["positive"] == 592 and r["marks"] == 5820
        if arm in ("original", "forward"):
            assert (r["hits"], r["alerts"]) == ((131, 426) if arm == "original" else (135, 428))
        print(arm, r, "event P R, TLS P R F1 nonmatches/min", r["matched"]/r["peaks"],
              r["matched"]/r["marks"], r["hits"]/r["alerts"], r["hits"]/r["positive"],
              f1(r), (r["alerts"]-r["hits"])/minutes)
        for n in files:
            b = table[n]
            print("file", arm, n, group[n], *(b[k] for k in (
                "positive", "unmatched", "interrupted", "span", "coverage", "withheld",
                "wrong", "intact", "hits", "alerts", "gained", "lost", "peaks", "matched")))

    def partition(label, names):
        inside = [total(tables[a], names) for a in ARMS]
        outside = [total(tables[a], set(files)-set(names)) for a in ARMS]
        print("omit", label, inside[0]["positive"],
              *(f"{r['hits']}/{r['alerts']}" for r in inside),
              *(f"{f1(outside[2])-f1(outside[j]):+.6f}" for j in (0, 1, 3)))
        return f1(outside[2]) > f1(outside[0])

    passed = [partition(g, [n for n in files if group[n] == g]) for g in sorted(set(group.values()))]
    dated = set()
    for date, stems in DATES.items():
        names = [n for n in files if n[7:] in stems]
        assert len(names) == len(stems) and len({group[n] for n in names}) == 1
        dated.update(names)
        partition(date, names)
    partition("dated", dated)
    partition("undated", set(files)-dated)
    r = total(tables["refit"], files)
    print("F1 pooled, deletion wins, P gate, R gate", f1(r) > f1(total(tables["original"], files)),
          sum(passed), 2*r["hits"] >= r["alerts"], 5*r["hits"] >= r["positive"])


def main(root, first, second):
    global d
    local = Path(__file__).with_name("id_clutter.py")
    assert sha256(local.read_bytes()).hexdigest() == "1e8a70b58937834fd7fe834a30e646c0f3f6e011a170c9c4c4714c99eb9102b7"
    c = runpy.run_path(str(local))
    h = c["pinned"](first, "7efdfd5c51ec6dbacb2924e787ae886c41458bb83b144f6ea6e6fa97eaaf89e9")
    d = c["pinned"](second, "a2270427d0f65840bf4d3467a1e96924ea0c5196b41a5ad514f853806800cc59")
    train, _, audio, cuts, _ = h["load"](root, False)
    ref, blocks, other, signals, lost = h["load"](root, True)
    assert not (audio & other or cuts & signals or lost)
    files = h["paths"](root, True)
    group = {n: min(blocks[n]) for n in files}
    assert len(set(group.values())) == 14 and len(train) == 2062
    arms, minutes = selections(files, group, c)
    queries = [c["assemble"](files, arms[arm], h, cuts) for arm in ARMS]
    tls = h["predict"](train, sum(queries, []))[:, list(h["FEATURES"]).index("TLS")]
    tables = {}
    for arm, query, pred in zip(ARMS, queries, np.split(tls, np.cumsum(list(map(len, queries)))[:-1]), strict=True):
        table, hits = score(files, arms[arm], query, pred, ref)
        if arm == "original":
            baseline = hits
        for label, subset in (("gained", hits-baseline), ("lost", baseline-hits)):
            for j in subset:
                table[ref[j]["name"]][label] += 1
        tables[arm] = table
    report(tables, group, minutes)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
