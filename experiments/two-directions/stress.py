import hashlib
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np

root, repo, data = map(Path, sys.argv[1:4])
sys.path.insert(0, str(root / "pacific"))
from test import estimates, gather, online, reduce, sc


def audit(rows, test, what):
    days = np.array([r["event"] for r in test])
    wt = sc.weights(days) / len(days)
    Y = np.array([r["target"] for r in test])
    Z = np.array([r["x"] for r in test])
    D = np.array([r["xa"] - r["xc"] for r in test])
    ev = Counter(r["event"] for r in rows)
    print(what, ev)

    def run(rs, tag, cluster=True):
        y = np.array([r["target"] for r in rs])
        d = np.array([r["xa"] - r["xc"] for r in rs])
        X = np.array([r["x"] for r in rs])
        ng = Counter(r["event"] for r in rs)
        w = np.array([1 / ng[r["event"]] for r in rs]) if cluster else np.ones(len(rs))
        w /= w.mean()

        def forecast(n):
            m = w @ X[:, :n] / len(w)
            s = np.sqrt(w @ ((X[:, :n] - m) ** 2) / len(w))
            s[s < 1e-8] = 1
            tr = (X[:, :n] - m) / s
            b = np.linalg.lstsq(
                np.vstack([tr * np.sqrt(w[:, None]), np.sqrt(10) * np.eye(n)]),
                np.r_[y * np.sqrt(w), np.zeros(n)],
                rcond=None,
            )[0]
            i = w @ y / len(y)
            return tr @ b + i, (Z[:, :n] - m) / s @ b + i

        f, S = forecast(13)
        beta = ((y - f) * w) @ d / (1.05 * (w * d) @ d)
        a = abs(Y - S) - abs(Y - (S + D * beta))
        g = wt @ a
        o = wt @ (abs(Y - forecast(8)[1]) - abs(Y - (S + D * beta)))
        c = wt @ (abs(Y) - abs(Y - (S + D * beta)))
        ok = sum(np.mean(a[days == k]) > 0 for k in set(days))
        print(
            what,
            tag,
            len(y),
            "beta %.8f bias %.8f gain %.8f own %.8f carry %.8f wins %d"
            % (beta, wt @ (S - Y), g, o, c, ok),
        )
        if cluster:
            given, _ = estimates(rs, test)
            assert np.allclose(given[:, 3], S + D * beta, rtol=0, atol=1e-11)

    run(rows, "main")
    run(rows, "pooled", False)
    for k in sorted(ev):
        run([r for r in rows if r["event"] != k], "-" + k)
        if ev[k] < 10 and ev[k] > 1:
            for i, r in enumerate(rows):
                if r["event"] == k:
                    run(rows[:i] + rows[i + 1 :], "-" + k + "_" + str(i))


def main():
    W = sc.win
    read = W["read"]
    roster = list(read["roster"](data / "ade"))
    n = 0
    for file, f, records in roster:
        with np.load(data / "ade" / (file + ".npz"), allow_pickle=False) as z:
            x, y = z["x"], z["y"]
        assert hashlib.sha256(x.tobytes()).hexdigest() == f["clicks_sha256"] and len(x) == int(
            f["clicks"]
        )
        n += len(x)
        for r in records:
            a = x[y == int(r["train"])]
            assert len(a) == int(r["clicks"])
            for ix, k in [(0, "start_s"), (-1, "end_s")]:
                assert abs(float(r[k]) - a[ix, 0]) <= 0.00051
    print(len(roster), n, "cache SHA x and summaries y passed")
    files = {}
    for l in (repo / "experiments" / "beat-clicks.md5").read_text().splitlines():
        _, f, k = l.split()
        files.setdefault(k, []).append(datetime.strptime(Path(f).stem[5:20], "%Y%m%d_%H%M%S"))
    test = []
    for path in sorted((data / "S08K").glob("*.npy")):
        day = path.stem
        seq = files[day]
        end = 60 + (max(seq) - min(seq)).total_seconds()
        last = np.load(path, allow_pickle=False)[-1, 0] / 1e5
        _, _, rs = gather.rows((repo, path.parent, path.name, True))
        print(
            day,
            end,
            last,
            "grid diff",
            int((end - 22) // 20) - int((last - 22) // 20),
            "largest tested t",
            max(r["t"] for r in rs),
        )
        test.extend(r for r in rs if not r["risk"] and r["ok"])
    assert len(test) == 137
    audit(reduce(W["build"](data / "ade", True)), test, "main")
    audit(reduce(online.build(data / "ade")), test, "online")


if __name__ == "__main__":
    main()
