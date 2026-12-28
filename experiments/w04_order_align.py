"""Do S28V coda numbers follow tape time, and does that place #28's W04 cases on the master tapes?

Plan: experiments/w04-order-align-plan.md. Uses the detector output, the fit and the event rule of
experiments/w04_master_recount.py unchanged, and adds one constraint: codas numbered later must
start later on the tape. The constraint is tested against shuffled coda numbers before it is used.

  --vachon   S28V rsos211737_si_002.xlsx (sheet FULL)
  --cases    experiments/w04-transfer-cases.csv (#28)
  --peaks    folders of peak files: <channel>.txt as in experiments/w04-master-recount-peaks/, or
             the <channel>.npz cache of w04_master_recount.py. A tape is read from the first folder
             that has it, so 90033 is its 60.6 kHz file if w04-order-align-peaks/ comes first
  --tapes    tapes to run (one process per tape can run side by side)
  --selftest check the method on simulated tapes with a known answer, and stop
  --anchors  write the start times of the anchored ordinary codas to this CSV (added after the count)
  --clip-plan      also draw the clip set of #1818's plan from the placed and anchored codas
  --masters, --clips, --key   with --clip-plan: cut the blind clips from the audio, seal the key
(the --clip-plan and --masters lines were added after the order test and before any clip was cut)

Prints no event time of a case or peer and no clip ID. Needs numpy and scipy. Run with python3 -I.
"""
import argparse
import csv
import hashlib
import json
import math
import random
import secrets
import sys
import wave
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w04_master_recount import EXTRA, LEN, PRE, events, opening, pcm, read_peaks, xlsx_rows  # noqa: E402

SCALES = [round(0.900 + 0.005 * i, 3) for i in range(45)]    # 0.900 .. 1.120
TOL_MS, FLOOR_MS = 3.0, 0.3    # frozen tolerance; smallest error used in a weight
CAP = math.log(1000)           # largest weight of one coda
ANCHOR = 3.0                   # weight of a window anchor: a chance fit in at most 1 of 20
N_FOREIGN, N_DECOY = 100, 300  # foreign codas per click count: chance rate; window decoys
N_PERM = 199
P_MAX = 0.01                   # a tape counts as ordered at p <= 0.01
GATE = 0.05                    # window decoy gate, on ANY fit in the window


def cat(n):
    return min(n, 9)           # 9-12 clicks pooled, as in the frozen gate


def chance_rates(chans, foreign, rng):
    """Mean number of events per foreign coda, by click count, at scale 1."""
    by = defaultdict(list)
    for r in foreign:
        by[cat(r["n"])].append(r)
    out = {}
    for n, lst in by.items():
        pick = rng.sample(lst, min(N_FOREIGN, len(lst)))
        out[n] = max(sum(len(events(chans, r["gaps"])) for r in pick) / len(pick), 1 / N_FOREIGN)
    return out


def candidates(chans, codas, scale, chance):
    """Per coda: [(start, weight)] of its events, keeping positive weights only."""
    out = []
    for r in codas:
        ev = events(chans, [g * scale for g in r["gaps"]])
        lam = max(chance.get(cat(r["n"]), 1.0), len(ev) - 1)
        keep = []
        for _, start, err in ev:
            share = (max(err * 1000, FLOOR_MS) / TOL_MS) ** (r["n"] - 1)
            w = min(-math.log(lam * share), CAP)
            if w > 0:
                keep.append((start, w))
        out.append(keep)
    return out


def chain(cands, want_path=False):
    """Heaviest set of events, at most one per coda, whose starts strictly increase with coda order."""
    times = sorted({s for c in cands for s, _ in c})
    rank = {s: i + 1 for i, s in enumerate(times)}
    size = len(times) + 1
    tree = [(0.0, None)] * (size + 1)        # Fenwick tree of prefix maxima: (score, node)
    nodes, best = [], (0.0, None)
    for i, c in enumerate(cands):
        new = []
        for s, w in c:
            q, top = rank[s] - 1, (0.0, None)
            while q > 0:
                if tree[q][0] > top[0]:
                    top = tree[q]
                q -= q & -q
            new.append((rank[s], top[0] + w, i, s, w, top[1]))
        for rk, sc, ci, s, w, prev in new:
            nodes.append((ci, s, w, prev))
            here = (sc, len(nodes) - 1)
            if sc > best[0]:
                best = here
            q = rk
            while q <= size:
                if sc > tree[q][0]:
                    tree[q] = here
                q += q & -q
    if not want_path:
        return best[0]
    path, k = [], best[1]
    while k is not None:
        ci, s, w, k = nodes[k]
        path.append((ci, s, w))
    return best[0], path[::-1]


def order_test(chans, codas, foreign, seed=1):
    """Best scale, its chain score, and the permutation p value of coda order."""
    rng = random.Random(seed)
    chance = chance_rates(chans, foreign, rng)
    per_scale = {s: candidates(chans, codas, s, chance) for s in SCALES}
    scores = {s: chain(c) for s, c in per_scale.items()}
    best = max(SCALES, key=lambda s: (scores[s], -abs(s - 1)))
    null = []
    for _ in range(N_PERM):
        perm = list(range(len(codas)))
        rng.shuffle(perm)
        null.append(max(chain([c[j] for j in perm]) for c in per_scale.values()))
    p = (1 + sum(v >= scores[best] for v in null)) / (N_PERM + 1)
    return best, scores, p, null, per_scale[best]


def window(anchors, number, end):
    lo = max((s for c, s in anchors if c < number), default=0.0)
    hi = min((s for c, s in anchors if c > number), default=end)
    return lo, hi


def in_window(chans, gaps, lo, hi):
    return [e for e in events(chans, gaps) if lo < e[1] < hi]


def load(folders, tape):
    """Peaks of one tape from the first folder that has any."""
    folder = next(f for f in folders if any(f.glob(f"{tape}*.txt")) or any(f.glob(f"{tape}*.npz")))
    txt = sorted(folder.glob(f"{tape}*.txt"))
    if txt:
        got = [read_peaks(p) for p in txt]
        return [g[3] for g in got], max(g[2] / g[1] for g in got)
    got = [np.load(p) for p in sorted(folder.glob(f"{tape}*.npz"))]
    assert got, f"no peaks for {tape}"
    return [z["t"] for z in got], max(float(z["dur"]) for z in got)


def selftest():
    """Simulated half-hour tapes: noise peaks at 6/s on 2 channels, 60 codas of 5-9 clicks."""
    rng = np.random.default_rng(7)

    def coda():
        n = int(rng.choice([5, 5, 5, 6, 7, 9]))
        return dict(n=n, gaps=list(rng.uniform(0.12, 0.40, n - 1)))
    foreign = [coda() for _ in range(900)]
    ok = True
    for name, scale, ordered, present in (("ordered, scale 1.05", 1.05, True, True),
                                          ("present, shuffled numbers", 1.0, False, True),
                                          ("codas not on the tape", 1.0, True, False)):
        codas = [coda() for _ in range(60)]
        chans = [np.sort(rng.uniform(0, 1800, 10800)) for _ in range(2)]
        starts = np.sort(rng.uniform(5, 1790, 60))
        if not ordered:
            rng.shuffle(starts)
        if present:
            for r, s in zip(codas, starts):
                t = s + np.concatenate([[0], np.cumsum(r["gaps"])]) * scale
                for c in range(2):
                    chans[c] = np.sort(np.concatenate([chans[c], t + rng.normal(0, 0.0004, len(t))]))
        best, scores, p, null, cands = order_test(chans, codas, foreign)
        _, path = chain(cands, True)
        right = sum(abs(s - starts[ci]) < 0.05 for ci, s, w in path if w >= ANCHOR)
        total = sum(w >= ANCHOR for *_, w in path)
        print(f"  {name}: scale {best}, score {scores[best]:.1f}, null median {np.median(null):.1f}, "
              f"max {max(null):.1f}, p {p:.3f}; anchors at the true time {right}/{total}")
        want = ordered and present
        ok &= (p <= P_MAX) == want and (not want or (abs(best - scale) < 0.006 and right >= 0.9 * total))
    print("Self-test " + ("passed" if ok else "FAILED"))
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vachon", type=Path)
    ap.add_argument("--cases", type=Path)
    ap.add_argument("--peaks", type=Path, nargs="+")
    ap.add_argument("--tapes", nargs="+")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--clip-plan", action="store_true")
    ap.add_argument("--anchors", type=Path)
    ap.add_argument("--masters", type=Path)
    ap.add_argument("--clips", type=Path)
    ap.add_argument("--key", type=Path)
    args = ap.parse_args()
    if args.selftest:
        sys.exit(not selftest())

    rows = []
    for r in xlsx_rows(args.vachon, "FULL"):
        n = int(float(r["NumClicks"]))
        rows.append(dict(coda=r["coda#"], rec=r["REC"], year=int(r["Year"]), n=n,
                         gaps=[float(r[f"ICI{i}"]) for i in range(1, n)]))
    with args.cases.open(newline="") as f:
        cases = list(csv.DictReader(f))
    role = {}
    for c in cases:
        role[c["coda"]] = ("hit" if c["seven"] == "1" else "non-hit") if c["peer_codas"] else "unmatched sharp"
    for c in cases:
        for p in c["peer_codas"].split():
            role.setdefault(p, "peer")

    found = []            # anchors, for --anchors
    where = {}            # coda -> (tape, scale, start) of placed cases, placed peers and anchors
    for tape in args.tapes:
        chans, end = load(args.peaks, tape)
        own = sorted((r for r in rows if r["rec"] == tape), key=lambda r: int(r["coda"]))
        years = {r["year"] for r in own}
        foreign = [r for r in rows if r["year"] not in years]
        ordinary = [r for r in own if r["coda"] not in role and r["n"] >= 4]
        best, scores, p, null, cands = order_test(chans, ordinary, foreign)
        ordered = p <= P_MAX
        _, path = chain(cands, True)
        anchors = [(int(ordinary[ci]["coda"]), s) for ci, s, w in path if w >= ANCHOR]
        if ordered:
            where.update({str(c): (tape, best, s) for c, s in anchors})
            found += [(tape, ordinary[ci]["coda"], ordinary[ci]["n"], f"{s:.4f}", f"{w:.2f}")
                      for ci, s, w in path if w >= ANCHOR]
        print(f"{tape}: {len(ordinary)} ordinary codas | scale {best:.3f} | chain score {scores[best]:.1f} "
              f"(scale 1: {scores[1.0]:.1f}) | shuffled median {np.median(null):.1f}, max {max(null):.1f} | "
              f"p {p:.3f} | {'ORDERED' if ordered else 'not ordered'} | anchors {len(anchors)}")
        if not ordered:
            for r in own:
                if r["coda"] in role:
                    print(f"  {r['coda']} {role[r['coda']]}, {r['n']} clicks: NOT PLACED (tape not ordered)")
            continue
        rng = random.Random(2)
        pool = defaultdict(list)
        for r in foreign:
            pool[cat(r["n"])].append(r)
        used = {c for c, _ in anchors}
        tally = defaultdict(lambda: [0, 0, 0.0])
        for r in own:
            if r["coda"] not in role and (int(r["coda"]) in used or r["n"] < 5):
                continue
            lo, hi = window(anchors, int(r["coda"]), end)
            ev = in_window(chans, [g * best for g in r["gaps"]], lo, hi)
            size = N_DECOY if r["coda"] in role else 40
            dec = rng.sample(pool[cat(r["n"])], min(size, len(pool[cat(r["n"])])))
            anyfit = sum(bool(in_window(chans, [g * best for g in d["gaps"]], lo, hi)) for d in dec) / len(dec)
            if r["coda"] not in role:
                t = tally[cat(r["n"])]
                t[0] += bool(ev)
                t[1] += 1
                t[2] += anyfit
                continue
            if not ev:
                verdict = "NOT PLACED (no fit in window)"
            elif len(ev) > 1:
                verdict = f"NOT PLACED ({len(ev)} fits in window)"
            else:
                verdict = "PLACED" if anyfit < GATE else "NOT PLACED (one fit, decoy gate)"
                if verdict == "PLACED":
                    where[r["coda"]] = (tape, best, ev[0][1])
            print(f"  {r['coda']} {role[r['coda']]}, {r['n']} clicks: window {hi - lo:.1f} s, "
                  f"decoys with a fit {100 * anyfit:.1f} %, {verdict}")
        for n, (a, b, c) in sorted(tally.items()):
            print(f"  other ordinary codas, {n}{'+' if n == 9 else ''} clicks: own with a fit in the window "
                  f"{a}/{b}, decoys {100 * c / b:.0f} %")

    if args.anchors:
        with args.anchors.open("w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerows([("tape", "coda", "clicks", "start_s", "weight"), *found])
    if args.clip_plan:
        clip_set(args, rows, role, where)


def clip_set(args, rows, role, where):
    """The clip set of #1818's plan (rules 3 and 4), with "located" meaning placed or anchored."""
    by_id = {r["coda"]: r for r in rows}
    plan = [(c, role[c]) for c in where if c in role]
    recs = sorted({where[c][0] for c, rl in plan if rl in ("hit", "non-hit")})
    for rec in recs:
        rng = random.Random(63)
        pool = [r for r in rows if r["rec"] == rec and r["coda"] not in role and opening(r["gaps"]) is None]
        long_ = [r["coda"] for r in pool if r["n"] >= 7]
        short = [r["coda"] for r in pool if r["n"] in (5, 6)]
        l2, s2 = rng.sample(long_, min(2, len(long_))), rng.sample(short, min(2, len(short)))
        rest_l, rest_s = [c for c in long_ if c not in l2], [c for c in short if c not in s2]
        plan += [(c, "ordinary long") for c in l2] + [(c, "ordinary short") for c in s2]
        plan += [(c, "ordinary long (extension)") for c in rng.sample(rest_l, min(EXTRA, len(rest_l)))]
        plan += [(c, "ordinary short (extension)") for c in rng.sample(rest_s, min(EXTRA, len(rest_s)))]
    print(f"\nClip set from tapes {', '.join(recs) or '-'}: drawn, and located (placed or anchored)")
    for rl in dict.fromkeys(rl for _, rl in plan):
        got = [c for c, x in plan if x == rl]
        print(f"  {rl}: {sum(c in where for c in got)}/{len(got)} located: "
              + " ".join(c if c in where else f"({c})" for c in got))
    for tape in sorted({where[c][0] for c, _ in plan if c in where}):
        starts = [where[c][2] for c in sorted((c for c, _ in plan if c in where and where[c][0] == tape), key=int)]
        print(f"  {tape}: start times rise with coda number across its clips: {starts == sorted(starts)}")
    if not args.clips:
        return
    assert args.key and args.masters, "--clips needs --masters and --key"
    args.clips.mkdir(parents=True, exist_ok=True)
    assert not any(args.clips.iterdir()), "clip directory must be empty"
    todo = [(c, rl) for c, rl in plan if c in where]
    random.SystemRandom().shuffle(todo)
    key = []
    for c, rl in todo:
        tape, scale, start = where[c]
        chans, _ = load(args.peaks, tape)
        files = sorted((args.masters / tape).glob("*.wav"))
        assert len(files) == len(chans)
        ci, start, err = min((e for e in events(chans, [g * scale for g in by_id[c]["gaps"]])
                              if abs(e[1] - start) < 1e-6), key=lambda e: e[2])
        start = getattr(chans, "own_time", lambda _, s: s)(ci, start)    # w04_clock_align.py: back to the file's clock
        sr, x = pcm(files[ci])
        a, n = int(round((start - PRE) * sr)), int(round(LEN * sr))
        y = np.zeros(n)
        lo, hi = max(a, 0), min(a + n, len(x))
        y[lo - a:hi - a] = x[lo:hi]
        y = np.round(y / (np.abs(y).max() or 1) * 32767).astype(np.int16)
        cid = secrets.token_hex(4)
        out = args.clips / f"{cid}.wav"
        with wave.open(str(out), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(sr)
            w.writeframes(y.tobytes())
        key.append(dict(clip=cid, coda=c, role=rl, rec=tape, file=files[ci].name, scale=scale,
                        first_click_s=round(start, 4), max_gap_error_ms=round(err * 1000, 2),
                        padded=bool(a < 0 or a + n > len(x)), annotated_clicks=by_id[c]["n"],
                        sha256=hashlib.sha256(out.read_bytes()).hexdigest()))
    args.key.write_text(json.dumps(dict(plan="experiments/w04-order-align-plan.md",
                                        clips=sorted(key, key=lambda k: k["clip"])), indent=1))
    print(f"\nWrote {len(key)} clips ({dict(Counter(k['role'] for k in key))}) and a sealed key.")


if __name__ == "__main__":
    main()
