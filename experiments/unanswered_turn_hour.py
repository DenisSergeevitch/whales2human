"""POST HOC correction of the clock hour in T-1943, 26 December 2026.

Nothing here decides the verdict. The plan, the scorer, the recount and their saved outputs stay as they were.
TagOnTime of 078a, 090b, 091a and 091b in the coda table is one hour early (theories/current/dive-order.md).
T-1943 used it for the time of day, one part of the rival model. This program adds that hour and changes
nothing else. It runs the frozen scorer, the separate recount (pandas, its own code) and the latency script,
each once with the hour as written and once corrected:
  1. the as-written run must equal the saved output, or the program stops;
  2. what the hour error looks like on the clock that the two tags of a pair share;
  3. the held-out errors behind criterion (c), next to those of a plain average;
  4. every line of the three outputs that changes. Lines not shown are the same.
Only counts, coefficients, errors and clock differences are printed, no coda or click times.

Usage: python3 -I experiments/unanswered_turn_hour.py RETAG_CSV S06_DIR --out FILE
"""
import contextlib
import io
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import unanswered_turn as U  # noqa: E402  (frozen scorer)
import unanswered_turn_check as R  # noqa: E402  (separate recount)
import unanswered_turn_latency as L  # noqa: E402  (latency script, uses the recount's code)

EARLY = ("078a", "090b", "091a", "091b")
SAVED = HERE / "unanswered-turn"
LOAD_U, LOAD_R = U.load_codas, R.codas
OUT = []


def say(s=""):
    print(s, flush=True)
    OUT.append(s)


# ---------------------------------------------------------------- the one change, made separately for each code
def scorer_codas(path, tags):
    rows, tagon = LOAD_U(path, tags)
    for tag in tagon:
        if tag.split("_")[1] in EARLY:
            hh, mm, ss = tagon[tag].split(":")
            tagon[tag] = f"{int(hh) + 1}:{mm}:{ss}"
    return rows, tagon


def recount_codas(path):
    df = LOAD_R(path)
    hit = df.Tag.isin(["sw" + t for t in EARLY])
    assert df[hit].Tag.nunique() == len(EARLY)
    df.loc[hit, "TagOnTime"] = df.loc[hit, "TagOnTime"].str.replace(
        r"^\d+", lambda m: str(int(m.group()) + 1), regex=True)
    return df


def corrected(on):
    U.load_codas = scorer_codas if on else LOAD_U
    R.codas = recount_codas if on else LOAD_R


def run(module, retag, s06):
    buf, argv = io.StringIO(), sys.argv
    sys.argv = [module.__name__, retag, s06]
    try:
        with contextlib.redirect_stdout(buf):
            module.main()
    finally:
        sys.argv = argv
    return buf.getvalue().splitlines()


def saved_lines(name):
    lines = (SAVED / name).read_text().splitlines()
    assert lines[0].startswith("$ python3 -I ")
    return lines


# ---------------------------------------------------------------- parts
def seconds(hms):
    hh, mm, ss = map(int, hms.split(":"))
    return hh * 3600 + mm * 60 + ss


def clocks(retag):
    tags = {"sw" + t.split("_")[1]: t for a, b, _, _ in U.PAIRS for t in (a, b)}
    codas, tagon = LOAD_U(retag, tags)
    fixed = scorer_codas(retag, tags)[1]
    for a, b, pub, date in U.PAIRS:
        off = U.estimate_offset(codas[a], codas[b], pub)[0]
        diff = [round(seconds(t[a]) - seconds(t[b]) - off) for t in (tagon, fixed)]
        say(f"  {date} {a} against {b}: {diff[0]:+d} s as written, {diff[1]:+d} s corrected")
    say("  On 2015-04-01 both tags are early by the same hour, so the pair cannot show it; it stands on the")
    say("  photographs of T-2023. That pair gave no moments.")


def moments(retag, s06, on):
    corrected(on)
    tags = {"sw" + t.split("_")[1]: t for a, b, _, _ in U.PAIRS for t in (a, b)}
    codas, tagon = U.load_codas(retag, tags)
    prh = {t: U.load_prh(s06, t) for t in sorted(tags.values())}
    offsets = {(a, b): U.estimate_offset(codas[a], codas[b], pub)[0] for a, b, pub, _ in U.PAIRS}
    return U.build(codas, tagon, prh, offsets)


def held_out(old, new):
    same = [k for k in old[0] if k not in ("tod_sin", "tod_cos")]
    assert len(old) == len(new) and all(x[k] == y[k] for x, y in zip(old, new) for k in same)
    moved = [y["B"] for x, y in zip(old, new) if (x["tod_sin"], x["tod_cos"]) != (y["tod_sin"], y["tod_cos"])]
    say(f"  moments {len(new)}; time of day changes for {len(moved)}, on {', '.join(sorted(set(moved)))}")
    say("  mean squared error, deg^2: plain average of the other dates | rival -> rival + cue")
    for label, rows in (("as written", old), ("corrected", new)):
        res, tot, rest = U.lodo(rows), np.zeros(3), np.zeros(3)
        for d, (n, a, b) in res.items():
            avg = np.mean([r["y"] for r in rows if r["date"] != d])
            line = np.array([np.mean([(r["y"] - avg) ** 2 for r in rows if r["date"] == d]), a, b])
            tot += n * line
            rest += n * line * (d != "2015-03-31")
            say(f"  {label:10s} {d}: n {n}  {line[0]:.1f} | {a:.1f} -> {b:.1f} ({100 * (b / a - 1):+.2f}%)")
        n31 = res["2015-03-31"][0]
        for name, t, n in (("pooled, criterion (c)", tot, len(rows)), ("without 2015-03-31", rest, len(rows) - n31)):
            t = t / n
            say(f"  {label:10s} {name}: {t[0]:.1f} | {t[1]:.2f} -> {t[2]:.2f} ({100 * (t[2] / t[1] - 1):+.2f}%)")


def heading(lines, i):
    """The line that names the part line i belongs to: the last one before it that is indented less."""
    depth = len(lines[i]) - len(lines[i].lstrip())
    for x in reversed(lines[:i]):
        if "bootstrap fits failed" in x:
            continue
        if x.startswith("POST HOC") or (x and len(x) - len(x.lstrip()) < depth):
            return x.strip()


def changed(title, old, new):
    assert len(old) == len(new), title
    rows = [i for i in range(len(old)) if old[i] != new[i]]
    say(f"\n{title}: {len(rows)} of {len(old)} lines change")
    last = None
    for i in rows:
        name = heading(old, i)
        if name and name != last:
            say(f"  {name}")
        last = name
        say(f"    as written | {old[i].strip()}")
        say(f"    corrected  | {new[i].strip()}")


def main():
    retag, s06 = sys.argv[1], sys.argv[2]
    out = Path(sys.argv[sys.argv.index("--out") + 1])
    say("POST HOC, 26 December 2026. The frozen result of T-1943 stands; only the clock hour is corrected here.")
    runs = {}
    for module, name in ((U, "output.txt"), (R, "check-output.txt"), (L, "latency-output.txt")):
        for on in (False, True):
            corrected(on)
            runs[name, on] = run(module, retag, s06)
        body = [x for x in runs[name, False] if x]
        assert [x for x in saved_lines(name) if x][-len(body):] == body, f"{name} is not reproduced"
    say("\n1. With the hour as written, all three programs reproduce their saved outputs.")
    say("\n2. Tag-on times of the two tags of a pair, minus the offset from the codas both recorded")
    clocks(retag)
    say("\n3. Held-out error, leave one date out (frozen scorer)")
    held_out(moments(retag, s06, False), moments(retag, s06, True))
    say("\n4. Lines that change")
    for title, name in (("Frozen scorer", "output.txt"), ("Separate recount and its post hoc checks", "check-output.txt"),
                        ("Latency script", "latency-output.txt")):
        changed(title, runs[name, False], runs[name, True])
        for x in runs[name, True]:
            if "VERDICT" in x:
                say(f"  verdict with the hour corrected | {x}")
    out.write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
