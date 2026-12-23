"""Score #1152 BLE dates using the frozen SAV training data only."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import id_adeonline as study
import id_adeonline_neither as direct
import id_adeonline_roll as roll
from id_adeonline_ble import manifest, al, source
from id_adeonline_check import history


def read(path):
    with np.load(path, allow_pickle=False) as archive:
        return dict(archive)


def join(files):
    # Index offsets keep disjoint-history reservations local to each file.
    offset, indices = 0, []
    for r in files:
        assert r["site"] == "BLE"
        indices.append(r["q"] + offset)
        offset += len(r["times"])
        audit = []
        answers = []
        for j in range(len(r["times"])):
            result = history(r["times"], r["labels"], j)
            if result is not None:
                ids, prev = result
                target = r["labels"][j]
                audit.append(prev + [j])
                answers.append(ids.index(target) if target in ids else 2)
        assert np.array_equal(np.array(audit).reshape(-1, 5), r["q"])
        assert np.array_equal(answers, r["y"])
    return dict(x=np.concatenate([r["x"] for r in files]),
                y=np.concatenate([r["y"] for r in files]), q=np.concatenate(indices))


def report(tag, rows):
    s, d, g = map(np.array, zip(*rows))
    gain = s[:, 3]-s[:, 2]
    pooled = g.sum(0)
    print(tag, "T A TA TAS latest swap", s.mean(0), "gain", gain.mean(),
          "disjoint", np.nanmean(d, axis=0))
    print(tag, "gate direct", pooled.tolist(), direct.rates(pooled).tolist())


if __name__ == "__main__":
    folder, replicate, audio = map(Path, sys.argv[1:])
    dates = {}
    for sp in manifest():
        dates.setdefault(sp.date_utc, []).append(sp)
    train = []
    for sp in al.HOLDOUT_MANIFEST:
        if sp.site == "SAV":
            r = read(folder/(sp.date_utc+".npz"))
            if np.bincount(r["y"], minlength=3)[:2].min() >= 20:
                train.append(r)
    assert len(train) == 7
    models = {k: study.fit(train, cols) for k, cols in study.columns.items()}
    models["direct"] = direct.fit(train)
    hashes = al.load_sha256_map(source/"audio.sha256")
    results, eligible = {}, {}
    for day, specs in dates.items():
        files = [read(replicate/(Path(sp.filename).stem+".npz")) for sp in specs]
        r = join(files)
        support = np.bincount(r["y"], minlength=3)
        print("support", day, specs[0].amar, sum(int(f["tracks"]) for f in files),
              sum(len(f["labels"]) for f in files), *support)
        if support[:2].min() < 20:
            continue
        scores, n, disjoint, _ = study.evaluate(r, models)
        counts = direct.evaluate(r, models["direct"], models["TAS"], False)[:2]
        print("held", day, *scores.round(6), *n, *disjoint[2:4].round(6), *counts[0, :3], *counts[1, :3])
        results[day] = scores, disjoint, counts
        eligible[day] = list(zip(specs, files))
    recorders = sorted({dates[k][0].amar for k in results})
    print("minimum support", len(results) >= 4 and len(recorders) == 2)
    if not results:
        raise SystemExit("No supported dates")
    report("all", list(results.values()))
    for unit in recorders:
        report(unit, [v for k, v in results.items() if dates[k][0].amar == unit])
    for day in results:
        rest = [v for k, v in results.items() if k != day]
        if rest:
            scores, _, counts = map(np.stack, zip(*rest))
            rates = direct.rates(counts.sum(0))
            print("omit", day, round((scores[:, 3]-scores[:, 2]).mean(), 6),
                  round(rates[1, 0]-rates[0, 0], 6), *rates[1].round(6))
    blocks = []
    for day, items in eligible.items():
        by_file = []
        for sp, r in items:
            raw = al.load_flac_4ch(audio/sp.filename, hashes[sp.filename])[:, 0].copy()
            by_file.append(roll.run(r, raw, models))
        blocks.append(np.concatenate(by_file))
        roll.report(day, blocks[-1])
    roll.report("all", np.concatenate(blocks))
