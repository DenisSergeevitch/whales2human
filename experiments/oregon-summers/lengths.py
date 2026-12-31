"""How long is a sperm whale that one hydrophone hears? From the pulses inside its clicks, as in ../oregon-lengths (T-4927), where two hydrophones had to agree

python3 lengths.py open RAW2024 OUT [K N]       the 294 files of 2023 and 2024 of T-4927, here with hydrophone 105 alone. RAW2024 as ../oregon-lengths/whales.py fetch leaves it
python3 lengths.py control RAW2024 OUT [K N]    the 30 recordings from the Atlantic of its control, each with small whales, laid into the same three files off Oregon without whales
python3 lengths.py fresh RAW2024 OUT [K N]      32 other recordings on 32 other dates, each laid into another file off Oregon without whales. Not to be run before the rule is fixed
python3 lengths.py tell OUT                     what the rule makes of them
python3 lengths.py controls                     controls.csv: the 62 recordings of both controls, their SHA-256, the times from pulse to pulse of their whales, and the file off Oregon into which each is laid. Opens no sound. Added after the count
python3 lengths.py match OUT                    calibration.csv: each train of 2023 and 2024 that the rule calls large, and the train of T-4927 that lies over it, one for one. Added after the count

With K and N a worker takes the K-th of every N files. OUT is a folder outside the repository.

The rule: a train of clicks that passes as a whale and is no echo of a better one, 16 clean loud clicks or more, and the most prominent peak of the mean cepstrum at 7 to 10 ms in five readings: from all clicks, every other
one, the rest, the first half and the second half, with less than 0.08 ms between the largest and the smallest.
"""

import hashlib
import io
import pathlib
import sys

import numpy as np
import pandas as pd
from scipy import signal

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / x) for x in ("oregon-seasons", "oregon-lengths", "adeon")]
import pilot  # noqa: E402
import whales as two  # noqa: E402  the program of T-4927
from fetch import outside, save  # noqa: E402

FS, p = pilot.FS, pilot.p
LARGE, FIVE = (7, 10), ["all_ms", "odd_ms", "even_ms", "first_half_ms", "second_half_ms"]  # ms
COLUMNS = ["train", "clicks", "clean_clicks", "begin_s", "end_s", "pace_s", *FIVE, "quarters_ms"]


def trains(x, date):
    """One line for each whale train of a file with enough clean clicks. Clean: 12 dB over the sound 64 to 38 ms before, no ping from 6 ms before to 24 after it, no click of another train from 5 before to 22 after"""
    every, knocks, _ = pilot.trains(x, pilot.ping(date))
    good = [t for t, why in every if why == "whale"]
    if not good:
        return [], 0, knocks
    pings = p.peaks(next(pilot.analytic(x, (26500.0, 30500.0))), 5.0, 4000)[0] / FS
    y = signal.sosfiltfilt(two.SOS, x).astype("f4")
    power, out = np.convolve(y**2, np.ones(64) / 64, "same"), []
    echo = [[m for m in range(n) if max(p.share(t, good[m], -1), p.share(good[m], t, 1)) >= p.ECHO] for n, t in enumerate(good)]
    for n, t in enumerate(good):
        if echo[n]:
            continue
        ok = ~two.soon(t, pings, 0.006, 0.024)
        for m, o in enumerate(good):
            if m != n and n not in echo[m]:
                ok &= ~two.soon(t, o, 0.005, 0.022)
        at = np.rint(t[ok] * FS).astype(int)
        at = at[(at > 4200) & (at < len(x) - 1500)]
        at = at[[10 * np.log10(power[i - 32 : i + 33].max() / power[i - 4096 : i - 2432].mean()) > two.LOUD for i in at]] if len(at) else at
        if len(at) < two.CLICKS:
            continue
        c, half = two.cepstra(y, at), len(at) // 2
        five = [two.peak(v.mean(axis=0)) for v in (c, c[0::2], c[1::2], c[:half], c[half:])]
        out.append((n, len(t), len(at), round(t[0], 2), round(t[-1], 2), round(np.median(np.diff(t)), 4), *np.round(five, 6), " ".join(f"{two.peak(c[k::4].mean(axis=0)):.3f}" for k in range(4))))
    return out, len(good), knocks


def large(q):
    """The rule on a table of trains"""
    v = q[FIVE]
    return ((v >= LARGE[0]) & (v <= LARGE[1])).all(axis=1) & (v.max(axis=1) - v.min(axis=1) < two.AGREE) & (q.knocks == 0)


def keep(out, name, work, **about):
    """The table of a file, one line without a train if it has none"""
    path = out / f"{name}.csv"
    if not path.exists():
        rows, whales, knocks = work()
        q = pd.DataFrame(rows, columns=COLUMNS) if rows else pd.DataFrame([[np.nan] * len(COLUMNS)], columns=COLUMNS)
        q.assign(whales=whales, knocks=knocks, **about).to_csv(path.with_suffix(".part"), index=False)
        path.with_suffix(".part").rename(path)
        print(name, flush=True)


def open_files(raw, out, k=0, n=1):
    q = pd.concat([two.slots(s)[0].assign(s=s) for s in ("spring", "third", "autumn")])
    pins = two.slots("spring")[1]
    for r in list(q.itertuples())[int(k) :: int(n)]:
        path = raw / two.name(r.date, r.time, 105)
        assert hashlib.sha256(path.read_bytes()).hexdigest() == pins.loc[105, r.date, r.time].sha256, path.name
        keep(out / "open", two.name(r.date, r.time), lambda r=r, path=path: trains(pilot.read(path)[0], r.date), sample=r.s, date=r.date, time=r.time)


def recordings(which):
    """Recording and the file off Oregon into which it is laid"""
    known = pd.read_csv(HERE.parent / "adeon" / "length-development.csv")
    known["date"] = known.recording.str.extract(r"\.(\d{8})T")[0]
    clear = known[(known.clear == 1) & (known.clicks >= 150)]
    old = clear[clear.spacing < 3.4].recording.drop_duplicates().sample(30, random_state=11).sort_values()
    if which == "control":
        return known, [(a, *two.QUIET[n % 3]) for n, a in enumerate(old)]
    days = set(known.date[(known.clear == 1) & (known.spacing >= LARGE[0])]) | set(old.str.extract(r"\.(\d{8})T")[0])
    new = clear[(clear.spacing < LARGE[0]) & ~clear.date.isin(days)].sort_values("recording").drop_duplicates("date").recording
    f = pd.read_csv(HERE.parent / "oregon-pair" / "files.csv")
    f = f[(f["sample"] == "spring") & (f.whale == 0) & (f.train_105 == 0) & (f.knocking == 0) & (f.knocking_105 == 0) & (f.false_trains == 0) & (f.seconds >= pilot.WHOLE)]
    f = f[~pd.Series(list(zip(f.date, f.time)), f.index).isin(two.QUIET)].sample(len(new), random_state=32)
    return known, list(zip(new, f.date, f.time))


def controls():
    sums, pins = pd.read_csv(HERE.parent / "dive-starts" / "recordings.csv").set_index("recording").sha256, two.slots("spring")[1]
    rows = []
    for which in ("control", "fresh"):
        known, some = recordings(which)
        for a, date, time in some:
            ms = sorted(known.spacing[(known.recording == a) & (known.clear == 1)])
            rows.append((which, a, pd.Timestamp(a.split(".")[1][:8]).date(), " ".join(f"{s:.3f}" for s in ms), sums[f"{a}.flac"], date, time, pins.loc[105, date, time].sha256))
    save(pd.DataFrame(rows, columns=["set", "recording", "recorded_on", "spacings_ms", "sha256", "oregon_date", "oregon_time", "oregon_sha256"]), "controls.csv")


def laid(which, raw, out, k=0, n=1):
    """As control() of T-4927: seconds 60 to 360 of the first channel, as loud as the sound off Oregon at 3 to 7.4 kHz, are added to it"""
    import lander
    import soundfile

    sums = pd.read_csv(HERE.parent / "dive-starts" / "recordings.csv").set_index("recording").sha256
    band = signal.butter(4, [3000, 7400], "band", fs=FS, output="sos")
    level = lambda v: np.median(np.abs(signal.sosfilt(band, v[: 60 * FS])))  # noqa: E731
    known, some = recordings(which)
    pins = two.slots("spring")[1]
    for a, date, time in some[int(k) :: int(n)]:

        def work():
            if not (raw / two.name(date, time, 105)).exists():
                two.fetch(raw, date, time, pins)
            path = raw / two.name(date, time, 105)
            assert hashlib.sha256(path.read_bytes()).hexdigest() == pins.loc[105, date, time].sha256, path.name
            x = pilot.read(path)[0]
            whole = lander.fetch(f"adeon/audio/ble/adeon_ble_{a.split('.')[0].lower()}.1-2-3-4.16/audio/{a}.flac")
            assert hashlib.sha256(whole).hexdigest() == sums[f"{a}.flac"], a
            v = soundfile.read(io.BytesIO(whole), dtype="float32", always_2d=True)[0].T[0, 960000:5760000]
            v = signal.resample_poly(v, 4, 1).astype("f4")
            m = min(len(x), len(v))
            return trains(pilot.even(x[:m] + level(x) / level(v) * v[:m]), date)

        spacings = known.spacing[(known.recording == a) & (known.clear == 1)]
        keep(out / which, a, work, recording=a, date=date, time=time, known_ms=" ".join(f"{s:.3f}" for s in sorted(spacings)))


def tell(out):
    def table(x):
        """Every file that has to be there, and no other"""
        names = [two.name(r.date, r.time) for s in ("spring", "third", "autumn") for r in two.slots(s)[0].itertuples()] if x == "open" else [a for a, *_ in recordings(x)[1]]
        there = {f.stem: f for f in (out / x).glob("*.csv")}
        assert set(names) == set(there), f"{x}: {len(set(names) - set(there))} are missing, {len(set(there) - set(names))} too many"
        return pd.concat([pd.read_csv(there[n]) for n in names], ignore_index=True)

    q = table("open")
    q["large"] = large(q)
    old = pd.concat([pd.read_csv(HERE.parent / "oregon-lengths" / f"{s}.csv").assign(sample=s) for s in ("spring", "third", "autumn")])
    old = old[old.spacing_ms.between(*LARGE)]
    slots = lambda g: g.groupby(["date", "time"]).ngroups  # noqa: E731
    go = {}
    for s, g in q.groupby("sample"):
        o, new = old[old["sample"] == s], g[g.large]
        n = [o[(o.date == r.date) & (o.time == r.time) & (np.abs(o.spacing_ms - r.all_ms) < two.AGREE) & (o.begin_s < r.end_s) & (o.end_s > r.begin_s)].index for r in new.itertuples()]
        same = new[np.array([len(x) > 0 for x in n], dtype=bool)]
        go[s] = same.date.nunique(), slots(same)
        print(
            f"{s}: {slots(g)} files, {slots(g[g.all_ms.notna()])} with 16 clean clicks in a train. Large with two hydrophones: {len(o)} trains in {slots(o)} files on {o.date.nunique()} days. "
            f"With one: {len(new)} trains, {len(same)} of them the same train and time, in {go[s][1]} files on {go[s][0]} days. In files with none by two: {len(new) - sum(((o.date == r.date) & (o.time == r.time)).any() for r in new.itertuples())}"
        )
    three = [sum(abs(float(v) - r.all_ms) < two.AGREE for v in r.quarters_ms.split()) >= 3 for r in q[q.large].itertuples()]
    print(f"large trains {q.large.sum()}, three of four quarters say the same in {sum(three)}")
    wrong = {}
    for x in ("control", "fresh"):
        if (out / x).exists():
            c = table(x)
            c["large"] = large(c)
            wrong[x] = c[c.large].recording.nunique()
            print(
                f"{x}: {c.recording.nunique()} recordings, {c[c.whales > 0].recording.nunique()} with a whale by the rule, {c[c.all_ms.notna()].recording.nunique()} with 16 clean clicks in a train, {wrong[x]} called large: {c[c.large][['recording', 'clean_clicks', *FIVE, 'known_ms']].to_dict('records')}"
            )
    print(
        "asked for before it was run, for a stricter plan: none of the 30 controls large, the same large train on 20 of the 25 summer days or more, and in 44 of the 87 files or more:",
        "yes" if wrong.get("control") == 0 and go["third"][0] >= 20 and go["third"][1] >= 44 else "no",
    )
    if "fresh" in wrong:
        print("at most one of the 32 fresh ones large:", "yes" if wrong["fresh"] <= 1 else "no")


def match(out):
    from scipy.optimize import linear_sum_assignment

    q = pd.concat([pd.read_csv(out / "open" / f"{two.name(r.date, r.time)}.csv") for s in ("spring", "third", "autumn") for r in two.slots(s)[0].itertuples()], ignore_index=True)
    q = q[large(q)].reset_index(drop=True)
    old = pd.concat([pd.read_csv(HERE.parent / "oregon-lengths" / f"{s}.csv") for s in ("spring", "third", "autumn")], ignore_index=True)
    old = old[old.spacing_ms.between(*LARGE)].reset_index(drop=True)
    over = np.array([np.where((old.date == r.date) & (old.time == r.time) & (np.abs(old.spacing_ms - r.all_ms) < two.AGREE), np.minimum(old.end_s, r.end_s) - np.maximum(old.begin_s, r.begin_s), 0).clip(0) for r in q.itertuples()])
    of = {i: j for i, j in zip(*linear_sum_assignment(-over)) if over[i, j] > 0}
    k = q[["sample", "date", "time", "train", "begin_s", "end_s", "clean_clicks", "all_ms"]].copy()
    for c in ("train", "begin_s", "end_s", "spacing_ms"):
        k[f"two_{c}"] = [old[c][of[i]] if i in of else np.nan for i in range(len(q))]
    k["over_each_other_s"] = [round(over[i, of[i]], 1) if i in of else np.nan for i in range(len(q))]
    save(k.astype({"two_train": "Int64"}), "calibration.csv")
    part = k.over_each_other_s / (k.end_s - k.begin_s)
    print(f"{len(k)} large trains with one hydrophone, {len(of)} of them matched one for one, over each other for {k.over_each_other_s.min()} s or more, {k.over_each_other_s.median():.0f} s in the middle, and for {part.min():.0%} of their length or more")


if __name__ == "__main__":
    step, *a = sys.argv[1:]
    folders = [pathlib.Path(x) for x in a[:2]]
    if step == "controls":
        controls()
    elif step in ("tell", "match"):
        {"tell": tell, "match": match}[step](folders[0])
    else:
        (outside(folders[1]) / step).mkdir(parents=True, exist_ok=True)
        open_files(*folders, *a[2:]) if step == "open" else laid(step, *folders, *a[2:])
