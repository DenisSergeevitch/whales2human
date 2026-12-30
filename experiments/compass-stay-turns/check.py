"""Independently project the S06 nose onto each horizontal plane."""
import argparse
import importlib.util
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("turn_score", Path(__file__).with_name("score.py"))
published = importlib.util.module_from_spec(spec)
spec.loader.exec_module(published)

STAYS = {
    "sw14_106b": ((0, 16754), (19904, 32117)),
    "sw14_114b": ((0, 3784), (4309, 21962), (22396, 23339)),
}
END = {"sw14_106b": 32120, "sw14_114b": 23360}


def normalize(v):
    return v / np.linalg.norm(v, axis=1)[:, None]


def basis(a, m):
    up = normalize(a)
    left = normalize(np.cross(a, m))
    return np.stack((up, left, np.cross(up, left)), axis=2)


def project(a, m):
    """Complex heading from the north and east components along the nose."""
    frame = basis(a, m)
    return frame[:, 0, 2] + 1j * frame[:, 0, 1]


def repaired_head(a, m, body_a, body_m, blame_acc):
    tag_basis = basis(a, m)
    body_basis = basis(body_a, body_m)
    flipped = m * [-1, 1, 1]
    components = (tag_basis * flipped[:, :, None]).sum(axis=1)
    rotated_m = (body_basis * components[:, None, :]).sum(axis=2)
    if blame_acc:
        mirror = np.array([1, -1, 1])
        return project(body_a * mirror, rotated_m * mirror)
    return project(body_a, rotated_m)


def recount(folder, tag):
    import csv

    path = published.pinned_input(folder, tag)
    raw = loadmat(path, variable_names=published.FIELDS)
    assert raw["fs"].item() == 10
    limit = END[tag] * 10
    p, pitch, head = (raw[key].ravel()[:limit] for key in ("p", "pitch", "head"))
    p = p.copy()
    # Fault 0–1.2 s, extended by 1 s. At the left edge the reader uses
    # the first good sample after the missing interval.
    p[:23] = p[23]
    a, m, aw, mw = (raw[key][:limit].astype(float) for key in ("A", "M", "Aw", "Mw"))
    fixed_a = np.full_like(a, np.nan)
    fixed_m = np.full_like(m, np.nan)
    source = published.pinned_blob("experiments/nose-axis/stays.csv").decode().splitlines()
    rows = [r for r in csv.DictReader(source) if r["tag"] == tag and r["drifts"] == "1"]
    for bounds, row in zip(STAYS[tag], rows, strict=True):
        lo, hi = bounds
        assert bounds == (int(row["from_s"]), int(row["to_s"]))
        turn = np.array([[float(row[f"{axis}_{dim}"]) for dim in "xyz"]
                         for axis in ("forward", "right", "up")])
        region = slice(lo * 10, hi * 10)
        fixed_a[region] = (a[region, None, :] * turn).sum(axis=2)
        fixed_m[region] = (m[region, None, :] * turn).sum(axis=2)
    phasors = [np.cos(head) + 1j * np.sin(head), project(fixed_a, fixed_m)]
    for blame_acc in (True, False):
        phasors.append(repaired_head(a, m, aw, mw, blame_acc))
        phasors.append(repaired_head(a, m, fixed_a, fixed_m, blame_acc))
    phasors = np.array(phasors)

    for step in (100, 1):
        start = np.arange(0, len(p) - 100, step)
        end = start + 100
        stay = np.zeros(start.shape, bool)
        for lo, hi in STAYS[tag]:
            stay |= (lo <= start / 10) & (end / 10 < hi)
        deep = np.minimum(p[start], p[end]) > 100
        pitch_ok = np.maximum(abs(pitch[start]), abs(pitch[end])) < np.pi / 3
        finite = (np.isfinite(phasors[:, start]) & np.isfinite(phasors[:, end])).all(axis=0)
        eligible = stay & deep & pitch_ok & finite
        excluded = [int(x.sum()) for x in (~stay, stay & ~deep,
                    stay & deep & ~pitch_ok, stay & deep & pitch_ok & ~finite)]
        product = phasors[:, end[eligible]] * phasors[:, start[eligible]].conj()
        # Use the dot product instead of subtracting the two headings.
        magnitudes = np.degrees(np.arccos(np.clip(product.real / abs(product), -1, 1)))
        large = magnitudes > 10
        pairs = [(int(large[i].sum() - (large[i] & large[j]).sum()),
                  int(large[j].sum() - (large[i] & large[j]).sum()))
                 for i, j in ((0, 2), (2, 3), (0, 4), (4, 5))]
        yield tag, step, int(eligible.sum()), excluded, np.median(magnitudes, axis=1), large.sum(1), pairs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    folder = parser.parse_args().folder
    independent = (result for tag in STAYS for result in recount(folder, tag))
    for first, second in zip(published.summaries(folder), independent, strict=True):
        assert first[:4] == second[:4], (first[:4], second[:4])
        np.testing.assert_allclose(first[4], second[4], atol=1e-5, rtol=0)
        np.testing.assert_array_equal(first[5], second[5])
        assert first[6] == second[6], (first[6], second[6])
        print(f"Independent check agrees for {second[0]} step={second[1]}: "
              f"{second[2]} eligible; compass-only to both switches {sum(second[6][1])}")


if __name__ == "__main__":
    main()
