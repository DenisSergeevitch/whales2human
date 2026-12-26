"""T-3338. Predict only catalogue entries. Check attribution after matching."""
import argparse
import csv
import hashlib
import sys
import warnings
from bisect import bisect_left
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

import numpy as np
import rdata

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "click-imprint"))
from intervals import audit_columns  # T-2648, verifies S2648R v1 SHA-256

PRESSURE = "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8"
ORIGIN = 1567067566.040627
US = 1_000_000
CLOCKS = ("nominal", "minus1", "plus1", "early", "all", "minus60", "plus60")
LINES = {"early": (31714, .114388, 69784, .853096),
         "all": (30714, .841459, 68984, .183678)}


def pressure(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PRESSURE:
        raise ValueError("Expected S160W Supplementary_data.Rdata at 0a36e4c7")
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", 'Missing constructor for R class "POSIX')
        table = rdata.read_rda(path)["mtab"]
    minutes = (4230 + np.arange(3, 1251) * 60) * US
    ok = np.ones(len(minutes), bool)
    for side in "ab":
        f = table[table.ind == "sw19_241" + side].sort_values("datetime")
        t = np.rint((f.datetime.to_numpy(float) - ORIGIN) * US).astype("int64")
        z = f.depth_first.to_numpy(float)
        k = t.searchsorted(minutes) - 1
        assert k.min() >= 1 and t[-1] > minutes[-1] + 68 * US
        ok &= np.isfinite(z[k]) & np.isfinite(z[k - 1])
        ok &= (minutes - t[k] <= 61 * US) & (abs(t[k] - t[k - 1] - 60 * US) <= 10000)
        print("pressure", side, len(t), "missing depth", sum(~np.isfinite(z)))
    print("minutes kept, lost", sum(ok), sum(~ok))
    return set((minutes[ok] // US).tolist())


def sounds(path):
    ids, sec, _, _, label, _ = audit_columns(path)
    streams = {}
    for i, side in enumerate("ab"):
        rows = ids == 29 + i
        for code in ("SC", "RC", "BUZZ", "SON"):
            v = sec[rows & (label == code.encode())]
            streams[side, code] = np.sort(v[np.isfinite(v)] + i * 4230)
            print("starts", side, code, "total, lost", len(v), sum(~np.isfinite(v)))
    return streams


def marks(streams, side, clock, sending):
    def apply(code):
        x = streams[side, code]
        if side == "b":
            if clock in LINES:
                a, y, b, z = LINES[clock]
                x = x + (y + (z - y) * (x - a) / (b - a))
            else:
                x = x + {"minus1": -1, "plus1": 1}.get(clock, 0)
        if sending and code == "SC":
            x = x + {"minus60": -60, "plus60": 60}.get(clock, 0)
        return np.rint(x * US).astype("int64").tolist()

    return [apply(c) for c in ("SC", "RC", "BUZZ", "SON")]


def history(t, a, b, other):
    # All windows end strictly before the decision, including at exact ties.
    def n(seq, lo, hi=0):
        return bisect_left(seq, t - hi * US) - bisect_left(seq, t - lo * US)

    if n(b, 14):
        return "B", ()
    if n(a, 2):
        return "A", ()
    key = (min(2, n(a, 64, 4)), bool(n(b, 64, 14)), *(bool(n(x, 60)) for x in other))
    return ("cue" if n(a, 4, 2) else "control"), key


def issue(minutes, a, b, other, earlier):
    # Matching uses only recorded histories of the two ticks being compared.
    stats, states, matches = Counter(), {}, {}
    for m in sorted(minutes):
        groups = defaultdict(list)
        for t in range(m * US, (m + 60) * US, 2 * US):
            state, key = history(t, a, b, other)
            stats[state] += 1
            states[t] = state
            if not key:
                continue
            cut = [s[bisect_left(s, t - 64 * US):bisect_left(s, t)] for s in [a, b, *other]]
            assert history(t, cut[0], cut[1], cut[2:]) == (state, key)
            assert history(t, cut[0], cut[1] + [t], cut[2:]) == (state, key)
            groups[key].append(t)
        for times in groups.values():
            for t in times:
                if states[t] == "cue":
                    matches[t] = [u for u in times if states[u] == "control"
                                  and abs(u - t) >= 10 * US and (not earlier or u < t)]
    return stats, states, matches


def targets(a, b):
    # A hit can share its target with other cue or control windows.
    pairs = [(u, v) for u in set(a) for v in set(b) if abs(u - v) <= 1_500_000]
    disputed = {v for u, v in pairs}
    repeat = {v for u, v in pairs for x, y in pairs
              if 0 < abs(x - u) <= 30 * US and 0 < abs(y - v) <= 30 * US
              and abs((u - v) - (x - y)) <= 100_000}

    def first(t):
        i = bisect_left(b, t)
        if i == len(b) or b[i] >= t + 10 * US:
            return 0, "miss"
        v = b[i]
        return i + 1, ("repeat" if v in repeat else "near" if v in disputed else "other")

    return first


def forecast(minutes, streams, sender, clock, earlier, details):
    receiver = "b" if sender == "a" else "a"
    a, *x = marks(streams, sender, clock, True)
    b, *y = marks(streams, receiver, clock, False)
    stat, states, matches = issue(minutes, a, b, x + y, earlier)
    first = targets(a, b)
    selected = {}
    for t, controls in matches.items():
        rows = [(u, *first(u)) for u in [t, *controls]]
        if controls:
            selected[sender, t] = rows
        if details:
            for u, rank, kind in rows:
                details.writerow([clock, int(earlier), sender, t // US, len(controls),
                                  u // US, "cue" if u == t else "control", rank, kind])
    uses = [u for c in matches.values() for u in c]
    print("flow", sender, *(stat[k] for k in ("B", "A", "cue", "control")),
          len(selected), len(set(uses)), len(uses))
    return selected, {(sender, t): s for t, s in states.items()}


def summarize(label, sample):
    if not sample:
        print(label, "unsupported")
        return
    weights, seen = Counter(), [Counter(), Counter()]
    credit = [Counter(), Counter()]
    n = len(sample)
    for (side, _), rows in sample.items():
        for i, (t, rank, kind) in enumerate(rows):
            arm = int(i > 0)
            w = Fraction(1, n * (len(rows) - 1 if arm else 1))
            seen[arm][kind] += 1
            credit[arm][kind] += w
            if kind in {"near", "repeat"}:
                weights[side, rank] += -w if arm else w
    raw = [1 - arm["miss"] for arm in credit]
    clean = [arm["other"] for arm in credit]
    d = clean[0] - clean[1]
    lo = d + sum(min(v, 0) for v in weights.values())
    hi = d + sum(max(v, 0) for v in weights.values())
    assert lo <= raw[0] - raw[1] <= hi
    values = [*raw, raw[0] - raw[1], *clean, d, lo, hi]
    print(label, n, *(arm[k] for arm in seen for k in ("other", "near", "repeat", "miss")),
          *(f"{100 * float(v):.5f}" for v in values))


def run(folder, details):
    minutes = pressure(folder / "Supplementary_data.Rdata")
    streams = sounds(folder / "experiment_clean.RData")
    print("flow sender B_recent A_recent cue control matched unique_controls uses")
    print("label n [other near repeat miss]x2 raw_cue raw_control diff",
          "screened_cue screened_control diff lower upper (percent)")
    for clock, earlier in [(c, False) for c in CLOCKS] + [("nominal", True)]:
        print("clock", clock, "earlier" if earlier else "all controls")
        results, now = {}, {}
        for sender in "ab":
            sample, states = forecast(minutes, streams, sender, clock, earlier, details)
            summarize(sender, sample)
            results.update(sample)
            now.update(states)
        summarize("both", results)
        if clock == "nominal" and not earlier:
            base, initial = results, now
            hour = {k: (k[1] // US - 4230) // 3600 for k in base}
            for h in sorted(set(hour.values())):
                summarize(f"omit{h}", {k: v for k, v in base.items() if hour[k] != h})
        else:
            shared = results.keys() & base.keys()
            print("changed arm or exclusion, lost, gained, hit flips, screen flips",
                  sum(s != initial[t] for t, s in now.items()),
                  len(base) - len(shared), len(results) - len(shared),
                  *(sum((results[k][0][2] in hit) != (base[k][0][2] in hit) for k in shared)
                    for hit in [{"near", "repeat", "other"}, {"other"}]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--details", type=Path, help="new external CSV for source locators")
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError("Enable checks by running without -O")
    if args.details:
        with args.details.open("x", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow("clock earlier sender cue_s controls tick_s arm target_rank status".split())
            run(args.folder, writer)
    else:
        run(args.folder, None)
