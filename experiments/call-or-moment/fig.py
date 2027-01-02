#!/usr/bin/env python3
"""call-or-moment.png from attack.txt, count.txt and fresh.txt.   python3 fig.py"""
import re, pathlib, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
H = pathlib.Path(__file__).parent; A, C, F = [(H / f).read_text() for f in ("attack.txt", "count.txt", "fresh.txt")]
T = [(int(a), int(b), float(d), float(e)) for a, b, d, e in re.findall(r"^  ([+-]\d+) to ([+-]\d+) min: (\S+) \+- (\S+)", A, re.M)]
def pick(text, name): m = re.search(re.escape(name) + r": (\d+) cases.*?difference (\S+) \((\S+) to (\S+?)\)", text); return int(m[1]), *map(float, m.groups()[1:])
plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False}); fig, (a, b) = plt.subplots(1, 2, figsize=(12, 4.3), gridspec_kw=dict(width_ratios=[1.25, 1]))
x = [(p + q) / 2 for p, q, _, _ in T]; a.axhline(0, color="#888", lw=1); a.axvline(0, color="#888", lw=1, ls=":"); a.fill_between(x, [d - e for *_, d, e in T], [d + e for *_, d, e in T], color="#2a78d6", alpha=.18, lw=0); a.plot(x, [d for *_, d, _ in T], "-o", color="#2a78d6"); a.set(xlabel="minutes from the call (middle of six minutes)", ylabel="net way, call less like moments", title="After a call more lines sink, then it is over", ylim=(-.06, .14)); a.text(.4, .125, "call", color="#555")
R = [("old calls after an ascent\n(first count)", pick(C, "PRIMARY, after a heard ascent")), ("all old calls", pick(C, "all calls")), ("fresh calls\n(second count)", pick(F, "FRESH CALLS, taken by both readers")), ("no call: the same hours\n42 to 51 min later", pick((H / "blind.txt").read_text(), "42 to 54 after the call"))]
for i, (n, (k, d, lo, hi)) in enumerate(R): c = "#2a78d6" if i < 3 else "#888"; b.plot([lo, hi], [-i, -i], color=c, lw=2); b.plot(d, -i, "o", color=c, ms=8); b.text(hi + .006, -i, f"{k}", va="center", color="#555")
b.axvline(0, color="#888", lw=1); b.set(yticks=[-i for i in range(4)], yticklabels=[n for n, _ in R], xlim=(-.06, .2), ylim=(-3.6, .6), xlabel="difference with 95% limits, number of cases", title="Against hours without a marked call"); fig.tight_layout(); fig.savefig(H / "call-or-moment.png", dpi=150)
