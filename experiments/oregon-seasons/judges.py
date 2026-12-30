"""Are the trains sperm whales? Pictures for two judges who know neither date nor season, and what comes of their answers

python3 judges.py draw RAW OUT BLIND        ten files with a whale of each season, 20 files without any train, and 20 that the rule rejects although they knock or have many clicks, each as BLIND/NN.png. The key goes to OUT/key.csv, nobody looks into it before both have answered
python3 judges.py rest RAW OUT BLIND        after the count, on the advice of @cheack: all other files with a whale, 24 without any train and 24 that the rule rejects as above, each as BLIND/NNN.png. The key goes to OUT/key-rest.csv
python3 judges.py tell-rest OUT A.csv B.csv     their answers, in judged-rest.csv
python3 judges.py tell OUT A.csv B.csv      A and B: number, answer ("sperm whale", "not", "cannot tell"). Writes judged.csv: the part of the ten of each season that both call sperm whale

RAW holds the sound, OUT what measure.py run has written
"""

import pathlib
import sys

import matplotlib
import numpy as np
import pandas as pd

import pilot
import tell

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from fetch import outside, pinned, same, save

HERE = pathlib.Path(__file__).resolve().parent
FS, PIECE, EACH, NONE, ODD = pilot.FS, 20, 10, 20, 20  # samples a second, seconds shown, files of a season, files without a train, files that the rule rejects although they knock or have many clicks
ANSWERS = ("sperm whale", "not", "cannot tell")


def picture(x, clicks, start, path, mark=False):
    """Above: 20 seconds, with a triangle over each sound shown below, if mark. Below: the clicks of the train under each other, or the loudest sounds if there is no train, and their mean level"""
    fig, axes = plt.subplot_mosaic("aa;bc", figsize=(12, 8), height_ratios=(3, 2))
    y = x[int(start * FS) : int((start + PIECE) * FS)]
    axes["a"].specgram(y, NFFT=512, Fs=FS, noverlap=128, cmap="magma", vmin=np.percentile(20 * np.log10(np.abs(y) + 1), 50) - 60)
    axes["a"].set(ylim=(0, 32000), xlabel="seconds", ylabel="Hz")
    if mark:
        axes["a"].plot(clicks / FS - start, np.full(len(clicks), 1.02), "v", color="#c2410c", ms=6, transform=axes["a"].get_xaxis_transform(), clip_on=False)
    w = np.pad(x, 2048)[clicks[:, None] + 2048 + np.arange(-256, 1408)]
    f = np.fft.rfftfreq(1664, 1 / FS)
    z = np.zeros(w.shape, "c16")
    z[:, : len(f)] = np.fft.rfft(w) * 2 * ((f >= 2000) & (f <= 15000))
    e = 20 * np.log10(np.abs(np.fft.ifft(z)) + 1)
    e -= np.median(e[:, :128], axis=1, keepdims=True)
    ms = (np.arange(1664) - 256) / FS * 1000
    axes["b"].imshow(e, aspect="auto", extent=(ms[0], ms[-1], len(e), 0), cmap="magma", vmin=0, vmax=30)
    axes["b"].set(xlabel="ms around each sound, 2 to 15 kHz", ylabel="one after the other")
    axes["c"].plot(ms, e.mean(0), color="k", lw=1)
    axes["c"].set(xlabel="ms", ylabel="mean level, dB")
    fig.tight_layout()
    fig.text(0.004, 0.982, path.stem, fontsize=13, weight="bold")  # since the third round, winter.md says why
    fig.savefig(path, dpi=75)
    plt.close(fig)


def shown(x, s, out):
    """The clicks of the loudest train, or the 40 loudest sounds if there is none, in the 20 seconds with most of them, and where these begin"""
    if s.yes:
        z = np.load(out / f"{s.date}T{s.time[:5].replace(':', '')}.npz")
        loud = [np.median(pilot.loud(pilot.cut(x, z["sample"][z["train"] == k] / FS)[0])) for k in range(z["train"].max() + 1)]
        c = z["sample"][z["train"] == np.argmax(loud)]
    else:
        t, level = pilot.hear(x, pilot.ping(s.date))[:2]
        c = np.sort((t[np.argsort(level)[-40:]] * FS).astype(int))
    first = max(c, key=lambda a: ((c >= a) & (c < a + PIECE * FS)).sum())
    start = min(max(first / FS - 0.5, 0), len(x) / FS - PIECE)
    return c[(c >= start * FS) & (c < (start + PIECE) * FS)], start


def pictures(some, raw, out, blind, key):
    pins, out, blind = pinned(HERE / f"{tell.SLOTS}.csv"), outside(out), outside(blind)
    blind.mkdir(parents=True)
    some = some.assign(number=range(1, len(some) + 1))
    some.fillna({"odd": 0})[["number", "season", "date", "time", "yes", "odd"]].to_csv(out / key, index=False)
    for s in some.itertuples():
        x, _ = pilot.read(same(raw / s.file.replace(":", ""), pins[s.file]))
        picture(x, *shown(x, s, out), blind / f"{s.number:0{len(str(len(some)))}d}.png")
    print(len(some), "pictures")


def rest(raw, out, blind):
    q = tell.heard()[1].merge(pd.read_csv(HERE / f"{tell.SLOTS}.csv"))
    seen = pd.read_csv(HERE / tell.JUDGED)
    q = q[~pd.Series(list(zip(q.date, q.time))).isin(set(zip(seen.date, seen.time)))]
    r, odd = np.random.default_rng(61), (q.yes == 0) & ((q.knocks == 1) | (q.clicks >= pilot.DENSE))
    none = q[(q.trains == 0) & ~odd].sample(24, random_state=int(r.integers(1 << 30)))
    some = pd.concat([q[q.yes == 1], none, q[odd].sample(24, random_state=int(r.integers(1 << 30))).assign(odd=1)])
    pictures(some.sample(frac=1, random_state=int(r.integers(1 << 30))).reset_index(drop=True), raw, out, blind, "key-rest.csv")


def mended(raw, out, blind):
    """winter.py: of the files with the fault of early 2022, mended, all with a whale and as many without, or five"""
    q = pd.read_csv(HERE / "winter-mended-files.csv").merge(pd.read_csv(HERE / f"{tell.SLOTS}.csv"))
    q["yes"], pilot.MEND = q.train * (1 - q.knocks), True
    yes, no, r = q[q.yes == 1], q[q.yes == 0], np.random.default_rng(62)
    some = pd.concat([yes, no.sample(min(len(no), max(len(yes), 5)), random_state=int(r.integers(1 << 30)))])
    pictures(some.sample(frac=1, random_state=int(r.integers(1 << 30))).reset_index(drop=True).assign(odd=0), raw, out, blind, "key-mended.csv")


def draw(raw, out, blind):
    q = tell.heard()[1].merge(pd.read_csv(HERE / f"{tell.SLOTS}.csv"))
    r = np.random.default_rng(60)
    some = [g.sample(min(EACH, len(g)), random_state=int(r.integers(1 << 30))) for _, g in q[q.yes == 1].groupby("season")]
    odd = (q.yes == 0) & ((q.knocks == 1) | (q.clicks >= pilot.DENSE))
    some.append(q[(q.trains == 0) & ~odd].sample(NONE, random_state=int(r.integers(1 << 30))))
    some.append(q[odd].sample(min(ODD, odd.sum()), random_state=int(r.integers(1 << 30))).assign(odd=1))
    some = pd.concat(some).sample(frac=1, random_state=int(r.integers(1 << 30))).reset_index(drop=True)
    pictures(some, raw, out, blind, "key.csv")


def answers(out, a, b, key="key.csv", name=None):
    key = pd.read_csv(out / key)
    A, B = (pd.read_csv(f).set_index("number").answer.str.strip() for f in (a, b))
    assert all(set(v.index) == set(key.number) and v.index.is_unique and v.isin(ANSWERS).all() for v in (A, B)), "an answer is missing"
    key["a"], key["b"] = key.number.map(A), key.number.map(B)
    save(key, name or tell.JUDGED)
    for name, k in (("files without a train", (key.yes == 0) & (key.odd == 0)), ("files that the rule rejects although they knock or have many clicks", key.odd == 1)):
        print(
            f"{name}: called sperm whale by the first {(key.a[k] == ANSWERS[0]).sum()}, the second {(key.b[k] == ANSWERS[0]).sum()} and both {((key.a == ANSWERS[0]) & (key.b == ANSWERS[0]))[k].sum()} of {k.sum()}, by season",
            (key.season[k] + ": " + key.a[k] + " / " + key.b[k]).value_counts().to_dict(),
        )
    print((key[key.yes == 1].assign(both=lambda k: (k.a == ANSWERS[0]) & (k.b == ANSWERS[0])).groupby("season").both.agg(["sum", "size"])).to_string())


if __name__ == "__main__":
    {"draw": draw, "rest": rest, "tell": answers, "tell-rest": lambda *a: answers(*a, "key-rest.csv", "judged-rest.csv")}[sys.argv[1]](*map(pathlib.Path, sys.argv[2:]))
