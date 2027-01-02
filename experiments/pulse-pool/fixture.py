"""Synthetic checks and an optional deletion test, without clocks or answer keys."""

import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pool_reader as reader
import verify_pool as check

TRUTH = (5, 3, 1)


def planted(same=False):
    """Fixed filters on each side, arbitrary gains, signs, delays and distractors."""
    rng = np.random.default_rng(59)
    sources = rng.normal(size=(6, 11))
    if same:
        sources[:] = sources[0]
    h = rng.normal(size=(2, 4, 9))
    dt = [-2, 3, 0, 1, 0, -3, 2, 2, -1]
    gains = [2, -0.55, 0.9, -0.6, 0.4, 1.8, 0.3, -1.2, 2.5]
    out = np.zeros((9, 256, 4))
    for k, s in enumerate([0, 1, 2, 3, 2, 4, 1, 5, 0]):
        wave = np.stack([np.convolve(sources[s], mic) for mic in h[int(k >= 3)]], axis=1)
        t = 96 - 9 + dt[k]
        out[k, t : t + len(wave)] = gains[k] * wave
    return out


def holes(path):
    """Simulate each single deletion by putting an unusable packet in its slot."""
    rows = np.load(path, mmap_mode="r", allow_pickle=False)
    assert rows.shape[1:] == (9, 256, 4)
    for row in rows:
        base = reader.scores(row)
        for k in range(6):
            reduced = row.copy()
            reduced[k + 3] = 0
            keep = np.array([k not in p for p in check.ORDER])
            trial = reader.scores(reduced)
            assert not trial[~keep].any()
            assert np.array_equal(trial[keep], base[keep])
    print(f"All {6 * len(rows)} deletions preserved their 60 surviving scores exactly.")


def run(library=None, legacy=None, deletions=None):
    original = check.reference(legacy)
    search = check.searcher(library)
    noise = np.random.default_rng(112).normal(size=(9, 256, 4))
    flat = noise.copy()
    flat[3] = 0.23
    lost = noise.copy()
    lost[7, 0, 2] = np.nan
    missing_x = noise.copy()
    missing_x[1] = 0
    cases = [planted(), planted(True), noise, flat, lost, missing_x]
    assert reader.HEADER == check.HEADER and reader.HEADER[1::119] == ["p012", "p543"]
    answers = []
    for row in cases:
        out = reader.scores(row)
        np.testing.assert_allclose(out, check.scores(row, search), rtol=0, atol=1e-12)
        if original is not None:
            wanted = check.grouped(row, original)
            assert [f"{v:.12f}" for v in out] == [f"{v:.12f}" for v in wanted]
        answers.append(out)
    true = check.ORDER.index(TRUTH)
    assert abs(answers[0][true] - 1) < 1e-12 and max(np.delete(answers[0], true)) < 1 - 1e-12
    np.testing.assert_allclose(answers[1], 1, atol=1e-12, rtol=0)
    assert np.count_nonzero(answers[-1]) == 0
    for k in range(6):
        # A dropped Y must not change any surviving assignment, even after reordering.
        changed = noise.copy()
        changed[k + 3] = 0
        out = reader.scores(changed)
        keep = np.array([k not in p for p in check.ORDER])
        assert keep.sum() == 60 and not out[~keep].any()
        np.testing.assert_array_equal(out[keep], answers[2][keep])
    for out, packet in ((answers[3], 0), (answers[4], 4)):
        mask = np.array([packet in p for p in check.ORDER])
        assert not out[mask].any()
        np.testing.assert_array_equal(out[~mask], answers[2][~mask])
    perm = [4, 0, 5, 1, 3, 2]
    moved = np.concatenate((noise[:3], noise[3:][perm]))
    expected = [check.ORDER.index(tuple(perm[k] for k in p)) for p in check.ORDER]
    np.testing.assert_array_equal(reader.scores(moved), answers[2][expected])
    if library:
        r, _ = check.direct(noise)
        np.testing.assert_allclose(search(r), check.exhaustive(r), rtol=0, atol=1e-14)
    print("All 120 scores passed on six synthetic rows. Deletion and shuffle checks passed.")
    if original is not None:
        print("All 720 synthetic values matched the original decoder to 12 decimal places.")
    if deletions is not None:
        holes(deletions)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--library")
    parser.add_argument("--legacy")
    parser.add_argument("--deletions", help="Masked input for all single-deletion checks")
    run(**vars(parser.parse_args()))
