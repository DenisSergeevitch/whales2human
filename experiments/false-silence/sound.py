"""Are there short high sounds in the weeks that the Hawaiian table calls silent? Ten seconds at four random moments of every day, from the open archive of NOAA.

  python3 sound.py hear OUT NAME [NAME ...]     NAME is H28 for Hawaii 28 or A05 for Kauai 5. Writes OUT/NAME.csv. A piece costs 1.2 MB, nothing is kept of the sound. Needs ffmpeg
  python3 sound.py fit OUT TABLES               which count tells marked hours from unmarked ones best, on H27 and H29, which have no empty stretch
  python3 sound.py score OUT TABLES             the plan's first question. TABLES is the folder of the Hawaiian table
  python3 sound.py after OUT TABLES             a look after the count, not planned

A piece keeps the background in five bands (the middle spectrum of its 1,024-sample frames) and the number of short sounds between 20 and 85 kHz that stand 8, 15 and 30 times above the
middle of the envelope. The head of each FLAC file of the archive tells the clock of every 75 s and has a table of places, so that ten seconds can be cut out of 300 MB."""

import concurrent.futures as cf
import csv
import datetime as dt
import json
import pathlib
import random
import re
import struct
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request
import numpy as np
import pandas as pd
from hawaii import DAY, DEPLOYMENTS, stretches, table

BUCKET = "noaa-passive-bioacoustic"
FOLDER = {"H": "pifsc/audio/pipan_200/hawaii_k/pipan_hawaii_k_{}_200/", "A": "pifsc/audio/pipan_200/kauai_a/pipan_kauai_a_{}_200/"}
BANDS = {"1-5": (1e3, 5e3), "5-10": (5e3, 1e4), "10-20": (1e4, 2e4), "20-40": (2e4, 4e4), "40-80": (4e4, 8e4)}
LOUD, EACH, FIRST = (8, 15, 30), 4, {"A05": 120}  # of Kauai 5 the first 120 days
RULE = (8, 20)  # from fit: 20 short sounds or more at 8 times the middle
POOR = {"H28": ("2018-06-09", "2018-06-25"), "H16": ("2014-03-23", "2014-04-04")}  # called compromised or unusable by the archive
ASKED, CONTROL = ("H13", "H14", "H28", "A05"), "H22"
READ, LOCK = [0], threading.Lock()


def get(url, span=None):
    for k in range(6):
        try:
            b = urllib.request.urlopen(urllib.request.Request(url, headers={"Range": f"bytes={span[0]}-{span[1] - 1}"} if span else {}), timeout=60).read()
            with LOCK:
                READ[0] += len(b)
            return b
        except OSError as e:
            err = e
            time.sleep(60 if getattr(e, "code", 0) == 429 else 1 + 2 * k)  # Zenodo allows 133 requests a minute
    raise err


def files(name):
    """[(first second by its name, name)] of a deployment"""
    out, tok = [], ""
    while True:
        d = json.loads(
            get(
                f"https://storage.googleapis.com/storage/v1/b/{BUCKET}/o?"
                + urllib.parse.urlencode({"prefix": FOLDER[name[0]].format(name[1:]) + "audio/", "maxResults": 1000, "fields": "items(name),nextPageToken"} | ({"pageToken": tok} if tok else {}))
            )
        )
        for i in d.get("items", []):
            m = re.search(r"_(\d{6})_(\d{6})[._][^/]*flac$", i["name"])
            if m and m[1] > "05":
                out.append((dt.datetime.strptime(m[1] + m[2], "%y%m%d%H%M%S"), i["name"]))
        tok = d.get("nextPageToken")
        if not tok:
            return sorted(out)


def head(name):
    url = f"https://storage.googleapis.com/{BUCKET}/{urllib.parse.quote(name)}"
    d, base, p, h = get(url, (0, 64000)), 0, 4, {"url": url, "blocks": [], "seek": []}
    if d[:4] != b"fLaC":
        raise ValueError("no FLAC")
    while True:
        if p + 4 > base + len(d):
            d, base = get(url, (p, p + 64000)), p
        last, kind, n, q = d[p - base] >> 7, d[p - base] & 127, int.from_bytes(d[p - base + 1 : p - base + 4], "big"), p + 4
        if kind in (0, 2, 3) and q + n > base + len(d):
            d, base = get(url, (q, q + n + 64000)), q
        b = d[q - base : q - base + n]
        if kind == 0:
            v = int.from_bytes(b[10:18], "big")
            h |= {"info": b, "rate": v >> 44, "n": v & ((1 << 36) - 1)}
        elif kind == 3:
            h["seek"] = [x for x in (struct.unpack(">QQH", b[i : i + 18])[:2] for i in range(0, n - 17, 18)) if x[0] != (1 << 64) - 1]
        elif kind == 2 and b[:8] == b"riffharp":  # the recorder's own list of blocks
            c, pos = b[12:], 0
            for i in range(56, len(c) - 31, 32):
                y, mo, da, hh, mi, ss, ms = struct.unpack("<6BH", c[i : i + 8])
                m = struct.unpack("<4I", c[i + 8 : i + 24])[1] // 2
                try:
                    h["blocks"].append((pos, dt.datetime(2000 + y, mo, da, hh, mi, ss) + dt.timedelta(milliseconds=ms)))
                except ValueError:
                    pass
                pos += m
        p = q + n
        if last:
            h["start"] = p
            return h


def piece(h, at):
    """the ten seconds between two places of the table, and the clock of the first sample"""
    s = h["seek"]
    i = max(k for k, x in enumerate(s) if x[0] <= at)
    i = min(i, len(s) - 2)
    a, z = s[i], s[i + 1]
    r = subprocess.run(
        ["ffmpeg", "-v", "quiet", "-threads", "1", "-f", "flac", "-i", "pipe:0", "-f", "s16le", "-ac", "1", "pipe:1"],
        input=b"fLaC\x80" + (34).to_bytes(3, "big") + h["info"] + get(h["url"], (h["start"] + a[1], h["start"] + z[1])),
        stdout=subprocess.PIPE,
    )
    pos, t = [b for b in h["blocks"] if b[0] <= a[0]][-1]
    return np.frombuffer(r.stdout, "<i2").astype("f4")[: z[0] - a[0]] / 32768, t + dt.timedelta(seconds=(a[0] - pos) / h["rate"]), a[0]


def measure(x, rate):
    from scipy import signal

    n = len(x) // 1024
    f = np.fft.rfftfreq(1024, 1 / rate)
    s = np.median(np.abs(np.fft.rfft(x[: n * 1024].reshape(n, 1024) * np.hanning(1024), axis=1)) ** 2, 0)
    e = np.abs(signal.hilbert(signal.sosfilt(signal.butter(4, [20000, 85000], "bandpass", fs=rate, output="sos"), x)))
    m = np.median(e)
    return (
        [round(10 * np.log10(s[(f >= a) & (f < b)].mean() + 1e-20), 2) for a, b in BANDS.values()]
        + [float(f"{m:.3g}")]
        + [len(signal.find_peaks(e, height=k * m, distance=int(0.002 * rate))[0]) for k in LOUD]
    )


def one(job):
    name, u = job
    try:
        h = head(name)
        x, t, a = piece(h, int(u * h["n"]))
        return [name.split("/")[-1], a, t.isoformat(timespec="seconds"), round(len(x) / h["rate"], 2)] + measure(x, h["rate"])
    except Exception as e:
        return [name.split("/")[-1], "", "", 0, repr(e)[:80]]


def hear(out, names):
    for name in names:
        rng, by = random.Random(f"{'K' + name[1:] if name[0] == 'H' else name} 2026-12-28"), {}
        for t, n in files(name):
            by.setdefault(t.date(), []).append(n)
        jobs = [(rng.choice(v), rng.random()) for _, v in sorted(by.items()) for _ in range(EACH)][: FIRST.get(name, 10**6) * EACH]
        with cf.ThreadPoolExecutor(5) as p, open(pathlib.Path(out) / f"{name}.csv", "w") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["file", "sample", "utc", "seconds", *BANDS, "middle", *[f"over{k}" for k in LOUD]])
            w.writerows(p.map(one, jobs))
        print(name, len(jobs), "pieces,", round(READ[0] / 1e9, 2), "GB so far", flush=True)


def heard(out, name):
    p = pd.read_csv(pathlib.Path(out) / f"{name}.csv")
    p = p[p.seconds >= 9].copy()
    p["utc"] = pd.to_datetime(p.utc)
    p["day"] = p.utc.dt.floor("D")
    p["has"] = p[f"over{RULE[0]}"] >= RULE[1]
    return p


def fit(out, tables):
    t = table(tables, "Hawaii")
    t["marks"] = t.filter(like="_counts").sum(axis=1)
    t = t.drop_duplicates("t").set_index("t")
    p = pd.concat([heard(out, k) for k in ("H27", "H29")])
    p = p.join(t.marks, on=p.utc.dt.floor("h").rename("hour")).dropna(subset="marks")
    yes, no = p[p.marks >= 6], p[p.marks == 0]
    r = [(k, n, (yes[f"over{k}"] >= n).mean(), (no[f"over{k}"] >= n).mean()) for k in LOUD for n in (1, 3, 5, 10, 20, 50, 100)]
    r.sort(key=lambda x: x[3] - x[2])
    print(len(yes), "pieces in hours with a count of 6 or more,", len(no), "in hours without a mark. Share with N short sounds or more:")
    [print(f"   {k} times the middle, N = {n}: {a:.2f} and {b:.2f}") for k, n, a, b in r[:5]]


def ratio(a, b, rng):
    """share of pieces with sounds on days a over that on days b, with 95% from draws of days. a and b are (pieces, pieces with sounds) for each day"""
    f = lambda x: x[:, 1].sum() / x[:, 0].sum()
    d = [f(a[rng.integers(len(a), size=len(a))]) / max(f(b[rng.integers(len(b), size=len(b))]), 1e-9) for _ in range(2000)]
    lo, hi = np.percentile(d, [2.5, 97.5])
    return f(a) / f(b), lo, max(hi, 3 / a[:, 0].sum() / f(b)) if a[:, 1].sum() == 0 else hi  # no hit at all: three in n


def score(out, tables):
    rng = np.random.default_rng(20261228)
    S = stretches(tables)
    S = S[S.counts]
    S["name"] = S.site.map({"Hawaii": "H", "Kauai": "A"}) + S.number.map("{:02d}".format)
    S = S.set_index("name")
    say = {}
    for name in (CONTROL, *ASKED):
        s = S.loc[name]
        p = heard(out, name)
        d = DEPLOYMENTS[(DEPLOYMENTS.site == s.site) & (DEPLOYMENTS.number == s.number)].iloc[0]
        p = p[(p.day >= d["first"]) & (p.day <= d["last"])]
        if name in POOR:
            p = p[~p.day.between(*map(pd.Timestamp, POOR[name]))]
        g = p.groupby("day").agg(n=("has", "size"), k=("has", "sum"), **{b: (b, "median") for b in BANDS})
        g = g[g.n >= 2]
        at = (g.index >= s["first"]) & (g.index <= s["last"])
        near = (g.index >= s["first"] - DAY) & (g.index <= s["last"] + DAY)
        A, B = g[at], g[~near]
        r, lo, hi = ratio(A[["n", "k"]].to_numpy(), B[["n", "k"]].to_numpy(), rng)
        beside = B[(B.index >= s["first"] - 31 * DAY) & (B.index <= s["last"] + 31 * DAY)]
        say[name] = "short sounds go on" if lo > 0.5 else "the sound is emptier too" if hi < 0.5 else "cannot tell"
        print(
            f"{name}, {s['first'].date()} to {s['last'].date()}: {int(A.n.sum())} pieces on {len(A)} days, with short sounds {A.k.sum() / A.n.sum():.0%}; {int(B.n.sum())} pieces on {len(B)} other days, {B.k.sum() / B.n.sum():.0%}; ratio {r:.2f} ({lo:.2f} to {hi:.2f}): {say[name]}"
        )
        print(
            "     background against the 31 days on either side, dB:",
            ", ".join(f"{b} kHz {A[b].median() - beside[b].median():+.1f}" for b in BANDS),
            "| spread from day to day (10 to 90%), in the stretch and beside:",
            ", ".join(f"{b} {np.ptp(np.percentile(A[b], [10, 90])):.1f} and {np.ptp(np.percentile(beside[b], [10, 90])):.1f}" for b in BANDS),
        )
    print("CONTROL", "holds: the recorder was off its place, and the sound is emptier too" if say[CONTROL] == "the sound is emptier too" else "FAILS: we withhold what we would say of the others")
    w = []  # what the same ratio does where nothing is wrong
    for name in ("H27", "H29"):
        g = heard(out, name).groupby("day").agg(n=("has", "size"), k=("has", "sum"))
        for n in S.days[[CONTROL, *ASKED]].unique():
            w += [(n, (x := g.iloc[i : i + n]).k.sum() / x.n.sum() / ((y := g.drop(g.index[max(i - 1, 0) : i + n + 1])).k.sum() / y.n.sum())) for i in range(0, len(g) - n + 1, 7)]
    for n in sorted({k for k, _ in w}):
        v = [r for k, r in w if k == n]
        print(f"windows of {n} days in H27 and H29, where nothing is missing: {len(v)}, ratio {min(v):.2f} to {max(v):.2f}")


def after(out, tables):
    """looked at after the count, not planned: can the counter tell marked hours from unmarked ones on each recorder, and are the hours of a stretch like the unmarked hours of other days?"""
    rng = np.random.default_rng(7)
    S = stretches(tables)
    S = S[S.counts]
    S["name"] = S.site.map({"Hawaii": "H", "Kauai": "A"}) + S.number.map("{:02d}".format)
    S = S.set_index("name")
    T = {}
    for site in ("Hawaii", "Kauai"):
        d = table(tables, site)
        d["marks"] = d.filter(like="_counts").sum(axis=1)
        T[site] = d.drop_duplicates("t").set_index("t").marks
    for name in (CONTROL, *ASKED):
        s = S.loc[name]
        p = heard(out, name)
        p = p.join(T[s.site], on=p.utc.dt.floor("h").rename("hour")).dropna(subset="marks")
        if name in POOR:
            p = p[~p.day.between(*map(pd.Timestamp, POOR[name]))]
        at = p.day.between(s["first"], s["last"])
        other = p[(p.day < s["first"] - DAY) | (p.day > s["last"] + DAY)]
        busy, idle, quiet = other[other.marks >= 6], other[other.marks == 0], p[at & (p.marks == 0)]
        g = lambda x: x.groupby("day").has.agg(["size", "sum"]).to_numpy()
        r, lo, hi = ratio(g(quiet), g(idle), rng)
        print(
            f"{name}: short sounds on other days in {busy.has.mean():.0%} of {len(busy)} pieces from hours with a count of 6 or more and in {idle.has.mean():.0%} of {len(idle)} from hours without a mark; in the stretch, hours without a mark, {quiet.has.mean():.0%} of {len(quiet)}; the last over the one before {r:.2f} ({lo:.2f} to {hi:.2f})"
        )


if __name__ == "__main__":
    what, out, *rest = sys.argv[1:]
    {"hear": lambda: hear(out, rest), "fit": lambda: fit(out, *rest), "score": lambda: score(out, *rest), "after": lambda: after(out, *rest)}[what]()
