"""Frozen matched forecast for one spent blue whale encounter."""
import argparse
import hashlib
import json
import os
from pathlib import Path

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.io import loadmat

HASHES = {
    "Bm190916-TDR14 lunges.mat": "1f8cd07da6f16f99ce53b86ed7779284fbb94bf1a2bcf02f13d639f6b4682359",
    "Bm190916-TDR15 lunges.mat": "719ccac468d92efa34c5a643ec87a0c1dbd2d4bde04c62da5602beb99efb2918",
    "Bm190916-TDR14 1Hzprh.mat": "083608e75c62bcdadd44cc3b69afde315947e743b5c36dd89687459b2a711618",
    "Bm190916-TDR15 1Hzprh.mat": "b4c84e3c2693e93e973a274e004e329dfc00f36d019849cf4ffa47ea88a8cef3",
}
SCALES = np.array([25, 1, 30, 1] * 2)
OFFSETS = (0, -5, -2, 2, 5)


def clock(values, scale):
    return np.floor((values - 719529) * 86400 * scale + 0.5).astype(np.int64)


def load(directory, tag):
    name = "Bm190916-TDR" + tag
    paths = [directory / (name + suffix) for suffix in (" 1Hzprh.mat", " lunges.mat")]
    for path in paths:
        with path.open("rb") as stream:
            actual = hashlib.file_digest(stream, "sha256").hexdigest()
        if actual != HASHES[path.name]:
            raise ValueError(f"Unexpected SHA-256 for {path.name}")
    raw = loadmat(paths[0], variable_names=["DN", "p", "tagon"])
    dn, p, tagon = (raw[key].ravel() for key in ("DN", "p", "tagon"))
    if not (len(dn) == len(p) == len(tagon)) or not np.isfinite(dn).all():
        raise ValueError(f"Invalid depth sample arrays: {name}")
    if np.any(dn[1:] < dn[:-1]):
        raise ValueError(f"Out-of-order depth samples: {name}")
    t = clock(dn, 1)
    starts, counts = np.unique(t, return_counts=True)
    unique = np.isin(t, starts[counts == 1], assume_unique=False)
    worn = tagon == 1
    valid = unique & worn & np.isfinite(p) & (p >= 0)
    pressure = np.full(int(t[-1] - t[0] + 1), np.nan)
    pressure[t[valid] - t[0]] = p[valid]
    # Prefix counts let the continuous coverage checks use the original seconds.
    gaps = np.r_[0, np.cumsum(~np.isfinite(pressure))]
    data = loadmat(paths[1], variable_names=["LungeDN", "AuditDN", "AuditType"])
    lunges = data["LungeDN"].ravel()
    finite = np.isfinite(lunges)
    lunge = np.unique(clock(lunges[finite], 1000))
    audit_dn, kind = (data[key].ravel() for key in ("AuditDN", "AuditType"))
    if len(audit_dn) != len(kind):
        raise ValueError(f"Mismatched audit arrays: {name}")
    finite_audit = np.isfinite(audit_dn)
    if not np.isin(kind[finite_audit], [1, 2, 3]).all():
        raise ValueError(f"Undocumented finite audit type: {name}")
    marks = np.unique(np.c_[clock(audit_dn[finite_audit], 1000), kind[finite_audit].astype(int)], axis=0)
    return {
        "first": int(t[0]), "span": (int(t[worn][0]), int(t[worn][-1])),
        "pressure": pressure, "gaps": gaps, "lunge": lunge, "marks": marks,
        "duplicates": [int(np.count_nonzero(finite) - len(lunge)), int(np.count_nonzero(finite_audit) - len(marks))],
    }


def covered(tag, start, end):
    lo = start - tag["first"]
    hi = end - tag["first"] + 1
    return 0 <= lo < hi < len(tag["gaps"]) and tag["gaps"][hi] == tag["gaps"][lo]


def feature(tag, t, lunges):
    depth = tag["pressure"]
    i = t - tag["first"]
    now = t * 1000
    prior = int(np.searchsorted(lunges, now, side="right"))
    elapsed = min(300, (now - int(lunges[prior - 1])) / 1000) if prior else 300
    count = prior - int(np.searchsorted(lunges, now - 120_000))
    return [depth[i], (depth[i] - depth[i - 5]) / 5, elapsed, count]


def issue(a, b, t, a_lunges, b_lunges):
    if not all(covered(tag, t - 300, t) for tag in (a, b)):
        return "past_coverage", None
    for tag in (a, b):
        i = t - tag["first"]
        if np.any(tag["pressure"][i - 5:i + 1] < 10):
            return "shallow", None
    now = t * 1000
    if np.searchsorted(b_lunges, now, side="right") > np.searchsorted(b_lunges, now - 5000):
        return "recent_B_lunge", None
    return None, np.array(feature(a, t, a_lunges) + feature(b, t, b_lunges)) / SCALES


def assessment(a, b, t):
    reason, x = issue(a, b, t, a["lunge"], b["lunge"])
    if reason is not None:
        return reason, None, None
    if not all(covered(tag, t + 1, t + 20) for tag in (a, b)):
        return "future_coverage", None, None
    future = np.searchsorted(b["lunge"], t * 1000, side="right")
    event = int(future < len(b["lunge"]) and b["lunge"][future] <= (t + 20) * 1000)
    return None, x, event


def isolated(mark_times, mark, landmark):
    return (
        np.searchsorted(mark_times, landmark * 1000, side="right")
        - np.searchsorted(mark_times, mark - 30_000) == 1
    )


def overlaps(t, selected):
    return any(abs(t - earlier) <= 20 for earlier in selected)


def match(a, b, t, x, assigned):
    earliest = max(t - 1200, t // 1800 * 1800)
    mark_times = a["marks"][:, 0]
    best_distance = float("inf")
    best = None
    for s in range(t - 21, earliest - 1, -1):
        if overlaps(s, assigned):
            continue
        before = np.searchsorted(mark_times, (s - 30) * 1000)
        after = np.searchsorted(mark_times, s * 1000, side="right")
        if before != after:
            continue
        reason, comparison, outcome = assessment(a, b, s)
        if reason:
            continue
        delta = comparison - x
        distance = float(delta @ delta)
        if np.max(np.abs(delta)) <= 2 and distance < best_distance:
            best_distance = distance
            best = (s, comparison, outcome)
    return best


def rows(a, original, shift):
    b = dict(original)
    b["first"] += shift
    b["span"] = tuple(edge + shift for edge in b["span"])
    b["lunge"] = b["lunge"] + shift * 1000
    lo, hi = max(a["span"][0], b["span"][0]), min(a["span"][1], b["span"][1])
    mark_times = a["marks"][:, 0]
    result = []
    opportunity = []
    selected = []
    seen = set()
    for mark, kind in a["marks"]:
        if kind != 2 or not lo * 1000 <= mark <= hi * 1000:
            continue
        mark = int(mark)
        t = (mark + 999) // 1000
        row = {"mark": mark, "t": t}
        opportunity.append(row)
        if not isolated(mark_times, mark, t):
            row["reason"] = "other_audit_mark"
            continue
        if t in seen:
            row["reason"] = "duplicate_landmark"
            continue
        seen.add(t)
        reason, x, y = assessment(a, b, t)
        if reason:
            row["reason"] = reason
            continue
        # Removing all future event annotations cannot change the issued features or mark flag.
        al = a["lunge"][a["lunge"] <= t * 1000]
        bl = b["lunge"][b["lunge"] <= t * 1000]
        trimmed_times = mark_times[mark_times <= t * 1000]
        prior_reason, prior_x = issue(a, b, t, al, bl)
        if prior_reason or not np.array_equal(x, prior_x) or not isolated(trimmed_times, mark, t):
            raise AssertionError("Forecast changes after removing future annotations")
        row["observed"] = y
        control = match(a, b, t, x, selected)
        selected.append(t)
        if control is None:
            row["reason"] = "no_match"
            continue
        s, cx, cy = control
        selected.append(s)
        row.update({"control": s, "control_outcome": cy})
        result.append((row, x, cx))
    return result, opportunity


def fit(x, y, other):
    design = np.column_stack((np.ones(len(x)), x))
    penalty = np.diag([0] + [0.1 * len(x)] * x.shape[1])
    beta = np.linalg.solve(design.T @ design + penalty, design.T @ y)
    predictions = np.clip(np.column_stack((np.ones(len(other)), other)) @ beta, 0, 1)
    return predictions, beta[-1]


def score(pairs, opportunity):
    from collections import Counter

    counts = Counter(row.get("reason", "matched") for row in opportunity)
    summary = {"candidate": len(opportunity), "attrition": dict(counts),
               "issued": sum("observed" in row or row.get("reason") == "future_coverage" for row in opportunity)}
    by_block = {}
    if pairs:
        block = np.repeat([r["t"] // 7200 for r, _, _ in pairs], 2)
        x = np.array([v for _, position, control in pairs for v in (position, control)])
        y = np.array([v for r, _, _ in pairs for v in (r["observed"], r["control_outcome"])])
        indicator = np.tile([1, 0], len(pairs))
        augmented = np.column_stack((x, indicator))
        for held in sorted(set(block)):
            test = block == held
            if np.unique(y[~test]).size != 2:
                continue
            base, _ = fit(x[~test], y[~test], x[test])
            add, coefficient = fit(augmented[~test], y[~test], augmented[test])
            if coefficient <= 0:
                add = base
            observed = y[test]
            losses = (np.array([base, add]) - observed) ** 2
            for i, j in enumerate(np.flatnonzero(test)[::2]):
                row = pairs[j // 2][0]
                row["base"] = base[2 * i:2 * i + 2].tolist()
                row["augmented"] = add[2 * i:2 * i + 2].tolist()
            by_block[int(held)] = {
                "pairs": len(observed) // 2, "baseline": float(losses[0].mean()),
                "augmented": float(losses[1].mean()), "marked_gain": float((losses[0, ::2] - losses[1, ::2]).mean()),
            }
    scored = [row for row, _, _ in pairs if "base" in row]
    discordant = sum(r["observed"] != r["control_outcome"] for r in scored)
    gains = [b["baseline"] - b["augmented"] for b in by_block.values()]
    enough = (
        len(scored) >= 12 and len(by_block) >= 3 and discordant >= 4
        and len({r[key] for r in scored for key in ("observed", "control_outcome")}) == 2
    )
    summary.update({"matched": len(pairs), "scored": len(scored), "blocks": list(by_block.values()),
                    "discordant": discordant, "marked_events": sum(r["observed"] for r in scored),
                    "control_events": sum(r["control_outcome"] for r in scored)})
    passes = False
    if gains:
        for key in ("baseline", "augmented", "marked_gain"):
            summary[key] = float(np.mean([b[key] for b in by_block.values()]))
        summary["gain"] = float(np.mean(gains))
        omit = [float(np.mean(gains[:i] + gains[i + 1:])) for i in range(len(gains))] if len(gains) > 1 else []
        summary["omit_gain"] = omit
        passes = summary["gain"] >= 0.01 and summary["marked_gain"] > 0 and bool(omit) and min(omit) > 0
    summary["verdict"] = "insufficient coverage" if not enough else "positive exploratory" if passes else "forecast failed"
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("--private-cases", type=Path)
    args = parser.parse_args()
    a, b = (load(args.input_dir, tag) for tag in ("14", "15"))
    public = {"duplicate_lunges_audit": [a["duplicates"], b["duplicates"]], "offsets": {}}
    private = {}
    reference = {}
    for shift in OFFSETS:
        pairs, candidates = rows(a, b, shift)
        outcome = {row["mark"]: row["observed"] for row in candidates if "observed" in row}
        summary = score(pairs, candidates)
        if shift == 0:
            reference = outcome
        common = outcome.keys() & reference.keys()
        summary["common_nominal_outcomes"] = len(common)
        summary["changed_nominal_outcomes"] = sum(outcome[mark] != reference[mark] for mark in common)
        public["offsets"][shift] = summary
        private[shift] = candidates
    if args.private_cases:
        args.private_cases.write_text(json.dumps(private, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(public, indent=2))


if __name__ == "__main__":
    main()
