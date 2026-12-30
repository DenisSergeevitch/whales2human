"""One sample of each packet, 135 a second, is wrong in the recordings from 27 January to 10 February 2022, all others are good. This puts the mean of its two neighbours in its place

python3 mend.py control RAW2024 RAW OUT [K N]   does the mending make or hide whales? The wrong samples of a real faulty file are put into 24 good files, two with a whale and two without of each season of plan.md, and mended again.
                                                The rule is asked before and after. Into the files without a whale the trains of the pilot are laid first, as if whales had clicked while the instrument had the fault.
                                                OUT is a folder outside the repository, with K and N a worker takes the K-th of every N files
python3 mend.py tell OUT                        mend-control.csv, and how often the answers before and after differ

In these files 135 samples a second, one in each of 134 packets of 476 samples and one of 216, lie more than two million counts below the others, which hold the sea as always, at most some ten thousand counts loud. OOI's archive has them so
"""

import pathlib
import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
FAR, STEP, LEAST = 500_000, 476, 100  # counts from the median, samples from one to the next, so many of them
FAULTY = "2022-02-09", "00:00:00"  # the file whose wrong samples are put into good ones


def wrong(x):
    """The places of the wrong samples: far from the median, single, and with another one 476 samples before or after. And how many other samples are as far off, which stay as they are"""
    far = np.flatnonzero(np.abs(x.astype("f8") - np.median(x)) > FAR)
    near = np.isin(far - STEP, far) | np.isin(far + STEP, far)
    alone = ~(np.isin(far - 1, far) | np.isin(far + 1, far)) & (far > 0) & (far < len(x) - 1)
    ok = near & alone
    if ok.sum() < LEAST:
        ok[:] = False
    return far[ok], int(len(far) - ok.sum())


def mend(x):
    """The sound, how many samples were mended, and how many far ones were left"""
    bad, left = wrong(x)
    if len(bad):
        y = x.copy()
        y[bad] = x[bad - 1] / 2 + x[bad + 1] / 2
        x = y
    return x, len(bad), left


def control(raw24, raw, out, k=0, n=1):
    import pilot
    from fetch import known, outside, same

    out = outside(out)
    out.mkdir(parents=True, exist_ok=True)
    q = pd.read_csv(HERE / "slots-files.csv").merge(pd.read_csv(HERE / "slots.csv"))
    q["yes"] = q.train * (1 - q.knocks)
    some = q.groupby(["season", "yes"]).sample(2, random_state=476).sort_values(["yes", "date"])
    f = pd.read_csv(HERE / "winter.csv").merge(pd.read_csv(HERE / "winter-inputs.csv")).set_index(["date", "time"]).loc[FAULTY]
    bad = wrong(pilot.read(same(raw / f.file.replace(":", ""), f.sha256))[0])[0]
    assert len(bad) > 40_000
    source = pilot.sources(raw24)

    def again(x):
        """The fault put in, and mended"""
        y, here = x.copy(), bad[bad < len(x) - 1]
        y[here] = -2_360_000
        z, many, left = mend(y)
        assert many == len(here) and left == 0
        return z

    for i, r in list(enumerate(some.itertuples()))[int(k) :: int(n)]:
        path = out / f"{r.date}T{r.time[:5].replace(':', '')}.csv"
        if path.exists():
            continue
        x, _ = pilot.read(known(HERE / "slots.csv", raw, r))
        ping, rows = pilot.ping(r.date), []

        def asked(x, laid=None, **what):
            for name, y in (("good", x), ("mended", again(x))):
                yes, ours, knocks, about = pilot.answer(y, ping, laid)
                rows.append(dict(season=r.season, date=r.date, time=r.time, in_the_count=r.yes, sound=name, whale=yes, found=ours, knocks=knocks, clicks=about["clicks"], ping_s=about["ping_s"], ping_in=about["ping_in"]) | what)

        asked(x)
        if not r.yes:
            for j in range(2):
                plant = (i + 3 * j) % 8
                clicks, at = source[plant]
                start = int(np.random.default_rng([i, j]).uniform(1, pilot.WHOLE - 1 - at[-1] / pilot.FS) * pilot.FS)
                for level in pilot.LEVELS:
                    asked(pilot.laid(x, clicks, at, start, level), (at + start) / pilot.FS, plant=plant, level=level)
        pd.DataFrame(rows).to_csv(path.with_suffix(".part"), index=False)
        path.with_suffix(".part").rename(path)
        print(r.date, r.time, flush=True)


def tell(out):
    from fetch import save

    q = pd.concat([pd.read_csv(f) for f in sorted(out.glob("*.csv"))], ignore_index=True)
    save(q, "mend-control.csv")
    a, b = (q[q.sound == s].sort_values(["date", "time", "plant", "level"]).reset_index(drop=True) for s in ("good", "mended"))
    alone = a.level.isna()
    assert a[["date", "time", "plant", "level"]].equals(b[["date", "time", "plant", "level"]]) and alone.sum() == 24 and (~alone).sum() == 96, "not every answer is there twice"
    print("files as they are, a whale by the rule: good sound (rows) and mended (columns)")
    print(pd.crosstab(a.whale[alone], b.whale[alone]).to_string())
    print(
        f"clicks of a file, mended against good, middle and range: {(b.clicks / a.clicks)[alone].median():.2f}, {(b.clicks / a.clicks)[alone].min():.2f} to {(b.clicks / a.clicks)[alone].max():.2f}. Largest change of the ping's period {(b.ping_s - a.ping_s)[alone].abs().max():.4f} s, of its share {(b.ping_in - a.ping_in)[alone].abs().max():.2f}. Knocking changes in {(a.knocks != b.knocks)[alone].sum()}"
    )
    print("trains laid in, by level: found in good sound, in mended sound, only in good, only in mended")
    for level, k in a[~alone].groupby("level"):
        x, y = a.found[k.index], b.found[k.index]
        print(f"  {level:.0f} dB: {x.sum()}, {y.sum()}, {((x == 1) & (y == 0)).sum()}, {((x == 0) & (y == 1)).sum()} of {len(x)}")


if __name__ == "__main__":
    {"control": control, "tell": tell}[sys.argv[1]](*map(pathlib.Path, sys.argv[2:5]), *sys.argv[5:])
