"""The picture of the result page of T-4223, from the recorded outputs alone.

python3 figure.py SCORE.txt LAID.txt PICTURE.png     SCORE.txt: what `callers.py score` printed. LAID.txt: laid.txt beside this program. Needs matplotlib"""
import re, sys

N = r"([+-]?\s*[\d.]+)"
LINE = re.compile(rf"^(.{{40}})\s*(\d+) of\s+(\d+) =\s*([\d.]+)%, usual\s+([\d.]+) =\s*([\d.]+)%, more by\s+{N} \(\s*{N} to\s+{N}\), p ([\d.]+) \| without one encounter\s+{N} at least, with pulses\s+{N} \|\s*(\d+) of\s+(\d+) ended before, usual\s+([\d.]+) =\s*([\d.]+)%, turned round p ([\d.]+) \| (\d+) of (\d+) encounters \| (\d+) have no other place$")
KEYS = "hunts silent share expected usual more low high p alone pulses ended after expected_ended usual_ended turned hunted encounters fixed".split()
TAGS = {1: (100 * 19 / 106, 100 * 2.5 / 106, "19 of 106"), 2: (100 * 20 / 278, 100 * 6.8 / 278, "20 of 278")}        # tags.txt


def line(l):
    """One printed line of a count as name and numbers."""
    m = LINE.match(l); return (m[1].strip(), {k: float(v.replace(" ", "")) for k, v in zip(KEYS, m.groups()[1:])}) if m else (l[:40].strip(), None) if re.match(r"^.{40}none$", l) else None


def score(text):
    """Question -> its lines, its reading, and every hunt after a call."""
    Q, q = {}, None
    for l in text.splitlines():
        if re.match(r"^[12]\. ", l): q = int(l[0]); Q[q] = dict(lines={}, hunts=[], reading=None); continue
        if q is None: continue
        if x := line(l): Q[q]["lines"][x[0]] = x[1]; continue
        if l.startswith("READING:"): Q[q]["reading"] = l[8:].strip(); continue
        m = re.match(r"^  (\S+) (\S+)\s+([\d.]+)\s+(\d+)( or more)?  encounter (\d+)(  pulses)?$", l)
        if m: Q[q]["hunts"].append(dict(recorder=m[1], recording=m[2], wait=float(m[3]), silence=int(m[4]), more=bool(m[5]), encounter=int(m[6]), pulses=bool(m[7])))
        elif " of " in l and "usual" in l: raise ValueError(l[:120])
    if set(Q) != {1, 2} or not all(Q[k]["reading"] and Q[k]["lines"].get("all") for k in Q): raise ValueError("this is not what the score prints")
    return Q


def worlds(text):
    """World of laid.txt -> question -> share, usual share, excess, and how often each reading came."""
    W = {}
    for block in re.split(r"\n(?=\d+\. )", "\n" + text):
        if m := re.match(r"\s*(\d+)\. ", block):
            W[int(m[1])] = {int(a): dict(share=float(c), usual=float(d), more=float(e), says={k.strip(" ,"): int(v) for k, v in re.findall(r"([^,|%][^%]*?) (\d+)%", r)}) for a, _, _, c, d, e, _, _, r in re.findall(r"question (\d):\s+([\d.]+) hunts of\s+([\d.]+) =\s*([\d.]+)%, usual ([\d.]+)%, more by ([+-][\d.]+) points, in 9 of 10 studies ([+-][\d.]+) to ([+-][\d.]+) \| (.+)", block)}
    return W


def draw(Q, W, picture):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    ink, soft, seen, grid, band = "#1f2328", "#6e7781", "#2a78d6", "#e4e7eb", "#eef4fc"
    plt.rcParams.update({"font.family": ["Helvetica Neue", "Arial", "DejaVu Sans"], "font.size": 9, "text.color": ink, "axes.labelcolor": soft, "xtick.color": soft, "ytick.color": ink}); fig, ax = plt.subplots(1, 2, figsize=(9.6, 3.7), sharex=True)
    for a, k, title in zip(ax, (1, 2), ("1. A hunt is heard to begin where a call ends", "2. … after any row, foretold at once")):
        r = Q[k]["lines"]["all"]
        rows = [(f"BLAKE ESCARPMENT\n{int(r['hunts'])} of {int(r['silent'])}", r["share"], r["usual"], (r["usual"] + r["low"], r["usual"] + r["high"])), (f"before it: a hunt had ended\n{int(r['ended'])} of {int(r['after'])}", 100 * r["ended"] / max(r["after"], 1), r["usual_ended"], None),
                ("these tags heard from here,\nhalf of the callers heard", W[2][k]["share"], W[2][k]["usual"], None), ("these tags heard from here,\nall callers heard", W[1][k]["share"], W[1][k]["usual"], None), (f"tags off Dominica\n{TAGS[k][2]}", *TAGS[k][:2], None)]
        a.axhspan(-.45, 1.45, color=band, zorder=0)
        for y, (name, s, u, span) in enumerate(rows):
            own = y < 2; c = seen if own else soft
            if span: a.plot([max(span[0], 0), span[1]], [y, y], color=seen, lw=6, alpha=.22, solid_capstyle="butt", zorder=1)
            a.plot([u, s], [y, y], color=c, lw=2, solid_capstyle="round", zorder=2); a.plot(u, y, "o", ms=6.5, mfc="white", mec=soft, mew=1.5, zorder=3); a.plot(s, y, "o", ms=8 if own else 7, color=c, mec="white", mew=1, zorder=4)
            a.annotate(f"{s:.1f}%", (s, y) if span else (max(s, u), y), xytext=(0, 7) if span else (9, 0), textcoords="offset points", ha="center" if span else "left", va="bottom" if span else "center", fontsize=9, color=ink, fontweight="bold" if y == 0 else "normal")
        a.set_yticks(range(len(rows)), [x[0] for x in rows]); a.get_yticklabels()[0].set_fontweight("bold"); a.set_ylim(-.6, len(rows) - .4); top = max(21.5, 1.5 + max(Q[j]["lines"]["all"]["usual"] + Q[j]["lines"]["all"]["high"] for j in Q)); a.set_xlim(-.4, top); a.set_title(title, loc="left", fontsize=10.5, fontweight="bold")
        ticks = list(range(0, int(top), 5 if top < 31 else 10)); a.set_xticks(ticks, [str(x) for x in ticks[:-1]] + [f"{ticks[-1]}%"]); a.xaxis.grid(True, color=grid, lw=.8, zorder=0); a.set_axisbelow(True)
        for side in ("top", "right", "left"): a.spines[side].set_visible(False)
        a.spines["bottom"].set_color(grid); a.tick_params(length=0)
    h = [plt.Line2D([], [], marker="o", ls="", ms=6.5, mfc="white", mec=soft, mew=1.5), plt.Line2D([], [], marker="o", ls="", ms=8, color=seen), plt.Line2D([], [], marker="o", ls="", ms=7, color=soft), plt.Line2D([], [], lw=6, color=seen, alpha=.22)]
    fig.legend(h, ["usual, if calls and hunts had nothing to do with each other", "seen here", "seen on tags", "95% interval"], loc="lower center", ncol=4, frameon=False, fontsize=8.5, handletextpad=.5, columnspacing=1.6); fig.tight_layout(rect=(0, .07, 1, 1), w_pad=2); fig.savefig(picture, dpi=170)


if __name__ == "__main__":
    if "--help" in sys.argv or len(sys.argv) != 4: sys.exit(print(__doc__))
    draw(score(open(sys.argv[1], encoding="utf-8").read()), worlds(open(sys.argv[2], encoding="utf-8").read()), sys.argv[3])
