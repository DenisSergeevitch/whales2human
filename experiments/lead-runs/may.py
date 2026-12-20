"""Can unlabelled May windows be resolved without using their order?"""

import sys
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import chain
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd
from scipy.signal import butter, sosfiltfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fetch import manifest
from runs import S, read

FS = 60000


def possible(v):
    """Time-only ceiling. Consider every possible starting position."""
    out = []
    for i in range(len(v) - 1):
        j = i
        while j + 1 < len(v) and 0 < v[j + 1].t - v[j].t <= 3 * S // 2:
            if j > i and (
                v[j].t - v[j - 1].t <= S // 2 or v[j + 1].t - v[j - 1].t > 8 * S
            ):
                break
            j += 2
        if j - i >= 8:
            out.append(v[i:j])
    return out


def features(v, path, checksum):
    if sha256(path.read_bytes()).hexdigest() != checksum:
        raise ValueError(path.name)
    wav, fs = sf.read(path)
    assert fs == FS and wav.ndim == 1
    x = sosfiltfilt(
        butter(3, (2000, 20000), fs=FS, btype="bandpass", output="sos"), wav
    )
    ipi = xlrd.open_workbook(str(path.with_suffix(".xls"))).sheet_by_index(0)
    times = {c.row: np.rint(np.cumsum([c.t, *c.gaps]) * FS / S).astype(int) for c in v}
    feat = {}
    hann = np.hanning(240)
    for c in v:
        marks = times[c.row]
        other = np.concatenate([u for j, u in times.items() if j != c.row])
        near = np.min(np.abs(marks[:, None] - other[None, :])) <= 240
        spectra = []
        powers = []
        for m in marks:
            j = m - 120 + int(np.argmax(abs(x[m - 120 : m + 121])))
            assert 120 <= j < len(x) - 120
            e = abs(np.fft.rfft(x[j - 120 : j + 120] * hann))[4:100] ** 2
            spectra.append(np.sqrt(e.reshape(24, 4).sum(axis=1) / max(e.sum(), 1e-20)))
            powers.append(20 * np.log10(max(abs(x[j]), 1e-12)))
        m = marks[0]
        ok = (
            m >= 1800
            and powers[0]
            - 20 * np.log10(max(1e-12, np.median(abs(x[m - 1800 : m - 600]))))
            >= 12
        )
        feat[c.row] = (
            np.median(spectra, axis=0),
            np.array([np.median(powers)]),
            bool(ok),
            bool(near),
            ipi.cell_value(c.row - 1, 3),
        )
    return feat


def train(trainset, table, feat, col):
    groups = defaultdict(list)
    for k in trainset:
        for c in table[k]:
            groups[c.who].append(feat[k][c.row][col])
    assert set(groups) == {0, 1}
    return np.stack([np.mean(groups[i], axis=0) for i in range(2)])


def coherent(g, y):
    if set(y) != {"0", "1"}:
        return False
    sets = [[u[4] for u, t in zip(g, y) if t == str(l)] for l in (0, 1)]
    return (
        all(1 <= q <= 8 for q in chain(*sets))
        and all(max(w) - min(w) <= 0.05 + 1e-9 for w in sets)
        and all(
            abs(a - b) > 0.10 + 1e-9
            for a, b in zip([u[4] for u in g[::2]], [u[4] for u in g[1::2]])
        )
    )


def main(root):
    data = read(root, "S04")
    feat = {}
    for _, digest, name, _ in manifest("may-mono.tsv"):
        p = Path(root) / name
        feat[p.stem] = features(data[p.stem], p, digest)
    trainkeys = sorted(k for k in feat if data[k][0].valid)
    a = Counter()
    for k, v in data.items():
        w = possible(v)
        status = "labelled" if v[0].valid else "unlabelled"
        assert all(c.valid == v[0].valid for c in v)
        a[status] += len(w)
        print(
            "ceiling",
            k,
            status,
            len(v),
            len(w),
            "max pairs at least four",
            max((len(z) // 2 for z in w), default=0),
        )
        if not w or k not in feat:
            continue
        a[status + " audited"] += len(w)
        assignment = []
        for leave in [False, True]:
            trainset = [
                j for j in trainkeys if j != k and not (leave and j.endswith("_27"))
            ]
            for col in [0, 1]:
                centres = train(trainset, data, feat, col)

                def guess(x, centres=centres):
                    return int(np.argmin(((centres - x) ** 2).sum(axis=1)))

                y = {i: guess(g[col]) for i, g in feat[k].items()}
                assignment.append(y)
                if v[0].valid:
                    print(
                        " audit",
                        k,
                        "drop27",
                        leave,
                        "feature",
                        ("bands", "power")[col],
                        "calls",
                        sum(c.who == y[c.row] for c in v),
                        "of",
                        len(v),
                        "full windows",
                        sum(all(c.who == y[c.row] for c in z[:8]) for z in w),
                        "of",
                        len(w),
                    )
        for z in w:
            rows = [c.row for c in z[:8]]
            votes = ["".join(str(y[i]) for i in rows) for y in assignment]
            g = [feat[k][i] for i in rows]
            agree = len(set(votes)) == 1
            clear = all(u[2] and not u[3] for u in g)
            good = coherent(g, votes[0])
            truth = "".join(str(c.who) for c in z[:8]) if z[0].valid else "?"
            print(
                " candidate",
                k,
                rows,
                "labels",
                truth,
                "spectra,level with/without27",
                *votes,
                "agree",
                agree,
                "clear",
                clear,
                "ipi",
                good,
                "retain",
                agree and clear and good,
            )
            a[status + " unanimous"] += agree
            a[status + " retained"] += agree and clear and good
            if truth != "?":
                a[status + " correct in both"] += agree and votes[0] == truth
    print("ceiling and retained", dict(a))


if __name__ == "__main__":
    main(sys.argv[1])
