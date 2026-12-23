"""T02 / #829. See pulse-reset-plan.md. DATA contains S04/."""
import argparse
import hashlib
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import soundfile as sf
import xlrd
from scipy.signal import butter, sosfilt
from scipy.special import expit

ROOT = Path(__file__).resolve().parent
FILTER = butter(3, [2000, 24000], btype="bandpass", fs=60000, output="sos")
MS, S, STEP = 1000, 1_000_000, 200_000


def pins(name):
    return {k: v for v, k in (r.split() for r in (ROOT / name).read_text().splitlines() if r)
            if k.startswith("S04/")}


def check(file, sha):
    with file.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != sha:
            raise ValueError(file.name)


def detect(x):
    """Element j closes at j milliseconds. E[0] is a dummy."""
    y = sosfilt(FILTER, x[:len(x)//60 * 60])
    e = np.r_[0., np.mean(y.reshape(-1, 60)**2, axis=1)]
    high = np.zeros(len(e), bool)
    if len(e) > 210:
        windows = np.lib.stride_tricks.sliding_window_view(e, 200)
        for j in range(210, len(e), 8192):
            end = min(j + 8192, len(e))
            floor = np.median(windows[j-209:end-209], axis=1)
            high[j:end] = e[j:end] > 16 * np.maximum(1., floor)
    accepted = []
    for j in np.flatnonzero(high[1:] & ~high[:-1]) + 1:
        if not accepted or j - accepted[-1] >= 25:
            accepted.append(j)
    return e, np.array(accepted, dtype=int)


def pairs(p):
    gap = np.diff(p)
    good = (p[:-1] >= 610) & (gap >= 50) & (gap <= 300)
    reset = (np.diff(p, prepend=-1000)[:-1] >= 400)
    return p[:-1][good], p[1:][good], reset[good]


@dataclass
class Tick:
    clip: str
    t: int
    row: int
    y: int
    h: tuple
    audio: tuple
    d: int
    r: int
    z: int
    guard: int
    oracle: int
    clear: bool
    covered: bool
    thin: bool
    first: int
    second: int


def opportunities(clip, marks, x, audit):
    starts = np.array(sorted(t[0] for role, t in marks if role))
    clicks = np.array(sorted(u for role, t in marks if role for u in t))
    others = np.array([t[0] for role, t in marks if not role])
    rows = np.array([t[0] for role, t in marks])
    wearer = np.array([role for role, _ in marks], bool)
    e, p = detect(x)
    a, b, paused = pairs(p)
    edge = no_history = outside = kept = 0
    prev = -1200
    for t in range(0, len(x)//60 + 1, 200):
        now = t * MS
        if (t + 200)*60 > len(x):
            edge += 1
            continue
        i = starts.searchsorted(now, side="right") - 1
        if i < 0:
            no_history += 1
            continue
        age = now - starts[i]
        if not S <= age <= 8*S:
            outside += 1
            continue
        kept += 1

        def count(times, lo, hi):
            return min(5, np.count_nonzero((now-hi < times) & (times <= now-lo)))

        def level(lo, hi):
            n = min(5, np.count_nonzero((t-hi < p) & (p <= t-lo)))
            peak = e[t-hi+1:t-lo+1].max()
            return n, np.log1p(peak)/20

        def recent(clock):
            return (clock-800 < a) & (a <= clock-200) & (b <= clock)

        gap = starts[i] - starts[i-1] if i else 10*S
        idx = min(13, (age-S)//500_000)
        h = (1, *(int(k == idx) for k in range(14)), min(gap, 10*S)/(10*S),
             int(i > 0 and abs(age-gap) <= S//2), count(starts, 0, 8*S),
             count(clicks, 0, STEP), count(clicks, STEP, 4*STEP))
        here = recent(t)
        r = here & paused
        first, second = (a[r][0], b[r][0]) if r.any() else (-1, -1)
        thin = t - prev >= 1200
        if thin:
            prev = t
        target = np.flatnonzero((now < rows) & (rows <= now+STEP) & wearer)
        if audit and (kept == 1 or kept % 60 == 0):
            before, accepted = detect(x[:t*60])
            np.testing.assert_array_equal(before, e[:t+1])
            np.testing.assert_array_equal(accepted, p[p <= t])
        yield Tick(clip, t, target[0]+2 if target.size else 0, int(target.size > 0),
                   h, (*level(0, 200), *level(200, 800)), int(here.any()), int(r.any()),
                   int((recent(t-1000) & paused).any()), int((r & (b <= t-20)).any()),
                   int(count(others, STEP, 4*STEP) > 0), count(clicks, 0, S) == 0,
                   np.any((now+STEP <= rows) & (rows <= now+10*S)), thin, first, second)
    print("clip", clip, "frames marks wearer clicks peaks", len(x), len(rows),
          len(starts), sum(len(t) for _, t in marks), len(p),
          "edge pre-start outside kept", edge, no_history, outside, kept)


def read(root, audit):
    audio = pins("may-audio.sha256")
    sheets = pins("inputs.sha256")
    assert len(sheets) == len(audio) == 27
    for name, digest in sorted(sheets.items()):
        check(root / name, digest)
        file = (root / name).with_suffix(".flac")
        check(file, audio[name[:-4]+".flac"])
        sheet = xlrd.open_workbook(str(root / name)).sheet_by_index(0)
        if set(sheet.col_values(1)[1:]) - {0, 1} or file.stem in (
                "sw140b_Coda_27", "sw143a_Coda_8"):
            print("skip", file.stem, sheet.nrows-1)
            continue
        assert sf.info(file).subtype == "PCM_16"
        x, rate = sf.read(file, dtype="int16")
        assert rate == 60000 and x.ndim == 1
        marks = []
        for i in range(1, sheet.nrows):
            seq = [round(float(u)*S) for u in sheet.row_values(i)[4:] if u != ""]
            assert seq and seq[0] >= 0 and seq == sorted(seq)
            marks.append((int(sheet.cell_value(i, 1)), seq))
        yield from opportunities(file.stem, marks, x, audit)


def design(rows):
    h = np.array([r.h for r in rows])
    b = np.column_stack((h, [r.audio for r in rows], [r.d for r in rows]))
    oracle = np.column_stack((b, [r.oracle for r in rows]))
    return dict(H=h, B=b, R=np.column_stack((b, [r.r for r in rows])),
                Z=np.column_stack((b, [r.z for r in rows])),
                G=np.column_stack((b, [r.guard for r in rows])),
                O=oracle, OR=np.column_stack((oracle, [r.r for r in rows])))


def fit(x, y):
    b = np.zeros(x.shape[1])
    penalty = np.eye(b.size)
    penalty[0, 0] = 0
    for _ in range(50):
        p = expit(x @ b)
        d = np.linalg.solve(x.T @ ((p*(1-p))[:, None]*x) + penalty,
                            x.T @ (p-y) + penalty @ b)
        b -= d
        if np.max(np.abs(d)) < 1e-10:
            return b
    raise ValueError("Did not converge")


def score(label, train, test, detail=False):
    x, xt = design(train), design(test)
    params = {k: fit(v, np.array([r.y for r in train])) for k, v in x.items()}
    y = np.array([r.y for r in test])
    eta = {k: xt[k] @ beta for k, beta in params.items()}
    loss = {k: np.logaddexp(0, (1-2*y)*e) for k, e in eta.items()}
    print(label, "train", len(train), "slope R", round(params["R"][-1], 8),
          "test losses/1000", {k: float(round(1000*v.mean(), 6)) for k, v in loss.items()})

    def report(key, mask, model="R", base="B"):
        idx = np.array(mask, bool)
        flags = np.array([r.guard if model == "G" else r.r for r in test], bool) & idx
        print(label, key, idx.sum(), y[idx].sum(), flags.sum(), y[flags].sum(),
              "gain", round(1000*(loss[base]-loss[model])[idx].mean(), 6) if idx.any() else "-")

    report("all", np.ones(len(y)))
    if not detail:
        return
    for key in ("clear", "covered", "thin"):
        report(key, [getattr(r, key) for r in test])
    report("guard", np.ones(len(y)), "G")
    report("oracle", np.ones(len(y)), "OR", "O")
    for clip in sorted(set(r.clip for r in test)):
        report("omit-"+clip, [r.clip != clip for r in test])
    for i, r in enumerate(test):
        print("row", label, r.clip, r.t, r.row, r.y, r.d, r.r, r.z, r.guard,
              r.oracle, int(r.clear), int(r.covered), int(r.thin), r.first, r.second,
              *(round(expit(eta[k][i]), 9) for k in ("B", "R")),
              round(loss["B"][i]-loss["R"][i], 9))


def echo_check():
    """A synthetic delayed copy can also set R. No claim about field echoes."""
    cluster = np.array([12000, 6000, 3000, 1500])
    idx = 42000 + 240*np.arange(4)
    for delay in (0, 8, 80):
        x = np.zeros(126017, dtype=np.int16)
        x[idx] = cluster
        if delay:
            x[idx + delay*60] = -cluster//4
        _, p = detect(x)
        a, b, paused = pairs(p)
        flag = ((a > 200) & (a <= 800) & (b <= 980) & paused).any()
        print("synthetic", delay, "ms", p.tolist(), "guarded at 1000 ms", int(flag))
        assert flag == (delay == 80)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--audit", action="store_true", help="also truncate waveform prefixes")
    args = parser.parse_args()
    if args.audit:
        echo_check()
    rows = list(read(args.data, args.audit))
    early, late = [[r for r in rows if r.clip.startswith(tag)] for tag in ("sw140", "sw143")]
    assert len(rows) == len(early) + len(late)
    for day, group in (("20", early), ("23", late)):
        print(day, "n y", len(group), sum(r.y for r in group))
        for key in ("d", "r", "z", "guard", "oracle"):
            sub = [r for r in group if getattr(r, key)]
            print(day, key, len(sub), sum(r.y for r in sub))
        for a in (0, 1):
            for b in (0, 1):
                sub = [r for r in group if r.r == a and r.oracle == b]
                print(day, "R oracle", a, b, len(sub), sum(r.y for r in sub))
    clean = [r for r in early if r.clip not in ("sw140a_Coda_15", "sw140a_Coda_16")]
    score("forward", early, late, True)
    score("reverse", late, early, True)
    score("clean-forward", clean, late)
    score("clean-reverse", late, clean)


if __name__ == "__main__":
    main()
