"""Post-review diagnostics using only the frozen 2019 primary forecasts."""

import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean, pvariance


def main(path):
    pairs = defaultdict(list)
    counts = defaultdict(Counter)
    seen = set()
    for line in path.read_text().splitlines():
        if not line.startswith("row "):
            continue
        (_, group, phase, a, ra, b, rb, rb2, _, flag, outcome, _,
         base, q, updated, saved) = line.split()
        if phase != "0":
            continue
        key = (group, a, ra, b, rb, rb2)
        assert key not in seen
        seen.add(key)
        x, q = int(flag), float(q)
        residual = x - q
        error = int(outcome[0]) - int(outcome[1]) - float(base)
        assert abs(float(updated) - float(base) - .10 * residual) < 2e-12
        assert abs(float(saved) - (error**2 - (error - .10 * residual)**2)) < 2e-12
        counts[x][outcome] += 1
        pairs[group].append((x, q, residual, error))

    assert {g: len(v) for g, v in pairs.items()} == {"241": 638, "245": 232, "255": 362, "259": 191}
    for x, c in sorted(counts.items()):
        print("A", x, "windows", c.total(), "B first", c["10"] + c["11"],
              "second", c["01"] + c["11"], "both", c["11"], "neither", c["00"])

    def equal_pairs(fn):
        return fmean(fmean(fn(r, e) for _, _, r, e in rows) for rows in pairs.values())

    for group, rows in sorted(pairs.items()):
        positive = [q for x, q, _, _ in rows if x]
        negative = [q for x, q, _, _ in rows if not x]
        auc = fmean((a > b) + .5 * (a == b) for a in positive for b in negative)
        flags, _, residuals, _ = zip(*rows)
        print(group, "AUC", f"{auc:.6f}", "residual/flag variance",
              f"{pvariance(residuals) / pvariance(flags):.6f}")

    # For e = beta*r + noise orthogonal to r, expected gain is (2*w*beta - w**2)*Q.
    Q = equal_pairs(lambda r, e: r * r)
    loss = equal_pairs(lambda r, e: e * e)
    slope = equal_pairs(lambda r, e: r * e) / Q
    print("Q", f"{Q:.8f}", "loss", f"{loss:.8f}", "slope", f"{slope:.6f}")
    print("w=.10 gain at beta=0", f"{-.01 * Q:.8f}",
          "beta=.10 gain / observed loss", f"{.01 * Q / loss:.4%}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
