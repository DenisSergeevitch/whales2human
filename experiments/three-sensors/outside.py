"""A timing-only challenge from other minutes in the files, after seeing the examples."""
from collections import defaultdict, Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from examples import proposed


def links(roster, folder):
    from frame import TABLE, table, blocks, tracks, timestamp, match, MINUTE, RATE

    files = defaultdict(list)
    for n, row in roster.items():
        files[tuple(s["stamp"] for s in row["sites"])].append(n)
    data = [blocks(Path(folder), k, {key[i] for key in files}) for i,k in enumerate((384, 705))]
    out = defaultdict(list)
    for w in table(TABLE):
        f,g = key = w["A"],w["B"]
        if key not in files:
            continue
        t = int(w["minute"])*MINUTE
        s = t+(timestamp(f)-51-timestamp(g))*RATE
        if any(start <= b+10*RATE and start+MINUTE >= a-10*RATE
               for n in files[key]
               for start, (a,b) in zip((t,s), [z["ticks"] for z in roster[n]["sites"]], strict=True)):
            continue
        X = tracks(data[0][f], t)
        Y = tracks(data[1][g], s)
        pairs = {}
        for a, b in product(X, Y):
            pair = match(X[a], Y[b])
            if pair is not None:
                # Medians are integral or half-integral samples.
                tick = round(2*RATE*pair[0])
                assert abs(tick-2*RATE*pair[0]) < 1e-6
                pairs[a,b] = -51000-F(tick, 32)
        ca,cb = Counter(a for a,b in pairs),Counter(b for a,b in pairs)
        for (a,b), value in pairs.items():
            if ca[a] == cb[b] == 1:
                for n in files[key]:
                    out[n].append((t//MINUTE, value))
    return out


def envelope(v, error=2):
    width = F(562,3)+2*error
    return max(v)-width, min(v)+width


def challenge(roster, folder):
    rows = links(roster, folder)
    print("Other minutes. Clock in ms, 705 minus 384. Intervals displayed to 0.001 ms.")
    print("case links minutes before after C lower upper C-pass literal -1s +1s -250 +250 wide omit-pass/total")
    for n, r in roster.items():
        t = r["sites"][0]["ticks"][0]//960000
        minutes = sorted({m for m,v in rows[n]})
        if len(minutes) < 2:
            print(n, len(rows[n]), len(minutes), "insufficient minutes")
            continue
        v = [value for _,value in rows[n]]
        lo,hi = envelope(v)
        C = F(round(proposed(n, r)*1e6), 10**6)  # input offsets in integer ns
        assert abs(float(C)-proposed(n, r)) < 1e-8
        hits = [int(lo <= val <= hi) for val in [C, -51000, C-1000, C+1000, C-250, C+250]]
        L,H = envelope(v, 10)
        leave = [envelope([v for m,v in rows[n] if m != omitted]) for omitted in minutes]
        print(n, len(v), len(minutes), sum(m<t for m in minutes), sum(m>t for m in minutes),
              *(f"{float(q):.3f}" for q in [C,lo,hi]), *hits, int(L<=C<=H),
              f"{sum(u<=C<=w for u,w in leave)}/{len(leave)}")
    print("Clock difference in shared file pair, cases 3 minus 1 (ms)",
          f"{proposed(3,roster[3])-proposed(1,roster[1]):.6f}")


if __name__ == "__main__":
    from panel import prepare
    roster, _ = prepare(*sys.argv[1:4])
    challenge(roster, sys.argv[2])
