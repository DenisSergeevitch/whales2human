"""Static image-source consistency for the fifth clicks of two overlapping trains."""

from pathlib import Path
import csv
import sys
import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, str(Path(__file__).resolve().parent))
import arrival_paths as ap


def observable(direct, echo, c=1500):
    # Source index 0 for five, 1 for seven. Tag index 0 for A15, 1 for B19.
    excess = (echo - direct) * c / ap.fs
    lag = np.diff(direct, axis=1).ravel() / 60
    return excess, (lag[0] - lag[1]) * c / 1000, lag


def lengths(u):
    # Tag A at horizontal origin, B three meters due x (arbitrary frame).
    tags = np.array([[0, 0, u[0]], [3, 0, u[1]]])
    src = u[2:].reshape(2, 3)
    v = src[:, None, :] - tags[None, :, :]
    refl = src[:, None, :] * np.array([1, 1, -1]) - tags[None, :, :]
    direct = np.linalg.norm(v, axis=2)
    delayed = np.linalg.norm(refl, axis=2)
    cosine = np.sum(v * refl, axis=2) / (direct * delayed)
    angle = np.degrees(np.arccos(np.clip(cosine, -1, 1)))
    return direct, delayed, angle


def fit(u, excess, k, sign, own):
    d, r, _ = lengths(u)
    e = r - d
    # Residuals in metres. Only the tag spacing, depth-order guard and own
    # offsets are assumed. No head direction or field measurement is supplied.
    return np.r_[
        (e - excess).ravel(),
        d[0, 1] + d[1, 0] - d[0, 0] - d[1, 1] - k,
        d.diagonal() - own,
        min(0, sign * (u[1] - u[0]) - 0.05),
    ]


def solve(excess, k, lag, sign, own):
    guesses = [
        np.array([27, 27 + sign, 1.3, 2, 28, 2.0, -3, 26]),
        np.array([27.5, 27.5 + sign * 0.2, 1.4, 1, 25, 1.4, -2, 28]),
    ]
    args = (excess, k, sign, own)
    fits = [
        least_squares(fit, x, args=args, max_nfev=1000, ftol=1e-12, gtol=1e-12, xtol=1e-12)
        for x in guesses
    ]
    best = min(fits, key=lambda r: r.cost)
    u = best.x
    d, r, angle = lengths(u)
    origins = lag - 1000 * np.diff(d, axis=1).ravel() / 1500
    delta = np.mean(origins)
    predicted = np.diff(d, axis=1).ravel() * 1000 / 1500 + delta
    err_ms = max(np.max(abs(predicted - lag)), np.max(abs((r - d - excess) * 1000 / 1500)))
    return dict(
        achieved_order="B deeper" if u[1] > u[0] else "A deeper",
        order="B deeper" if sign == 1 else "A deeper",
        own_a=own[0],
        own_b=own[1],
        tag_a_z=u[0],
        tag_b_z=u[1],
        five_x=u[2],
        five_y=u[3],
        five_z=u[4],
        seven_x=u[5],
        seven_y=u[6],
        seven_z=u[7],
        clock_ms=delta,
        angle_five_b=angle[0, 1],
        angle_seven_a=angle[1, 0],
        cross_ab=d[0, 1],
        cross_ba=d[1, 0],
        max_time_error_ms=err_ms,
        max_joint_error_m=max(abs(best.fun)),
    )


def bound(excess, k):
    # For any flat surface, s_i z_j = e_ij (e_ij + 2 d_ij)/4 is a
    # rank-one positive matrix. For d_00=a and d_11=b, let x,y be the
    # cross distances. x+y=a+b+k. AM-GM applied to x+e01/2,y+e10/2
    # with the required product gives this necessary lower bound.
    aa, ab, ba, bb = excess.ravel()

    def f(a, b):
        return (
            np.sqrt(aa * (aa + 2 * a) * bb * (bb + 2 * b) / (ab * ba)) - (ab + ba) / 2 - a - b - k
        )

    # Geometric mean of positive affine functions is concave, so the minimum
    # on the rectangle is attained at a vertex.
    return min(f(a, b) for a in (1, 5) for b in (1, 5))


def analyze(out):
    with (out / "scene.csv").open() as f:
        rows = [r for r in csv.DictReader(f) if r["lo"] == "30" and r["click"] == "5"]
    assert [(r["series"], r["tag"]) for r in rows] == [
        ("5", "a15"),
        ("5", "b19"),
        ("7", "a15"),
        ("7", "b19"),
    ]

    def t(key):
        return np.array([int(r[key]) for r in rows]).reshape(2, 2)

    echo = t("return_sample")
    early = t("direct")
    late = early.copy()
    late[0, 1] = t("label_sample")[0, 1]
    fits = []
    tests = []
    for label, direct in [
        ("early", early),
        ("only_B_late", late),
        ("all_original", t("label_sample")),
    ]:
        for c in (1450, 1500, 1550):
            e, k, lag = observable(direct, echo, c)
            for ms in (0, 0.25, 0.5):
                # Deliberately conservative. Allow independent worst cases for
                # all path excesses AND lag contrast even though times are shared.
                m = ms * c / 1000
                low = e + np.array([[-2, 2], [2, -2]]) * m
                b = bound(low, k + 4 * m)
                tests.append(
                    dict(
                        anchors=label,
                        c=c,
                        tolerance_ms=ms,
                        min_gap_m=b,
                        impossible=bool(b > 0),
                        # Each path requires both endpoints at least e_ij/2 deep.
                        # Report the strongest nominal requirement across paths.
                        minimum_depth_m=e.max() / 2,
                    )
                )
        e, k, lag = observable(direct, echo)
        print(
            label,
            "lags ms",
            np.round(lag, 4),
            "excesses m",
            np.round(e.ravel(), 4),
            "contrast m",
            round(k, 4),
            "AM-GM minimum m",
            round(bound(e, k), 5),
        )
        if label != "early":
            continue
        for sign in (-1, 1):
            for own in ((1, 1), (3, 3), (3, 5), (5, 5)):
                s = solve(e, k, lag, sign, own)
                print(
                    s["order"],
                    own,
                    "fit error m, depths, angles",
                    np.round(
                        [
                            s[n]
                            for n in (
                                "max_joint_error_m",
                                "tag_a_z",
                                "tag_b_z",
                                "angle_five_b",
                                "angle_seven_a",
                            )
                        ],
                        5,
                    ),
                )
                fits.append(s)
    # Unequal path excesses in the three fifth-click assignments at 1,500 m/s.
    np.testing.assert_allclose(
        [t["minimum_depth_m"] for t in tests if t["c"] == 1500 and t["tolerance_ms"] == 0],
        [26.025, 26.025, 26.1125],
    )
    ap.save(out, "examples.csv", fits)
    ap.save(out, "bounds.csv", tests)


if __name__ == "__main__":
    analyze(Path(sys.argv[1]))
