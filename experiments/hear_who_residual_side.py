"""Post hoc, after the second independent review: what the frozen rule names. Not gates.

The frozen scorer (hear_who_residual.py) is imported unchanged for reading, matching
and the leave-one-excerpt-pair-out OLS residuals. tau is the frozen 2.0 ms.

M  Motion allowance of #81: 2 ms plus 6 ms per second between the two calls compared.
   Here the second call is the nearest coda (in TsTo of tag X) that the coda's clock
   line was fitted on, the most lenient choice. On tag Y the spacing differs by the
   change in offset, a few ms at most.
E  Excerpt or coda: each excerpt pair's median residual (all its matched codas). How
   many decisions sit in excerpts whose median is >= tau off the line, on its side.
   Rule E1 names the side of the excerpt median only. Rule E2 uses only a coda's
   deviation from its own excerpt median (r - median, same tau), so no clock.
N  Codas credited to neither wearer (and double credits): how often a wearer is named.
Z  Within excerpts holding both single X and single Y credits: median residual of each
   credit group, the gap Y - X and the midpoint. Under the plan's model the midpoint
   marks the clock zero, so it shows how far the line sits from it. Uses labels.
C  Clock: leave-one-out slopes (ppm) and mean residual by recording-file pair.
P  Agreements by excerpt pair (cue) on each held-out tag pair.
L  Excerpt pairs that share a REC on one tag (left out separately).
Usage: python3 -I experiments/hear_who_residual_side.py RETAG_CSV OUT_TXT
"""
import os
import sys
from collections import Counter, defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hear_who_residual as H  # noqa: E402

TAU = 2.0
say = H.say


def side(r):
    return H.call(r, TAU)


def fpair(m):
    return (m["e"][0].rsplit("_", 1)[0], m["e"][1].rsplit("_", 1)[0])


def loo_slopes(ms):
    out = {}
    for e in sorted(set(m["e"] for m in ms)):
        oth = [q for q in ms if q["e"] != e]
        if len(set(q["e"] for q in oth)) < 2 or len(oth) < 5:
            continue
        t = np.array([q["t"] for q in oth]); o = np.array([q["o"] for q in oth])
        tc = t.mean()
        out[e] = float(np.sum((t - tc) * (o - o.mean())) / np.sum((t - tc) ** 2))
    return out


def main():
    rows = H.load(sys.argv[1])
    pairs = H.match(rows)
    for ms in pairs.values():
        H.loo_ols(ms)
    held_pairs = [k for k in pairs if k != H.DEV and len(set(m["e"] for m in pairs[k])) >= 3]
    scored = [H.DEV] + held_pairs
    say("POST HOC after the second independent review. Not gates; frozen output unchanged. tau %.1f ms." % TAU)
    say("Held-out pairs:", held_pairs, "development:", H.DEV)

    exmed = {}
    for k in scored:
        for e in set(m["e"] for m in pairs[k]):
            exmed[(k, e)] = float(np.median([m["r"] for m in pairs[k] if m["e"] == e and m["r"] is not None]))

    def decided(k):
        return [m for m in pairs[k] if m["cred"] in ("X", "Y") and side(m["r"]) in ("X", "Y")]

    # M: motion allowance
    say("== M: #81 motion allowance, 2 ms + 6 ms per s to the nearest coda used for the line ==")
    for label, keys in (("development", [H.DEV]), ("held-out", held_pairs)):
        gaps, clear, n = [], 0, 0
        for k in keys:
            for m in decided(k):
                dt = min(abs(q["t"] - m["t"]) for q in pairs[k] if q["e"] != m["e"])
                allow = 2.0 + 6.0 * dt
                ok = abs(m["r"]) >= allow
                n += 1; clear += ok; gaps.append(dt)
                if label == "held-out":
                    say("  %s/%s %s %s cred %s call %s r %+.2f ms, nearest line coda %.1f s, allowance %.0f ms%s"
                        % (k[0], k[1], m["e"][0], m["e"][1], m["cred"], side(m["r"]), m["r"], dt, allow,
                           " CLEARS" if ok else ""))
        say("%s: decided single credits %d, clear the allowance %d; nearest line coda %.1f-%.1f s (median %.1f s), allowance %.0f-%.0f ms (median %.0f ms)"
            % (label, n, clear, min(gaps), max(gaps), float(np.median(gaps)), 2 + 6 * min(gaps), 2 + 6 * max(gaps),
               2 + 6 * float(np.median(gaps))))
    k = ("sw119a", "sw119b")
    dbl = [m for m in pairs[k] if m["cred"] == "double" and side(m["r"]) in ("X", "Y")]
    dclr = sum(abs(m["r"]) >= 2 + 6 * min(abs(q["t"] - m["t"]) for q in pairs[k] if q["e"] != m["e"]) for m in dbl)
    say("119a/b double credits named a wearer %d, clear the allowance %d" % (len(dbl), dclr))

    # E: excerpt or coda
    say("== E: are decisions set by the whole excerpt? (excerpt median residual over all its matched codas) ==")
    tot = Counter()
    for k in scored:
        d = decided(k)
        big = sum(1 for m in d if abs(exmed[(k, m["e"])]) >= TAU)
        same = sum(1 for m in d if side(exmed[(k, m["e"])]) == side(m["r"]))
        singles = [m for m in pairs[k] if m["cred"] in ("X", "Y") and m["r"] is not None]
        e1 = [m for m in singles if side(exmed[(k, m["e"])]) in ("X", "Y")]
        a1 = sum(side(exmed[(k, m["e"])]) == m["cred"] for m in e1)
        e2 = [m for m in singles if side(m["r"] - exmed[(k, m["e"])]) in ("X", "Y")]
        a2 = sum(side(m["r"] - exmed[(k, m["e"])]) == m["cred"] for m in e2)
        where = Counter(m["e"][0] for m in e2)
        say("%s/%s: decided %d; in excerpts with |median| >= tau %d; on the excerpt median's side %d | E1 excerpt median only %d/%d | E2 within-excerpt deviation only %d/%d %s"
            % (k[0], k[1], len(d), big, same, a1, len(e1), a2, len(e2), dict(where)))
        if k != H.DEV:
            tot.update(dict(d=len(d), big=big, same=same, e1=len(e1), a1=a1, e2=len(e2), a2=a2))
    say("held-out pooled: decided %(d)d; in excerpts with |median| >= tau %(big)d, on its side %(same)d | E1 %(a1)d/%(e1)d | E2 %(a2)d/%(e2)d" % tot)

    # N: neither and double credits
    say("== N: codas credited to neither wearer, and double credits: how often a wearer is named ==")
    for k in scored:
        c = Counter((m["cred"], side(m["r"]) in ("X", "Y")) for m in pairs[k] if m["r"] is not None)
        txt = ", ".join("%s named %d of %d" % (cr, c[(cr, True)], c[(cr, True)] + c[(cr, False)])
                        for cr in ("X", "Y", "neither", "double") if c[(cr, True)] + c[(cr, False)])
        say("%s/%s: %s" % (k[0], k[1], txt))
        by = Counter(m["e"][0] for m in pairs[k] if m["cred"] == "neither" and side(m["r"]) in ("X", "Y"))
        if by:
            say("   neither named, by excerpt on %s: %s" % (k[0], dict(by)))
    hn = [m for k in held_pairs for m in pairs[k] if m["cred"] == "neither"]
    say("held-out neither named %d of %d" % (sum(side(m["r"]) in ("X", "Y") for m in hn), len(hn)))
    e = ("sw090a001_5117", "sw090b001_3663")
    g = [m for m in pairs[H.DEV] if m["e"] == e]
    dev_agree = sum(side(m["r"]) == m["cred"] for m in decided(H.DEV))
    say("dev excerpt %s/%s: neither named %d of %d; single-credit agreements %d of the %d on 090a/b"
        % (e[0], e[1], sum(side(m["r"]) in ("X", "Y") for m in g if m["cred"] == "neither"),
           sum(1 for m in g if m["cred"] == "neither"),
           sum(side(m["r"]) == m["cred"] for m in g if m["cred"] in ("X", "Y")), dev_agree))

    # Z: line zero against credit midpoints
    say("== Z: excerpts with both single X and single Y credits: median r by credit, gap Y-X, midpoint (ms) ==")
    for k in scored:
        for e in sorted(set(m["e"] for m in pairs[k]), key=lambda e: min(m["t"] for m in pairs[k] if m["e"] == e)):
            x = [m["r"] for m in pairs[k] if m["e"] == e and m["cred"] == "X" and m["r"] is not None]
            y = [m["r"] for m in pairs[k] if m["e"] == e and m["cred"] == "Y" and m["r"] is not None]
            if x and y:
                mx, my = float(np.median(x)), float(np.median(y))
                say("  %s/%s %s %s nX %d nY %d X %+.2f Y %+.2f gap %+.2f midpoint %+.2f"
                    % (k[0], k[1], e[0], e[1], len(x), len(y), mx, my, my - mx, (mx + my) / 2))
    for k in scored:
        mix = []
        for e in sorted(set(m["e"] for m in decided(k))):
            c = Counter(q["cred"] for q in pairs[k] if q["e"] != e)
            mix.append((c["X"], c["Y"], c["double"], c["neither"]))
        if mix:
            say("  line fitted on (decided excerpts of %s/%s): X %d-%d, Y %d-%d, double %d-%d, neither %d-%d"
                % (k[0], k[1], *[f(v[i] for v in mix) for i in range(4) for f in (min, max)]))

    # C: clock
    say("== C: leave-one-out slopes and residual by recording-file pair ==")
    for k in scored:
        sl = sorted(abs(b) * 1e6 for b in loo_slopes(pairs[k]).values())
        say("%s/%s: |slope| min %.0f, median %.0f, max %.0f ppm over %d left-out excerpt pairs"
            % (k[0], k[1], sl[0], float(np.median(sl)), sl[-1], len(sl)))
    for k in scored:
        byf = defaultdict(list)
        for m in pairs[k]:
            byf[fpair(m)].append(m)
        for f in sorted(byf, key=lambda f: min(m["t"] for m in byf[f])):
            g = byf[f]
            ex = sorted(set(m["e"] for m in g), key=lambda e: min(m["t"] for m in g if m["e"] == e))
            span = max(m["t"] for m in g) - min(m["t"] for m in g)
            say("  %s/%s %s/%s: %d codas, %d excerpt pairs over %.0f s, mean r %+.2f ms; excerpt medians %s"
                % (k[0], k[1], f[0], f[1], len(g), len(ex), span, float(np.mean([m["r"] for m in g])),
                   " ".join("%+.2f" % exmed[(k, e)] for e in ex)))

    # P: agreements by cue
    say("== P: decided single credits by excerpt pair (agree / decided) ==")
    for k in held_pairs:
        g = defaultdict(lambda: [0, 0])
        for m in decided(k):
            g[m["e"]][0] += side(m["r"]) == m["cred"]
            g[m["e"]][1] += 1
        say("%s/%s: %s" % (k[0], k[1], "; ".join("%s/%s %d/%d" % (e[0], e[1], *g[e]) for e in sorted(g))))

    # L: excerpt pairs that share a REC
    say("== L: excerpt pairs sharing one REC (each left out on its own; the others stay in its line) ==")
    for k in scored:
        for i in (0, 1):
            cnt = defaultdict(set)
            for m in pairs[k]:
                cnt[m["e"][i]].add(m["e"])
            for rec, es in sorted(cnt.items()):
                if len(es) > 1:
                    say("  %s/%s %s in %d excerpt pairs: %s" % (k[0], k[1], rec, len(es),
                                                                ", ".join(e[1 - i] for e in sorted(es))))
    with open(sys.argv[2], "w") as f:
        f.write("\n".join(H.OUT) + "\n")


if __name__ == "__main__":
    main()
