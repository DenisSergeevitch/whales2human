"""After the score, no vote: the 56 recordings heard again.

    python3 -I after.py audio            streams about 3 GB, writes heard.csv, keeps no sound
    python3 -I after.py read             what it says

For every caller of cases.csv:
  sure     share of 40 trials in which a row is still found in its direction after each slow click is moved by up to 2 s.
           A real row should then mostly break, a chance row has nothing to lose
  earlier  s by which the row begins earlier if clicks down to 8 dB above the noise are let in (11.8 dB in the table)
           and up to two may be missing between two of them"""
import csv
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "adeon"), str(HERE.parent / "slow-listeners")]
import answers as A


def one(r):
    import lander
    import overlap
    import slow
    season = {"AMAR511": "2022", "AMAR700": "2023", "AMAR370": "2024"}[r["recording"].split(".")[0]]
    cal = {k: np.array(v) for k, v in json.loads((HERE.parent / "slow-listeners/array.json").read_text())[season].items()}
    x = lander.load(overlap.name(r["recording"]))
    rows = {round(float(v["begin"]), 1): v for v in csv.DictReader(open(HERE.parent / f"slow-listeners/{season}-bouts.csv")) if v["recording"] == r["recording"]}
    d, u = lander.directions(lander.usable(lander.detect(x)[0]), cal, 11.8)
    t, az = d[:, 0].astype(float), lander.azel(u, cal["up"])[0]
    w, v = lander.directions(lander.usable(lander.detect(x, thr=6.3)[0]), cal, 8.0)
    s, bz = w[:, 0].astype(float), lander.azel(v, cal["up"])[0]
    out = []
    for b in r["begins_s"].split():
        o = rows[round(float(b), 1)]
        bearing, begin, gap = float(o["bearing"]), float(o["begin"]), float(o["gap"])
        m = abs(slow.turn(az - bearing)) < 12
        again = [z for z in slow.bouts(t[m], az[m], d[m, 1], d[m, 9]) if abs(slow.turn(z[5] - bearing)) < 10 and abs(z[0] - begin) < 1]
        still = np.mean([any(abs(slow.turn(z[5] - bearing)) < 10 for z in slow.bouts(t[m], az[m], d[m, 1], d[m, 9], np.random.default_rng(k))) for k in range(40)])
        k = abs(slow.turn(bz - bearing)) < 6
        q, first = np.sort(s[k & (w[:, 9] > 0.55)]), begin
        while True:                                                            # back one, two or three beats, within a tenth of a beat
            z = [c for n in (1, 2, 3) for c in q[abs(q - (first - n * gap)) < 0.1 * gap * np.sqrt(n)]]
            if not z:
                break
            first = max(z)
        out.append((r["recording"], b, int(bool(again)), round(float(still), 2), round(begin - first, 1), o["snr"], o["bearing"]))
    return out


def audio():
    with Pool(2) as p, open(HERE / "heard.csv", "w") as f:
        f.write("recording,begin_s,found_again,still_found_when_moved,earlier_s,snr,bearing\n")
        for rows in p.imap(one, list(csv.DictReader(open(HERE / "cases.csv")))):
            for r in rows:
                f.write(",".join(map(str, r)) + "\n")


def read():
    H = {(r["recording"], r["begin_s"]): r for r in csv.DictReader(open(HERE / "heard.csv"))}
    C, hit, q, week = A.test(A.read())
    key = lambda r, x: H[r["rec"], f"{x:.1f}"]
    print(f"{len(H)} callers, {sum(int(h['found_again']) for h in H.values())} found again at the same moment")
    still = np.array([float(h["still_found_when_moved"]) for h in H.values()])
    print(f"still a row when every click is moved: {still.mean():.2f} on average, under a quarter of the trials for {np.mean(still < 0.25):.0%} of the callers")
    early = np.array([float(h["earlier_s"]) for h in H.values()])
    print(f"begins earlier with fainter clicks: {np.mean(early > 0):.0%} of the callers, by more than 30 s for {np.mean(early > 30):.0%}; middle {np.median(early):.1f} s")
    for name, ok in (("both rows hold up (moved clicks break them)", lambda r: sum(float(key(r, x)["still_found_when_moved"]) < 0.25 for x in r["rows"][:, 0]) >= 2),
                     ("some row does not", lambda r: sum(float(key(r, x)["still_found_when_moved"]) < 0.25 for x in r["rows"][:, 0]) < 2)):
        k = np.array([ok(r) for r in C])
        print(f"{name}: {hit[k].sum()} of {k.sum()}, {q[k].sum():.1f} by chance, p {A.spread(q[k])[hit[k].sum():].sum():.3f}")
    rng = np.random.default_rng(1)                                             # the earlier beginnings: cases and chance treated alike
    pool = {}
    for long in (True, False):
        pool[long] = np.array([x for r in A.read() if r["long"] == long and len(r["rows"]) and r["rows"][:, 0].min() >= A.SEEN for x in r["rows"]])
    h2, q2 = [], []
    for r in C:
        x = r["rows"].copy()
        x[:, 0] -= [float(key(r, b)["earlier_s"]) for b in x[:, 0]]
        h2.append(A.soon(x[None])[0])
        y = pool[r["long"]][rng.integers(0, len(pool[r["long"]]), (4000, len(x)))]
        y[:, :, 0] = np.maximum(y[:, :, 0] - rng.choice(early, y.shape[:2]), 0)
        q2.append(A.soon(y).mean())
    h2, q2 = np.array(h2), np.array(q2)
    print(f"with the earlier beginnings: {h2.sum()} of {len(h2)}, {q2.sum():.1f} by chance, p {A.spread(q2)[h2.sum():].sum():.3f}")
    far = lambda r: max(abs(A.turn(float(key(r, a)["bearing"]) - float(key(r, b)["bearing"]))) for a in r["rows"][:, 0] for b in r["rows"][:, 0])
    k = np.array([far(r) <= 40 for r in C])
    print(f"callers 15 to 40 degrees apart: {hit[k].sum()} of {k.sum()}, {q[k].sum():.1f} by chance; the others {hit[~k].sum()} of {(~k).sum()}, {q[~k].sum():.1f} by chance")
    for keep in (1.0, 0.86, 0.75, 0.6):
        print(f"close pairs listed {keep:.0%} as often: {A.decide(hit, q, week, keep)[0]}, at most {A.limit(hit, q, keep):.0%} answer")


if __name__ == "__main__":
    dict(audio=audio, read=read)[sys.argv[1]]()
