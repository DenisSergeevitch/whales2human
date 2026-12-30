"""Fresh-process acoustic-only pass for the forward legs of within-period training."""

from pathlib import Path
import sys
import json

sys.path.insert(0, str(Path(__file__).resolve().parent))
import base as b
from launch import alarm, candidate, model_for, references, measure
import numpy as np
from scipy.special import expit
from scipy.spatial import cKDTree

# The detectors were already specified. Stage fit reads only training labels
# from the fixed HTM export. Stage score refuses access to those exports.
PERIODS = {"May": ("2018-05-20", "2018-05-23"), "Remote": ("2022", "2023")}


def train(data, labels):
    refs = {}
    for panel, (day, _) in PERIODS.items():
        subset = [r for r in data if b.forecast.parts(r[0].stem)[1] == day]
        names = {r[0].stem for r in subset}
        refs = {k: v for k, v in references(labels, panel).items() if k in names}
        fitted = model_for(subset, refs, "within")
        yield panel, fitted


def export(fit):
    def node(t):
        return [
            int(t["feature_idx"]),
            float(t["num_threshold"]),
            int(t["left"]),
            int(t["right"]),
            int(t["is_leaf"]),
            float(t["value"]),
        ]

    return dict(
        bias=float(fit._baseline_prediction.item()),
        trees=[[node(t) for t in group[0].nodes] for group in fit._predictors],
    )


class PlainTrees:
    def __init__(self, stored):
        self.stored = stored

    def predict_proba(self, X):
        acc = np.full(len(X), self.stored["bias"])
        assert np.isfinite(X).all()

        def visit(nodes, index, ids):
            col, threshold, left, right, terminal, value = nodes[index]
            if terminal:
                acc[ids] += value
                return
            mask = X[ids, col].astype(float) <= threshold
            visit(nodes, left, ids[mask])
            visit(nodes, right, ids[~mask])

        for tree in self.stored["trees"]:
            visit(tree, 0, np.arange(len(X)))
        y = expit(acc)
        return np.column_stack((1 - y, y))


def main(mode, s01, may, remote, model, other):
    def guard(event, args):
        if event == "open":
            leaf = Path(str(args[0])).name
            if leaf.lower().endswith((".xls", ".xlsx")) or (
                mode == "score" and (leaf.startswith("private-") or leaf.endswith(".tsv"))
            ):
                raise PermissionError("Blocked non-acoustic input")

    sys.addaudithook(guard)
    assert mode in ("fit", "score")
    pins = b.inventory.pins()
    b.inventory.checked(s01, pins[b.inventory.S01])
    dictionary = b.clock.Dictionary(b.clock.read_dictionary(s01)[0])
    tree = cKDTree(dictionary.logs[:, :2])
    paths = []
    for f in sorted(pins):
        if f.endswith((".flac", ".WAV")):
            panel, day, _ = b.forecast.parts(Path(f).stem)
            if day == PERIODS[panel][mode == "score"]:
                paths.append(b.inventory.checked((may if panel == "May" else remote) / f, pins[f]))
    data = b.runaudio(paths, tree)
    if mode == "fit":
        models = {}
        for panel, fitted in train(data, other):
            blob = export(fitted)
            verify = PlainTrees(json.loads(json.dumps(blob)))
            for path, k, n, X, C in data:
                if b.forecast.parts(path.stem)[0] == panel:
                    np.testing.assert_allclose(
                        verify.predict_proba(X)[:, 1], fitted.predict_proba(X)[:, 1], rtol=1e-13
                    )
            models[panel] = blob
        model.write_text(json.dumps(models))
    else:
        models = json.loads(model.read_text())
        for panel in PERIODS:
            rows = []
            for path, k, n, X, C in data:
                if b.forecast.parts(path.stem)[0] != panel:
                    continue
                bank = candidate(X, C, PlainTrees(models[panel]))
                selected = {i: ["strict"] for i, tags in alarm(C, bank).items() if "strict" in tags}
                pcm, _ = b.forecast.read_sound(path)
                alarms, _ = measure(pcm, k, C, selected, dictionary)
                rows.extend(alarms)
            assert all(r["status"] == "full" for r in rows)
            print(
                panel,
                "strict later period",
                len(rows),
                {
                    t: round(float(np.mean([r[t] for r in rows])), 6)
                    for t in ("Ofhit", "Of", "Mf", "Rf", "Ob")
                },
            )


if __name__ == "__main__":
    main(sys.argv[1], *map(Path, sys.argv[2:]), *([None] if sys.argv[1] == "score" else []))
