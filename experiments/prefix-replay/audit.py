"""Study 99. Necessary window support, conditional on the published first centres."""
import argparse
import csv
import gzip
import hashlib
from collections import Counter
from pathlib import Path
from statistics import fmean
from urllib.request import urlopen

RAW = "https://raw.githubusercontent.com/"
FORECAST = "djsaijr/whales2human/f4d55ab69fbed74efd1e499e76fd1531ce7123fe/experiments/flank-pace/"
TABLES = "DenisSergeevitch/whales2human/daba796b52be127cec3c4bf828cc6f364b9f493f/experiments/"
PINS = {
    "inputs.csv": "f821fe3b45e2707cd6738b919ae27395f3efdae0ba608242ef6d65cc04001526",
    "decisions.csv": "be046faf619503736b839de20c114e9aab3fe2cd0d48ebe763e981f2455c0ec5",
}


def checked(cache, url, digest, fetch):
    path = cache / url.rsplit("/", 1)[1]
    if not path.exists() and fetch:
        with urlopen(RAW + url, timeout=60) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(url)
        path.write_bytes(data)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(path)
    return path


def decisions(cache, fetch):
    cache.mkdir(parents=True, exist_ok=True)
    paths = {k: checked(cache, FORECAST + k, v, fetch) for k, v in PINS.items()}
    with paths["inputs.csv"].open(encoding="utf8") as f:
        files = [r for r in csv.DictReader(f) if r["file"].startswith("whale-minutes/whales/")]
    assert len(files) == 24
    first = {}
    for info in files:
        rec = info["file"].split("/")[-1].split(".")[0]
        assert not rec.startswith(("BLE", "SAV"))
        path = checked(cache, TABLES + info["file"], info["sha256"], fetch)
        with gzip.open(path, "rt", encoding="utf8") as f:
            for r in csv.DictReader(f):
                key = rec, r["recording"], int(r["whale"])
                assert key not in first
                first[key] = int(r["first"])
                assert first[key] >= 30 and first[key] % 30 == 0
    seen = set()
    with paths["decisions.csv"].open(encoding="utf8") as f:
        for r in csv.DictReader(f):
            file = r["rec"], r["file"]
            key = file, int(r["m"]), int(r["B"])
            assert key not in seen
            seen.add(key)
            t = 60 * (int(r["m"]) + 1)
            centers = [first[file + (int(r[k]),)] for k in ("B", "minus", "plus") if r[k]]
            assert len(centers) >= 2
            for start in centers:
                check_windows(start, t)
            delay = max(0, max(centers) + 150 - t)
            who = (centers[0] + 150 > t, max(centers[1:]) + 150 > t)
            yield dict(file=file, day=file[1][:8], role=who, delay=delay,
                       open_ok=max(centers) + 90 < t, y=r["y"],
                       motion=float(r["motion"]), cue=float(r["cue"]))


def check_windows(start, t):
    # Direct scheduling, without using the closed-form delays.
    left_edges = list(range(start - 30, t, 30))
    assert (len(left_edges) >= 5) == (start + 90 < t)
    assert (sum(a + 60 <= t for a in left_edges) >= 5) == (start + 150 <= t)


def counts(rows):
    return len(rows), len({r["file"] for r in rows}), len({r["day"] for r in rows})


def losses(rows):
    motion = fmean((r["motion"] - int(r["y"])) ** 2 for r in rows)
    cue = fmean((r["cue"] - int(r["y"])) ** 2 for r in rows)
    return motion, cue, motion - cue


def summary(label, rows):
    print(label, "issues files dates:", *counts(rows))
    marked = [r for r in rows if r["y"] in ("0", "1")]
    print("  scored files dates:", *counts(marked))
    if marked:
        hits = [sum((r[key] - .5) * (int(r["y"]) - .5) > 0 for r in marked)
                for key in ("motion", "cue")]
        print("  correct motion cue:", *hits)
        print("  Brier motion cue gain:", *("%.6f" % x for x in losses(marked)))
        days = sorted({r["day"] for r in marked})
        if len(days) > 1:
            gains = [losses([r for r in marked if r["day"] != day])[2] for day in days]
            print("  omit one scored date, gain: %.6f to %.6f" % (min(gains), max(gains)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--fetch", action="store_true", help="download missing pinned inputs")
    args = parser.parse_args()
    records = list(decisions(args.cache, args.fetch))
    print("T-3419, 26 pinned inputs checked. Time units are seconds.")
    summary("published", records)
    closed = [r for r in records if not r["delay"]]
    summary("five windows could have closed", closed)
    for who, label in [((True, False), "B only"), ((False, True), "neighbour only"),
                       ((True, True), "both"), ((False, False), "neither")]:
        print("late", label, "issues files dates:", *counts([r for r in records if r["role"] == who]))
    print("minimum extra time : issues", sorted(Counter(r["delay"] for r in records).items()))
    for label, chosen in [
            ("permissive at issue", [r for r in records if r["open_ok"]]),
            ("closed by target start", [r for r in records if r["delay"] <= 60])]:
        print(label, "issues files dates:", *counts(chosen))
    daily = {}
    for day in sorted({r["day"] for r in records}):
        delays = [r["delay"] for r in records if r["day"] == day]
        daily[day] = len(delays), sum(v > 0 for v in delays)
    fractions = [b / a for a, b in daily.values()]
    print("late share per date: %.6f to %.6f" % (min(fractions), max(fractions)))
    loo = [(len(records) - len(closed) - b) / (len(records) - a) for a, b in daily.values()]
    print("omit one issue date, late share: %.6f to %.6f" % (min(loo), max(loo)))
    print("T-3234 new source rule only. No case data.")
    for start in (180, 210):
        t = 60 * ((start + 59) // 60 + 1)
        check_windows(start, t)
        print("F mod 60, T-F, extra to close, extra to start (strictly greater than):",
              start % 60, t - start, start + 150 - t, start + 90 - t)
    # Synthetic successes are window labels, not reconstructed sound.
    t = 120
    prefix = [a for a in range(0, 121, 30) if a + 60 <= t]
    extended = prefix + [a for a in range(0, 121, 30) if a >= t and a + 60 > t]
    # Supply two full new windows after T, keeping adjacent centres <=60 s apart.
    extended.append(150)
    assert extended[:len(prefix)] == prefix and [a for a in extended if a + 60 <= t] == prefix
    assert len(prefix) < 5 <= len(extended)
    assert max(b - a for a, b in zip(extended, extended[1:])) <= 60
    print("synthetic closed prefix, then silence / continued success, total hits:",
          len(prefix), len(prefix), len(extended))


if __name__ == "__main__":
    main()
