"""Compare wrong-time rejection at exactly 80 percent original retention."""
import argparse
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from panel import panel
from slices import paths, verify
from close_lead import FILTER


def scorer(path):
    source = Path(path).resolve()
    digest = sha256(source.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if digest != "879974eda70d9d26b7df7fa6bf6648b2968342c4311144ea8d77651ca5c32f48":
        raise ValueError("expected #5744 compare.py")
    sys.path.insert(0, str(source.parent))
    import compare
    if Path(compare.__file__).resolve() != source:
        raise ValueError("unexpected scorer")
    return compare


def operating_point(original, crossed):
    if len(original) != len(crossed) or not len(original):
        raise ValueError("empty or unmatched arms")
    a, b = np.round(np.array([original, crossed], dtype=float), 10)
    if not np.isfinite([a, b]).all():
        raise ValueError("invalid train score")
    n = len(a)
    # Descending rank ceil(4n/5). Fractional credit applies to both arms.
    cutoff = np.sort(a)[-((4*n + 4) // 5)]
    tied = (4*n - 5*int(sum(a > cutoff))) / (5*int(sum(a == cutoff)))

    def mass(scores):
        return int(sum(scores > cutoff)) + tied*int(sum(scores == cutoff))

    if abs(mass(a) - 0.8*n) > 1e-10:
        raise ArithmeticError("unequal retention")
    return (float(cutoff), tied, int(sum(a == cutoff)), int(sum(b == cutoff)),
            mass(a), 1 - mass(b)/n)


def extract(samples, ticks, radius, model):
    return [model.features(samples[t-radius:t+radius].astype(np.float64), radius, FILTER)
            for t in ticks]


def compare_eight(a, b, eight, radius, model):
    ref, partner = zip(*eight)
    left, right = extract(a, ref, radius, model), extract(b, partner, radius, model)
    for i in (0, 4):
        # Swap intact partner trains. Recenter dB separately for each quartet.
        yield [np.diagonal(model.matrices(left[i:i+4], right[j:j+4]), axis1=1, axis2=2).mean(axis=1)
               for j in (i, 4-i)]


def summarize(mode, rows):
    rejection = np.array(rows)
    gaps = np.round(rejection[:, 0] - rejection[:, 1], 12)
    loo = (gaps.sum() - gaps) / (len(gaps) - 1)
    print("duration date_mean_shape date_mean_level gap wins ties losses omit_min omit_max gate")
    held = round(gaps.mean(), 12) >= .10 and sum(gaps > 0) > len(gaps)/2 and round(loo.min(), 12) > 0
    print(mode, *(f"{x:.8f}" for x in (*rejection.mean(axis=0), gaps.mean())),
          sum(gaps > 0), sum(gaps == 0), sum(gaps < 0),
          f"{loo.min():.8f}", f"{loo.max():.8f}", bool(held))


def run(directory, model):
    selected = panel()
    if len(selected) < 5:
        return
    files = {dt: paths(dt, r, p) for dt, (r, p, _) in selected.items()}
    for names in files.values():
        for name in names:
            verify(directory / name, name)
    for radius in (1200, 600):
        rates = []
        print("date ms n metric cutoff keep_at_cutoff original_ties crossed_ties retained rejected_fraction")
        for day, (_, _, groups) in selected.items():
            a, b = (np.load(directory / name, mmap_mode="r", allow_pickle=False) for name in files[day])
            values = np.array([pair for _, eight in groups
                               for pair in compare_eight(a[0], b, eight, radius, model)])
            row = []
            for k, name in enumerate(("shape", "level")):
                threshold, weight, same, moved, mass, rejected = operating_point(*values[:, :, k].T)
                print(day, radius//50, len(values), name, f"{threshold:.10f}", f"{weight:.8f}",
                      same, moved, f"{mass:.1f}", f"{rejected:.8f}")
                row.append(rejected)
            rates.append(row)
        summarize(radius//50, rates)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("directory", type=Path)
    cli.add_argument("compare", type=Path, help="pinned #5744 compare.py")
    args = cli.parse_args()
    run(args.directory, scorer(args.compare))
