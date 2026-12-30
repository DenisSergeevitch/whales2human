"""Are the trains that we call large each one sperm whale, and do its pulses stand where we say? Pictures for two reviewers who know neither date nor answer. Added after the count, no verdict

python3 look.py draw RAW OUT BLIND        each large train of trains.csv, and as many recordings of the same summers without a whale, each as BLIND/NN.png with its number in it. The key goes to OUT/key.csv
python3 look.py answers OUT A.csv B.csv   A and B: number, answer ("sperm whale", "not", "cannot tell") and ms, the distance of the next pulse that they see. Writes looked.csv beside the other temporary files
python3 look.py told                      what looked.csv in this folder says

RAW holds the sound as summers.py measure fetches it. The brief for the reviewers is look-brief.md
"""

import pathlib
import sys

import numpy as np
import pandas as pd

import summers

pilot, lengths = summers.pilot, summers.lengths
import judges  # noqa: E402  of ../oregon-seasons
from fetch import outside, same, save  # noqa: E402

HERE = summers.HERE


def sample():
    f, t = pd.read_csv(HERE / "files.csv"), pd.read_csv(HERE / "trains.csv")
    big, r = t[lengths.large(t)][["date", "time", "train"]].assign(yes=1, ms=t.all_ms.round(2)), np.random.default_rng(531)
    none = f[~f.heard & (f.seconds >= pilot.WHOLE)].sample(len(big), random_state=int(r.integers(1 << 30)))[["date", "time"]].assign(train=-1, yes=0)
    q = pd.concat([big, none]).merge(pd.read_csv(HERE / "summers.csv")[["date", "time", "file"]], on=["date", "time"]).merge(f[["date", "time", "sha256"]], on=["date", "time"])
    assert len(q) == 2 * len(big)
    q = q.sample(frac=1, random_state=int(r.integers(1 << 30))).reset_index(drop=True)
    return q.assign(number=range(1, len(q) + 1))


def draw(raw, out, blind):
    out, blind = outside(out), outside(blind)
    out.mkdir(parents=True, exist_ok=True)
    blind.mkdir(parents=True)
    q = sample()
    q[["number", "date", "time", "train", "yes", "ms"]].to_csv(out / "key.csv", index=False)
    for s in q.itertuples():
        x, _ = pilot.read(same(raw / s.file.replace(":", ""), s.sha256))
        if s.yes:
            whales = [t for t, why in pilot.trains(x, pilot.ping(s.date))[0] if why == "whale"]
            c = (whales[int(s.train)] * pilot.FS).astype(int)
            most = max(c, key=lambda a: ((c >= a) & (c < a + judges.PIECE * pilot.FS)).sum())
            start = min(max(most / pilot.FS - 0.5, 0), len(x) / pilot.FS - judges.PIECE)
            clicks = c[(c >= start * pilot.FS) & (c < (start + judges.PIECE) * pilot.FS)]
        else:
            clicks, start = judges.shown(x, s, out)
        judges.picture(x, clicks, start, blind / f"{s.number:02d}.png", mark=True)
        print(s.number, "of", len(q), flush=True)


def answers(out, a, b):
    key = pd.read_csv(out / "key.csv").astype({"train": int})
    for n, f in (("a", a), ("b", b)):
        v = pd.read_csv(f).set_index("number")
        v["answer"] = v.answer.str.strip()
        assert v.index.is_unique and set(v.index) == set(key.number) and v.answer.isin(judges.ANSWERS).all(), "an answer is missing"
        key[n], key[f"{n}_ms"] = key.number.map(v.answer), key.number.map(pd.to_numeric(v.ms))
    save(key, "looked.csv")
    told(key)


def told(key):
    whale = {n: key[n] == judges.ANSWERS[0] for n in "ab"}
    for name, k in (("large trains", key.yes == 1), ("recordings without a whale", key.yes == 0)):
        print(f"{name}: both say one sperm whale of {(whale['a'] & whale['b'] & k).sum()} of {k.sum()}, the first of {(whale['a'] & k).sum()}, the second of {(whale['b'] & k).sum()}")
    k, r = key.yes == 1, np.random.default_rng(532)
    for n in "ab":  # all of these trains have 7 to 9 ms, so whoever always says 8 is never far off. Do the answers follow the program's from picture to picture?
        v = key[k & key[f"{n}_ms"].notna()]
        read, true = v[f"{n}_ms"].to_numpy(), v.ms.to_numpy()
        error = np.abs(read - true).mean()
        mixed = np.array([np.abs(r.permutation(read) - true).mean() for _ in range(20000)])
        print(
            f"reader {n}: a distance for {len(v)} of {k.sum()} large trains, {error:.2f} ms beside the program's in the mean. One and the same number for all would be {np.abs(np.median(true) - true).mean():.2f} beside it, the reader's own numbers mixed up {mixed.mean():.2f}, and as near as here in {(1 + (mixed <= error).sum()) / 20001:.2%} of the mixtures"
        )
    beside = {n: (key[f"{n}_ms"] - key.ms).abs() for n in "ab"}
    print(
        "half of the readers' distances lie within",
        {n: float(round(beside[n][k].median(), 2)) for n in "ab"},
        "ms of the program's. Within 1 ms:",
        {n: int((beside[n][k] <= 1).sum()) for n in "ab"},
        "both:",
        int((k & (beside["a"] <= 1) & (beside["b"] <= 1)).sum()),
    )
    other = k & (beside["a"] > 1) & (beside["b"] > 1) & ((key.a_ms - key.b_ms).abs() <= 0.5)
    print("both read the same other distance:", [(q.date, q.time[:5], q.ms, q.a_ms, q.b_ms) for q in key[other].sort_values(["date", "time"]).itertuples()])
    one = k & whale["a"] & whale["b"]
    for name, q in (("large trains", k), ("both call it one sperm whale", one), ("and both read the program's distance within 1 ms", one & (beside["a"] <= 1) & (beside["b"] <= 1))):
        print(f"{name}: {q.sum()}, days in each summer {key[q].groupby(key.date.str[:4]).date.nunique().to_dict()}")


if __name__ == "__main__":
    {"draw": draw, "answers": answers, "told": lambda: told(pd.read_csv(HERE / "looked.csv"))}[sys.argv[1]](*map(pathlib.Path, sys.argv[2:5]))
