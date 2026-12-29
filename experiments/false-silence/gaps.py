"""When did the recorders of the Hawaiian table record nothing for an hour or longer? Writes gaps.csv: site, deployment, from and to in universal time.

  python3 gaps.py     reads names and heads of files in NOAA's open archive, some 50 MB

The names of the sound files tell when each begins. Where the next one comes more than 45 minutes later than usual, the head of the file is read: the recorder's own list of blocks tells when it recorded.
Of Hawaii 18, 19, 20 and 25 the archive has a copy at 10 kHz only. If a head has no list of blocks, the length of the file tells when it ends."""

import concurrent.futures as cf
import csv
import datetime as dt
import itertools
import statistics
import sound
from hawaii import DEPLOYMENTS

PLACE = {"Hawaii": "hawaii_k", "Kauai": "kauai_a"}
LONG = dt.timedelta(hours=1)
sound.FOLDER |= {(d.site, d.number): f"pifsc/audio/pipan_200/{p}/pipan_{p}_{d.number:02d}_200/" for d in DEPLOYMENTS.itertuples() for p in [PLACE.get(d.site, "phr_a" if d.number < 7 else "phr_b")]}
sound.FOLDER |= {("Hawaii", n): f"pifsc/audio/pipan_10/hawaii/pipan_hawaii_{n}/" for n in (18, 19, 20, 25)}


def files(d):
    sound.FOLDER["x"] = sound.FOLDER[d.site, d.number]
    return sound.files("x")


def spans(name, begin):
    """from when to when each block of a file was recorded"""
    h = sound.head(name)
    blocks = h["blocks"] or [(0, begin)]
    return [(t, t + dt.timedelta(seconds=(e - p) / h["rate"])) for (p, t), e in zip(blocks, [p for p, _ in blocks[1:]] + [h["n"]])]


if __name__ == "__main__":
    with open("gaps.csv", "w", newline="") as f, cf.ThreadPoolExecutor(6) as pool:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["site", "deployment", "from_utc", "to_utc"])
        for d in DEPLOYMENTS.itertuples():
            v = files(d)
            usual = statistics.median(b[0] - a[0] for a, b in itertools.pairwise(v))
            odd = {a[1]: a[0] for a, b in itertools.pairwise(v) if b[0] - a[0] > usual + dt.timedelta(minutes=45) and b[0] > d.first}
            heard = sorted(s for x in pool.map(spans, odd, odd.values()) for s in x)
            heard = sorted(heard + [(t, min(t + usual, after)) for (t, name), after in zip(v, [t for t, _ in v[1:]] + [v[-1][0] + usual]) if name not in odd])
            found, end = [], heard[0][1]  # some files overlap, so a pause is what no block covers
            for a, b in heard:
                if a - end >= LONG and a > d.first:
                    found.append((end, a))
                end = max(end, b)
            out.writerows([d.site, d.number, *(t.isoformat(sep=" ", timespec="seconds") for t in g)] for g in found)
            print(d.site, d.number, len(v), "files, looked into", len(odd), "pauses", len(found), "hours", round(sum((b - a).total_seconds() for a, b in found) / 3600, 1), flush=True)
