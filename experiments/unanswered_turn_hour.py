"""POST HOC correction of the known input errors in T-1943, 26 December 2026.

Nothing here decides the verdict. The plan, the scorer, the recount and their saved outputs stay as they were.
Three errors of the inputs were documented by others:
  hour     the tag-on times of 078a and 090b in the coda table are one hour early, and those of 091a and 091b as
           well (theories/current/dive-order.md). T-1943 takes the time of day from them, a part of its rival model.
  compass  one axis of a sensor of 119b has the wrong sign, so its heading is wrong (tools/s06.md). The repair is
           that of tools/s06.py, with the accelerometer blamed as there by default.
  posture  pitch, roll and heading of 090a, 090b and 091a drift during dives. Only one row of part 3 uses the repair
           of experiments/nose-axis/frame.py, the whole posture as in T-2669. That repair has weaker support: for the
           roll it failed its own checks.
This program runs the frozen scorer, the separate recount (pandas, its own code) and the latency script on the
corrected inputs and changes nothing in them:
  1. on the inputs as published each must print its saved output, or the program stops;
  2. the hour on the clock that the two tags of a pair share. It shows a difference, not which tag is wrong;
  3. the score with neither hour nor compass corrected, with each alone and with both, then three variants of both;
  4. held-out error by date, next to that of a plain average;
  5. the four ways to share out the hour inside the two pairs;
  6. every line of the three outputs that changes when hour and compass are corrected.
Only counts, coefficients, errors and clock differences are printed, no coda or click times.

Usage: python3 -I experiments/unanswered_turn_hour.py RETAG_CSV S06_DIR --out FILE
"""
import contextlib
import functools
import io
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "tools")]
import s06  # noqa: E402  (merged repairs of the movement records)
sys.path[:0] = [str(HERE / "nose-axis"), str(HERE / "compass-repair")]
from frame import put_right  # noqa: E402  (posture repair of T-2647)
del sys.path[:2]
import unanswered_turn as U  # noqa: E402  (frozen scorer)
import unanswered_turn_check as R  # noqa: E402  (separate recount)
import unanswered_turn_latency as L  # noqa: E402  (latency script, uses the recount's code)

HOUR = {"078a": 1, "090b": 1, "091a": 1, "091b": 1}  # hours to add to the tag-on time, by T-2023
SIDES = (("078a and 090b early (T-2023)", HOUR),
         ("078c late, 090b early", {**HOUR, "078a": 0, "078c": -1}),
         ("078a early, 090a late", {**HOUR, "090b": 0, "090a": -1}),
         ("078c late, 090a late", {**HOUR, "078a": 0, "078c": -1, "090b": 0, "090a": -1}))
COMPASS, MAGNETOMETER, ALL = "compass", "magnetometer", "all of s06.py"
REPAIR = {COMPASS: dict(repair=("compass",), blame="acc"), MAGNETOMETER: dict(repair=("compass",), blame="mag"),
          ALL: dict(repair=s06.ALL, blame="acc")}
POSTURE = "compass and posture"
DRIFTS = ("sw15_090a", "sw15_090b", "sw15_091a")
SAVED = HERE / "unanswered-turn"
LOAD_U, LOAD_R, LOADMAT = U.load_codas, R.codas, U.loadmat
OUT = []


def say(s=""):
    print(s, flush=True)
    OUT.append(s)


# ---------------------------------------------------------------- the changes, the hour separately for each code
def moved(hms, hours):
    hh, rest = hms.split(":", 1)
    return f"{int(hh) + hours}:{rest}"


def inputs(hours=None, posture=None):
    """From now on the three programs read these inputs. None means as published."""
    hours = hours or {}

    def scorer_codas(path, tags):
        rows, tagon = LOAD_U(path, tags)
        return rows, {t: moved(v, hours.get(t.split("_")[1], 0)) for t, v in tagon.items()}

    def recount_codas(path):
        df = LOAD_R(path)
        for tag, h in hours.items():
            hit = df.Tag == "sw" + tag
            assert hit.any(), tag
            df.loc[hit, "TagOnTime"] = df.loc[hit, "TagOnTime"].map(lambda v: moved(v, h))
        return df

    U.load_codas, R.codas = scorer_codas, recount_codas
    U.loadmat = R.loadmat = (LOADMAT if posture is None else with_posture if posture == POSTURE
                             else functools.partial(s06.loadmat, **REPAIR[posture]))


def with_posture(path, **options):
    """A record with the compass repaired and, on three tags, the whole posture put right."""
    m, tag = s06.loadmat(path, **REPAIR[COMPASS]), Path(path).name[:9]
    if tag in DRIFTS:
        new = put_right(m, tag, whole=True)
        m.update({k: new[k].reshape(np.shape(m[k])) for k in ("pitch", "roll", "head", "Aw", "Mw")})
    return {k: np.squeeze(v)[()] if hasattr(v, "shape") else v for k, v in m.items()}


DONE = {}


def run(module, retag, s06_dir, hours=None, posture=None):
    """The lines that a program prints on these inputs. Each case is run once."""
    key = module.__name__, tuple(sorted((hours or {}).items())), posture
    if key not in DONE:
        inputs(hours, posture)
        buf, argv = io.StringIO(), sys.argv
        sys.argv = [module.__name__, retag, s06_dir]
        try:
            with contextlib.redirect_stdout(buf):
                module.main()
        finally:
            sys.argv = argv
        DONE[key] = buf.getvalue().splitlines()
    return DONE[key]


def saved_lines(name):
    lines = (SAVED / name).read_text().splitlines()
    assert lines[0].startswith("$ python3 -I ")
    return lines


# ---------------------------------------------------------------- parts
def seconds(hms):
    hh, mm, ss = map(int, hms.split(":"))
    return hh * 3600 + mm * 60 + ss


def tag_names():
    return {"sw" + t.split("_")[1]: t for a, b, _, _ in U.PAIRS for t in (a, b)}


def clocks(retag):
    inputs()
    codas, tagon = U.load_codas(retag, tag_names())
    inputs(HOUR)
    fixed = U.load_codas(retag, tag_names())[1]
    for a, b, pub, date in U.PAIRS:
        off = U.estimate_offset(codas[a], codas[b], pub)[0]
        diff = [round(seconds(t[a]) - seconds(t[b]) - off) for t in (tagon, fixed)]
        say(f"  {date} {a} against {b}: {diff[0]:+d} s as written, {diff[1]:+d} s corrected")
    say("  The codas show an hour between the tags of two pairs, not which tag is wrong. That 078a and 090b are the")
    say("  early ones, and that 091a and 091b are both early, rests on the photographs of T-2023.")


def moments(retag, s06_dir):
    codas, tagon = U.load_codas(retag, tag_names())
    prh = {t: U.load_prh(s06_dir, t) for t in sorted(tag_names().values())}
    offsets = {(a, b): U.estimate_offset(codas[a], codas[b], pub)[0] for a, b, pub, _ in U.PAIRS}
    return U.build(codas, tagon, prh, offsets)


def pick(lines, start):
    return [x.strip() for x in lines if x.strip().startswith(start)]


def score(retag, s06_dir, hours, posture):
    """What the frozen scorer prints about its own rule: F, D, errors, criteria, verdict."""
    lines = run(U, retag, s06_dir, hours, posture)
    crit = pick(lines, "Pass rule:")[0].split(":", 1)[1]
    return dict(all=pick(lines, "all dates:")[0].split("; ", 1)[1], n=pick(lines, "all dates:")[0].split(";")[0][11:],
                raw=[pick(lines, w)[0] for w in ("unanswered:", "answered:")], pooled=pick(lines, "pooled:")[0],
                met=[k for k in "abcd" if f"'{k}': True" in crit], verdict=pick(lines, "VERDICT:")[0])


def met(r):
    return f"criteria met {', '.join('(' + k + ')' for k in r['met']) or 'none'}; {r['verdict']}"


def combinations(retag, s06_dir):
    for label, hours, posture, recount in (
            ("neither corrected", None, None, True), ("hour only", HOUR, None, True), ("compass only", None, COMPASS, True),
            ("hour and compass", HOUR, COMPASS, True), ("hour and compass, magnetometer blamed", HOUR, MAGNETOMETER, False),
            ("hour and all repairs of tools/s06.py", HOUR, ALL, False), ("hour, compass and posture", HOUR, POSTURE, True)):
        r = score(retag, s06_dir, hours, posture)
        say(f"  {label}: {r['n']}; {met(r)}")
        say(f"    scorer  | {r['all']}; held-out error {r['pooled']}")
        say(f"    scorer  | raw mean turn, deg: {'; '.join(r['raw'])}")
        if recount:
            x = [y[8:] for y in run(R, retag, s06_dir, hours, posture) if y.startswith("RECOUNT ")]
            for start in ("F", "pooled", "criteria"):
                say(f"    recount | {next(y for y in x if y.startswith(start))}")


def held_out(retag, s06_dir):
    say("  mean squared error, deg^2: plain average of the other dates | rival -> rival + cue (times the average)")
    first = None
    for label, hours, posture in (("neither", None, None), ("hour", HOUR, None), ("compass", None, COMPASS), ("both", HOUR, COMPASS)):
        inputs(hours, posture)
        rows = moments(retag, s06_dir)
        first = first or rows
        day = [(x["tod_sin"], x["tod_cos"]) != (y["tod_sin"], y["tod_cos"]) for x, y in zip(first, rows)]
        assert len(first) == len(rows) and all(x["unanswered"] == y["unanswered"] and x["tA"] == y["tA"] for x, y in zip(first, rows))
        head = [abs(x["y"] - y["y"]) > 1e-6 for x, y in zip(first, rows)]
        say(f"  {label}: {len(rows)} moments, {sum(r['unanswered'] for r in rows)} unanswered; other time of day for {sum(day)}"
            f"{names(rows, day)}, other outcome for {sum(head)}{names(rows, head)}")
        tot, rest, n31 = np.zeros(3), np.zeros(3), 0
        for d, (n, a, b) in U.lodo(rows).items():
            avg = np.mean([r["y"] for r in rows if r["date"] != d])
            line = np.array([np.mean([(r["y"] - avg) ** 2 for r in rows if r["date"] == d]), a, b])
            tot += n * line
            if d == "2015-03-31":
                n31 = n
            else:
                rest += n * line
            errors(f"{d}, n {n}", line)
        errors("pooled, criterion (c)", tot / len(rows))
        errors("without 2015-03-31", rest / (len(rows) - n31))


def names(rows, hit):
    tags = sorted({r["B"].split("_")[1] for r, h in zip(rows, hit) if h})
    return f" ({', '.join(tags)})" if tags else ""


def errors(label, x):
    say(f"    {label}: {x[0]:.1f} | {x[1]:.1f} -> {x[2]:.1f} ({100 * (x[2] / x[1] - 1):+.2f}%), {x[1] / x[0]:.1f} and {x[2] / x[0]:.1f} times")


def sides(retag, s06_dir):
    for label, hours in SIDES:
        for name, posture in (("compass as published", None), ("compass corrected", COMPASS)):
            r = score(retag, s06_dir, hours, posture)
            say(f"  {label}, {name}: {r['all'].split(';')[0]}; {r['pooled']}; {met(r)}")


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
        say(f"    published | {old[i].strip()}")
        say(f"    corrected | {new[i].strip()}")


def main():
    retag, s06_dir = sys.argv[1], sys.argv[2]
    out = Path(sys.argv[sys.argv.index("--out") + 1])
    say("POST HOC, 26 December 2026. The frozen result of T-1943 stands. Known errors of its inputs are corrected here.")
    programs = ((U, "output.txt", "Frozen scorer"), (R, "check-output.txt", "Separate recount and its post hoc checks"),
                (L, "latency-output.txt", "Latency script"))
    for module, name, _ in programs:
        body = [x for x in run(module, retag, s06_dir) if x]
        assert [x for x in saved_lines(name) if x][-len(body):] == body, f"{name} is not reproduced"
    say("\n1. On the inputs as published, all three programs reproduce their saved outputs.")
    say("\n2. Tag-on times of the two tags of a pair, minus the offset from the codas both recorded")
    clocks(retag)
    say("\n3. The planned score with neither hour nor compass corrected, with each alone and with both, then variants")
    combinations(retag, s06_dir)
    say("\n4. Held-out error by date, leave one date out (frozen scorer)")
    held_out(retag, s06_dir)
    say("\n5. The four ways to share out the hour inside the 078 and 090 pairs (frozen scorer)")
    sides(retag, s06_dir)
    say("\n6. Lines that change when hour and compass are corrected. Lines not shown are the same")
    for module, _, title in programs:
        changed(title, run(module, retag, s06_dir), run(module, retag, s06_dir, HOUR, COMPASS))
    out.write_text("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
