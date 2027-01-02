"""Fit on one other collection. Rebuild and evaluate alarms without direct worksheet access."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import base as b
from sklearn.ensemble import HistGradientBoostingClassifier
from collections import defaultdict
import numpy as np
from scipy.spatial import cKDTree
import csv

BUDGET = 223.496
POLICIES = {
    "learn": ("free", 0.90),
    "liberal": ("free", 0.50),
    "strict": ("free", 0.99),
    "cap": ("free", 0.50),
    "s01": ("simple", 12.0),
    "restricted": ("chain", 0.90),
}
EVENTS = "21c767067c88853052b4b4704aa81fbf0e3e3c677a8ae65b274ebea3e0900afb"
AUDIT = "2273d4c87570b62cb2f7896f3cb63662fd4007c8e38fa13a61eb11207e482ac2"


def read(path, digest):
    with b.inventory.checked(path, digest).open() as f:
        yield from csv.DictReader(f, delimiter="\t")


def references(run, training=None):
    ref = defaultdict(list)
    for r in read(run / "private-events.tsv", EVENTS):
        if training and r["panel"] != training:
            continue
        if r["mask"] != ("prefix" if training == "Remote" else "primary"):
            continue
        ref[r["file"]].append(tuple(int(r[c]) for c in ("x", "y", "z", "line")))
    return {f: np.array(a) for f, a in ref.items()}


def near(T, k, ref, dims=(0, 1, 2)):
    if ref is None:
        return np.full(len(T), -1)
    d, idx = cKDTree(ref[:, dims]).query(T[:, dims] * k + k // 2, p=np.inf)
    return np.where(d <= 3 * k, ref[idx, 3], -1)


def candidate(X, C, model):
    score = model.predict_proba(X)[:, 1]
    bank = {}
    for name, q in [("free", score), ("chain", score), ("simple", C[:, 7]), ("amplitude", C[:, 6])]:
        idx = np.flatnonzero(C[:, 5] == int(name == "chain"))
        order = idx[np.lexsort((C[idx, 0], -q[idx], C[idx, 2]))]
        best = order[np.r_[True, np.diff(C[order, 2]) != 0]] if len(order) else order
        bank[name] = (best, q[best])
    return bank


def alarm(C, bank):
    selection = defaultdict(list)
    for label, (name, cut) in POLICIES.items():
        I, S = bank[name]
        last, seen, balance = -25, 0.0, 0.0
        for j in I[S >= cut]:
            z = C[j, 2]
            if z - last < 25:
                continue
            if label in ("cap", "wide"):
                rate = BUDGET if label == "cap" else 450.0
                balance = min(16.0, balance + (z + 5 - seen) * rate / 3600000)
                seen = z + 5
                if balance < 1:
                    continue
                balance -= 1
            last = z
            selection[int(j)].append(label)
    return dict(selection)


class Portable:
    # Each pulse block contains relative level, contrast, share and 7 spectral levels.
    keep = list(range(7)) + [8, 9, 18, 19, 28, 29] + list(range(40, 46)) + list(range(47, 59))

    def __init__(self, model):
        self.model = model

    def predict_proba(self, X):
        return self.model.predict_proba(X[:, self.keep])


def model_for(train, refs, variant):
    features, targets = [], []
    for path, k, n, X, C in train:
        m = C[:, 5] == 0
        features.append(X[m])
        targets.append(near(C[m], k, refs.get(path.stem)) != -1)
    x, y = np.vstack(features), np.concatenate(targets)
    print("training on", len(train), "files", x.shape, "positives", y.sum(), flush=True)
    model = HistGradientBoostingClassifier(
        max_iter=140,
        learning_rate=0.08,
        max_leaf_nodes=15,
        min_samples_leaf=25,
        l2_regularization=2,
        early_stopping=False,
        random_state=122,
    )
    if variant == "portable":
        x = x[:, Portable.keep]
    model.fit(x, y, sample_weight=np.where(y, 10.0, 1.0))
    return Portable(model) if variant == "portable" else model


def checks(pcm, k, tree, model, C, S):
    cuts = {len(pcm) * 2 // 3}
    if S:
        end = int(C[sorted(S)[len(S) // 2], 2] + 5) * k
        cuts.update([end - 1, end])
    for n in sorted(cuts):
        v = b.features(pcm[:n], k, tree)
        if v is None:
            assert not any((C[i, 2] + 5) * k <= n for i in S)
            continue
        x, c = v
        pred = alarm(c, candidate(x, c, model))

        def comparable(U, s):
            return [(tuple(U[i, :6]), tuple(v)) for i, v in s.items() if (U[i, 2] + 5) * k <= n]

        assert comparable(C, S) == comparable(c, pred)
    return len(cuts)


def audit_energy(pcm, k, p, guesses, row):
    for m, (delay, _) in guesses.items():
        for d, tag in [(0, "hit"), (-30, "left"), (30, "right")]:
            for pos, sign, side in [(p.z, 1, "f"), (p.x, -1, "b")]:
                center = pos + sign * (delay + d) * k
                window = pcm[center - 12 * k - k // 2 - 1 : center + 12 * k + k // 2].astype(
                    "int64"
                )
                power = np.lib.stride_tricks.sliding_window_view(np.diff(window) ** 2, k)
                assert power.shape == (24 * k + 1, k)
                expected = int(power.sum(1).max() >= max(p.noise * 10, p.weakest / 16))
                assert row[m + side + tag] == expected


def measure(pcm, k, C, S, dic):
    checked = 0
    rows = []
    for j, names in sorted(S.items()):
        x, y, z, N, L = C[j, :5]
        p = b.sound.Opening(*(int(t) * k + k // 2 for t in (x, y, z)), N, int(L))
        methods = dic.forecast(p.y - p.x, p.z - p.y, k)
        guesses = {m: methods[m] for m in "OMR"}
        status = "tail" if len(pcm) - p.z < 510 * k else "early" if p.x < 510 * k else "full"
        row = dict(
            j=j,
            status=status,
            rail=b.sound.saturated(pcm, p, k),
            **{m + "d": v[0] for m, v in guesses.items()},
        )
        if status != "tail":
            row.update(b.stream.measure(pcm, k, p, guesses))
        if not checked and status == "full":
            audit_energy(pcm, k, p, guesses, row)
            checked = 1
        for mode in names:
            rows.append(dict(mode=mode, **row))
    return rows, checked


def match(C, idx, k, ref, dims=(0, 1, 2)):
    pairs = {}
    if ref is None:
        return pairs
    used = set()
    for j in idx:
        may = abs(C[j, list(dims)] * k + k // 2 - ref[:, dims]).max(1) <= 3 * k
        choices = set(ref[may, 3]) - used
        if choices:
            line = int(min(choices))
            pairs[j] = line
            used.add(line)
    return pairs


def coverage(C, bank, ref, k):
    pool = dict(all=np.flatnonzero(C[:, 5] == 0), **{q: v[0] for q, v in bank.items()})
    cap = {}
    for name, j in pool.items():
        n = near(C[j], k, ref)
        cap[name + "_n"] = len(j)
        cap[name + "_rows"] = len(set(n) - {-1})
    return cap


def rank_alarms(pool, minutes, denom):
    results = []
    for q, items in pool.items():
        ordered = sorted(items, key=lambda r: (-r[0], r[1], r[2]))
        scores = np.array([r[0] for r in ordered])
        good = np.array([r[3] >= 0 for r in ordered])
        unmatched = np.arange(1, len(items) + 1) - np.cumsum(good)
        for rate in (60, BUDGET, 450):
            ok = (unmatched <= rate * minutes / 60) & np.r_[scores[:-1] != scores[1:], True]
            n = int(np.flatnonzero(ok)[-1] + 1) if ok.any() else 0
            hit = int(good[:n].sum())
            results.append(
                dict(
                    method=q,
                    budget=rate,
                    n=n,
                    hit=hit,
                    miss=n - hit,
                    recall=round(hit / denom, 6),
                    unmatched_h=round((n - hit) * 60 / minutes, 4),
                    cut=round(float(scores[n - 1]), 7) if n else "NA",
                )
            )
    return results


def compare(segment, run):
    refs = references(run)
    audit = {(r["file"], int(r["line"])): r for r in read(run / "private-audit-marks.tsv", AUDIT)}
    extra = {
        (r["file"], int(r["line"])): r
        for r in read(run / "private-events.tsv", EVENTS)
        if r["mask"] == "primary"
    }
    findings, issues, frontiers = [], [], []
    pools = defaultdict(lambda: defaultdict(list))
    for path, k, n, C, bank, rows, cuts, verified in segment:
        f = path.stem
        panel, period, key = b.forecast.parts(f)
        base = dict(panel=panel, period=period, key=key, file=f)
        R = refs.get(f)
        size = 0 if R is None else len(R)
        findings.append(
            dict(
                **base,
                seconds=n / (k * 1000),
                rows=size,
                checks=cuts,
                audits=verified,
                **coverage(C, bank, R, k),
            )
        )
        for method, (idx, score) in bank.items():
            lines = match(C, idx[np.argsort(-score, kind="stable")], k, R)
            pools[panel][method].extend(
                (float(q), f, int(C[j, 2]), lines.get(j, -1)) for j, q in zip(idx, score)
            )
        for mode in POLICIES:
            selected = [r for r in rows if r["mode"] == mode]
            idx = [r["j"] for r in selected]
            assigned = match(C, idx, k, R)
            endpoint = match(C, idx, k, R, (0, 2))
            for r in selected:
                j = r["j"]
                line = assigned.get(j, -1)
                raw, before, hasfourth = 0, 0, 0
                if line > 0:
                    m, a = extra[f, line], audit[f, line]
                    first, third = int(m["first"]), int(m["third"])
                    if a["mark_tick"] != "na":
                        middle = int(m["y"]) - int(a["mark_tick"])
                        raw = int(max(abs(C[j, :3] * k + k // 2 - [first, middle, third])) <= 3 * k)
                    hasfourth = int(a["hasfourth"])
                    before = int(
                        any(
                            v == "1"
                            for col, v in a.items()
                            if col.endswith("marked")
                            and not col.startswith("local")
                            and int(a[col[:-6] + "d"]) >= 50
                        )
                    )
                issues.append(
                    dict(
                        **base,
                        **r,
                        line=line,
                        hit=int(line > 0),
                        pair=int(j in endpoint),
                        raw=raw,
                        before=before,
                        hasfourth=hasfourth,
                    )
                )
    for panel, pool in pools.items():
        panelrows = [r for r in findings if r["panel"] == panel]
        for r in rank_alarms(
            pool, sum(v["seconds"] for v in panelrows) / 60, sum(v["rows"] for v in panelrows)
        ):
            frontiers.append(dict(panel=panel, **r))
    return findings, issues, frontiers, extra


def main(s01, may, remote, run, dest, variant="transfer"):
    global POLICIES
    b.WAVES = variant in ("wave", "adapt")
    if b.WAVES:
        POLICIES = {k: v for k, v in POLICIES.items() if k in ("learn", "liberal", "cap")}
        POLICIES["wide"] = ("free", 0.50)
    elif variant != "transfer":
        POLICIES = {
            k: v
            for k, v in POLICIES.items()
            if k
            in (
                ("learn", "liberal", "strict", "cap")
                if variant == "within"
                else ("learn", "liberal")
            )
        }
    dest.mkdir(exist_ok=True, parents=True)
    paths = list(b.files(s01, may, remote))
    dic = b.clock.Dictionary(b.clock.read_dictionary(s01)[0])
    tree = cKDTree(dic.logs[:, :2])
    data = b.runaudio(paths, tree)
    print("Audio features", len(data), "files", sum(len(r[3]) for r in data), flush=True)
    streams = []
    groups = [("May", None, None), ("Remote", None, None)]
    if variant in ("within", "adapt"):
        groups = [
            (p, a, b_)
            for p, x, y in [("May", "2018-05-20", "2018-05-23"), ("Remote", "2022", "2023")]
            for a, b_ in [(x, y), (y, x)]
        ]
    for train, period, other in groups:

        def partition(r, training):
            label, date, _ = b.forecast.parts(r[0].stem)
            if variant == "adapt" and training:
                return date != other
            if period:
                return label == train and date == (period if training else other)
            return (label == train) == training

        refs = references(run, train)
        if variant == "adapt":
            refs.update(references(run, "Remote" if train == "May" else "May"))
        model = model_for([r for r in data if partition(r, True)], refs, variant)
        for path, k, n, X, C in [r for r in data if partition(r, False)]:
            bank = candidate(X, C, model)
            issued = alarm(C, bank)
            pcm, _ = b.forecast.read_sound(path)
            cuts = checks(pcm, k, tree, model, C, issued)
            rows, verified = measure(pcm, k, C, issued, dic)
            streams.append((path, k, n, C, bank, rows, cuts, verified))
        print("Scored transfer from", train, len(streams), "files", flush=True)
    findings, issues, frontiers, extra = compare(streams, run)
    b.forecast.table(dest / "coverage.tsv", findings)
    b.forecast.table(dest / "frontiers.tsv", frontiers)
    from summary import report, reference_noise

    report(dest, findings, issues, POLICIES)
    reference_noise(dest, extra, issues, POLICIES)
    if variant == "within":
        from deadline import check as deadlines

        audit = {
            (r["file"], int(r["line"])): r for r in read(run / "private-audit-marks.tsv", AUDIT)
        }
        deadlines(dest, streams, issues, extra, audit, POLICIES)


if __name__ == "__main__":
    if len(sys.argv) > 6:
        assert sys.argv[6] in ("transfer", "portable", "within", "wave", "adapt")

    def check(event, args):
        if event == "open" and str(args[0]).lower().endswith((".xls", ".xlsx")):
            raise PermissionError("Do not open spreadsheets in this run.")

    sys.addaudithook(check)
    main(*map(Path, sys.argv[1:6]), *sys.argv[6:])
