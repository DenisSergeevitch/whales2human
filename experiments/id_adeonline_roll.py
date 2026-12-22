"""Five targets after seeding. T-1570 post-score diagnostic."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import id_adeonline as study
import id_adeonline_neither as direct
from id_adeonline_extract import al, base

modes = ["oracle", "self", "gated", "TA", "direct"]


def run(r, raw, models, modes=modes):
    t, labels = r["times"], r["labels"]
    band, env = al.preprocess_bandpass_env(raw)
    features = [base.extract_click_mono_features(ts, raw, band, env) for ts in t]
    tracker, err = base.run_causal_mono_tracker(t, None, "ICI")
    cache = {}

    def pair(i, j):
        if (i, j) not in cache:
            timing = base.compute_ici_pair_features(t[i], t[j], t, tracker[i], tracker[j], err[j])
            level, spec, _ = base.compute_non_ici_pair_features(features[i], features[j])
            cache[i, j] = np.r_[timing, level, spec]
        return cache[i, j]

    records = []
    end = -1
    for n, q in enumerate(r["q"]):
        start = q[-1]
        if q.min() <= end or start+5 > len(t):
            continue
        end = start+4
        ids = list(labels[q[[0, 2]]])
        truth = [ids.index(k) if k in ids else 2 for k in labels[start:end+1]]
        choices = []
        for mode in modes:
            model = "TA" if mode == "TA" else "TAS"
            hist = [list(q[:2]), list(q[2:4])]
            assignments = []
            for j in range(start, end+1):
                indices = hist[0] + hist[1]
                decision = 2
                if all(.05 <= t[j]-t[i] <= 2.50 for i in indices):
                    x = np.array([pair(i, j) for i in indices]).reshape(1, 2, 2, 20)
                    if j == start:
                        np.testing.assert_allclose(x[0], r["x"][n], atol=1e-5, rtol=1e-5)
                    if mode in ("direct", "ordered"):
                        reverse = mode == "ordered" and hist[1][0] > hist[0][0]
                        order = [1, 0] if reverse else [0, 1]
                        scores = models["direct"](x[:, order])[0, order]
                        if scores.max() >= .95:
                            decision = int(scores.argmax())
                    else:
                        scores = study.predict(x[:, :, :, study.columns[model]], models[model])[0].mean(1)
                        if scores[0] != scores[1] and (mode != "gated" or
                                (scores.max() >= .80 and scores.min() <= .20)):
                            decision = int(scores.argmax())
                assignments.append(decision)
                update = truth[j-start] if mode == "oracle" else decision
                if update < 2:
                    hist[update] = [j, hist[update][0]]
            choices.append(assignments)
        assert choices[0][0] == choices[1][0]
        records.append([truth] + choices)
    return np.array(records, dtype=int).reshape(-1, 1+len(modes), 5)


def report(title, arr):
    for i, mode in enumerate(modes, 1):
        for step in (range(6) if title == "all" else [0]):
            sub = arr if step == 0 else arr[:, :, step-1:step]
            y, p = sub[:, 0], sub[:, i]
            good = (p == y) & (y < 2)
            bad = (p != y) & (p < 2) & (y < 2)
            print(title, mode, step, len(y), good.sum(), bad.sum(), ((p == 2) & (y < 2)).sum(),
                  ((p < 2) & (y == 2)).sum(), (y == 2).sum(), np.all(p == y, axis=1).sum())


if __name__ == "__main__":
    root, folder = map(Path, sys.argv[1:])
    hashes = al.load_sha256_map(Path(__file__).with_name("adeon-listener.sha256"))
    data = {}
    for sp in al.HOLDOUT_MANIFEST:
        with np.load(folder/(sp.date_utc+".npz")) as f:
            if np.bincount(f["y"], minlength=3)[:2].min() >= 20:
                data[sp] = dict(f)
    results = []
    print("subset mode step blocks right wrong withheld neither_issued neither_total exact")
    for site in ("BLE", "SAV"):
        train = [r for sp, r in data.items() if sp.site != site]
        models = {k: study.fit(train, study.columns[k]) for k in ("TA", "TAS")}
        models["direct"] = direct.fit(train)
        files = []
        for sp, r in data.items():
            if sp.site == site:
                raw = al.load_flac_4ch(root/sp.filename, hashes[sp.filename])[:, 0].copy()
                blocks = run(r, raw, models)
                report(sp.date_utc, blocks)
                files.append(blocks)
        results.append(np.concatenate(files))
        report(site, results[-1])
    all_blocks = np.concatenate(results)
    report("all", all_blocks)
    report("closed", all_blocks[(all_blocks[:, 0] < 2).all(axis=1)])
