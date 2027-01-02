"""Post hoc feasibility test for ONE threshold on the fitted Variable scores."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np


def audit(all_scores, fixed):
    """Check alarm-budget intersection independently of score calibration."""
    boxes = []
    for (tag, arm), s in all_scores.items():
        assert s.shape == (16000, 3) and np.isfinite(s).all()
        bg = s[::2, 2]
        weak = s[1::4, 2]
        benchmark = int((s[1::4, 0] > fixed[0]).sum())
        # For strict >, ties at a threshold all stay negative.
        floor = max(np.sort(bg)[-81], np.sort(bg[::2])[-41])
        ceiling = np.sort(weak)[-benchmark-1] if benchmark < 4000 else -np.inf
        boxes.append((tag, arm, bg, weak, benchmark, floor, ceiling))
    assert len(boxes) == 8
    global_floor = max(r[5] for r in boxes)
    upper = min(r[6] for r in boxes if r[1] in ('silent', 'double'))
    print('POST HOC. Empirical feasibility for strict score > cutoff.')
    print('panel arm floor ceiling Wide_hits best_global best_local FP_global weak_FP_global')
    for t, a, bg, hits, bench, low, high in boxes:
        common = int((hits > global_floor).sum())
        local = int((hits > low).sum())
        f = int((bg > global_floor).sum())
        w = int((bg[::2] > global_floor).sum())
        assert f <= 80 and w <= 40 and common <= local
        assert (common > bench) == (global_floor < high)
        assert (local > bench) == (low < high)
        print(t, a, '%.12f %.12f' % (low, high), bench, common, local, f, w)
    # Independent exhaustive enumeration of all effective cutoffs, including ties.
    grid = np.unique(np.concatenate([np.r_[r[2], r[3]] for r in boxes] + [np.array([-np.inf])]))
    valid = np.ones(len(grid), dtype=bool)
    gain = np.ones(len(grid), dtype=bool)
    for t, a, bg, hits, bench, low, high in boxes:
        def above(v):
            return len(v)-np.searchsorted(np.sort(v), grid, side='right')
        ok = (above(bg) <= 80) & (above(bg[::2]) <= 40)
        assert np.array_equal(ok, grid >= low)
        valid &= ok
        if a in ('silent', 'double'):
            gain &= above(hits) > bench
    assert grid[valid].min() == global_floor
    assert np.array_equal(valid & gain, (grid >= global_floor) & (grid < upper))
    print('common lower inclusive, extreme upper exclusive', '%.12f %.12f' % (global_floor, upper))
    print('effective thresholds', len(grid), 'feasible', int((valid & gain).sum()))
    print('Any common threshold strictly beats all four extreme Wide counts within all caps?',
          bool(np.any(valid & gain)))
