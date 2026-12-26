"""Independent nominal recount and T-3338 single-deletion check. See omission-plan.md."""
import csv
import gzip
import hashlib
import struct
import sys
import warnings
from collections import Counter, defaultdict
from fractions import Fraction
from math import isfinite
from pathlib import Path

import rdata

ARCHIVE = "22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9"
DEPTH = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
U = 1_000_000


def source(root):
    archive, depth = root / "experiment_clean.RData", root / "Supplementary_data.Rdata"
    for path, want in [(archive, ARCHIVE), (depth, DEPTH)]:
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != want:
                raise ValueError(f"wrong version of {path.name}")
    # S2648R XDR locators from T-2648. Decode only the three needed columns.
    with gzip.open(archive) as f:
        f.seek(527381907 + 8)
        tags = struct.unpack(">53567i", f.read(53567 * 4))
        f.seek(527596981 + 8)
        times = struct.unpack(">53567d", f.read(53567 * 8))
        f.seek(528882689 + 8)
        events = defaultdict(list)
        for i, s in zip(tags, times):
            flag, n = struct.unpack(">Ii", f.read(8))
            assert flag & 255 == 9 and -1 <= n < 65536
            code = f.read(max(n, 0))
            if i in (29, 30) and code in [b"SC", b"RC", b"BUZZ", b"SON"]:
                events["ab"[i - 29], code.decode()].append(round((s + 4230 * (i - 29)) * U))
    for seq in events.values():
        seq.sort()
    # Check the complete time grid and finite prior depths before using all minutes.
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        f = rdata.read_rda(depth)["mtab"]
    for tag in "ab":
        view = f[f.ind == "sw19_241" + tag]
        assert all(isfinite(z) for z in view.depth_first)
        t = sorted(round((v - 1567067566.040627) * U) for v in view.datetime)
        assert all(abs(v - u - 60 * U) <= 10000 for u, v in zip(t, t[1:]))
        assert t[1] < 4410 * U and t[-1] > 79298 * U
    return events


def compare(a, b, context, m):
    # Find possible cue ticks from the slow clicks, then scan their minute directly.
    def triggers(t):
        return (4230 + ((t // U + 4 - 4230) // 2) * 2) * U

    cues = {triggers(t) for t in a if m <= triggers(t) < m + 60 * U}
    if not cues:
        return {}
    rows = {}
    for t in range(m, m + 60 * U, 2 * U):
        if any(0 < t - y <= 14 * U for y in b) or any(0 < t - x <= 2 * U for x in a):
            continue
        rows[t] = (min(2, sum(4 * U < t - x <= 64 * U for x in a)),
                   any(14 * U < t - y <= 64 * U for y in b),
                   [any(0 < t - z <= 60 * U for z in stream) for stream in context])

    def hit(t):
        y = next((z for z in b if t <= z < t + 10 * U), None)
        return t // U, y, y is not None and any(2 * abs(x - y) <= 3 * U for x in a)

    out = {}
    for t in cues & rows.keys():
        controls = [hit(u) for u in rows if u not in cues and abs(u-t) >= 10*U
                    and rows[u] == rows[t]]
        if controls:
            out[t // U] = [hit(t), *controls]
    return out


def recalculate(all_events, lost=None):
    out = {}
    for s, r in ["ab", "ba"]:
        for m, local in all_events:
            def subset(tag):
                seq = list(local[tag, "SC"])
                if lost and lost[0] == tag and lost[1] in seq:
                    seq.remove(lost[1])  # One entry, even for the tied a155/a156.
                return seq

            data = compare(subset(s), subset(r), [v for k, v in local.items() if k[1] != "SC"], m)
            out.update({(s, t): rows for t, rows in data.items()})
    return out


def rates(data):
    if not data:
        return None
    raw = screened = 0
    for rows in data.values():
        for j, (_, v, disputed) in enumerate(rows):
            if v is not None:
                w = 1 if not j else Fraction(-1, len(rows) - 1)
                raw += w
                if not disputed:
                    screened += w
    return len(data), float(raw / len(data) * 100), float(screened / len(data) * 100)


def main(folder, path):
    events = source(folder)
    entries = [(side, t, j) for side in "ab" for j, t in enumerate(events[side, "SC"], 1)]
    ranks = {}
    for side, x, j in entries:
        ranks.setdefault((side, x), j)
    assert len(entries) == 365 and len(ranks) == 364
    # Removing a row cannot create an SC cue in a minute with none originally.
    minutes = []
    for j in range(3, 1251):
        m = (4230 + 60 * j) * U
        if any(m - 4 * U <= x < m + 56 * U for _, x in ranks):
            local = {k: [x for x in v if m - 64 * U <= x < m + 70 * U]
                     for k, v in events.items()}
            minutes.append((m, local))
    base = recalculate(minutes)
    got = Counter()
    hits = Counter()
    for (s, t), rows in base.items():
        r = "b" if s == "a" else "a"
        for u, v, disputed in rows:
            rank = ranks.get((r, v), 0)
            got[s, t, u, rank, disputed] += 1
            if rank and t == u:
                hits[r, rank] += 1
    with path.open(newline="") as f:
        want = Counter((x["sender"], int(x["cue_s"]), int(x["tick_s"]),
                        int(x["target_rank"]), x["status"] in ("near", "repeat"))
                       for x in csv.DictReader(f) if x["clock"] == "nominal"
                       and x["earlier"] == "0" and int(x["controls"]))
    assert got == want
    print("matched rows checked", got.total(), "distinct cue targets", len(hits))
    print("deleted n raw_pp screened_pp")
    print("none %d %.6f %.6f" % rates(base))
    trials = {}
    for side, x, rank in entries:
        tag = side + str(rank)
        trials[tag] = rates(recalculate(minutes, (side, x)))
        if (side, rank) in hits:
            print(tag, "%d %.6f %.6f" % trials[tag])
    valid = {tag: row for tag, row in trials.items() if row}
    print("trials unsupported", len(trials), len(trials) - len(valid))
    for i, label in enumerate(["n", "raw_pp", "screened_pp"]):
        vals = [v[i] for v in valid.values()]
        print(label, "min max nonpositive", f"{min(vals):.6f}", f"{max(vals):.6f}",
              sum(x <= 0 for x in vals))
        for f in (min, max):
            z = f(vals)
            print(f.__name__, *(k for k, v in valid.items() if v[i] == z))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    main(Path(sys.argv[1]), Path(sys.argv[2]))
