"""The hunting rows of T-3316, laid into the raw sound of the Gulf of Mexico and read by the unchanged program of T-3250. Rules: plan.md.

python3 lay.py hunts CLALL.txt SHEET2,SHEET3 KEEP LIST.csv FIRST LAST PROCESSES OUT.csv [TRIAL]
python3 lay.py calls S01.csv - KEEP LIST.csv FIRST LAST PROCESSES OUT.csv

CLALL.txt is the list of S429C, SHEET2 and SHEET3 are the two data sheets of S243C, S01.csv is sperm-whale-dialogues.csv.
KEEP holds donors.pkl, made by ../own-clicks/donors.py. LIST is ../own-clicks/test.csv, or practice.csv for the trial.
TRIAL bends the loudness of the hunting rows, for the practice alone. fall30: from a moment drawn by lot on they get fainter by 30 dB a second.
drop10: every click after the one that ends the wide gap is 10 dB fainter. The first laying is then as loud all along as its first nine clicks.
Needs NumPy, SciPy, Numba and soundfile. No sound is kept."""
import csv
import importlib.util
import pathlib
import pickle
import sys
import time
import zipfile
from multiprocessing import Pool

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "own-clicks"), str(HERE.parent)]
import listen                                                        # noqa: E402  the reader of T-3250
import made_up                                                       # noqa: E402  how T-3250 lays calls into sound
import words                                                         # noqa: E402  its rules for W01

PIECE, LENGTH = 16., 10.5                                            # s of sound; s of a row that are laid into it
LOUD = made_up.LOUD                                                  # dB over the noise: only such rows count in T-3250
OURS = 5                                                             # clicks of ours that make a row ours, if they are at least half of its clicks
LOTS = {"hunts": 9, "calls": 10}                                     # with the number of the row they decide all its draws
COLUMNS = ("kind number row tag host loud clicks cut truth truth_sure truth_steady truth_three rows counted level clicks_read own ends_early_s word readings steady three end_db "
           "click left after_ms pace_ms").split()


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def shorter(t):
    """The clicks of the first LENGTH seconds, but never a cut within five clicks after the first wide gap. Times from the first click on."""
    n = int(np.searchsorted(t, LENGTH))
    _, k, _ = words.forecast(t)
    if k is not None and k < n < k + 6:
        n = min(len(t), k + 6)
    return n


def hunts(source):
    """The hunting rows of T-3316 (S429C), read and chosen by its own program: from 100 m on, without the lists that it leaves out. Tag, gaps (s), cut short or not."""
    theirs = module("rows", HERE.parent / "hunting-rows" / "rows.py")
    out = []
    for tag, g, depth in theirs.tagged(source):
        if depth >= 100 and tag not in theirs.SHORT and tag != "sw19_243a" and theirs.opening(g) is not None:
            t = np.r_[0, np.cumsum(g / 1000)]
            n = shorter(t)
            out.append((tag, np.diff(t[:n]), n < len(t)))
    return out


def calls(source):
    """The calls off Dominica that pass the opening of W01, as T-3250 takes them for its made-up calls."""
    return [("S01", np.array(g), False) for g in made_up.times(source)]


def loud_rows(sheets):
    """The hunting rows of S243C with the opening of W01: times from the first click on, and how loud each click is (dB). A row goes on until the table has no click for .6 s."""
    reader = module("buzzes", HERE.parent / "ending-without-listener" / "buzzes.py")
    for sheet in sheets:
        z = zipfile.ZipFile(sheet)
        for name in z.namelist():
            if "C_table" not in name:
                continue
            d = reader.load(z.read(name))
            t, i = np.unique(d["sfromtot"].ravel(), return_index=True)
            db = d["ppeak"].ravel()[i].astype(float)
            cut = np.flatnonzero(np.diff(t) >= words.SILENCE)
            for a, b in zip(np.r_[0, cut[:-1] + 1], cut):
                u, v = t[a:b + 1] - t[a], db[a:b + 1]
                if len(u) >= words.WAIT and words.opening(np.diff(u)) is not None:
                    yield u, v


def curves(sheets):
    """How loud a row is from its first click to its last, dB against the middle one of the first nine clicks: rows of 20 clicks and more, 10.5 s at most."""
    return [v - np.median(v[:9]) for u, v in loud_rows(sheets) if len(u) >= 20 and u[-1] < LENGTH and np.isfinite(v).all()]


def stretched(curve, n):
    """A curve of loudness for n clicks."""
    v = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(curve)), curve)
    return v - np.median(v[:9])


def steps(t, n):
    """Do the last n steps up to the first wide gap all go up? n steps are read from n + 1 gaps, the wide one is the last of them. None without a wide gap."""
    g = np.diff(t)
    k = next((i for i in range(words.WAIT - 2, len(g)) if g[i] >= words.LONG), None)
    return None if k is None else bool((np.diff(g[k - n:k + 1]) > 1e-9).all())


def said(x):
    return "" if x is None else int(x)


def bent(t, trial, since):
    """How many dB fainter each click gets in a trial."""
    how, much = trial[:4], float(trial[4:])
    if how == "fall":
        return much * np.maximum(0, t - since * t[-1])
    assert how == "drop"
    _, k, _ = words.forecast(t)
    return much * (np.arange(len(t)) > (len(t) if k is None else k))


def changed():
    """made_up.lay with one line changed: the loudness of every click is given. The rest of its text is untouched, so nothing else can differ."""
    text = (HERE.parent / "own-clicks" / "made_up.py").read_text()
    body = text[text.index("def lay("):text.index("def make(")]
    old = "L[:4] += contour[:4]; L[-6:] += contour[4:]"
    assert body.count(old) == 1
    space = dict(np=np, listen=listen)
    exec(body.replace(old, "L = top + contour"), space)
    return space["lay"]


def one(job):
    kind, number, trial = job
    g = np.random.default_rng([LOTS[kind], number])
    deployment, stem, at = HOSTS[g.integers(len(HOSTS))]
    w = listen.sea(deployment)
    name, size = listen.files(deployment)[stem]
    row = number % len(ROWS) if kind == "hunts" else int(g.integers(len(ROWS)))     # hunting rows: every row once, then once more
    tag, gaps, cut = ROWS[row]
    near = g.uniform(-1.5, 1.5)
    for tries in range(4):
        try:
            begin = float(np.clip(at - 3.5 + near, 0, max(0, w.length(name) - PIECE - 1)))
            x, t0 = w.sound(name, size, begin, begin + PIECE)
            break
        except Exception as e:
            error = repr(e)[:150]
            time.sleep(1 + 2 * tries)
    else:
        return dict(number=number, error=error)
    x = np.array(x[int((begin - t0) * w.FS):][:int(PIECE * w.FS)], "f4")
    if len(x) < (PIECE - .5) * w.FS or not np.abs(x).max():
        return dict(number=number, error="no sound")
    donor, contour = DONORS[g.integers(len(DONORS))], CONTOURS[g.integers(len(CONTOURS))]
    curve, since = CURVES[g.integers(len(CURVES))] if CURVES else None, g.uniform()
    loudness = stretched(curve, len(gaps) + 1) if kind == "hunts" and number // len(ROWS) % 2 else None      # every second time with the loudness of a hunt
    if trial:
        t = np.r_[0, np.cumsum(gaps)]
        loudness = (np.zeros(len(t)) if loudness is None else loudness) - bent(t, trial, since)
    x, T, _, m = made_up.lay(x, w, g, donor["clicks"], gaps, contour) if loudness is None else LAY(x, w, g, donor["clicks"], gaps, loudness)
    found, _ = listen.read(x, 0., w)
    ours = lambda t: int(sum(np.abs(T - q).min() < made_up.SAME for q in t))
    mine = [c for c in found if ours(c["t"]) >= max(OURS, len(c["t"]) / 2)]        # we do not keep how other rows end
    count = [c for c in mine if words.opening(np.diff(c["t"])) is not None and np.median(c["db"][:9]) >= LOUD]
    o = dict(kind=kind, number=number, row=row, tag=tag, host=f"{deployment}_{stem}@{at:.1f}", loud=m["loud"], clicks=len(T), cut=int(cut), truth=words.forecast(T)[0], truth_sure=words.judge(T)[0],
             truth_steady=said(steps(T, 4)), truth_three=said(steps(T, 3)), rows=len(mine), counted=len(count))
    if count:
        c = min(count, key=lambda c: c["t"][0])                      # the first row that counts
        t, db = c["t"], c["db"]
        word, every, *_ = words.judge(t, c["hidden"])
        _, k, left = words.forecast(t)
        gap = np.diff(t)
        o.update(level=round(float(np.median(db[:9])), 1), clicks_read=len(t), own=ours(t), ends_early_s=round(float(T[-1] - t[-1]), 2), word=word, readings="|".join(every),
                 steady=said(steps(t, 4)), three=said(steps(t, 3)), end_db=round(float(np.median(db[-3:]) - np.median(db[:9])), 1))
        if k is not None:
            o.update(click=k + 1, left=left, after_ms=round(1e3 * float(gap[:k].sum())), pace_ms=round(1e3 * float(words.opening(gap)), 1))
    return o


def start(rows, loud, keep, table):
    global ROWS, CURVES, HOSTS, DONORS, CONTOURS, LAY
    ROWS, CURVES, LAY = rows, loud, changed()
    HOSTS = [(r["deployment"], r["file"], float(c)) for r in csv.DictReader(open(table)) if r["deployment"].startswith("dep0") for c in r["calls"].split()]
    DONORS = [d for d in pickle.load(open(pathlib.Path(keep) / "donors.pkl", "rb")) if d["deployment"].startswith("dep")]
    CONTOURS = made_up.contours()["gulf"]
    for d in sorted({h[0] for h in HOSTS}):
        listen.files(d)


if __name__ == "__main__":
    kind, first, second, keep, table, begin, end, processes, out = sys.argv[1:10]
    trial = sys.argv[10] if len(sys.argv) > 10 else ""
    assert not trial or "practice" in table, "the loudness is bent on practice sound only"
    rows, loud = (hunts(first), curves(second.split(","))) if kind == "hunts" else (calls(first), [])
    print(f"{len(rows)} rows of {len({r[0] for r in rows})} tags, the middle one with {np.median([len(r[1]) + 1 for r in rows]):.0f} clicks as laid, {sum(r[2] for r in rows)} cut short; {len(loud)} curves of loudness", flush=True)
    with Pool(int(processes), start, (rows, loud, keep, table)) as pool:
        done = sorted(pool.imap_unordered(one, [(kind, i, trial) for i in range(int(begin), int(end))]), key=lambda o: o["number"])
    bad = [o for o in done if "error" in o]
    print(f"{len(done)} rows laid, {len(bad)} without sound", [(o["number"], o["error"]) for o in bad][:3])
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, COLUMNS, lineterminator="\n")
        w.writeheader()
        w.writerows(o for o in done if "error" not in o)
