"""Were the empty weeks of the Hawaiian table searched at all? The labels behind it, one file for each deployment and class, also hold a class for noise and sperm whales.

  python3 labels.py get FOLDER                    fetches the start of every bin with a label, 328 files, from the open copy at https://zenodo.org/records/6462487 (Dryad 10.5061/dryad.8pk0p2npb, CC0)
  python3 labels.py score FOLDER TABLES           the rule of the addendum in plan.md
  python3 labels.py runs FOLDER TABLES           the longest runs of hours without any label, for each deployment
  python3 labels.py times FOLDER                 writes label-times.csv.gz, the start of every label, for proof.py
  python3 labels.py sums ORIGINALS               compares whole files from the archive with label-files.csv (SHA-256)

The files hold 2.6 GB. Read are only their times (tInt, days since year 0, universal time), some 200 MB of traffic. Class 11 is noise of ships and echo sounders, and sperm whales."""

import concurrent.futures as cf
import hashlib
import io
import json
import pathlib
import re
import sys
import h5py
import numpy as np
import pandas as pd
from hawaii import DAY, DEPLOYMENTS, HERE, rows, stretches, table
from sound import get as web

RECORD = "https://zenodo.org/api/records/6462487"
NAMES = re.compile(r"(HAWAII|Hawaii_K|Hawaii|HI|KAUAI|Kauai_A|PHR_A|PHR)_?(\d\d)A?_cbins_class([\d_]+)\.mat")
LETTERS = {"Hawaii": "H", "Kauai": "A", "Manawai": "P"}  # Manawai is Pearl and Hermes Reef, PHR


def archive():
    """{name of a file: (address, size)}"""
    return {f["key"]: (f["links"]["self"], f["size"]) for f in json.loads(web(RECORD))["files"] if NAMES.fullmatch(f["key"])}


def files(folder):
    """{(H, A or P and number, class): file}. Some deployments have no file for a kind. Whether it was looked for there the release does not tell"""
    all_ = {m: p for p in pathlib.Path(folder).glob("*.mat") if (m := NAMES.fullmatch(p.name))}
    if len(all_) != 328:
        raise SystemExit(f"{len(all_)} of 328 files, first: python3 labels.py get {folder}")
    return {({"h": "H", "k": "A", "p": "P"}[m[1][0].lower()] + m[2], m[3]): p for m, p in all_.items()}


class Far(io.RawIOBase):
    """a file of the archive that is read where it is asked for"""

    def __init__(self, link, size):
        self.link, self.size, self.at = link, size, 0

    def readable(self):
        return True

    seekable = readable

    def tell(self):
        return self.at

    def seek(self, offset, whence=0):
        self.at = (0, self.at, self.size)[whence] + offset
        return self.at

    def readinto(self, b):
        n = min(len(b), self.size - self.at)
        if n > 0:
            b[:n] = web(self.link, (self.at, self.at + n))
            self.at += n
        return max(n, 0)


def far(link, size):
    return h5py.File(io.BufferedReader(Far(link, size), 1 << 18))


def one(job):
    path, (link, size) = job
    if not path.exists():
        part = path.with_suffix(".part")
        with far(link, size) as f, h5py.File(part, "w") as g:
            f.copy("tInt", g)
        part.rename(path)
    return path.name


def get(folder):
    pathlib.Path(folder).mkdir(exist_ok=True)
    with cf.ProcessPoolExecutor(3) as pool:  # processes, because h5py reads one file at a time
        for name in pool.map(one, [(pathlib.Path(folder) / k, f) for k, f in sorted(archive().items())]):
            print(name, flush=True)


def starts(path):
    """the start of every bin in a file, in universal time"""
    with h5py.File(path) as f:
        t = np.array(f["tInt"][0]) if "MATLAB_empty" not in f["tInt"].attrs else np.zeros(0)  # starts, then ends
    return pd.DatetimeIndex(pd.Timestamp("1970-01-01") + pd.to_timedelta(t - 719529, unit="D")).round("s")


def score(folder, tables):
    s = stretches(tables)
    for r in s[s.counts & ~((s.site == "Hawaii") & (s.number == 16))].itertuples():
        name = f"{LETTERS[r.site]}{r.number:02d}"
        d = DEPLOYMENTS[(DEPLOYMENTS.site == r.site) & (DEPLOYMENTS.number == r.number)].iloc[0]
        kinds = {c: starts(p) for (n, c), p in files(folder).items() if n == name}
        every = pd.date_range(d["first"], d["last"])
        at = (every >= r.first) & (every <= r.last)
        beside = (every < r.first - DAY) | (every > r.last + DAY)
        noise = kinds["11"].normalize().value_counts().reindex(every, fill_value=0).to_numpy()
        other = sum(kinds[k].normalize().value_counts().reindex(every, fill_value=0).to_numpy() for k in kinds if k != "11")
        a, b = (noise[at] > 0).mean(), (noise[beside] > 0).mean()
        say = "the weeks were searched" if a >= b / 2 else "no trace of a search" if a < b / 10 else "cannot tell"
        print(
            f"{name}, {r.first.date()} to {r.last.date()}: class 11 on {(noise[at] > 0).sum()} of {at.sum()} days ({a:.0%}), on other days {(noise[beside] > 0).sum()} of {beside.sum()} ({b:.0%}): {say}."
            f" Bins a day of class 11 {noise[at].mean():.1f} and {noise[beside].mean():.1f}, of the eight kinds {other[at].mean():.1f} and {other[beside].mean():.1f}. Days without a label of any class {(noise[at] + other[at] == 0).sum()} of {at.sum()}"
        )


def runs(folder, tables):
    """for each deployment the three longest runs of the table's hours in which no label of any class begins"""
    have, out = files(folder), []
    for site, letter in LETTERS.items():
        t = table(tables, site)
        for number, i in rows(t).items():
            x = t.iloc[i]
            seen = np.unique(np.concatenate([starts(p).floor("h").to_numpy() for (name, _), p in have.items() if name == f"{letter}{number:02d}"]))
            k = np.r_[-1, np.flatnonzero(np.isin(x.t.to_numpy(), seen)), len(x)]
            for a, b in sorted(((a + 1, b) for a, b in zip(k, k[1:]) if b - a > 1), key=lambda q: q[0] - q[1])[:3]:
                v = x.iloc[a:b]
                out.append(
                    (
                        b - a,
                        f"{b - a:5} hours, {site} {number}, {v.t.iloc[0]:%Y-%m-%d %H} h to {v.t.iloc[-1]:%Y-%m-%d %H} h, {'to the end' if b == len(x) else 'from the start' if a == 0 else 'in the middle'}, marks in {int(v['any'].sum())} hours of the table",
                    )
                )
        late = {c: starts(p) for (name, c), p in have.items() if name == f"{letter}02"}
        if site == "Kauai":
            late = {c: s[s > t.t[t.deployment == 2].max() + pd.Timedelta("1h")] for c, s in late.items()}
            print(
                f"Kauai 2 has {sum(map(len, late.values()))} labels after the last hour of the table, {t.t[t.deployment == 2].max()}, until {max(s.max() for s in late.values() if len(s))}, {len(late['11'])} of them class 11"
            )
    print(*(line for _, line in sorted(out, key=lambda q: -q[0])), sep="\n")


def times(folder):
    t = pd.concat([pd.DataFrame({"deployment": name, "class": c, "start": starts(p).sort_values()}) for (name, c), p in sorted(files(folder).items())])
    t.to_csv(HERE / "label-times.csv.gz", index=False, date_format="%Y-%m-%d %H:%M:%S", compression={"method": "gzip", "mtime": 0})
    print(len(t), "labels")


def sums(folder):
    for r in pd.read_csv(HERE / "label-files.csv").itertuples():
        with open(pathlib.Path(folder) / r.file, "rb") as f:
            print(r.file, "as pinned" if hashlib.file_digest(f, "sha256").hexdigest() == r.sha256 else "DIFFERENT")


if __name__ == "__main__":
    {"get": get, "score": score, "runs": runs, "times": times, "sums": sums}[sys.argv[1]](*sys.argv[2:])
