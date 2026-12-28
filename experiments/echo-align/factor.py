"""Cross #3118 delay and sign changes on the same drift draws."""
import csv
import hashlib
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else HERE))
import align
import numpy as np

p = align.parent
CELLS = ("neither", "shift", "flip", "both")


def variants(donors):
    rng = np.random.default_rng(812912)
    taps = .4 * np.array([[.55, 0, -.8, .2, 0], [-.45, .75, 0, -.25, .1]])
    for panel, a, b, original in p.paired_scenes(donors):
        # Consume both noise vectors per click even on fixed scenes.
        draws = rng.standard_normal((4, 2, 960, 2))
        if panel == "fixed":
            yield panel, (a, b), original
            continue
        ca, x = donors[a]
        cb, y = donors[b]
        weights = taps[::-1] if (ca + cb) % 2 else taps
        for cell in CELLS:
            direct, echo, second = [], [], []
            for i, (nd, ny) in enumerate(draws):
                direct.append(x[i] + p.normalize(nd) * 10**(-25 / 20))
                first = p.filter_window(x[i], weights)
                other = p.filter_window(x[i] if i < 2 else y[i], weights)
                for patch in (first, other):
                    if i >= 2 and cell in ("shift", "both"):
                        for ch, step in enumerate((12, 6)):
                            patch[:, ch] = p.shift(patch[:, ch], step * (i - 1))
                    if i == 3 and cell in ("flip", "both"):
                        patch[:, 0] *= -1
                scale = np.linalg.norm(first)
                noise = p.normalize(ny) * scale * 10**(-15 / 20)
                echo.append(p.normalize(first + noise) * scale)
                second.append(echo[-1] if i < 2 else
                              p.normalize(p.normalize(other) * scale + noise) * scale)
            case = tuple(map(np.array, (direct, echo, second)))
            if cell == "both":
                np.testing.assert_array_equal(case, original)
            yield cell, (a, b), case


def credit(score):
    delta = score[0] - score[1]
    return (delta > p.TIE) + .5 * (abs(delta) <= p.TIE)


def main(directory, manifest):
    assert hashlib.sha256(manifest.read_bytes()).hexdigest() == align.MANIFEST
    donors, _, _ = p.inventory(directory, manifest)
    panels = {cell: {} for cell in ("fixed", *CELLS)}
    for cell, key, case in variants(donors):
        panels[cell][key] = align.evaluate(case)
    keys = list(panels["fixed"])
    assert len(keys) == 200 and all(list(rows) == keys for rows in panels.values())
    rows = []
    for cell in CELLS:
        change = np.array([credit(panels[cell][k]) - credit(panels["neither"][k])
                           for k in keys])
        leave = np.array([change[[d not in k for k in keys]].mean(axis=0)
                          for d in donors])
        for j, r in enumerate(align.summarize(cell, panels[cell], panels["fixed"])):
            if r["method"] == "wrong":
                continue
            row = {k: r[k] for k in ("panel", "method", "total", "valid", "wins",
                                     "ties", "losses", "echo_calls", "false_calls")}
            row.update(gained=(change[:, j] > 0).sum(), lost=(change[:, j] < 0).sum(),
                       omit_delta_min=f"{leave[:, j].min():.6f}",
                       omit_delta_max=f"{leave[:, j].max():.6f}")
            rows.append(row)
    with (HERE / "factor.csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:3]))
