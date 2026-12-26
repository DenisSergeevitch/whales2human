#!/usr/bin/env python3
"""The pictures of the page.

    python3 figure.py ways calls.csv live.csv ways.png      what W01 can do with the same calls, heard in seven ways
    python3 figure.py ends calls.csv ends.png          every sure forecast: how many clicks were left after the first gap of 100 ms
    python3 figure.py call calls.csv PICKS call.png    single calls in the raw sound. PICKS: file@start,file@start,... or lot: three drawn by lot, one right in each sea and one wrong
    python3 figure.py moment calls.csv others.csv live.csv PICK moment.png    one call at the moment of its forecast and afterwards. PICK: file@start, or lot: a wrong forecast of the Gulf in whose gap clicks were found later
    python3 figure.py jumps calls.csv S01.csv jumps.png    the same against the size of the jump, beside the calls off Dominica on which W01 was found
"""
import collections, csv, sys
import live_count
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

BLUE, ORANGE, INK, SOFT, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e3"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#bbbbb6", "axes.linewidth": .8, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "figure.facecolor": "white", "axes.facecolor": "white"})
SEAS = dict(gulf="Gulf of Mexico", pacific="Pacific Islands")


def rows(path): return list(csv.DictReader(open(path)))


def ways(calls, live, out):
    """the last two bars: live.csv, both readers with nothing that they heard after the forecast. A gap that was seen too late stands with the open ones, a call that never had nine clicks by then cannot start"""
    R = rows(calls); at = {(r["file"], r["start"]): r for r in rows(live) if r["kind"] == "counted"}; tell = dict(late="open", silent="no forecast"); W = [("as_heard", "every click that is heard"), ("copies_out", "every click but the copies"), ("voice", "clicks given to one caller, by voice alone"), ("place", "the same with the ground's echo: the test"), ("second", "the second reader"), ("live", "the test's reader at the moment itself"), ("live_second", "the second reader at the moment itself")]
    for r in R: x = at.get((r["file"], r["start"])); r["live"], r["live_second"] = (tell.get(w, w) for w in ((live_count.word(x, "cut"), live_count.word(x, "second")) if x else ("not eligible",) * 2))
    C = [("right", BLUE, "white"), ("wrong", ORANGE, INK), ("open", "#c9c9c4", INK), ("no forecast", "#e9e9e5", INK), ("not eligible", "white", SOFT)]; fig, ax = plt.subplots(1, 2, figsize=(12, 4.6), sharey=True); fig.subplots_adjust(.268, .105, .99, .79, wspace=.05); low = lambda w: .25 * w.startswith("live")
    for a, sea in zip(ax, SEAS):
        Q = [r for r in R if r["sea"] == sea]
        for i, (w, name) in enumerate(W):
            n = collections.Counter(r[w] for r in Q); x = 0; y = len(W) - 1 - i - low(w)
            for k, c, ink in C:
                v = 100 * n[k] / max(1, len(Q)); a.barh(y, v, .68, left=x, color=c, edgecolor="#bbbbb6" if k == "not eligible" else "white", lw=.8 if k == "not eligible" else 1.6)
                if v >= 4: a.text(x + v / 2, y, f"{n[k]:,}", ha="center", va="center", color=ink, fontsize=9)
                x += v
        a.set_xlim(0, 100); a.set_title(f"{SEAS[sea]}, {len(Q):,} calls", loc="left", fontsize=11, fontweight="bold"); a.set_xlabel("of 100 calls"); a.tick_params(length=0); [a.spines[s].set_visible(False) for s in ("top", "right", "left")]
    ax[0].set_yticks([len(W) - 1 - i - low(w) for i, (w, _) in enumerate(W)]); ax[0].set_yticklabels([n for _, n in W], color=INK)
    fig.legend([plt.Rectangle((0, 0), 1, 1, fc=c, ec="#bbbbb6", lw=.6) for _, c, _ in C], ["W01 is right", "W01 is wrong", "open: a click may be missing", "no gap of 100 ms, no forecast", "W01 cannot start"], loc="upper left", bbox_to_anchor=(.263, 1.), ncol=5, frameon=False, fontsize=9.5, handlelength=1.1, columnspacing=1.6)
    fig.savefig(out, dpi=170); plt.close(fig)


def ends(calls, out, top=9):
    R = [r for r in rows(calls) if r["place"] in ("right", "wrong")]; fig, ax = plt.subplots(2, 1, figsize=(12, 6.4)); fig.subplots_adjust(.06, .075, .99, .93, hspace=.42)
    for a, sea in zip(ax, SEAS):
        Q = [r for r in R if r["sea"] == sea]; E = list(dict.fromkeys((r["deployment"], r["encounter"]) for r in Q)); x0 = 0; ticks = []
        a.axhspan(-.5, 2.5, color="#eef4fc", lw=0)
        for d in dict.fromkeys(e[0] for e in E):
            x1 = x0
            for e in [e for e in E if e[0] == d]:
                S = sorted((r for r in Q if (r["deployment"], r["encounter"]) == e), key=lambda r: r["utc"]); n = collections.Counter(); wide = 1
                for r in S:
                    y = min(int(r["left"]), top); k = n[y]; n[y] += 1; col, row = divmod(k, 5); a.plot(x0 + .22 * col, y + (row - 2) * .15 if len(S) > 1 else y, "o", ms=3.6, color=BLUE if y <= 2 else ORANGE, mew=0); wide = max(wide, col + 1)
                x0 += .22 * wide + .35
            ticks.append(((x1 + x0 - .35) / 2, d)); a.axvline(x0 - .1, color=GRID, lw=.8); x0 += .15
        a.set_xlim(-.3, x0); a.set_ylim(-.6, top + .6); a.set_yticks(range(top + 1)); a.set_yticklabels([*map(str, range(top)), f"{top}+"]); a.set_xticks([t for t, _ in ticks]); a.set_xticklabels([d.replace("dep0", "").replace("phr_", "") for _, d in ticks], fontsize=7, rotation=0); a.tick_params(length=0)
        a.set_ylabel("clicks left"); [a.spines[s].set_visible(False) for s in ("top", "right")]; h = sum(int(r["left"]) <= 2 for r in Q); a.set_title(f"{SEAS[sea]}: {h} of {len(Q)} end within two clicks", loc="left", fontsize=11, fontweight="bold")
    fig.savefig(out, dpi=170); plt.close(fig)


def call(calls, picks, out):
    """Loudness of the sound in steps of .6 ms, the caller's clicks in blue, all else in grey"""
    import jump, listen
    R = {f"{r['file']}@{r['start']}": r for r in rows(calls)}; g = np.random.default_rng(1)
    if picks == "lot": Q = [q[g.integers(len(q))] for q in ([r for r in R.values() if (r["sea"], r["place"]) == k and int(r["clicks"]) <= 25] for k in (("gulf", "right"), ("pacific", "right"), ("pacific", "wrong")))]
    else: Q = [R[p] for p in picks.split(",")]
    fig, ax = plt.subplots(len(Q), 1, figsize=(12, 2.25 * len(Q))); fig.subplots_adjust(.05, .16 / len(Q) + .03, .99, 1 - .3 / len(Q) * .55, hspace=.62)
    for a, r in zip(np.atleast_1d(ax), Q):
        w = listen.sea(r["deployment"]); name, size = listen.files(r["deployment"])[r["file"]]; g = np.array([float(x) for x in r["gaps_ms"].split()]) / 1e3; T = float(r["start"]) + np.r_[0, np.cumsum(g)]
        x, t0 = w.sound(name, size, max(0, T[0] - 1.5), T[-1] + 1.5); y = np.asarray(listen.flat(x, w), float); noise = np.median(np.median(np.abs(y[:len(y) // 2000 * 2000].reshape(-1, 2000)), 1) / .6745) ** 2
        e = 10 * np.log10(np.maximum(np.convolve(y ** 2, np.ones(10) / 10, "same") / noise, 1e-3)); n = int(.0006 * w.F4); e = e[:len(e) // n * n].reshape(-1, n).max(1); t = t0 + (np.arange(len(e)) + .5) * n / w.F4 - T[0]; T = T - T[0]; k = (t > -.1) & (t < T[-1] + .45); t, e = 1e3 * t[k], np.maximum(e[k], 8); T = 1e3 * T
        own = np.any([(t > q - 1.5) & (t < q + 2) for q in T], 0); a.fill_between(t, 8, e, color="#c4c4bf", lw=0); a.fill_between(t, 8, np.where(own, e, 8), color=BLUE, lw=0); top = e.max() + 12; a.set_ylim(8, top); a.set_xlim(t[0], t[-1])
        j = jump.jump(g); u, v = T[j[2] - 1], T[j[2]]; h = top - 6; a.annotate("", (v, h), (u, h), arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.3)); left = len(g) - j[2]
        a.text(v + 6, h, f"{1e3 * g[j[2] - 1]:.0f} ms, {j[0]:.1f} times the pace before it. Then {'no one two three four five six seven eight nine'.split()[left] if left < 10 else left} more click{'s' * (left > 1)}", va="center", fontsize=9.5, color=INK)
        a.set_title(f"{SEAS[r['sea']]}, {r['deployment']}, {r['utc']} UTC", loc="left", fontsize=10.5, fontweight="bold"); a.tick_params(length=0); [a.spines[q].set_visible(False) for q in ("top", "right")]; a.set_ylabel("dB over noise")
    a.set_xlabel("ms since the first click"); fig.savefig(out, dpi=170); plt.close(fig)


def moment(calls, others, live, pick, out):
    """above: what our reader had when it spoke, and nothing of what it had not heard. Below: the same call when all is heard"""
    import count, listen
    C = {(r["file"], r["start"]): r for r in count.table(calls, others)}; L = [r for r in rows(live) if r["kind"] == "counted" and live_count.word(r, "cut") == "wrong" and r["sea"] == "gulf" and int(r["clicks"]) <= 25 and live_count.fate(r, C[r["file"], r["start"]], "cut") == "clicks were found in it"]
    r = L[np.random.default_rng(1).integers(len(L))] if pick == "lot" else next(r for r in rows(live) if r["kind"] == "counted" and f"{r['file']}@{r['start']}" == pick); q = C[r["file"], r["start"]]; first = float(r["start"]); T = np.r_[0, np.cumsum(q["g"])]; g = np.array([float(x) for x in r["cut_gaps_ms"].split()]) / 1e3; k = int(r["cut_click"]); u = np.r_[0, np.cumsum(g)]; u += float(r["cut_end_ms"]) / 1e3 - u[k - 1]
    w = listen.sea(r["deployment"]); name, size = listen.files(r["deployment"])[r["file"]]; x, t0 = w.sound(name, size, max(0, first + min(T[0], u[0]) - 1.5), first + T[-1] + 1.5); y = np.asarray(listen.flat(x, w), float); noise = np.median(np.median(np.abs(y[:len(y) // 2000 * 2000].reshape(-1, 2000)), 1) / .6745) ** 2
    e = 10 * np.log10(np.maximum(np.convolve(y ** 2, np.ones(10) / 10, "same") / noise, 1e-3)); n = int(.0006 * w.F4); e = e[:len(e) // n * n].reshape(-1, n).max(1); t = t0 + (np.arange(len(e)) + .5) * n / w.F4 - first; a, b = min(T[0], u[0]) - .1, T[-1] + .3; s = (t > a) & (t < b); t, e = 1e3 * t[s], np.maximum(e[s], 8); T, u = 1e3 * T, 1e3 * u; end = u[k - 1]; top = e.max() + 14
    new = [v for v in T if v < end - 1 and np.abs(u - v).min() > 1]; fig, ax = plt.subplots(2, 1, figsize=(12, 5), sharex=True); fig.subplots_adjust(.05, .1, .99, .93, hspace=.3)
    for i, (z, mine) in enumerate(((ax[0], u), (ax[1], T))):
        here = t <= end + 21 if i == 0 else t < np.inf; own = np.any([(t > v - 1.5) & (t < v + 2) for v in mine], 0); late = np.any([(t > v - 1.5) & (t < v + 2) for v in new], 0) & (i == 1)
        for on, colour in ((here & ~own, "#c4c4bf"), (here & own & ~late, BLUE), (late, ORANGE)): z.fill_between(t, 8, np.where(on, e, 8), color=colour, lw=0)
        z.set_ylim(8, top); z.set_xlim(t[0], t[-1]); z.tick_params(length=0); [z.spines[v].set_visible(False) for v in ("top", "right")]; z.set_ylabel("dB over noise"); h = top - 6
        if i == 0: z.axvspan(end + 21, t[-1], color="#f4f4f1", lw=0); z.annotate("", (end, h), (u[k - 2], h), arrowprops=dict(arrowstyle="<->", color=ORANGE, lw=1.3)); z.text(end + 27, h, f"{end - u[k - 2]:.0f} ms without a click of the caller. W01 says: at most two more", va="center", fontsize=9.5); z.text(end + 27, top - 16, "not heard yet", va="center", fontsize=9.5, color=SOFT)
        else: z.text(end + 27, h, f"orange: clicks found only now. {int((T > end + 1).sum())} more come after the gap", va="center", fontsize=9.5)
    ax[0].set_title(f"At the moment of the forecast. {SEAS[r['sea']]}, {r['deployment']}, {q['utc']} UTC", loc="left", fontsize=10.5, fontweight="bold"); ax[1].set_title("The same call when all is heard", loc="left", fontsize=10.5, fontweight="bold"); ax[1].set_xlabel("ms since the first click"); fig.savefig(out, dpi=170); plt.close(fig); print(r["file"], r["start"], "out of", len(L), "clicks found", len(new), "in the gap", sum(v > u[k - 2] + 1 for v in new), "left", int((T > end + 1).sum()), "gap", round(end - u[k - 2], 1))


def jumps(calls, source, out, top=9):
    import made_up, jump
    ms = lambda x: np.array([float(v) for v in x.split()]) / 1e3; P = [("Off Dominica, the calls on which W01 was found", [(jump.jump(np.array(g)), len(g)) for g in made_up.times(source)])]
    for sea in SEAS: P.append((SEAS[sea], [(jump.jump(ms(r["gaps_ms"])), len(ms(r["gaps_ms"]))) for r in rows(calls) if r["sea"] == sea and r["place"] in ("right", "wrong")]))
    fig, ax = plt.subplots(1, 3, figsize=(12, 4.6), sharey=True); fig.subplots_adjust(.045, .135, .995, .84, wspace=.05); g = np.random.default_rng(4)
    for a, (name, Q) in zip(ax, P):
        Q = [(j[0], n - j[2]) for j, n in Q if j]; a.axhspan(-.5, 2.5, color="#eef4fc", lw=0); a.axvline(jump.JUMP, color="#888883", lw=1, ls=(0, (4, 3)))
        for x, y in Q: a.plot(min(x, 9.5), min(y, top) + g.uniform(-.33, .33), "o", ms=3.8, color=BLUE if y <= 2 else ORANGE, mew=.4, mec="white", alpha=.9)
        a.set_xscale("log"); a.set_xlim(.9, 10.5); a.set_xticks([1, 1.5, 2, 3, 5, 9]); a.set_xticklabels(["1", "1.5", "2", "3", "5", "9+"]); a.minorticks_off(); a.set_ylim(-.6, top + .6); a.set_yticks(range(top + 1)); a.set_yticklabels([*map(str, range(top)), f"{top}+"])
        n = [(sum(y <= 2 for x, y in Q if (x >= jump.JUMP) == k), sum((x >= jump.JUMP) == k for x, _ in Q)) for k in (False, True)]; a.set_title(name, loc="left", fontsize=11, fontweight="bold", pad=22); a.tick_params(length=0); [a.spines[s].set_visible(False) for s in ("top", "right")]
        a.text(.9, top + .75, f"right: {n[1][0]} of {n[1][1]} after a jump, {n[0][0]} of {n[0][1]} without one", fontsize=9.5, color=INK, va="bottom"); a.set_xlabel("first gap of 100 ms, in times of the pace just before it")
    ax[0].set_ylabel("clicks left after it"); fig.savefig(out, dpi=170); plt.close(fig)


if __name__ == "__main__": dict(ways=ways, ends=ends, call=call, moment=moment, jumps=jumps)[sys.argv[1]](*sys.argv[2:])
