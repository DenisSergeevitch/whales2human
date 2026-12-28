"""T-1286 training sensitivity. See training-plan.md. Read only pinned inputs."""
import argparse
import csv
import gzip
import hashlib
import runpy
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import numpy as np

HERE = Path(__file__).resolve().parent
load = runpy.run_path(str(HERE.parent / "right-whale-replies/rdata.py"))["load"]
check = runpy.run_path(str(HERE / "check.py"))


def verified(path, digest):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected version of {path.name}")
    return path


def inputs(folder, fit):
    if fit:
        path = verified(folder / "Manuscript_mtab_etab.Rd",
                        "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb")
    else:
        path = verified(folder / "Supplementary_data.Rdata",
                        "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8")
    data = load(path)
    m = data["mtab"]
    name, clock, rate, mark = (("Tag_ID", "Start_UTC", "fl_rate", "nBUZZ") if fit else
                               ("ind", "datetime", "fluken", "BUZZ_pres"))
    base = np.array(m["Session"]) == "Baseline" if fit else data["fitBool_baseline"] == 1
    tags = {}
    groups = check["TRAIN" if fit else "TEST"]
    for names in groups.values():
        for k in names:
            label, = {s for s in m[name] if s.endswith(k)}
            pos = np.flatnonzero(np.array(m[name]) == label)
            pos = pos[np.argsort(m[clock][pos])]
            raw = m[clock][pos] * 10
            t = np.rint(raw).astype(np.int64)
            assert np.max(abs(t - raw)) < 1e-4 and np.all(np.diff(t) == 600)
            x = m[mark][pos]
            x = np.where(np.isfinite(x), x, np.nan)
            # row is a one-based table position here, never an R row name.
            tags[k] = SimpleNamespace(t=t, row=pos + 1, label=label, base=base[pos],
                                      mark=np.minimum(x, 1), z=m["depth_first"][pos],
                                      stroke=m[rate][pos])
            if fit:
                tags[k].upas = m["UPAS_tsince"][pos]
    return tags


def readings(tags):
    yield "original", check["samples"](tags, check["TEST"])
    path = verified(HERE.parent / "buzz-key/reference.csv",
                    "e15928740edb2c4bf55448881eb01d27ce74e74dec62c82b9da954c380af6f61")
    additions = {}
    with path.open(newline="") as f:
        for r in csv.DictReader(f):
            if int(r["add_starts_per_row"]):
                for i in range(int(r["first_row"]), int(r["last_row"]) + 1):
                    assert i not in additions
                    additions[i] = r["deployment"]
    assert len(additions) == 257
    baseline = 0
    filled, dropped = tags.copy(), tags.copy()
    for k, expected in (("244a", 140), ("255b", 117)):
        tag = tags[k]
        fix = np.array([additions.get(i) == tag.label for i in tag.row])
        assert fix.sum() == expected and (tag.mark[fix] == 0).all()
        baseline += tag.base[fix].sum()
        filled[k] = SimpleNamespace(**{**vars(tag), "mark": np.where(fix, 1, tag.mark)})
        base = tag.base.copy()
        edges = np.flatnonzero(np.diff(np.r_[False, ~(tag.z < 15), False]))
        dives = 0
        for a, b in edges.reshape(-1, 2):
            if fix[a:b].sum() >= 5:
                base[a:b] = False
                dives += 1
        assert dives == 6
        dropped[k] = SimpleNamespace(**{**vars(tag), "base": base})
    assert baseline == 220
    yield "repaired", check["samples"](filled, check["TEST"])
    yield "dives out", check["samples"](dropped, check["TEST"])


def flags(path):
    verified(path, "40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b")
    result = {}
    with gzip.open(path, "rt", newline="") as f:
        for r in csv.DictReader(f):
            time = datetime.fromisoformat(r["start_utc"]).replace(tzinfo=timezone.utc)
            key = r["tag"], round(time.timestamp() * 10)
            assert key not in result and r["sonar"] in ("yes", "no")
            result[key] = r["session"], r["sonar"] == "yes"
    return result


def exclusions(tags, keys, other):
    used = set()
    hit = []
    for group, left, right in keys:
        native, external = [], []
        for k, row in zip(check["TRAIN"][group], (left, right)):
            tag = tags[k]
            i, = np.flatnonzero(tag.row == row)
            assert i >= 6
            for j in range(i - 6, i + 1):
                used.add((k, j))
                native.append(tag.upas[j] == 0)
                if other is not None:
                    session, value = other[tag.label, tag.t[j]]
                    assert session == "Baseline"
                    external.append(value)
        # Recheck the window union with only the two five-minute histories.
        for mask in (native, external):
            if mask:
                assert any(mask[:5] + mask[7:12]) == any(mask) == any(native)
        hit.append(any(native))
    missing = sum(not np.isfinite(tags[k].upas[j]) for k, j in used)
    print(len(used), "distinct training minutes,", missing, "without numeric UPAS_tsince")
    if other is not None:
        unmatched = different = used_different = 0
        for k, tag in tags.items():
            for j in np.flatnonzero(tag.base):
                match = other.get((tag.label, tag.t[j]))
                if match is None or match[0] != "Baseline":
                    unmatched += 1
                elif match[1] != (tag.upas[j] == 0):
                    different += 1
                    used_different += (k, j) in used
        print("Six training tags, Baseline unmatched / different / different and used",
              unmatched, different, used_different)
    return np.array(hit)


def score(train, test, remove):
    keys, x, y, design = train
    keep = ~remove
    # Both directions drop together. Recompute all three fits and scaling.
    subset = ([k for k, yes in zip(keys, keep) if yes], x[keep], y[keep], design[keep.repeat(2)])
    probabilities, contrast = check["forecast"](subset, test)
    group = np.array([key[0] for key in test[0]])
    losses = []
    for g in check["TEST"]:
        use = group == g
        values = check["scores"](test[2][use], probabilities[use], contrast[use])
        losses.append(values[:3])
    return np.array(losses)


def report(name, loss):
    h, c, f = loss.mean(axis=0)
    gains = loss[:, :2] - loss[:, 2:]
    omit = (gains[:, 1].sum() - gains[:, 1]) / 3
    print(name, *(f"{v:+.6f}" for v in (h, c, f, h-c, h-f, c-f, min(omit))),
          (gains[:, 1] > 0).sum(), (gains > 0).all(axis=1).sum())


def main(folder, headings):
    tags = inputs(folder, True)
    train = check["samples"](tags, check["TRAIN"])
    groups = np.array([key[0] for key in train[0]])
    assert [(groups == k).sum() for k in check["TRAIN"]] == [419, 145, 165]
    hit = exclusions(tags, train[0], flags(headings) if headings else None)
    rank = np.cumsum(groups == "199")
    assert np.array_equal(hit, (groups == "199") & (rank <= 132)) and hit.sum() == 132
    print("729 windows, first 132 of 419 on 199 flagged, history-only identical")
    if headings:
        print("729/729 complete matches, same exclusions with #3847")
    print("fit H C F H-C H-F C-F min_omit_C-F wins_C wins_both")
    test = dict(readings(inputs(folder, False)))
    assert test["original"][0] == test["repaired"][0]
    assert set(test["dives out"][0]) < set(test["original"][0])
    for name, sample in test.items():
        n = len(sample[0])
        singles = (sample[2].sum(axis=1) == 1).sum()
        assert len(set(sample[0])) == n
        print(name, n, "windows", singles, "singles")
        full = score(train, sample, np.zeros(len(hit), bool))
        h, c, f = full.mean(0)
        expected = {"original": (1121, 510, -.008582, .000631),
                    "repaired": (1121, 556, .019961, .009463),
                    "dives out": (948, 445, .022704, .010426)}
        assert (n, singles, round(h-f, 6), round(c-f, 6)) == expected[name]
        for label, losses in [("all", full), ("flagged-out", score(train, sample, hit)),
                              ("199-out", score(train, sample, groups == "199"))]:
            report(label, losses)
            if name == "repaired":
                if label == "flagged-out":
                    np.testing.assert_allclose(losses.mean(0), [.430697, .434458, .423939],
                                               rtol=0, atol=5e-7)
                for g, row in zip(check["TEST"], losses):
                    print(g, "H-F C-F", *(f"{v:+.6f}" for v in row[:2] - row[2]))

    later = np.array([score(train, test["repaired"],
                            (groups == "199") & (rank >= i) & (rank < i + 132))
                      for i in range(133, 289)])
    h, c, f = later.mean(axis=1).T
    by_pair = later[:, :, 1] - later[:, :, 2]
    wins = (by_pair > 0).sum(1)
    print("Later deletions", len(later), "with two C wins", (wins == 2).sum())
    assert len(later) == 156 and (wins == 2).all()
    assert np.all(by_pair[:, list(check["TEST"]).index("245")] < 0)
    for name, col in [("H-F", h-f), ("C-F", c-f), ("H-C", h-c), ("F", f),
                      ("245 C-F", by_pair[:, list(check["TEST"]).index("245")])]:
        print(name, f"{min(col):+.6f}", f"{max(col):+.6f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--headings", type=Path, help="optional pinned #3847 table")
    args = parser.parse_args()
    main(args.folder, args.headings)
