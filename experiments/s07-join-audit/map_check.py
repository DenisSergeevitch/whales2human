"""Check the map under test (clip-rows.csv) against public inputs.

usage: python3 -I map_check.py D [join.csv]
  1. Every mapped clip's length minus 1 s equals its row's Duration (crop rule
     coda + 0.5 s each side) within 25 µs (about one sample). Exits with an
     error if any pair's frames differ from (Duration + 1 s) x rate by more than
     one sample. Also: Duration equals the sum of the row's gaps (rows whose
     gaps are all listed), so the length came from that row; and which WAVs
     are all zeros.
  2. Rebuild the map from lengths and order alone: candidate rows within 25 µs,
     then the longest chain in which clip number and row both increase
     (patience method), and compare it with the committed map.
  3. Optional: Zer0dot's inferred links (S207R join.csv; its codaNUM column is
     DominicaCodas codaNUM2018), counted by block and compared with the map.
"""
import bisect
import csv
import os
import random
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ORDER, block, check_zer0dot, inputs, inventory, load_dc, load_map, read_pcm

TOL = 0.000025  # one sample at 44.1 and 48 kHz (a first version used 0.6 ms, about 30 samples)


def chain(clips, cand):
    """Longest chain with clip and row both strictly increasing."""
    items = [(c, j) for c in clips for j in sorted(cand[c], reverse=True)]
    tails, tail_item, back = [], [], []
    for k, (c, j) in enumerate(items):
        p = bisect.bisect_left(tails, j)
        if p == len(tails):
            tails.append(j)
            tail_item.append(k)
        else:
            tails[p] = j
            tail_item[p] = k
        back.append(tail_item[p - 1] if p else -1)
    out, k = {}, (tail_item[-1] if tail_item else -1)
    while k >= 0:
        out[items[k][0]] = items[k][1]
        k = back[k]
    return out


def candidates(lengths, durations):
    """clip -> rows (sorted by Duration) whose Duration is within TOL of the
    clip's length minus 1 s. lengths: clip -> s, durations: row -> s."""
    durs = sorted((d, ln) for ln, d in durations.items())
    keys = [d for d, _ in durs]
    return {c: [durs[k][1] for k in range(bisect.bisect_left(keys, x - TOL),
                                          bisect.bisect_right(keys, x + TOL))]
            for c, x in sorted(lengths.items())}


def main():
    S07, DCF = inputs(sys.argv[1])
    dc, inv, jm = load_dc(DCF), inventory(S07), load_map()
    length = {c: inv[c][2] / inv[c][0] - 1.0 for c in inv}
    print(f"map under test: {len(jm)} clips")
    off = {c: abs(inv[c][2] - (dc[jm[c]]["dur"] + 1.0) * inv[c][0]) for c in jm}
    bad = sorted(c for c in jm if off[c] > 1.0 + 1e-6)  # 1e-6: float rounding only
    print(f"|frames - (Duration + 1 s) x rate| max {max(off.values()):.2f} samples; "
          f"more than one sample: {len(bad)}")
    if bad:
        raise SystemExit(f"pairs off by more than one sample: {bad}")
    full = [c for c in jm if dc[jm[c]]["ok"]]
    gap = [abs(dc[jm[c]]["dur"] - sum(dc[jm[c]]["ici"])) * 1e3 for c in full]
    print(f"Duration = sum of the row's gaps within 0.01 ms: {sum(g <= 0.01 for g in gap)}/{len(full)} "
          f"mapped rows with all gaps listed (max {max(gap):.4f} ms)")
    zero = [c for c in sorted(inv) if not read_pcm(os.path.join(S07, f"{c}.wav"))[0].any()]
    print("all-zero WAVs:", ", ".join(f"{c}:{block(c, inv)}" for c in zero))
    by = defaultdict(list)
    for c in sorted(jm):
        by[block(c, inv)].append(c)
    for b in ORDER:
        cs = by[b]
        res = [abs(length[c] - dc[jm[c]]["dur"]) * 1e3 for c in cs]
        steps = Counter((jm[b2] - jm[a] == 1) for a, b2 in zip(cs, cs[1:]) if b2 == a + 1)
        down = sum(jm[b2] < jm[a] for a, b2 in zip(cs, cs[1:]))
        dates = sorted({dc[jm[c]]["date"] for c in cs})
        print(f"{b:13s} clips {len(cs):4d} ({cs[0]}-{cs[-1]}) lines {jm[cs[0]]}-{jm[cs[-1]]} | "
              f"|length-1 s - Duration| max {max(res):.3f} ms, within 25 us {sum(r <= 0.025 for r in res)}/{len(cs)} | "
              f"next clip = next row {steps[True]}/{steps[True] + steps[False]}, row decreases {down} | "
              f"{len(dates)} dates {dates[0]}..{dates[-1]}")

    cand = candidates(length, {ln: r["dur"] for ln, r in dc.items()})
    ch = chain(sorted(inv), cand)
    same = sum(ch.get(c) == jm[c] for c in jm)
    extra = sorted(c for c in ch if c not in jm)
    print(f"rebuilt chain: {len(ch)} links; equals the map on {same}/{len(jm)} mapped clips; "
          f"median candidates per clip {sorted(len(v) for v in cand.values())[750]}, "
          f"unique candidate for {sum(len(v) == 1 for v in cand.values())} clips")
    print("chain links not in the map:",
          ", ".join(f"{c}:{block(c, inv)}:{dc[ch[c]]['date']}" for c in extra))
    tail = [c for c in sorted(inv) if c >= 1423]
    rng = random.Random(1)
    shuffled = []
    for _ in range(20):
        o = tail[:]
        rng.shuffle(o)
        shuffled.append(len(chain(o, cand)))
    print(f"chain on clips 1423-1501 alone: {len(chain(tail, cand))} links; with shuffled clip order "
          f"{min(shuffled)}-{max(shuffled)} (20 shuffles)")

    if len(sys.argv) > 2:
        check_zer0dot(sys.argv[2])
        line_of = {r["num"]: ln for ln, r in dc.items()}
        with open(sys.argv[2], newline="") as f:
            z = {int(r["clip"]): line_of[r["codaNUM"]] for r in csv.DictReader(f)}
        zb = Counter(block(c, inv) for c in z)
        agree = Counter(block(c, inv) for c in z if jm.get(c) == z[c])
        print(f"Zer0dot join.csv: {len(z)} links")
        for b in ORDER:
            print(f"  {b:13s} links {zb[b]:4d}, same row as the map {agree[b]:4d}")
        print(f"  links on 48k or 44.1k stereo clips: {zb['48k'] + zb['44.1k stereo']}")


if __name__ == "__main__":
    main()
