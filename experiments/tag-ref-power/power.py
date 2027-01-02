"""How often Rf finds a planted silence when its strangers are placed by another world.

The rules are in experiments/tag-ref-power/plan.md. This file imports the bench and the
programs of T-5632, T-5690 and the mismatched-reference bench and calls their functions.
It does not copy their bodies and does not change them.

    python3 -I experiments/tag-ref-power/test_power.py
    python3 -I experiments/tag-ref-power/power.py --smoke N DIR [--jobs K]
    python3 -I experiments/tag-ref-power/power.py --jobs K

One study is a function of its seed. checks.txt and power.txt do not depend on the number
of workers. A failed check removes power.txt.
"""

import os

# Before numpy. The imported programs set the same limits, which is too late if numpy is
# already loaded.
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for _folder in (
    ROOT / "tools",
    ROOT / "experiments" / "tag-onset-bench",
    ROOT / "experiments" / "tag-bench-runs",
    ROOT / "experiments" / "tag-world-between",
    ROOT / "experiments" / "tag-ref-mismatch",
):
    sys.path.insert(0, str(_folder))

import between  # noqa: E402
import mismatch  # noqa: E402
import paired  # noqa: E402
import runs  # noqa: E402
import tag_onset_bench as tb  # noqa: E402

HERE = Path(__file__).resolve().parent
CHECKS_TXT = HERE / "checks.txt"
POWER_TXT = HERE / "power.txt"

RATE = 0.05
KIND = "buzz"
SHARES = (0.2, 0.5)
SIZES = (7, 29)
NEW_WORLDS = ("L50a", "L50b", "L75a", "L75b")
CUE_WORLDS = ("W0",) + NEW_WORLDS + ("W1",)
HUNT = "W1"
CLOCK = "W0"
NEW_BASE = 764000
HEADLINE = (0.2, 7)
PAIRS = 40
NOT_POWER = "null too generous: not power"

# Rf, nominal05 of 1,000, gap=none, in experiments/tag-bench-plants/plant.txt of #5645.
# That file is not on this branch. The plan has the same table with the line numbers.
PUBLISHED = {
    ("W0", 0.2, 7): 384,
    ("W0", 0.2, 29): 944,
    ("W1", 0.2, 7): 683,
    ("W1", 0.2, 29): 1000,
    ("W0", 0.5, 7): 839,
    ("W0", 0.5, 29): 1000,
    ("W1", 0.5, 7): 994,
    ("W1", 0.5, 29): 1000,
}


def refs_of(cue):
    """Reference worlds of one cue world: matched, hunt number, clock. A repeat is one cell."""
    out = [cue]
    for ref in (HUNT, CLOCK):
        if ref not in out:
            out.append(ref)
    return tuple(out)


def role_of(cue, ref):
    """What a reference is for this cue world. At an end of the scale one cell has two roles."""
    roles = []
    if ref == cue:
        roles.append("matched")
    if ref == HUNT:
        roles.append("hunt-number")
    if ref == CLOCK:
        roles.append("clock")
    return "+".join(roles)


def base_of(cue, share, size):
    """First seed of a group. W0 and W1 keep the published plants."""
    if cue in NEW_WORLDS:
        n = 4 * NEW_WORLDS.index(cue) + 2 * SHARES.index(share) + SIZES.index(size)
        return NEW_BASE + runs.PLANT_N * n
    return runs.PLANT_BASE[(share, cue, size)]


def make_group(cue, share, size, refs):
    return {
        "world": cue,
        "refs": tuple(refs),
        "size": size,
        "share": share,
        "how": "silence",
        "gap": None,
        "cue": KIND,
        "exposure": False,
        "busy": False,
        "base": base_of(cue, share, size),
        "count": runs.PLANT_N,
        "n_sets": runs.SETS,
    }


def groups():
    """The 24 groups: one cue world, share and size, read under each of its references."""
    return [
        make_group(cue, share, size, refs_of(cue))
        for cue in CUE_WORLDS
        for share in SHARES
        for size in SIZES
    ]


def published_groups():
    """The eight published cells, matched reference only."""
    return [make_group(cue, share, size, (cue,)) for (cue, share, size) in PUBLISHED]


def specs_of(group):
    out = []
    for i in range(group["count"]):
        spec = {key: value for key, value in group.items() if key not in ("base", "count")}
        spec["seed"] = group["base"] + i
        out.append(spec)
    return out


# ---------------------------------------------------------------- one study


def point_at(rows, data, spec, ref):
    """Take the reference strangers' cue lists from world `ref`. Nothing else moves.

    On a planted study alt_mean is None, so Rf scores row.alt_cues on the planted record.
    A mean made before the plant must not be there.
    """
    for row in rows:
        if row.alt_mean is not None:
            raise RuntimeError("a planted row carries means made before the plant")
        row.alt_cues = [
            data["cache"][(row.name, other, ref, spec["cue"], spec["exposure"])]
            for other in data["pool"][row.name]
        ]
    return rows


def build_once(data, spec):
    """The bench's planted study of the cue world. Its record and cues are made read-only."""
    rows = tb.build_study(data, spec)
    for row in rows:
        for arr in (row.buzz, row.click, row.cues):
            arr.flags.writeable = False
    return rows


def differing(first, other):
    """Names of what differs between two scorings of a study, the two p values of Rf apart.

    Returns the names and how many comparisons were looked at.
    """
    names = []
    looked = 0
    for score in ("buzz", "click"):
        for comp in runs.ORDER:
            a, b = first[score][comp], other[score][comp]
            if comp == "Rf":
                a = {key: value for key, value in a.items() if key not in ("plan", "rank")}
                b = {key: value for key, value in b.items() if key not in ("plan", "rank")}
            else:
                looked += 1
            if a != b:
                names.append(f"{score}:{comp}")
    return names, looked


def one_study(spec):
    """Build and plant once, then score the same rows once for each reference world."""
    data = tb.ensure()
    rows = build_once(data, spec)
    first = None
    plan, rank, differs = {}, {}, []
    looked = 0
    for ref in spec["refs"]:
        scored = runs.score_study(point_at(rows, data, spec, ref), spec["seed"], spec["n_sets"])
        rf = scored[KIND]["Rf"]
        plan[ref] = rf["plan"]
        rank[ref] = rf["rank"]
        if first is None:
            first = scored
        else:
            names, n = differing(first, scored)
            differs.extend(f"{ref}:{name}" for name in names)
            looked += n
    return {
        "seed": spec["seed"],
        "plan": plan,
        "rank": rank,
        "mean": first[KIND]["Rf"]["mean"],
        "differs": differs,
        "looked": looked,
    }


def run_group(group, jobs):
    """Payloads of one group in seed order. T-5632's pool is used, with this file's study."""
    saved = runs.one_study
    saved_band = tb.band_p
    runs.one_study = one_study
    try:
        payloads = runs.run_list(specs_of(group), jobs)
    finally:
        runs.one_study = saved
        tb.band_p = saved_band
    return sorted(payloads, key=lambda payload: payload["seed"])


# ---------------------------------------------------------------- counts


def flags(payloads, ref):
    """Found or not, study by study: the nearer-side p of Rf at .05."""
    return [runs._hits([payload["rank"][ref]], RATE) == 1 for payload in payloads]


def count_found(payloads, ref):
    return sum(flags(payloads, ref))


def split(payloads, ref, matched):
    """(found under both, under ref only, under matched only)."""
    both = more = fewer = 0
    for a, b in zip(flags(payloads, ref), flags(payloads, matched)):
        both += a and b
        more += a and not b
        fewer += b and not a
    return both, more, fewer


def pair_word(more, fewer):
    """The word of a pair, and the exact two-sided binomial p of the split."""
    p = paired.split_p(more, fewer)
    if p > RATE:
        return "not-told-apart", p
    return ("more" if more > fewer else "fewer"), p


def parse_mismatch(text):
    """Nearer-side Rf counts of 2,000, by (cue world, reference world, size)."""
    out = {}
    key = None
    for line in text.splitlines():
        if line.startswith("CELL "):
            parts = dict(piece.split("=", 1) for piece in line.split() if "=" in piece)
            key = (parts["cue"], parts["ref"], int(parts["size"]))
        elif line.startswith("READ "):
            break
        elif key is not None and line.startswith("Rf "):
            out[key] = int(line.split()[1].split("/")[0])
            key = None
    return out


def load_nulls(runs_text=None, between_text=None, mismatch_text=None):
    """The published null count of every cue world, reference and size that is read here."""
    runs_pub = between.parse_published(runs_text or mismatch.RUNS_TXT.read_text())
    between_pub = mismatch.parse_between_deciding(between_text or mismatch.BETWEEN_TXT.read_text())
    mismatch_pub = parse_mismatch(mismatch_text or mismatch.MISMATCH_TXT.read_text())
    out = {}
    for cue in CUE_WORLDS:
        for ref in refs_of(cue):
            for size in SIZES:
                if ref != cue:
                    k = mismatch_pub.get((cue, ref, size))
                elif cue in NEW_WORLDS:
                    k = between_pub.get((cue, size, KIND, "Rf"))
                else:
                    rec = runs_pub.get((cue, size, KIND, "Rf"))
                    k = None if rec is None else between.deciding_count(rec)
                if k is None:
                    raise SystemExit(f"no published null count for {cue} {ref} {size}")
                out[(cue, ref, size)] = k
    return out


def power_mark(null_count):
    """A found share is power only where the null of the same cell is not too generous."""
    if between.word_of(null_count, runs.NULL_N) == "too-generous":
        return NOT_POWER
    return "power"


# ---------------------------------------------------------------- checks


def _label(group):
    return f"cue={group['world']} share={group['share']:.1f} size={group['size']}"


def check_a(group, payloads):
    """The matched count of a published cell against the plan's table."""
    want = PUBLISHED[(group["world"], group["share"], group["size"])]
    got = count_found(payloads, group["world"])
    ok = got == want and len(payloads) == group["count"]
    return ok, f"CHECK A {_label(group)} Rf {got}/{want} {'PASS' if ok else 'FAIL'}"


def check_b(group, payloads):
    """Every study is there, and nothing but the two p values of Rf depends on the reference."""
    seeds = [payload["seed"] for payload in payloads]
    complete = seeds == list(range(group["base"], group["base"] + group["count"]))
    looked = sum(payload["looked"] for payload in payloads)
    expected = 2 * (len(runs.ORDER) - 1) * (len(group["refs"]) - 1) * group["count"]
    bad = [(payload["seed"], name) for payload in payloads for name in payload["differs"]]
    ok = complete and looked == expected and not bad
    line = (
        f"CHECK B {_label(group)} refs={','.join(group['refs'])} studies={len(payloads)} "
        f"compared={looked}/{expected} differ={len(bad)} {'PASS' if ok else 'FAIL'}"
    )
    if bad:
        line += f" first seed={bad[0][0]} {bad[0][1]}"
    return ok, line


# ---------------------------------------------------------------- the reading


def _mean_score(payloads):
    kept = [payload["mean"] for payload in payloads if payload["mean"] is not None]
    return f"{sum(kept) / len(kept):+.6f}" if kept else "missing"


def pair_line(group, payloads, ref, nulls):
    cue = group["world"]
    both, more, fewer = split(payloads, ref, cue)
    word, p = pair_word(more, fewer)
    strict = " marked-at-.05/40" if p <= RATE / PAIRS else ""
    return (
        f"PAIR {_label(group)} ref={ref} role={role_of(cue, ref)} "
        f"found={both + more} matched={both + fewer} of={len(payloads)} diff={more - fewer:+d} "
        f"both={both} more={more} fewer={fewer} p={p:.6f} {word}{strict} "
        f"[{power_mark(nulls[(cue, ref, group['size'])])}]"
    )


def format_group(group, payloads, nulls):
    """One line per reference, then one line per reference that is not the matched one."""
    cue, size, n = group["world"], group["size"], len(payloads)
    last = group["base"] + group["count"] - 1
    lines = [
        f"GROUP {_label(group)} how=silence gap=none studies={n} sets={group['n_sets']} "
        f"seeds={group['base']}-{last} mean={_mean_score(payloads)}"
    ]
    for ref in group["refs"]:
        k = count_found(payloads, ref)
        lo, hi = tb.wilson(k, n)
        null = nulls[(cue, ref, size)]
        lines.append(
            f"CELL {_label(group)} ref={ref} role={role_of(cue, ref)} found={k}/{n} "
            f"{100 * k / n:.1f}% Wilson {100 * lo:.2f}-{100 * hi:.2f} "
            f"null={null}/{runs.NULL_N} {between.word_of(null, runs.NULL_N)} [{power_mark(null)}]"
        )
    for ref in group["refs"][1:]:
        lines.append(pair_line(group, payloads, ref, nulls))
    return lines


def format_headline(done, nulls):
    """Size 7, share 0.2, the four worlds between, then whether the two draws of a level agree."""
    lines = []
    words = {}
    for group, payloads in done:
        cue = group["world"]
        if (group["share"], group["size"]) != HEADLINE or cue not in NEW_WORLDS:
            continue
        for ref in (HUNT, CLOCK):
            _both, more, fewer = split(payloads, ref, cue)
            words[(ref, cue)] = pair_word(more, fewer)[0]
            lines.append("HEADLINE " + pair_line(group, payloads, ref, nulls).split(" ", 1)[1])
    for ref in (HUNT, CLOCK):
        for level in (50, 75):
            a, b = words[(ref, f"L{level}a")], words[(ref, f"L{level}b")]
            word = a if a == b else "the draws disagree"
            lines.append(f"LEVEL {level} ref={ref} a={a} b={b}: {word}")
    return lines


# ---------------------------------------------------------------- commands


def _write(path, lines):
    path.write_text("\n".join(lines) + "\n")


def _load_data():
    between.install_worlds(tb.ensure())


def cmd_smoke(n, directory, jobs, runner=None):
    """The first n studies of every cell. A test that the program runs, not a count of a cell."""
    if not 1 <= n <= runs.PLANT_N:
        raise SystemExit(f"smoke N lies from 1 to {runs.PLANT_N}")
    if runner is None:
        _load_data()
    lines = ["tag-ref-power smoke", f"The first {n} studies of each cell. Not a count of a cell."]
    times = []
    failed = False
    for group in groups():
        short = dict(group, count=n)
        started = time.perf_counter()
        payloads = (runner or run_group)(short, jobs)
        times.append(f"{_label(group)} refs={len(group['refs'])} jobs={jobs} wall_s={time.perf_counter() - started:.3f}")
        ok, line = check_b(short, payloads)
        failed = failed or not ok
        lines.append(line)
        for ref in group["refs"]:
            lines.append(f"SMOKE {_label(group)} ref={ref} found={count_found(payloads, ref)}/{n}")
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    _write(directory / "smoke.txt", lines)
    _write(directory / "time.txt", times)
    print("\n".join(lines), flush=True)
    return 2 if failed else 0


def cmd_full(jobs, runner=None, nulls=None, checks_path=None, result_path=None):
    checks_path = CHECKS_TXT if checks_path is None else Path(checks_path)
    result_path = POWER_TXT if result_path is None else Path(result_path)
    # An older result must not survive a run that stops, also one that stops by an exception.
    result_path.unlink(missing_ok=True)
    nulls = load_nulls() if nulls is None else nulls
    if runner is None:
        _load_data()
    run = runner or run_group
    checks = ["tag-ref-power checks"]

    def step(check, group, payloads):
        ok, line = check(group, payloads)
        checks.append(line)
        print(line, flush=True)
        if not ok:
            checks.append("STOP a check failed; no later group was run and there is no power.txt")
        _write(checks_path, checks)
        return ok

    for group in published_groups():
        if not step(check_a, group, run(group, jobs)):
            return 2
    done = []
    for group in groups():
        payloads = run(group, jobs)
        if not step(check_b, group, payloads):
            return 2
        done.append((group, payloads))

    body = ["tag-ref-power", "CHECK A PASS", "CHECK B PASS"]
    for group, payloads in done:
        body.extend(format_group(group, payloads, nulls))
    body.extend(format_headline(done, nulls))
    _write(result_path, body)
    print("\n".join(body), flush=True)
    return 0


USAGE = "usage: power.py --smoke N DIR [--jobs K] | power.py --jobs K"


def main(argv):
    """`--jobs` or `--smoke` has to be given, so a bare call never starts the full run."""
    jobs = None
    smoke = None
    rest = list(argv)
    try:
        while rest:
            word = rest.pop(0)
            if word == "--jobs":
                jobs = int(rest.pop(0))
            elif word == "--smoke":
                smoke = (int(rest.pop(0)), rest.pop(0))
            else:
                raise SystemExit(USAGE)
    except (IndexError, ValueError):
        raise SystemExit(USAGE) from None
    if (jobs is None and smoke is None) or (jobs is not None and jobs < 1):
        raise SystemExit(USAGE)
    if smoke is not None:
        return cmd_smoke(smoke[0], smoke[1], jobs or 1)
    return cmd_full(jobs)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
