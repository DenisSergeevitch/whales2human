"""New synthetic panels after the one-millisecond failure. See timing-plan.md."""
import hashlib
from math import log, sqrt
from multiprocessing import Pool
from pathlib import Path
import sys
import numpy as np
from scipy.ndimage import maximum_filter1d

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scenes
from screen import D, KEY, M, P, POS, T, corr, score
from run import cells, splits

CAL, TEST, SHIFTS = 71483126, 71483127, 71483128
# Two controls, four random targets, 12 hybrids, 12 omissions, 3 x 4 fixed shifts.
COMPLETE = np.r_[0:6, 30:42]
FAMILY = ("W2", "P5")


def build(mode, i, seed):
    data = scenes.test_scene(seed, mode, i, calibration=True).astype(float)
    bg, w = data
    ends = w.copy()
    ends[:, 1150:3600] = bg[:, 1150:3600]
    if seed == CAL:
        return np.stack((bg, ends)).astype("f")
    jitter = np.random.default_rng([SHIFTS, mode, i]).integers(-16, 17, size=3)
    # A missing middle pulse is represented by -1 in this construction only.
    missing = np.repeat(D, 3, axis=0) + jitter
    missing[np.arange(12), np.arange(12) % 3] = -1
    slots = np.vstack((scenes.BANK[:16, 1:4] + jitter, missing,
                       D, scenes.BANK[16:, 1:4]))
    rows = np.broadcast_to(ends, (40, 4, 4096)).copy()
    for j, d in enumerate(D[0]):
        source = slice(d+595, d+897)
        pulse = w[:, source] - bg[:, source]
        for offset in np.unique(slots[:, j]):
            if offset >= 0:
                rows[slots[:, j] == offset, :, offset+595:offset+897] += pulse
    assert np.array_equal(rows[28].astype("f"), w)
    return np.concatenate([data[:1], ends[None], rows]).astype("f")


def expanded():
    group = KEY.copy()
    for a, b in zip(D[::2].flat, D[1::2].flat):
        for w in [*range(585, 595), *range(897, 906)]:
            group[group == group[w+b]] = group[w+a]
    _, idx, sizes = np.unique(group, return_inverse=True, return_counts=True)
    for a, b in zip(D[::2].flat, D[1::2].flat):
        assert np.array_equal(idx[a+585:a+906], idx[b+585:b+906])
    return idx, sizes[idx]


GROUP, SIZE = expanded()
NORM = np.sqrt(np.correlate(1/SIZE, P**2, 'valid'))
P_NORM = np.linalg.norm(P)


def local(signals):
    # Max-filter the complete correlation arrays before gathering the slots.
    x = sum(signals[:, k, k:k+M].astype(float) for k in range(4))/2
    rms = np.sqrt(np.mean(x[:, :512]**2, axis=1))
    assert np.isfinite(x).all() and (rms > 0).all()
    raw = corr(x)
    endpoint = raw[:, T-7] + raw[:, T+3200-7]
    top = np.sort(np.argsort(-endpoint, kind="stable")[:, :3], axis=1)
    row = np.arange(len(signals))[:, None]
    pooled = np.stack([np.bincount(GROUP, weights=v)[GROUP] for v in x])
    match = maximum_filter1d(corr(pooled/SIZE) / NORM, 41, axis=1)
    strength = match[row[..., None, None], POS[top]-7].sum(axis=-1)
    gate = strength.max(axis=(1, 2)) / rms

    positions = T[top, None, None] + D - 7
    over = maximum_filter1d(raw, 41, axis=1)[row[..., None, None], positions]
    win = over.max(axis=2)
    pick = (endpoint[row, top] + win.sum(axis=2)).argmax(axis=1)
    best = over.argmax(axis=2)[row.ravel(), pick]
    label = np.where((best == best[:, :1]).all(axis=1), best[:, 0], -1)
    normalizer = rms * P_NORM
    weakest = win[row.ravel(), pick].min(axis=1) / normalizer
    strongest = win.max(axis=(1, 2)) / normalizer
    return np.column_stack((gate, label, weakest, strongest))


def batch(job):
    panel, mode, i = job
    x = np.stack([build(mode, v, panel) for v in range(i, i+3 if i < 999 else 1000)])
    n = len(x)
    relevant = x if panel == CAL else x[:, COMPLETE]
    fixed, pred = score(relevant.reshape(-1, 4, 4096))
    result = np.column_stack((fixed[:, 2], pred)).reshape(n, -1, 2)
    return result, local(x.reshape(-1, 4, 4096)).reshape(n, -1, 4)


def panel(pool, which):
    jobs = [(which, m, i) for m in range(4) for i in range(0, 1000, 3)]
    result = [np.concatenate(a) for a in zip(*pool.map(batch, jobs))]
    assert all(len(a)==4000 and np.isfinite(a).all() for a in result)
    return result


def summarize(fixed, other, cut):
    base = np.full((4000, 42), -2)
    base[:, COMPLETE] = np.where(fixed[:, :, 0] > cut[0], fixed[:, :, 1], -2)
    gate = other[:, :, 0] > cut[1]
    loose = np.where(gate, other[:, :, 1], -2).astype(int)
    guard = np.where(gate & (other[:, :, 2] <= cut[2]), -1, loose)
    assert np.array_equal(guard != -2, gate)
    print("screen and final controls: bg, sham, either")
    for name, result in zip(("Fixed", "Local", "Guard"), (base, loose, guard)):
        c = result[:, :2]
        print(name, *(c != -2).sum(axis=0), (c != -2).any(axis=1).sum(),
              *(c >= 0).sum(axis=0), (c >= 0).any(axis=1).sum())
    print("case family rule | screen +only -only both neither | correct same",
          "| wrong labels | labelled +only -only both neither")
    for case, start in [("random", 2), ("zero", 30), ("h4", 34), ("h16", 38)]:
        for j, family in enumerate(FAMILY):
            section = slice(start+2*j, start+2*j+2)
            for name, result in zip(("Fixed", "Local", "Guard"), (base, loose, guard)):
                y = result[:, section]
                good = y == np.arange(2*j, 2*j+2)
                print(case, family, name, *cells(y != -2), *cells(good),
                      ((y >= 0) & ~good).sum(), *cells(y >= 0))

    rad = sqrt(log(180)/8000)
    fp = gate[:, :2].any(axis=1).mean()
    ok = [fp+rad <= .05]
    print("either screen FP", f"{fp:.6f}", "upper", f"{fp+rad:.6f}", ok[-1])
    for j, family in enumerate(FAMILY):
        section = slice(2+2*j, 4+2*j)
        truth = np.arange(2*j, 2*j+2)
        switch = (gate[:, 2+2*j] != gate[:, 3+2*j]).sum()
        ok.append(switch == 0)
        joint = np.stack([(v[:, section] == truth).all(axis=1)
                          for v in (base, loose, guard)], axis=1)
        mix = slice(6+6*j, 12+6*j)
        omit = slice(18+6*j, 24+6*j)
        print(family, "discordances", switch, "Guard-only Fixed-only both neither",
              *cells(joint[:, [2, 0]]))
        print("subset n correct Fixed Local Guard | false labels per six mixed Local Guard",
              "| per six omitted Local Guard")
        for label, keep in splits():
            print(label, keep.sum(), *joint[keep].sum(axis=0),
                  *((v[keep, part] >= 0).sum() for part in (mix, omit) for v in (loose, guard)))
        for key, part in (("mixed", mix), ("missing", omit)):
            for name, result in (("Local", loose), ("Guard", guard)):
                print(family, name, key, "by case", *(result[:, part] >= 0).sum(axis=0))
        checks = [("correct", joint[:, 2].mean(), .5, rad),
                  ("gain", joint[:, 2].mean()-joint[:, 0].mean(), .2, 2*rad),
                  ("mixed", (guard[:, mix] >= 0).mean(axis=1).mean(), .05, -rad),
                  ("missing", (guard[:, omit] >= 0).mean(axis=1).mean(), .05, -rad)]
        for label, value, target, delta in checks:
            limit = value - delta
            ok.append(limit >= target if delta > 0 else limit <= target)
            print(family, label, f"{value:.6f}", "lower" if delta > 0 else "upper",
                  f"{limit:.6f}", ok[-1])
    print("all follow-up conditions", all(ok))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    digest = hashlib.sha256((HERE/"scenes.py").read_bytes()).hexdigest()
    assert digest == "c323040bb4a5751c11b8ed18fc6101fa73d2395393a0f782026452f8bc6fed98"
    assert np.array_equal(D, scenes.SLOTS)
    with Pool(3) as pool:
        a, b = panel(pool, CAL)
        null = np.column_stack((a[:, :, 0].max(axis=1), b[:, :, 0].max(axis=1),
                                b[:, :, 3].max(axis=1)))
        cut = np.sort(null, axis=0)[[3959, 3959, 3799], [0, 1, 2]]
        print("Fixed Local floor", *(f"{v:.8f}" for v in cut))
        print("calibration above", *(null > cut).sum(axis=0))
        summarize(*panel(pool, TEST), cut)
