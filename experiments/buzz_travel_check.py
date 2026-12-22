"""Independent source-row replay of travel-order probability cases."""

import csv
import hashlib
import math
import sys
import warnings
from collections import Counter
from pathlib import Path

import numpy as np
import rdata
from scipy.optimize import minimize
from scipy.special import expit

FILES = (
    ("Manuscript_mtab_etab.Rd", "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"),
    ("Supplementary_data.Rdata", "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"),
)
EARLY = {
    "199": ("199a", "199b", "199c"),
    "182": ("182a", "182b"),
    "186": ("186a", "186b"),
}
TEST = {
    "241": ("241a", "241b"),
    "245": ("244a", "245a"),
    "255": ("255b", "255c"),
    "259": ("259a", "259b"),
}
MINUTE = 60_000
BETA = math.log(1.5)


class Tag:
    def __init__(self, table):
        self.table = table
        self.times = sorted(table)
        if not all(b-a == MINUTE for a, b in zip(self.times, self.times[1:])):
            raise ValueError("nonuniform minute grid")

    def history(self, t):
        """Return #368 motion and five flags at this boundary, if complete."""
        if any(t - k * MINUTE not in self.table for k in range(5, -1, -1)):
            return None
        rows = [self.table[t - k * MINUTE] for k in range(5, -1, -1)]
        # tuple fields: source row, depth, stroke, buzz mark, baseline mask
        if not all(row[4] for row in rows[:5]):
            return None
        depths = [row[1] for row in rows]
        strokes = [row[2] for row in rows[:5]]
        flags = [row[3] for row in rows[:5]]
        if not all(math.isfinite(v) for v in depths + strokes) or any(v is None for v in flags):
            return None
        steps = np.diff(depths)
        motion = (
            depths[-1], math.log1p(max(depths[-1], 0)), steps[-1], abs(steps[-1]),
            sum(steps), sum(abs(v) for v in steps), strokes[-1], sum(strokes) / 5,
        )
        return motion, flags, rows[-1][0]


def read_inputs(folder):
    tags = {}
    for index, (filename, digest) in enumerate(FILES):
        path = folder / filename
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"digest mismatch: {filename}")
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
            source = rdata.read_rda(path)
        frame = source["mtab"]
        if index == 0:
            cols = ("Tag_ID", "Start_UTC", "depth_first", "fl_rate", "nBUZZ")
            base = frame.Session.eq("Baseline").fillna(False).to_numpy(bool)
            mask = set().union(*EARLY.values())
        else:
            cols = ("ind", "datetime", "depth_first", "fluken", "BUZZ_pres")
            base = np.asarray(source["fitBool_baseline"], bool).ravel()
            mask = set().union(*TEST.values())
        gathered = {name: {} for name in mask}
        for row, is_base in zip(frame[list(cols)].itertuples(index=True, name=None), base, strict=True):
            # pandas index label is row[0]; the remaining values follow cols.
            loc, full, utc, depth, stroke, buzz = row
            tag = str(full)[-4:]
            if tag not in gathered:
                continue
            raw_ms = float(utc) * 1000
            moment = round(raw_ms)
            if abs(moment - raw_ms) > 0.01 or moment % 100:
                raise ValueError(f"unexpected timestamp precision: {tag}")
            mark = int(float(buzz) > 0) if math.isfinite(float(buzz)) else None
            if moment in gathered[tag]:
                raise ValueError(f"duplicate timestamp: {tag} {moment}")
            gathered[tag][moment] = (int(loc), float(depth), float(stroke), mark, bool(is_base))
        tags.update({name: Tag(table) for name, table in gathered.items()})
    return tags


def cases_from_source(tags, group, names):
    result = []
    for b in names:
        rec = tags[b]
        for t in rec.times:
            hb = rec.history(t)
            if hb is None:
                continue
            bm, bflags, rb = hb
            if bm[0] < 20:
                continue
            # Prediction outcomes require three consecutive baseline boundaries.
            future_times = (t, t + MINUTE, t + 2 * MINUTE)
            if any(u not in rec.table or not rec.table[u][4] or not math.isfinite(rec.table[u][1])
                   for u in future_times):
                continue
            choices = []
            for a in names:
                if a == b:
                    continue
                donor = tags[a]
                # Recover the one possible donor boundary from its grid phase.
                lag_ms = 30_000 + (t - 30_000 - donor.times[0]) % MINUTE
                u = t - lag_ms
                ah = donor.history(u)
                if ah is not None:
                    am, aflags, _ = ah
                    choices.append((lag_ms, a, am, aflags, donor.table[u - MINUTE][0]))
            if not choices:
                continue
            lag_ms, a, am, aflags, ra = min(choices, key=lambda item: (item[0], item[1]))
            if sum(aflags[-2:]) != 1:
                continue
            x = int(aflags[-1])
            z0, z1, z2 = (rec.table[u][1] for u in future_times)
            y = int(abs(z2 - z1) < abs(z1 - z0))
            previous = abs(rec.table[t-MINUTE][1] - rec.table[t-2*MINUTE][1])
            h_features = (*bm, *bflags, bm[3] - previous)
            c_features = (*h_features, *am, *aflags[:3], abs(bm[0] - am[0]), lag_ms / 1000)
            result.append({
                "group": group, "a": a, "b": b, "ra": str(ra), "rb": str(rb),
                "x": x, "y": y, "Hf": h_features, "Cf": c_features,
            })
    return result


def probability_fit(train, held, feature, target):
    x = np.asarray([row[feature] for row in train], dtype=float)
    y = np.asarray([row[target] for row in train], dtype=float)
    center = x.mean(axis=0)
    scale = x.std(axis=0)
    scale[scale < 1e-10] = 1.0
    design = np.column_stack((np.ones(len(x)), (x - center) / scale))
    penalty = np.r_[0.0, np.full(x.shape[1], 10.0)]

    def objective(weights):
        eta = design @ weights
        loss = np.logaddexp(0.0, eta) - y * eta
        return loss.sum() + 0.5 * np.dot(penalty * weights, weights)

    def gradient(weights):
        eta = design @ weights
        p = expit(eta)
        return design.T @ (p - y) + penalty * weights

    fit = minimize(objective, np.zeros(design.shape[1]), jac=gradient, method="BFGS",
                   options={"gtol": 1e-9, "maxiter": 1000})
    if not fit.success and np.max(np.abs(gradient(fit.x))) > 1e-6:
        raise ArithmeticError(f"ridge optimizer did not converge: {fit.message}")
    held_x = np.asarray([row[feature] for row in held], dtype=float)
    held_design = np.column_stack((np.ones(len(held_x)), (held_x - center) / scale))
    return held_design @ fit.x


def main():
    if len(sys.argv) != 3:
        raise SystemExit("usage: python -I experiments/buzz_travel_check.py INPUT_DIR cases.csv")
    tags = read_inputs(Path(sys.argv[1]))
    with Path(sys.argv[2]).open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        required = {"group", "a", "b", "ra", "rb", "x", "y", "H", "C", "q", "F"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("case CSV missing required columns")
        submitted = list(reader)
    training = []
    for group, names in EARLY.items():
        development_rows = cases_from_source(tags, group, names)
        print("development", group, "n", len(development_rows))
        training.extend(development_rows)
    reconstructed = []
    for group, names in TEST.items():
        reconstructed.extend(cases_from_source(tags, group, names))

    def keyed(row):
        return tuple(row[key] for key in ("group", "a", "b", "ra", "rb"))

    expected = {keyed(row): row for row in reconstructed}
    if len(expected) != len(reconstructed):
        raise ValueError("duplicate source locator")
    observed = {}
    for row in submitted:
        key = keyed(row)
        if key in observed:
            raise ValueError(f"duplicate CSV case: {key}")
        observed[key] = row
    if set(expected) != set(observed):
        raise ValueError(f"case set mismatch: missing={len(expected.keys()-observed.keys())} "
                         f"extra={len(observed.keys()-expected.keys())}")
    pair_losses = []
    for group in TEST:
        held = [expected[key] for key in expected if key[0] == group]
        csv_rows = [observed[key] for key in expected if key[0] == group]
        h_logit = probability_fit(training, held, "Hf", "y")
        c_logit = probability_fit(training, held, "Cf", "y")
        q_logit = probability_fit(training, held, "Cf", "x")
        q = expit(q_logit)
        x = np.array([row["x"] for row in held], dtype=float)
        f = expit(c_logit + BETA * (x - q))
        probs = np.column_stack((expit(h_logit), expit(c_logit), q, f))
        for row, csv_row, values in zip(held, csv_rows, probs, strict=True):
            if int(csv_row["x"]) != row["x"] or int(csv_row["y"]) != row["y"]:
                raise ValueError(f"cue/outcome mismatch: {keyed(row)}")
            for name, value in zip(("H", "C", "q", "F"), values, strict=True):
                submitted_value = float(csv_row[name])
                if not math.isclose(submitted_value, value, abs_tol=2e-7):
                    raise ValueError(f"{name} probability mismatch: {keyed(row)}")
        outcomes = np.array([row["y"] for row in held])
        losses = []
        for p in probs[:, (0, 1, 3)].T:
            losses.append(float(np.mean(-np.log(np.where(outcomes == 1, p, 1-p)))))
        pair_losses.append(losses)
        print(group, "n", len(held), "x", dict(Counter(row["x"] for row in held)),
              "y", dict(Counter(row["y"] for row in held)), "H C F nats", *(f"{v:.8f}" for v in losses))
    print("equal-pair H C F nats", *(f"{v:.8f}" for v in np.mean(pair_losses, axis=0)))


if __name__ == "__main__":
    main()
