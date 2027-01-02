"""Audit fitted scores and isolate extrapolation. Run with python -I."""
import runpy
from pathlib import Path

study = runpy.run_path(str(Path(__file__).with_name("transfer.py")))
np = study["np"]
forecast = study["forecast"]


def replay(train, test):
    # Rebuild weights by nested averages on unfiltered series.
    def parts(s):
        for b in sorted(set(s.block)):
            cells = sorted(set(s.call[s.block == b]))
            for c in cells:
                idx = np.flatnonzero(s.call == c)
                yield idx, 1/(len(idx)*len(cells)*len(set(s.block)))

    w = np.zeros(len(train.y))
    for idx, weight in parts(train):
        w[idx] = weight
    assert np.allclose(w, train.w)
    for m, k in (("H", [0, 4, 5]), ("C", list(range(9))), ("F", list(range(10)))):
        a = train.X[train.known][:, k]
        roots = np.sqrt(w[train.known])
        penalty = .1*np.eye(len(k))[1:]
        data = np.vstack([a*roots[:, None], penalty])
        target = np.r_[np.clip(train.y[train.known]/.06, -1, 1)*roots, np.zeros(len(k)-1)]
        beta = np.linalg.lstsq(data, target, rcond=None)[0]
        _, pred, loss = forecast(train, test, m)
        total = 0
        for idx, weight in parts(test):
            for i in idx:
                yhat = max(-1, min(1, sum(test.X[i, j]*b for j, b in zip(k, beta))))
                assert abs(yhat-pred[i]) < 1e-10
                if test.known[i]:
                    total += weight*(yhat-max(-1, min(1, test.y[i]/.06)))**2
        assert abs(total-test.w @ loss) < 1e-10
        print("checked", test.site, m, "%.9f" % total)


def support(train, test):
    # Test x against the range of measured training calls with that click count.
    flags = []
    x = test.X[:, -1].copy()
    for i, count in enumerate(test.X[:, 3]):
        ref = train.X[(train.X[:, 3] == count) & train.known, -1]
        if not len(ref):
            flags.append("unseen")
            continue
        flags.append("below" if x[i] < ref.min() else "above" if x[i] > ref.max() else "inside")
        x[i] = np.clip(x[i], ref.min(), ref.max())
    flags = np.asarray(flags)
    comparable = abs(test.y) <= .30 if test.site == "Blake" else test.known
    count = len(set(test.call[comparable]))
    assert count == {"Blake": 69, "Gulf": 168}[test.site]
    print("published measured call count", count)
    print("omit test range", end=" ")
    for mode in ("main", "planted"):
        _, _, lc = forecast(train, test, "C", mode)
        _, _, lf = forecast(train, test, "F", mode)
        _, _, clipped = forecast(train, test, "F", mode, shuffle={train.site: train.X[:, -1], test.site: x})
        clipped[flags == "unseen"] = lc[flags == "unseen"]
        if mode == "main":
            omit = [np.average((lc-lf)[test.block != b], weights=test.w[test.block != b])
                    for b in set(test.block)]
            print("%.9f %.9f" % (min(omit), max(omit)))
        print(mode, "region class calls measured_calls series measured_series weight gain contribution")
        for tag in ("inside", "below", "above", "unseen"):
            q = flags == tag
            seen = q & test.known
            print(test.site, tag, len(set(test.call[q])), len(set(test.call[seen])), q.sum(), seen.sum(),
                  "%.7f %.9f" % (test.w[seen].sum(), test.w[q] @ (lc-lf)[q]))
        print("gain with boundary rule %.9f" % (test.w @ (lc-clipped)))


if __name__ == "__main__":
    after, _ = study["load"]()
    for i in (0, 1):
        replay(after[1-i], after[i])
        support(after[1-i], after[i])
