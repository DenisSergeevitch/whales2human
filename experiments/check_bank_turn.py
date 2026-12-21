import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import three_click_pitch as source


def matrix(angles):
    p, r, h = np.radians(angles)
    a, b, c = np.cos([p, r, h])
    u, v, w = np.sin([p, r, h])
    return np.array([[c, -w, 0], [w, c, 0], [0, 0, 1]]) @ np.array(
        [[a, 0, -u], [0, 1, 0], [u, 0, a]]) @ np.array(
        [[1, 0, 0], [0, b, -v], [0, v, b]])


def measure(data):
    frames = [matrix(row[1:]) for row in data[::5]]
    pairs = []
    for first, last in zip(frames, frames[1:]):
        delta = last @ first.T
        skew = (delta - delta.T)/2
        v = skew[[2, 0, 1], [1, 2, 0]]
        sine = np.linalg.norm(v)
        if not sine:
            assert np.trace(delta) > 2
            pairs.append((0., 0.))
            continue
        angle = np.arctan2(sine, (np.trace(delta)-1)/2)
        k = skew/sine
        f = (np.eye(3) + np.sin(angle/2)*k + (1-np.cos(angle/2))*k@k) @ first[:, 0]
        up = np.cross(f, np.cross([0, 0, 1], f))
        assert np.linalg.norm(up) > 1e-12
        pairs.append(abs(v @ np.column_stack((f, up/np.linalg.norm(up)))) * angle/sine)
    small, large = np.sort(pairs).sum(axis=0)
    return (small/large if large else 0., *np.sum(pairs, axis=0))


def check(folder, files):
    output = {}
    for path in files:
        for line in Path(path).read_text().splitlines():
            if line.startswith("row "):
                fields = line.split()
                output[int(fields[2])] = list(map(float, fields[5:8]))
    tags = (*source.TRAIN, source.TEST)
    calls = source.rows(folder, "retagged/dswp-2014-2016-retagged-maor-2025.csv", tags)
    rec = {i: r["REC"] for calls_on_tag in calls.values() for i, r, _, _ in calls_on_tag}
    trials = [t for t in source.select(folder, tags) if t.agreement != "conflict"]
    assert len(trials) == len(output)
    x, y, groups = [], [], []
    for tag in tags:
        sensor = source.tag_data(folder, tag)
        for t in trials:
            if t.tag != tag:
                continue
            k = t.tick
            x.append((*t.x[0], *measure(sensor[k-40:k+1]), *measure(sensor[k-80:k-39]), t.cue))
            y.append(measure(sensor[k:k+41])[0])
            groups.append("shared" if tag in ("078a", "085a", "090a") else tag)
    x, y, groups = map(np.array, (x, y, groups))
    expected = np.array([output[t.row] for t in trials])
    result = np.column_stack((y, y, y))
    extra = groups == source.TEST
    for g in np.unique(groups):
        m = (groups != g) & ~extra
        for i, data in enumerate((x[:, :-1], x), 1):
            sd = data[m].std(axis=0)
            z = (data-data[m].mean(axis=0))/np.where(sd == 0, 1, sd)
            n = z.shape[1]
            a = np.vstack((z[m], np.eye(n)*np.sqrt(10)))
            b = np.r_[y[m]-y[m].mean(), np.zeros(n)]
            fit = np.linalg.lstsq(a, b, rcond=None)[0]
            result[groups == g, i] = y[m].mean() + z[groups == g] @ fit
    print("checked", len(result), "max errors", abs(result-expected).max(axis=0))
    np.testing.assert_allclose(result, expected, atol=1e-10, rtol=0)
    loss = (result[extra, 1:] - y[extra, None])**2
    ids = np.array([t.row for t in trials if t.tag == source.TEST])
    for labels in (ids, np.array([rec[i] for i in ids])):
        gains = []
        for label in np.unique(labels):
            a, b = loss[labels != label].mean(axis=0)
            gains.append(1-b/a)
        print("deletions", len(gains), min(gains), max(gains))


if __name__ == "__main__":
    check(Path(sys.argv[1]), sys.argv[2:])
