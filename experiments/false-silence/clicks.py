"""Do the clicks of the slipped columns stand in the sound at the time of their labels, or where the table puts them?

  python3 clicks.py LABELS TABLES      reads some 250 MB from NOAA's open archive. Needs ffmpeg

For each of the five kinds off Hawaii Island ten of the hours that moved, drawn at random among those whose two times are both in the archive. In each hour the ten seconds with the most clicks, looked for at the
time of the label and at the same place in the hour where the table has them. Only clicks that both pieces of sound cover are counted. A click is found if within 0.2 ms of its time the sound is sharper (second
difference) than at 95 of 100 places 1 to 49 ms before and after. The hours of the table tell how often that happens by chance."""

import bisect
import datetime as dt
import functools
import random
import sys
import numpy as np
import pandas as pd
from columns import CLASS, slipped
from hawaii import KINDS
from labels import archive, far, files
from sound import files as recordings, head, piece

EPOCH, EACH = dt.datetime(1970, 1, 1), 10
recordings, head = functools.cache(recordings), functools.cache(head)


def clicks(f, hour):
    """the seconds of the clicks that the label file has in this hour, universal time"""
    at = (pd.Timestamp("1970-01-01") + pd.to_timedelta(f["tInt"][0] - 719529, unit="D")).round("s").floor("h")
    return np.sort((np.concatenate([f[f["clickTimes"][0, i]][:].ravel() for i in np.flatnonzero(at == hour)]) - 719529) * 86400)


def place(h, when):
    """the sample of a moment in a recording, or None if the recorder rested then"""
    k = bisect.bisect_right([t for _, t in h["blocks"]], when) - 1
    if k < 0:
        return None
    at = h["blocks"][k][0] + (when - h["blocks"][k][1]).total_seconds() * h["rate"]
    return round(at) if at < (h["blocks"] + [(h["n"], None)])[k + 1][0] else None


def found(name, c, begin):
    """{number of a click: found or not} for the clicks c in the ten seconds from begin on, as far as the archive has them"""
    out = {}
    for second in (begin, begin + 10):  # the archive can be cut at places ten seconds apart
        when = EPOCH + dt.timedelta(seconds=second)
        k = bisect.bisect_right([t for t, _ in recordings(name)], when + dt.timedelta(seconds=1)) - 1
        h = head(recordings(name)[k][1]) if k >= 0 else None
        at = place(h, when) if h else None
        if at is None:
            continue
        x, _, first = piece(h, at)
        near, sharp = round(0.0002 * h["rate"]), np.abs(np.diff(x, n=2))
        for i in np.flatnonzero((c >= begin) & (c < begin + 10)):
            a = place(h, EPOCH + dt.timedelta(seconds=c[i]))
            if a is not None and 0.05 * h["rate"] < a - first < len(x) - 0.05 * h["rate"]:
                peak = [sharp[a - first + round(m * h["rate"] / 1000) - near :][: 2 * near + 1].max() for m in range(-49, 50)]
                out[i] = peak[49] > np.quantile(np.delete(peak, 49), 0.95)
    return out


def main(folder, tables):
    have, online, all_ = files(folder), archive(), np.zeros(3, int)
    for site, kind, t, r, v, labels, back, (stands, belongs) in slipped(folder, tables):
        if site != "Hawaii":
            continue
        name = {i: f"H{n:02d}" for n, k in r.items() for i in k}
        open_ = functools.cache(lambda n: far(*online[have[n, CLASS[kind]].name]))
        moved = [(a, b) for a, b in zip(belongs, stands) if labels[a] and a != b]
        random.Random(f"{kind} 2026-12-28").shuffle(moved)
        total, hours, better = np.zeros(3, int), 0, 0
        for a, b in moved:
            if not (recordings(name[a]) and recordings(name[b])):
                continue
            c = clicks(open_(name[a]), t.t[a])
            begin, shift = c[np.argmax(np.searchsorted(c, c + 10) - np.arange(len(c)))], (t.t[b] - t.t[a]).total_seconds()
            here = found(name[a], c, begin)
            there = found(name[b], c + shift, begin + shift) if here else {}
            both = here.keys() & there.keys()
            if not both:
                continue
            n = np.array([len(both), sum(here[i] for i in both), sum(there[i] for i in both)])
            total, hours, better = total + n, hours + 1, better + (n[1] > n[2])
            print(f"   {name[a]} label {t.t[a]:%Y-%m-%d %H} h, table {t.t[b]:%Y-%m-%d %H} h ({name[b]}): of {n[0]} clicks {n[1]} at the time of the label, {n[2]} at that of the table", flush=True)
            if hours == EACH:
                break
        all_ += total
        print(
            f"{KINDS[kind]}: of {total[0]} clicks {total[1]} ({total[1] / total[0]:.0%}) at the time of the label, {total[2]} ({total[2] / total[0]:.0%}) at that of the table. More at the label in {better} of {hours} hours",
            flush=True,
        )
    print(f"all: of {all_[0]} clicks {all_[1]} ({all_[1] / all_[0]:.0%}) at the time of the label, {all_[2]} ({all_[2] / all_[0]:.0%}) at that of the table")


if __name__ == "__main__":
    main(*sys.argv[1:3])
