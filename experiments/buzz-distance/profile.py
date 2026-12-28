"""After review: vary only the comparison depth, keeping Side controls fixed."""
import argparse
import csv
import hashlib
from itertools import permutations
from pathlib import Path
from runpy import run_path

import numpy as np


PARENT = Path(__file__).resolve().parents[1] / "towards-buzz"


def data(folder):
    for name, digest in [
        ("towards_buzz.py", "51676bf35d3bdde2ea92ceb8261ff733a8188a1f83336eaebc682a9a03a0e497"),
        ("other_dates.py", "50c8b60639d099f761582fb9a6cc14fb0975292c785b149241667b67d2902fb8"),
    ]:
        if hashlib.sha256((PARENT / name).read_bytes()).hexdigest() != digest:
            raise ValueError("Expected the T-2061 readers from 4716f7aa")
    other = run_path(str(PARENT / "other_dates.py"))
    tb = other["tb"]
    for name, digest in tb.SHA.items():
        with (folder / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError("Unexpected input version")
    clicks, base = tb.read(folder)
    more, minutes = other["read"](folder)
    dates = tb.NEAR.copy()
    for date, (_, tags) in other["DATES"].items():
        dates[date] = {k: other["origin"](more[k], minutes[k])[0] for k in tags}
        for k in tags:
            clicks[k] = more[k]
            base[k] = minutes[k][0], minutes[k][2]
    for date, offsets in dates.items():
        tracks = {k: tb.Whale(clicks[k], offset, base.get(k)) for k, offset in offsets.items()}
        for b in tracks.values():
            b.learn(60)
        for a, b in permutations(tracks, 2):
            pair = tb.Pair(date, tracks[a], tracks[b])
            if len(pair.g) > 96 and len(pair.at):
                yield date[:10], a, b, tracks[a], tracks[b], pair


def contributions(a, b, pair):
    g = pair.g
    d = a.depth(g-5) - b.depth(g)
    sign = np.sign(d)
    fitted = sign * (b.past(g) @ b.w - d)
    observed = sign * (b.depth(g+60) - b.depth(g) - d)
    # Case counts minus their uniform redistribution within each Side group.
    group = np.column_stack((a.hunt(g-5), b.hunt(g), sign))
    ids = np.unique(group, axis=0, return_inverse=True)[1].ravel()
    counts = np.bincount(pair.at, minlength=len(g))
    weights = counts - (np.bincount(ids, counts) / np.bincount(ids))[ids]
    inside = (np.minimum(abs(fitted), abs(observed)) < 30)[pair.at].sum()
    return np.r_[fitted, observed], np.r_[weights, -weights], len(pair.at), inside


def profile(label, parts, curves=None, *, quiet=False):
    """Evaluate sum w |x-y| at every slope change and at the three reference points."""
    groups = list(parts)
    n = sum(row[2] for row in groups)
    y = np.concatenate([row[0] for row in groups])
    w = np.concatenate([row[1] for row in groups]) / n
    if quiet:
        return y, w, 1, 0
    order = np.argsort(y)
    y, w = y[order], w[order]
    x = np.unique(np.r_[-30., 0., 30., y[(abs(y) < 30) & (w != 0)]])
    left = np.searchsorted(y, x)
    mass, moment = np.r_[0., np.cumsum(w)], np.r_[0., np.cumsum(y * w)]
    v = x * (2 * mass[left] - mass[-1]) - 2 * moment[left] + moment[-1]
    lo, zero, hi = v[0], v[x == 0][0], v[-1]
    q = zero - (lo + hi) / 2
    # w is positive for fitted distances and negative for observed distances.
    np.testing.assert_allclose(q, -w @ np.maximum(0, 30 - abs(y)), atol=1e-8, rtol=0)
    peaks = x[v >= max(v) - 1e-9]
    if curves is not None:
        curves.append((x, v-zero))
    print(f"{label:22} n={n:4} D(-30,0,30)={lo:+.5f} {zero:+.5f} {hi:+.5f} "
          f"Q={q:+.5f} min={min(v):+.5f} max={max(v):+.5f} "
          f"best-minus-zero={max(v)-zero:.5f} first/last peak={peaks[0]:+.4f}/{peaks[-1]:+.4f}")
    return y, w, 1, 0


def draw(curves, path):
    from matplotlib.figure import Figure

    fig = Figure(figsize=(9.5, 4.8))
    ax = fig.add_axes([.10, .17, .85, .64])
    ink, teal, grey = "#173748", "#04786f", "#a2b2bf"
    fig.text(.05, .915, "The best nearby reference improves the score by about 10 cm",
             fontsize=14, weight="bold", color=ink)
    fig.text(.05, .85, "1,307 cases  ·  Equal weight per date  ·  Change from the recorded reference (m)",
             fontsize=10, color=ink)
    for i, (x, y) in enumerate(curves[1:]):
        ax.plot(x, y, lw=1, color=grey, label="One date omitted" if i == 0 else None)
    x, y = curves[0]
    ax.plot(x, y, color=teal, lw=2.6, label="Seven dates")
    ax.axhline(0, color=ink, lw=.7, zorder=1.5)
    ax.axvline(0, color=ink, lw=.8, ls="--")
    j = np.argmax(y)
    ax.scatter([0, x[j]], [0, y[j]], color=teal, edgecolors="white", s=54, zorder=5)
    ax.annotate(f"+{y[j]:.3f} m at +{x[j]:.1f} m", (x[j], y[j]), xytext=(27, -.19),
                ha="right", color=ink, weight="bold", arrowprops=dict(arrowstyle="-", color=ink))
    ax.set_xlim(-30, 30)
    ax.set_xlabel("Reference shift (m)      ·      Negative is nearer B’s start, positive is farther",
                  labelpad=10, color=ink)
    ax.grid(axis="y", color="#e1e8ec", linewidth=.7)
    ax.set_axisbelow(True)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, colors=ink, pad=6)
    ax.legend(loc="lower right", frameon=False, labelcolor=ink)
    fig.savefig(path, format="png", dpi=150)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--plot", type=Path, help="optional PNG, needs matplotlib")
    parser.add_argument("--coverage", action="store_true", help="additional T-2964 list checks")
    args = parser.parse_args()
    by_date, entries = {}, []
    for date, sender, recipient, a, b, pair in data(args.folder):
        part = contributions(a, b, pair)
        profile(f"{sender} to {recipient}", [part])
        by_date.setdefault(date, []).append(part)
        entries.append((date, sender, recipient, part))
    n = sum(p[2] for group in by_date.values() for p in group)
    inside = sum(p[3] for group in by_date.values() for p in group)
    if (n, len(by_date)) != (1307, 7):
        raise ValueError("Reconcile counts with T-2061")
    print("Cases with either endpoint inside 30 m:", inside, "of", n)
    days = {d: profile(d, v) for d, v in by_date.items()}
    curves = []
    profile("equal dates", days.values(), curves)
    for omit in days:
        profile("without " + omit, [v for d, v in days.items() if d != omit], curves)
    if args.plot:
        draw(curves, args.plot)
    if args.coverage:
        path = PARENT.parent / "buzz-marks/recordings.csv"
        if hashlib.sha256(path.read_bytes()).hexdigest() != "5ec623bc03c5932f72ee487e789265c23b5577be56702de17e02d575b8a2763a":
            raise ValueError("Unexpected T-2964 list audit")
        with path.open() as f:
            status = {r["recording"]: r["whole"] for r in csv.DictReader(f)}
        for name, keep in (("omit short senders", lambda a, b: a != "no"),
                           ("checked senders", lambda a, b: a == "yes"),
                           ("both checked", lambda a, b: a == b == "yes")):
            selected = {}
            for d, a, b, part in entries:
                if keep(status.get(a), status.get(b)):
                    selected.setdefault(d, []).append(part)
            print(name, "cases", sum(p[2] for parts in selected.values() for p in parts))
            profile(name, [profile(d, parts, quiet=True) for d, parts in selected.items()])


if __name__ == "__main__":
    main()
