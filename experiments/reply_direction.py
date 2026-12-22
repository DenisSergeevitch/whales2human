"""Split reply timing by direction relative to the tag. Implements reply-direction-plan.md. Standard library only.

    python3 -I experiments/reply_direction.py "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
"""
import csv
import math
import random
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import ipi_roles as ir  # noqa: E402

DRAWS, BOOT = 1000, 2000


def prepare(path, voice=True):
    rows = ir.load(path)
    with open(path, newline="", encoding="utf-8") as f:
        dur = {n: float(r["Duration"]) for n, r in enumerate(csv.DictReader(f), start=2)}
    links, _ = ir.link(rows)
    doubled = {v["line"] for _, a, b, _ in links if a["focal"] and b["focal"] for v in (a, b)}
    sig = ir.signatures([r for r in rows if r["line"] not in doubled])
    tags, counts = defaultdict(list), defaultdict(lambda: defaultdict(int))
    blank = {r["tag"] for r in rows} - {r["tag"] for r in rows if r["focal"]}
    for r in rows:
        if r["tag"] in blank:
            continue
        c = counts[r["tag"]]
        if r["focal"]:
            if r["line"] in doubled:
                c["W doubled, dropped"] += 1
                continue
            if voice and r["tag"] in sig:
                if r["ipi"] is None or abs(r["ipi"] - sig[r["tag"]][0]) > 0.10:
                    c["W off-voice, dropped"] += 1
                    continue
                c["W checked"] += 1
            else:
                c["W unchecked"] += 1
            spk = "W"
        else:
            c["O"] += 1
            spk = "O"
        tags[r["tag"]].append({"s": r["t"], "d": dur[r["line"]], "spk": spk, "date": r["date"]})
    for v in tags.values():
        v.sort(key=lambda x: x["s"])
    return tags, counts, blank


def classify(codas):
    """Counts per direction: turn, overlap, wait."""
    out = {"W": [0, 0, 0], "N": [0, 0, 0]}
    for a, b in zip(codas, codas[1:]):
        if a["spk"] == b["spk"]:
            continue
        gap = b["s"] - (a["s"] + a["d"])
        if gap > 10:
            continue
        d = "W" if a["spk"] == "O" else "N"
        k = 1 if b["s"] < a["s"] + a["d"] else (0 if gap <= 2 else 2)
        out[d][k] += 1
    return out


def bouts(codas):
    groups, cur = [], []
    for c in codas:
        if cur and c["s"] - cur[-1]["s"] > 30:
            groups.append(cur)
            cur = []
        cur.append(c)
    if cur:
        groups.append(cur)
    return groups


def shuffle_bout(bout, rng):
    new = []
    for spk in ("W", "O"):
        mine = [c for c in bout if c["spk"] == spk]
        if not mine:
            continue
        iv = [b["s"] - a["s"] for a, b in zip(mine, mine[1:])]
        rng.shuffle(iv)
        t = mine[0]["s"]
        rest = mine[1:]  # durations travel with their codas, which are reordered at random
        perm = list(range(len(rest)))
        rng.shuffle(perm)
        new.append({"s": t, "d": mine[0]["d"], "spk": spk})
        for k, gap in enumerate(iv):
            t += gap
            new.append({"s": t, "d": rest[perm[k]]["d"], "spk": spk})
    return sorted(new, key=lambda c: c["s"])


def per_date(tags, seed=0):
    rng = random.Random(seed)
    obs, exp = defaultdict(lambda: {"W": [0, 0, 0], "N": [0, 0, 0]}), defaultdict(lambda: {"W": [0.0, 0.0], "N": [0.0, 0.0]})
    for tag in sorted(tags):
        codas = tags[tag]
        date = codas[0]["date"]
        o = classify(codas)
        for d in "WN":
            for k in range(3):
                obs[date][d][k] += o[d][k]
        bs = bouts(codas)
        tot = {"W": [0, 0], "N": [0, 0]}
        for _ in range(DRAWS):
            sim = {"W": [0, 0, 0], "N": [0, 0, 0]}
            for b in bs:
                c = classify(shuffle_bout(b, rng))
                for d in "WN":
                    for k in range(3):
                        sim[d][k] += c[d][k]
            for d in "WN":
                tot[d][0] += sim[d][0]
                tot[d][1] += sim[d][1]
        for d in "WN":
            exp[date][d][0] += tot[d][0] / DRAWS
            exp[date][d][1] += tot[d][1] / DRAWS
    return obs, exp


def ratios(obs, exp, dates):
    r = {}
    for d in "WN":
        O = sum(obs[x][d][0] for x in dates)
        E = sum(exp[x][d][0] for x in dates)
        Ov = sum(obs[x][d][1] for x in dates)
        Ev = sum(exp[x][d][1] for x in dates)
        r[d] = (O, E, O / E if E else math.nan, Ov, Ev, Ov / Ev if Ev else math.nan)
    return r


def analyse(tags, label, boot=True):
    obs, exp = per_date(tags)
    dates = sorted(obs)
    keep = [x for x in dates if sum(obs[x]["W"]) >= 10 and sum(obs[x]["N"]) >= 10]
    print(f"\n{label}")
    print("  date        W pairs (turn/overlap/wait)  O/E turn W   N pairs (turn/overlap/wait)  O/E turn N")
    for x in dates:
        w, n = obs[x]["W"], obs[x]["N"]
        ew, en = exp[x]["W"][0], exp[x]["N"][0]
        flag = "" if x in keep else "  (abstain: <10 pairs)"
        print(f"  {x}  {w[0]:3d}/{w[1]:3d}/{w[2]:3d}  {w[0] / ew if ew else math.nan:9.2f}      "
              f"{n[0]:3d}/{n[1]:3d}/{n[2]:3d}  {n[0] / en if en else math.nan:9.2f}{flag}")
    r = ratios(obs, exp, keep)
    for d, name in (("W", "W (wearer replies)"), ("N", "N (other replies)")):
        O, E, q, Ov, Ev, qv = r[d]
        print(f"  {name}: turns {O} vs {E:.1f} (O/E {q:.3f}); overlaps {Ov} vs {Ev:.1f} (O/E {qv:.3f})")
    delta = math.log(r["W"][2]) - math.log(r["N"][2])
    print(f"  Delta = log(O/E)_W - log(O/E)_N = {delta:+.3f} on {len(keep)} dates")
    if not boot:
        return
    rng = random.Random(1)
    bw, bn, bd = [], [], []
    for _ in range(BOOT):
        pick = [rng.choice(keep) for _ in keep]
        rr = ratios(obs, exp, pick)
        if rr["W"][2] > 0 and rr["N"][2] > 0:
            bw.append(rr["W"][2]); bn.append(rr["N"][2]); bd.append(math.log(rr["W"][2]) - math.log(rr["N"][2]))
    ci = lambda v: (sorted(v)[int(0.025 * len(v))], sorted(v)[int(0.975 * len(v)) - 1])
    cw, cn, cd = ci(bw), ci(bn), ci(bd)
    print(f"  95% date-bootstrap: O/E_W {cw[0]:.3f}-{cw[1]:.3f}, O/E_N {cn[0]:.3f}-{cn[1]:.3f}, Delta {cd[0]:+.3f} to {cd[1]:+.3f}")
    qw, qn = r["W"][2], r["N"][2]
    if cd[0] > 0 and qw >= 0.9:
        v = "B supported (travel-time artefact)"
    elif qw < 0.8 and qn < 0.8 and cw[1] < 1 and cn[1] < 1 and cd[0] <= 0 <= cd[1]:
        v = "A supported (avoidance in both directions)"
    elif cw[0] <= 1 <= cw[1] and cn[0] <= 1 <= cn[1]:
        v = "C supported (independent clocks)"
    else:
        v = "INCONCLUSIVE"
    print(f"  Verdict: {v}")


def main(path):
    tags, counts, blank = prepare(path)
    print(f"Excluded tags without focal labels: {sorted(blank)}")
    for t in sorted(counts):
        print(f"  {t}: {dict(counts[t])}")
    analyse(tags, "Primary (voice-checked wearer codas)")
    analyse({t: v for t, v in tags.items() if t != "sw061b"}, "Without sw061b")
    tags_all, _, _ = prepare(path, voice=False)
    analyse(tags_all, "Sensitivity: all focal rows (no voice check)")


if __name__ == "__main__":
    main(sys.argv[1])
