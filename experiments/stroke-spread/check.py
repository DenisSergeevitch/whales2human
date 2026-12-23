"""T-1505. Rebuild nominal cases from A's clock and score by absolute distances."""

import argparse
import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
import rdata


def read(path, digest, fields):
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Wrong SHA-256 for {path.name}")
    data = rdata.read_rda(path)
    m = data["mtab"]
    df = m[list(fields)].copy()
    df.columns = ["tag", "time", "depth", "strokes", "starts"]
    seconds = df.time
    df["time"] = (seconds * 10).round().astype("int64")
    assert (df.time - seconds * 10).abs().max() < 1e-4
    df["use"] = data["fitBool_baseline"] if "ind" in fields else m.Session.eq("Baseline")
    if "ind" in fields:
        # Use the full track, including the session rows omitted by the fit mask.
        assert m[["SEL_max_incr", "NS", "TS"]].notna().all().all()
        session = (m.SEL_max_incr > 0) | m.NS
        first = df.time.where(session).groupby(df.tag, observed=True).transform("min")
        df["before"] = first.isna() | (df.time < first)
        df["pulse"] = m.TS
    for day, stop in [("182", "2017-07-01 22:18"), ("186", "2017-07-06 04:12")]:
        cutoff = pd.Timestamp(stop, tz="UTC").timestamp()
        df.loc[df.tag.str.startswith("sw17_" + day) & (seconds > cutoff), "use"] = False
    df["use"] = df.use.fillna(False)
    return df


def history(frame, end, caller):
    """First five rows supply counts, sixth supplies just depth and period."""
    window = frame[end-5:end+1]
    z, s, x, ok = window.T
    s, x = s[:5], x[:5]
    if not ok.all() or not np.isfinite([*z, *s, *x]).all():
        return None
    step = z[5] - z[4]
    marks = x > 0
    clicks = [marks[:4].mean()] if caller else [marks[4], marks.mean()]
    return [z[5], step, abs(step), np.sign(step), z[4]-z[3], z[5]-z[0],
            s[4], s.mean(), *clicks, s.std()]


def cases(df, groups):
    records = []
    for year, tags in groups:
        for a, b in zip(tags, tags[1:] + tags[:1]):
            src, dst = [df[df.tag == f"sw{year}_{tag}"] for tag in (a, b)]
            for track in (src, dst):
                assert track.time.diff().dropna().eq(600).all()
            cols = ["depth", "strokes", "starts", "use"]
            A, B = [track[cols].to_numpy(float) for track in (src, dst)]
            start = dst.time.iloc[0]
            for j, u in enumerate(src.time):
                # First B boundary at least 30 seconds after this A boundary.
                i = (u + 300 - start + 599) // 600
                if j < 5 or not 5 <= i < len(B)-1 or B[i, 0] < 100:
                    continue
                h, donor = history(B, i, False), history(A, j, True)
                if not h or not donor or not B[i+1, 3] or not np.isfinite(B[i, 1]):
                    continue
                lag = (dst.time.iloc[i] - u) / 10
                assert 30 <= lag < 90
                c = h + donor + [abs(h[0] - donor[0]), lag]
                k = (u - 600 - start) // 600
                pre, prior, change = [abs(B[r, 1]-B[r-1, 1]) for r in (k-1, i-1, i)]
                records.append(dict(pair=tags[0][:3], A=a, B=b, ar=src.index[j-1],
                                    br=dst.index[i], X=int(A[j-1, 2] > 0), Y=B[i, 1],
                                    lag=lag, pre=pre, prior=prior, change=change, features=c))
    return pd.DataFrame(records).sort_values("br", ignore_index=True)


def neighbours(train, test, dim):
    x = np.stack(train.features)[:, :dim]
    scale = x.std(axis=0)
    scale[scale == 0] = 1
    rows = []
    for v in test.features:
        dist = np.linalg.norm((x - v[:dim]) / scale, axis=1)
        rows.append(np.argsort(dist, kind="stable")[:40])  # Already in B row order.
    return np.sort(train.Y.to_numpy()[rows], axis=1)


def loss(samples, y):
    """E|Z-y| minus half E|Z-Z'|, reducing ordered pair distances by rank."""
    n = samples.shape[1]
    ranks = 2*np.arange(n) + 1 - n
    half_distance = (np.sort(samples, axis=1) * ranks).sum(axis=1) / n**2
    return np.abs(samples - y[:, None]).mean(axis=1) - half_distance


def recount(train, test):
    h, c = [neighbours(train, test, d) for d in (11, 23)]
    step = np.minimum(c, 2)
    full = np.hstack([c - step, c + step])
    quarter = np.hstack([c] * 6 + [full])
    np.testing.assert_allclose(c.mean(axis=1), quarter.mean(axis=1))
    y = test.Y.to_numpy()
    test["mean"] = c.mean(axis=1)
    test["low"], test["high"] = c[:, 3], c[:, 35]
    test["miss"] = (y < test.low) | (y > test.high)
    test["H"], test["C"], test["always"] = [loss(z, y) for z in (h, c, quarter)]
    test["F"] = test.always.where(test.X == 1, test.C)
    test["gain"] = test.C - test.F
    pairs = test.groupby("pair")
    means = pairs[["H", "C", "F", "always", "gain"]].mean()
    print(pairs[["X", "miss"]].sum().assign(n=pairs.size()))
    print(means.to_string(float_format="%.10f"))
    print(means.mean().to_string(float_format="%.10f"))

    # Recover the quadratic loss at fraction f from three scored distributions.
    weight = 1 / (pairs.ngroups * pairs.Y.transform("size"))
    test["a"] = weight * (loss(full, y) - test.C - 4*(test.always-test.C)) / .75
    test["b"] = weight * (loss(full, y) - test.C) - test.a
    a, b = test.groupby("X")[["a", "b"]].sum().to_numpy().T
    assert (a > 0).all()
    common = np.clip(-b.sum() / (2*a.sum()), 0, 1)
    f = np.clip(-b / (2*a), 0, 1)
    print("separate optima without ordering (zero, start)", f)
    if f[0] > f[1]:
        f[:] = common
    print("common, ordered, extra saving", common, f,
          np.sum((common - f) * (a*(common + f) + b)))


def before_sessions(test, late):
    """Post hoc restriction of the scored forecasts. Never refit or rematch."""
    a, b = late.loc[test.ar], late.loc[test.br]
    keep = a.before.to_numpy(bool) & b.before.to_numpy(bool)
    pulse = a.pulse.to_numpy(bool) | b.pulse.to_numpy(bool)
    pairs = test[keep].groupby("pair")
    assert pairs.ngroups == test.pair.nunique()
    means = pairs[["H", "C", "F", "always", "gain"]].mean()
    print("before first session / marked cue minutes / with test pulse on either row",
          keep.sum(), test.loc[keep, "X"].sum(), (keep & pulse).sum())
    print(means.assign(n=pairs.size(), marked=pairs.X.sum()).to_string(float_format="%.10f"))
    print("equal pairs before first session", means.mean().to_string(float_format="%.10f"), sep="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--compare", type=Path)
    args = parser.parse_args()
    early = read(args.folder / "Manuscript_mtab_etab.Rd",
                 "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
                 ("Tag_ID", "Start_UTC", "depth_first", "fl_rate", "nBUZZ"))
    late = read(args.folder / "Supplementary_data.Rdata",
                "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
                ("ind", "datetime", "depth_first", "fluken", "BUZZ_pres"))
    train = cases(early, [("05", ["199a", "199b", "199c"]), ("17", ["182a", "182b"]),
                          ("17", ["186a", "186b"])])
    pairs = ("241a 241b", "244a 245a", "255b 255c", "259a 259b")
    test = cases(late, [("19", p.split()) for p in pairs])
    print("training", train.groupby("pair").size().to_dict(), "test", len(test))
    recount(train, test)
    before_sessions(test, late)
    tags = late[late.tag.isin(["sw19_248a", "sw19_248b"]) & (late.depth >= 100)]
    both = tags.pivot(index="time", columns="tag", values="strokes").dropna()
    print("248 differences >=2, total", (np.abs(np.diff(both.to_numpy())) >= 2).sum(), len(both))
    if args.compare:
        keys = ["A", "ar", "B", "br"]
        cols = "X Y lag pre prior change low high miss mean H C F always gain".split()

        def ordered(df):
            return df.set_index(keys, verify_integrity=True).sort_index()[cols].astype(float)

        expected, actual = ordered(test), ordered(pd.read_csv(args.compare))
        pd.testing.assert_index_equal(expected.index, actual.index, exact=False)
        np.testing.assert_allclose(expected, actual, atol=1e-9, rtol=0, equal_nan=False)
        error = (expected-actual).abs().to_numpy().max()
        print("matched", len(actual), "maximum difference", error)


if __name__ == "__main__":
    main()
