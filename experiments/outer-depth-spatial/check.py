"""Re-enumerate episodes by trio and verify the geometric signs by cosine rule."""
from itertools import combinations, pairwise
from math import isclose, radians, sin
from pathlib import Path
from runpy import run_path

study = run_path(str(Path(__file__).with_name("score.py")))


def pick_by_trio(rows, full_minutes):
    by_track = {}
    for row in rows:
        if all(row[column] for column in ("depth", "bearing", "interval")) and float(row["interval"]) > 0:
            by_track.setdefault(int(row["whale"]), {})[int(row["minute"])] = row
    candidates = []
    for ids in combinations(sorted(by_track), 3):
        views = [by_track[track] for track in ids]
        minutes = sorted(set.intersection(*(set(view) for view in views)))
        for prior, now in pairwise(minutes):
            if now - prior != 1 or not 1 <= now < full_minutes - 1:
                continue
            depths = [float(view[now]["depth"]) for view in views]
            if len(set(depths)) != 3:
                continue
            angles = [[round(float(view[m]["bearing"]) * 10) for view in views] for m in (prior, now)]
            minimum = min(abs((a - b + 1800) % 3600 - 1800)
                          for sightline in angles for a, b in combinations(sightline, 2))
            if minimum >= 200:
                roles = tuple(track for _, track in sorted(zip(depths, ids)))
                candidates.append((now, -minimum, ids, roles))
    if candidates:
        minute, _, _, roles = min(candidates)
        return minute, roles
    return None


def polar_squared(point, center):
    radius, angle, depth = point
    center_radius, center_angle, center_depth = center
    # Stable form of R² + C² - 2 R C cos(angle - center_angle).
    half_angle = radians((angle - center_angle) / 2)
    return (radius - center_radius) ** 2 + 4 * radius * center_radius * sin(half_angle) ** 2, (
        depth - center_depth
    ) ** 2


def verify():
    data = study["load"]()
    episodes = study["episodes"]
    measure = study["measure"]
    expected = []
    verified = []
    for first, second in zip(episodes(data, study["pick_trio"]), episodes(data, pick_by_trio), strict=True):
        assert first == second
        left = measure(first)
        right = measure(second, polar_squared)
        for field in ("vertical_positive", "spatial_positive", "strict_counterexample",
                      "both_nearer_in_depth", "robust"):
            assert getattr(left, field) == getattr(right, field)
        assert left.inward == right.inward
        assert all(isclose(a, b, rel_tol=1e-10, abs_tol=1e-9)
                   for a, b in zip(left.approach, right.approach, strict=True))
        assert all(isclose(a, b, rel_tol=1e-10, abs_tol=1e-7)
                   for pair_a, pair_b in zip(left.decomposition, right.decomposition, strict=True)
                   for a, b in zip(pair_a, pair_b, strict=True))
        expected.append(left)
        verified.append(right)
    for period, parent in study["PUBLIC_COVERAGE"].items():
        left = [row for row in expected if row.episode.period == period]
        right = [row for row in verified if row.episode.period == period]
        assert study["coverage"](right) == parent
        assert study["summarize"](left) == study["summarize"](right)
    print(f"Independent trio enumeration and cosine-rule agreement: {len(verified)} issues.")
    study["report"](verified)


if __name__ == "__main__":
    verify()
