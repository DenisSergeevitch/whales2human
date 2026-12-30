"""What do the plans of the flagged studies say about each table? python3 verdicts.py WORK

WORK is the folder of shared_click.py `find` and `draws`. For each study the rule of its own plan is applied to the output of its program, so that
every scenario and every draw is judged alike. Counted are the draws in which this gives another verdict than on the published table.
"""
import ast
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path


def number(text, pattern):
    m = re.search(pattern, text)
    return float(m[1]) if m else None


def summary(run):
    return json.loads(next(t for f, t in run["files"].items() if f.endswith(".json")))


def t747(r):                                                       # pair-voice-plan.md, the primary pair. The program prints its verdict
    out = r["out"][r["out"].index("## 090a-090b"):]
    return re.search(r"primary 090a-090b after the method check: ([\w ]+)", out)[1].strip(), number(out, r"delta = ([+-][\d.]+)")


def t284(r):                                                       # count-order-plan.md. Printed too
    return r["out"].split()[0], number(r["out"], r"'gain': ([-\d.e]+)")


def t1086(r):                                                      # returning-partner-plan.md:60-67
    top = r["out"].split("all decisions")[0]
    n, dates = map(int, re.search(r"primary N (\d+) dates (\d+)", top).groups())
    changed = [int(x) for x in re.findall(r"changed (\d+)", top)]
    follower, recent = ast.literal_eval(re.search(r"gains pp (\[.*?\])", top)[1])
    without = ast.literal_eval(re.search(r"omit one vs F (\{.*?\})", top)[1]).values()
    if n < 30 or dates < 4 or sum(changed) < 10 or sum(x > 0 for x in changed) < 2:
        return "inconclusive", follower
    return "useful" if follower >= 5 and min(without) > 0 and recent > 0 else "retired", follower


def t770(r):                                                       # repeat-transfer-plan.md:46,57-64, the fourth of four rules
    a, d, b = [x for x in r["out"].splitlines() if x.startswith(("H4 all", "H4 delete"))][:3]
    n, dates, _, update, rival, saved = map(float, a.split()[2:8])
    later = list(map(float, b.split()[2:8]))
    if n < 15 or dates < 3:
        return "inconclusive", saved
    good = saved >= .005 and min(v for _, v in ast.literal_eval(d[10:])) > 0 and update < rival and later[5] > 0
    return "fails" if not good else "passes" if later[0] >= 8 and later[1] >= 2 else "unresolved", saved


def t1278(r):                                                      # listener-power.md: tests that miss the pull at their own step, and at .5
    parts = {p.split()[0]: p for p in r["out"].split("\n\n") if p.strip()}
    sees = lambda test, w: re.search(rf"w={w} .*?conditions=(\w+)", parts[test])[1] == "PASS"
    blind = sum(not sees(t, w) for t, w in (("quarter-step", .25), ("gap-change", .5), ("third-gap", .25)))
    return f"{blind} blind, {sum(sees(t, .5) for t in parts)} of 4 see .5", blind


def t1028(r):                                                      # half-second/plan.md:57-70
    ticks, starts, dates, wins, scored = map(int, re.search(r"(\d+) ticks (\d+) starts (\d+) dates with both halves (\d+) / (\d+)", r["out"]).groups())
    gain, turned = number(r["out"], r"update, gain .*([+-][\d.]+)\n"), number(r["out"], r"strict wins (\d+)")
    if ticks < 100 or starts < 20 or dates < 4:
        return "inconclusive", gain
    alone, _, updated = map(float, re.search(r"loss own context update, gain ([\d.]+) ([\d.]+) ([\d.]+)", r["out"]).groups())
    rest = gain >= .01 and turned >= 949 and updated < alone       # more conditions follow, no run gets there
    return "retired" if gain <= 0 or wins < scored / 2 else "check the rest" if rest else "inconclusive", gain


def t39(r):                                                        # bend-plan.md:54-60. The number is the gain on the separate date
    first = number(r["out"], r"Equal dates: .* gain ([+-][\d.]+)")
    n, base, cue = map(float, re.search(r"^103a (\d+) MAE base/cue/shift ([\d.]+) ([\d.]+)", r["out"], re.M).groups())
    if first <= 0 or base - cue <= 0:
        return "retired", base - cue
    return "check the rest" if min(first, base - cue) >= .5 and n >= 10 else "inconclusive", base - cue


def t271(r):                                                       # partner-shape-plan.md:84-91, on the sample of its page, without late codas
    full = summary(r)["at_flag"]["full"]
    if full["n"] < 40 or sum(d["n"] >= 3 for d in full["daily"].values()) < 4:
        return "inconclusive", full["relative"]
    return "failed" if full["relative"] <= 0 else "check the rest" if full["relative"] >= .05 else "inconclusive", full["relative"]


def t319(r):                                                       # interference-plan.md:89-96. Printed. The number is the shortfall in points
    s = summary(r)
    return s["verdict"], 100 * s["main"]["equal_date"]["effect"]


def limits319(r):                                                  # its two limits: 2 points or more, and a rank of .05 or less
    m = summary(r)["main"]
    return m["equal_date"]["effect"] >= .02 and m["tail"]["lower"] <= .05


def t451(r):                                                       # click-avoid-plan.md. Printed. The number is the p of the pull, a lead of the page
    return re.search(r"verdict (\w+)", r["out"])[1], number(r["out"], r"attraction tail of the same null: p = ([\d.]+)")


def t310(r):                                                       # reciprocity-plan.md:79-92. Printed: the main question and two side predictions
    s = summary(r)
    return ", ".join(s["verdict"][k] for k in ("concordance", "direct", "mirror")), 100 * s["main"]["equal_date"]["excess"]["concordance"]


def t631(r):                                                       # calling-listener-plan.md:77-85. The number is the relative gain in percent
    n, dates = map(int, re.search(r"main cued n dates (\d+) (\d+)", r["out"]).groups())
    gain = 100 * number(r["out"], r"(?m)^gain [-+\d.e]+ relative ([-+\d.e]+)")
    least, hits, of = map(float, re.search(r"omission ([-+\d.e]+) \S+ tail (\d+) (\d+)", r["out"]).groups())
    rest = gain >= 1 and least > 0 and hits / of <= .05             # more conditions follow
    return "inconclusive" if n < 40 or dates < 6 else "retired" if gain <= 0 else "check the rest" if rest else "inconclusive", gain


def t3277(r):                                                      # tag-position-voice/plan.md. Printed. The number is that of the cases, 30 are needed
    return re.search(r"verdict: (\w+)", r["out"])[1].lower(), number(r["out"], r"(?m)^cases (\d+)")


def t4365(r):                                                      # coda-clock-transfer/plan.md. Printed. The number is the mean of medians in ms
    return re.search(r"Decision (\w+)", r["out"])[1], number(r["out"], r"line mean of medians ms ([\d.]+)")


STUDIES = {"T-747": ("pair_voice.py", t747), "T-284": ("count_order.py", t284), "#1086": ("returning_partner.py", t1086), "T-770": ("repeat_transfer.py", t770),
           "T-1278": ("listener-power.py", t1278), "T-1028": ("half-second/score.py", t1028), "T-39": ("bend.py", t39), "T-271": ("partner_shape_release.py", t271),
           "T-310": ("reciprocity.py", t310), "T-319": ("interference.py", t319), "T-451": ("click_avoid.py", t451),
           "T-631": ("calling_listener.py", t631), "T-3277": ("tag-position-voice/score.py", t3277), "#4365": ("coda-clock-transfer/run.py", t4365)}


def main(work):
    runs = defaultdict(dict)
    for folder in ("runs", "draws"):
        for f in sorted((Path(work) / folder).glob("*.json")):
            j = json.loads(f.read_text())
            runs[j["program"].removeprefix("experiments/")] |= j["runs"]
    for name, (program, rule) in STUDIES.items():
        got = {k: rule(r) if r["code"] == 0 else ("stops", None) for k, r in runs[program].items()}
        base = got["whole"][0]
        print(f"\n{name} {program}")
        for k in ("whole", "first", "second", "drop", "wearer1"):
            if k in got:
                print(f"  {k.rstrip('1'):7}", got[k][0], "" if got[k][1] is None else f"{got[k][1]:+.4g}")
        for kind in ("apart", "one", "nudge", "clicks", "rows"):
            some = [v for k, v in got.items() if re.fullmatch(kind + r"\d+", k)]
            if some:
                x = sorted(v[1] for v in some if v[1] is not None)
                ran = [v[0] for v in some if v[0] != "stops"]          # a program can check its counts and stop on a changed table
                print(f"  {kind:7} {sum(v != base for v in ran)} of {len(ran)} differ:", dict(Counter(ran)), f"{x[0]:+.4g} to {x[-1]:+.4g}" if x else "",
                      f"{len(some) - len(ran)} stop" if len(ran) < len(some) else "")
        if name == "T-319":
            passed = Counter(re.sub(r"\d", "", k) for k, r in runs[program].items() if r["code"] == 0 and limits319(r))
            print("  shortfall past both limits of the plan:", dict(passed))


if __name__ == "__main__":
    main(sys.argv[1])
