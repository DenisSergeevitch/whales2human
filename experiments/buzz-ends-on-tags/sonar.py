"""Seven of the eight whales off Norway met naval sonar while they wore the tag. Is the answer another one without these hours? Counted after the reading.

python3 sonar.py CLALL CALLS MINUTES > sonar.txt

MINUTES is Supplementary_data.Rdata of S160W, SHA-256 aba021b7...d7b8. The authors of the experiments give there for each minute how loud the sonar was, and which minutes they count as baseline.
The start of each recording comes from ../buzz-marks/recordings.csv (T-2964)."""
import csv
import gzip
import hashlib
import struct
import sys
from functools import cache as once

import numpy as np

import ends as E

E.factor = once(E.factor)
table, folder, minutes = sys.argv[1:4]


def rdata(path):
    """A saved table of R as plain numbers and words. Nothing in the file is run."""
    raw = open(path, "rb").read()
    assert hashlib.sha256(raw).hexdigest() == "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8", "another version of the file"
    raw, at, names = gzip.decompress(raw), [28], []                  # 28: after the header

    def whole():
        at[0] += 4
        return struct.unpack_from(">i", raw, at[0] - 4)[0]

    def item():
        flags = whole()
        kind, marked, tagged = flags & 255, flags & 512, flags & 1024
        if kind == 254:                                              # nothing
            return None
        if kind == 255:                                              # a name that came before
            return names[(flags >> 8 or whole()) - 1]
        if kind == 1:                                                # a name
            names.append(item())
            return names[-1]
        if kind == 2:                                                # named things, one after the other
            out = {}
            while kind == 2:
                name = item() if tagged else None
                out[name] = item()
                flags = whole()
                kind, tagged = flags & 255, flags & 1024
            return out
        n = whole()
        if kind == 9:                                                # letters
            at[0] += max(n, 0)
            return raw[at[0] - max(n, 0):at[0]].decode() if n >= 0 else None
        if kind in (16, 19):                                         # words, columns
            values = [item() for _ in range(n)]
        else:
            size = {10: 4, 13: 4, 14: 8}[kind]                       # yes or no, whole numbers, numbers
            values = np.frombuffer(raw, ">f8" if size == 8 else ">i4", n, at[0])
            at[0] += n * size
        return (values, item()) if marked else (values, {})
    return item()


saved = rdata(minutes)
columns, about = saved["mtab"]
M = dict(zip(about["names"][0], columns))
tag = np.array(M["ind"][1]["levels"][0])[M["ind"][0] - 1]
when = M["datetime"][0].astype(float)
calm = saved["fitBool_baseline"][0].astype(bool)
sonar = (M["SEL_max_incr"][0] > 0) | (M["SL_hrange_min"][0] != 0)
ship = sonar | (M["NS"][0] == 1)                                             # the ship came, with sonar or without

start = {r["recording"]: float(r["second_zero"]) for r in csv.DictReader(open(E.HERE.parent / "buzz-marks" / "recordings.csv")) if r["second_zero"]}
new = {k for days in E.NEW.values() for k in days}


def marked(name, second, mask):
    """Is the minute of this second marked in the mask?"""
    rows = np.flatnonzero(tag == name)
    i = np.searchsorted(when[rows], second, side="right") - 1
    return i >= 0 and second - when[rows[i]] < 120 and bool(mask[rows[i]])


buzzes = {}
for name, t, z in E.lists(table):
    if E.ONE.get(name, name) not in new:
        continue
    g = np.diff(t)
    cut = np.flatnonzero(g >= E.SPLIT)
    for a, b in zip(np.r_[0, cut[:-1] + 1], cut):
        x = g[a:b]
        if len(x) + 1 >= E.BUZZ and g[b] >= E.SILENCE and E.pace(x) <= E.PACE and np.nanmedian(z[a:b + 1]) >= E.DEEP:
            buzzes.setdefault(E.ONE.get(name, name), []).append((x, E.pace(x), name, start.get(name, np.nan) + t[b], start.get(name, np.nan) + t[a]))
vote = {k: [q for q in v if q[0][-1] >= E.LONG * q[1]] for k, v in buzzes.items() if len(v) >= E.MANY}
vote = {k: v for k, v in vote.items() if len(v) >= E.VOTE * len(buzzes[k])}
met = {n: when[(tag == n) & ship].min() for v in vote.values() for _, _, n, *_ in v if ((tag == n) & ship).any()}
calls = [E.whale(v) for v in E.calls(folder)[0].values()]
print(f"{len(vote)} whales with a vote. Tags that met the ship: {', '.join(sorted(met))}. sw19_259a met none, the other seas have no such table")
print("   Are the clocks right? Buzzes that begin in a minute in which the table has a buzz, and with the clock a minute early or late: " + ", ".join(
    f"{n} " + " ".join(f"{100 * np.mean([marked(n, q[4] + s, M['BUZZ_pres'][0] > 0) for v in buzzes.values() for q in v if q[2] == n]):.0f}%" for s in (0, -60, 60)) for n in sorted(met)) + ". T-2964 found that the table lost marks of sw19_255b")
for title, stays in (("all, as in the plan", lambda n, s: True), ("only minutes that these authors call baseline", lambda n, s: marked(n, s, calm)), ("only before the ship came for the first time", lambda n, s: n not in met or s < met[n])):
    left = {k: [g for g, _, n, s, _ in v if np.isnan(s) or stays(n, s)] for k, v in vote.items()}
    off = [E.whale(v) for k, v in left.items() if k.startswith("sw19")]
    a, out, _, d, t = E.judge(calls, [E.whale(v) for v in left.values()])
    print(f"   {title:48s} {sum(len(v) for k, v in left.items() if k.startswith('sw19'))} ends off Norway, {100 * np.mean(off, 0)[0]:.0f}% steady | {len(left)} whales, calls less buzzes "
          + "{:+.0f} ({:+.0f} to {:+.0f})".format(*(100 * x for x in d["steady, one mistake forgiven in the buzzes"])) + " | " + E.words(a, out))
ends = {n: [[bool(E.up(g).all()) for v in vote.values() for g, _, m, s, _ in v if m == n and marked(n, s, sonar) == loud] for loud in (True, False)] for n in met}
print("   the seven tags that met the ship, each with the same weight: " + ", ".join(f"{sum(len(v[i]) for v in ends.values())} ends in {what} {100 * np.mean([np.mean(v[i]) for v in ends.values()]):.0f}% steady ({100 * np.mean([x for v in ends.values() for x in v[i]]):.0f}% of all together)" for i, what in ((0, "minutes with sonar"), (1, "other minutes"))))
