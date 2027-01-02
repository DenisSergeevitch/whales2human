#!/usr/bin/env python3
"""A quick look: in which recordings of the four recorders does a sperm whale click? look.md has the rule in words.

    python3 look.py list files.csv                            the recordings by name, size and MD5, from the archive's list
    python3 look.py read files.csv looked.csv [PROCESSES]     four pieces of 2.5 MB of each recording
    python3 look.py count looked.csv                          recordings with a whale, and in which hours
    python3 look.py single single.csv                         a quarter of the recordings of the single recorders of the same waters, 800 m deep or more; then read and count_single
"""
import csv, datetime, json, pathlib, re, sys, time, urllib.parse, urllib.request
from collections import defaultdict
from multiprocessing import get_context
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(1, str(HERE.parent / "rocky-islands"))
SITES = "1n", "2e", "3s", "4w"
PLACES, PIECE = (1 / 8, 3 / 8, 5 / 8, 7 / 8), 2_500_000              # of the file; bytes, about 11 s
LOUD, LOW, ALONE, LEAST = 18., 6., .03, 4                           # dB over the noise; dB; s; clicks, and different seconds


SINGLE = ("socal02-c socal05-e socal07-e socal14-e socal18-d socal18-h socal19-e socal24-a2 socal25-a2 socal26-a2 socal26-h socal27-a2 socal27-e socal29-a2 socal29-e socal29-h socal30-h "
          "socal31-a2 socal31-e socal31-g2 socal31-h socal31-m socal31-n socal32-a2 socal32-e flip07-h").split()      # all deployments of the collection 800 m deep or more
EVERY = 4


def files(site):
    o, page = [], ""; site = site if "-" in site else "flip07-" + site; part = "flip" if site[:4] == "flip" else "socal"
    while True:
        q = json.load(urllib.request.urlopen("https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?" + urllib.parse.urlencode(dict(prefix=f"mbarc_{part}/audio/mbarc_lmr_{site}/audio/", fields="items(name,size,md5Hash),nextPageToken", maxResults=1000, **({"pageToken": page} if page else {}))), timeout=90))
        o += [dict(site=site, file=f["name"], bytes=f["size"], md5=f["md5Hash"]) for f in q.get("items", []) if f["name"].endswith(".flac")]; page = q.get("nextPageToken")
        if not page: return o


def write(out, R):
    with open(out, "w", newline="") as f: o = csv.DictWriter(f, list(R[0]), lineterminator="\n"); o.writeheader(); o.writerows(R)


def burst(t):
    """The recorder writes to its disk at the start of every 75 s."""
    u = t % 75.; return (u < .06) | ((u > 3.1) & (u < 3.56))


def whale_like(t, s, k):
    p = 10 ** (k / 10); low = 10 * np.log10(p[:, :3].sum(1) / p[:, 4:].sum(1)); a = t[~burst(t) & (low > LOW) & (s >= LOUD)]; keep = []      # 3 to 16 kHz against 25 to 60 kHz
    for x in a:
        if not keep or x - keep[-1] > ALONE: keep.append(float(x))
    return keep


def one(r):
    import islands, whale as w
    w.BUCKET = "https://storage.googleapis.com/noaa-passive-bioacoustic/"; name, size = r["file"], int(r["bytes"]); N, S = [], []; r = {k: r[k] for k in ("site", "file")}
    try:
        for q in PLACES:
            at = int(size * q) - PIECE // 2; x, t0 = w.decode(w.fetch(name, max(0, at), min(size, at + PIECE)), name, at <= 0)
            if len(x) < w.FS: N.append(0); S.append(0); continue
            z = w.clicks(x); a = whale_like(z["t"] + t0, z["s"], z["k"]) if len(z["t"]) else []; N.append(len(a)); S.append(len({int(v - t0) for v in a}))
    except Exception as e: return dict(r, clicks="", seconds="", whale="", why=repr(e)[:80])
    return dict(r, clicks=" ".join(map(str, N)), seconds=" ".join(map(str, S)), whale=sum(min(a, b) >= LEAST for a, b in zip(N, S)), why="")


def read(table, out, processes=8):
    import islands, whale as w
    R = list(csv.DictReader(open(table))); t = time.time(); w.clicks(np.random.default_rng(0).normal(size=w.FS * 2).astype("f4") * 1e-3); O = []
    with get_context("fork").Pool(int(processes)) as p:
        for i, r in enumerate(p.imap(one, R, 4), 1):
            O.append(r)
            if i % 500 == 0: print(i, "of", len(R), round(time.time() - t), "s", flush=True)
    write(out, O)


def count_single(table):
    R = list(csv.DictReader(open(table))); all_ = [0, 0]
    for s in SINGLE:
        q = [r for r in R if r["site"] == s]; h = [r for r in q if r["whale"] not in ("", "0")]; days = {re.findall(r"_(\d{6})_\d{6}", r["file"])[-1] for r in h}; all_[0] += len(q); all_[1] += len(h)
        print(f"{s:10s} {len(q):5d} recordings, {sum(r['why'] != '' for r in q):3d} could not be read, {len(h):3d} with a sperm whale by the rule, on {len(days):2d} days")
    print("all", *all_)


def count(table):
    R = list(csv.DictReader(open(table))); H = defaultdict(dict)
    for s in SITES: q = [r for r in R if r["site"] == s]; print(f"{s}: {len(q)} recordings, {sum(r['why'] != '' for r in q)} could not be read, {sum(r['whale'] not in ('', '0') for r in q)} with a sperm whale by the rule")
    for r in R:
        if r["whale"] not in ("", "0"): d, h = re.findall(r"_(\d{6})_(\d{6})", r["file"])[-1]; H[d, h[:4]][r["site"]] = r["clicks"]
    for k, v in sorted(H.items()): print(*k, "; ".join(f"{s}: {c}" for s, c in sorted(v.items())))
    # recording times with a whale at two recorders or more: 1n, 2e and 3s start together, 4w does not, so its recordings count for each one that they overlap
    at = lambda f: datetime.datetime.strptime(f, "%y%m%d %H%M"); T = {k: at(" ".join(k)) for k in H}; own = [k for k in sorted(H) if set(H[k]) - {"4w"}]; west = [T[k] for k in H if "4w" in H[k]]
    two = [k for k in own if len(set(H[k]) - {"4w"}) + any(abs((T[k] - x).total_seconds()) < 2250 for x in west) >= 2]; print(len(two), "recording times with a whale at two recorders or more, on", len({k[0] for k in two}), "days:", ", ".join(" ".join(k) for k in two))


if __name__ == "__main__":
    what, *a = sys.argv[1:]
    if what == "list": write(a[0], [r for s in SITES for r in files(s)])
    elif what == "single": write(a[0], [r for s in SINGLE for r in sorted((x for x in files(s) if s != "socal29-e" or "29A2" not in x["file"]), key=lambda x: re.findall(r"_(\d{6}_\d{6})", x["file"])[-1])[::EVERY]])      # some files of 29-a2 stand in the folder of 29-e
    else: dict(read=read, count=count, count_single=count_single)[what](*a)
