"""Where a real pair of tags sits between the bench's two worlds.

    python3 -I experiments/tag-pair-worlds/pairs.py census
    python3 -I experiments/tag-pair-worlds/pairs.py measure

The rules are in experiments/tag-pair-worlds/plan.md. census prints no share
and no position. measure writes pairs.txt. Tests use made-up records only.
"""

import csv
import gzip
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import tools.tag_onset_bench as bench

MIN_SHARED = 3600.0
MIN_KEPT = 20
SHIFT_STEP = 600
SHIFT_MIN = 1800
DENOM_MIN = 0.05
CLOCK_SHIFT = 300
WINDOW = bench.WINDOW

# One whale wearing two tags. Printed and left out of every summary.
ONE_WHALE = (
    (("sw19_248a", "sw19_248b"), "theories/failed/two-tags.md:11-13"),
    (("sw19_250a", "sw19_250b"), "theories/failed/two-tags.md:11-13"),
    (("sw19_253a", "sw19_253b"), "theories/failed/buzz-cap.md:106-108"),
    (("sw19_255a", "sw19_255b"), "theories/failed/buzz-cap.md:106-108"),
    (("sw19_253b", "sw19_253c"), "experiments/no-catch-no-stay/amendment.md:37"),
)

ATTACHMENT = frozenset({
    "sw05_199a", "sw05_199b", "sw05_199c", "sw17_182a", "sw17_186b",
})
MINUTES_APART = frozenset({
    "sw19_241a", "sw19_241b", "sw19_244a", "sw19_245a", "sw19_250a", "sw19_250b",
    "sw19_254a", "sw19_255b", "sw19_255c", "sw19_255d", "sw19_259a", "sw19_259b",
    "sw05_199a", "sw05_199b", "sw05_199c", "sw17_182a", "sw17_182b",
    "sw17_186a", "sw17_186b",
})
BASELINE_SONAR = frozenset({
    "sw05_199a", "sw05_199b", "sw05_199c", "sw17_182a",
    "sw19_244a", "sw19_250b", "sw19_255b", "sw19_255c",
})

CENSUS_KEYS = (
    "rows", "rc", "buzz", "tags", "ge50", "dates", "years", "hours", "hmin", "hmax",
    "pairs", "components", "qualifying", "hunts", "buzz_in", "buzz_out",
)
OUT = ROOT / "experiments" / "tag-pair-worlds" / "pairs.txt"

T5655 = (
    "T-5655 Rf, nominal p <= .05, a planted silence, of 1000 made-up studies",
    "one cue in ten, 7 encounters: W0 141, W1 291",
    "one cue in five, 7 encounters: W0 384, W1 683",
    "one cue in five, 10 encounters: W0 479, W1 830",
    "one cue in two, 7 encounters: W0 839, W1 994",
    "the bar on that page was 800 of 1000",
)


def fmt(value):
    return f"{value:.6f}"


def fmt_s(value):
    return f"{value:.3f}"


def text(lines):
    return "\n".join(lines) + "\n"


def one_whale_page(a, b):
    pair = frozenset((a, b))
    for (left, right), page in ONE_WHALE:
        if pair == frozenset((left, right)):
            return page
    return None


def pair_marks(a, b, shared, kept_a, kept_b):
    """Marks for an unordered pair. few names each tag under 20 kept buzzes."""
    marks = []
    page = one_whale_page(a, b)
    if page is not None:
        marks.append("one-whale:" + page)
    if shared < MIN_SHARED:
        marks.append("too-short")
    few = [name for name, n in ((a, kept_a), (b, kept_b)) if n < MIN_KEPT]
    if few:
        marks.append("few:" + ",".join(few))
    if a in ATTACHMENT or b in ATTACHMENT:
        marks.append("clock-fault:norway-attachment")
    if a in MINUTES_APART and b in MINUTES_APART:
        marks.append("clock-fault:norway-minutes-apart")
    if a in BASELINE_SONAR or b in BASELINE_SONAR:
        marks.append("exposure-before-cut")
    return marks


def grid_of(start, end):
    """Integer seconds from isec(start) through isec(end), inclusive."""
    g0 = bench.isec(start)
    g1 = bench.isec(end)
    return g0, g1, g1 - g0 + 1


def kept_seconds(events, start, end, g0, g1, strict_end):
    """Buzz integer seconds whose 120 s window lies on this grid.

    strict_end: the raw end is a cut, so the buzz must start strictly before it
    and the last grid second is the bench's floor(cut - 1e-9).
    """
    last = int(bench.math.floor(end - 1e-9)) if strict_end else g1
    out = []
    for raw, second, _hunt in events:
        if raw < start:
            continue
        if strict_end:
            if raw >= end:
                continue
        elif raw > end:
            continue
        if g0 + WINDOW <= second <= last - WINDOW:
            out.append(second)
    return out, last


def count_inside(seconds, listener):
    """How many integer seconds fall on a hunt of listener. Off the grid counts as out."""
    n = 0
    index = listener.hunt_index
    g0 = listener.g0
    length = listener.length
    for second in seconds:
        idx = second - g0
        if 0 <= idx < length and index[idx] >= 0:
            n += 1
    return n


def hunt_share(seconds, listener):
    """Share of integer seconds on a hunt of listener, and the count."""
    total = len(seconds)
    if total == 0:
        return None, 0
    return count_inside(seconds, listener) / total, total


def shift_offsets(n):
    """Distinct circle shifts of 600 s whose shorter way to 0 is at least 1800 s.

    Multiples smaller than the circle, forward and backward: less than one turn each way.
    The plan does not say how far the multiples go. With every turn the set would be all
    multiples of gcd(600, n); recount.py prints that count beside this one.
    """
    if n <= 0:
        return []
    offsets = set()
    step = SHIFT_STEP
    while step < n:
        # A multiple of 600 s forward, and the same multiple backward, which is n - step.
        for value in (step, n - step):
            if min(value, n - value) >= SHIFT_MIN:
                offsets.add(value)
        step += SHIFT_STEP
    return sorted(offsets)


def shift_summary(seconds, listener, g0, n):
    """Shares after moving the kept seconds together around the shared grid."""
    offsets = shift_offsets(n)
    total = len(seconds)
    if total == 0 or not offsets:
        return {"n": len(offsets), "mean": None, "lo": None, "hi": None, "n_ge": None}
    real = count_inside(seconds, listener)
    shares = []
    n_ge = 0
    for step in offsets:
        moved = [g0 + (second - g0 + step) % n for second in seconds]
        got = count_inside(moved, listener)
        shares.append(got / total)
        if got >= real:
            n_ge += 1
    return {
        "n": len(offsets),
        "mean": sum(shares) / len(shares),
        "lo": min(shares),
        "hi": max(shares),
        "n_ge": n_ge,
    }


def placed_share(stranger, listener, mapping):
    """Share of the bench's placed buzz cues that land on a hunt of listener."""
    idx = bench.cue_indices(stranger, listener, mapping, "buzz")
    total = int(len(idx))
    if total == 0:
        return None, 0
    index = listener.hunt_index
    got = sum(1 for i in idx if index[int(i)] >= 0)
    return got / total, total


def world_summary(listener, stranger_names, tags):
    """W0 mean and range, and the W1 value, over strangers that place a cue."""
    w0 = []
    w1 = []
    skip0 = skip1 = 0
    for name in stranger_names:
        other = tags[name]
        s0, n0 = placed_share(other, listener, "W0")
        s1, n1 = placed_share(other, listener, "W1")
        if n0 == 0:
            skip0 += 1
        else:
            w0.append(s0)
        if n1 == 0:
            skip1 += 1
        else:
            w1.append(s1)
    out = {
        "n": len(stranger_names),
        "skip0": skip0,
        "skip1": skip1,
        "w0_mean": None,
        "w0_lo": None,
        "w0_hi": None,
        "w1": None,
        "w1_not_1": None,
    }
    if w0:
        out["w0_mean"] = sum(w0) / len(w0)
        out["w0_lo"] = min(w0)
        out["w0_hi"] = max(w0)
    if w1:
        out["w1"] = sum(w1) / len(w1)
        out["w1_not_1"] = sum(1 for value in w1 if value < 1.0 - 1e-12)
    return out


def position(share, w0, w1):
    """0 is the clock world, 1 is hunts locked by number. None if undefined."""
    if share is None or w0 is None or w1 is None:
        return None
    den = w1 - w0
    if den < DENOM_MIN:
        return None
    return (share - w0) / den


def denominator(w0, w1):
    if w0 is None or w1 is None:
        return None
    return w1 - w0


def qualifies(one_whale, too_short, n_caller, pos):
    """An ordered pair enters an encounter mean only when all four hold."""
    return (not one_whale) and (not too_short) and n_caller >= MIN_KEPT and pos is not None


def median(values):
    xs = sorted(values)
    n = len(xs)
    if n == 0:
        return None
    if n % 2 == 1:
        return xs[n // 2]
    return (xs[n // 2 - 1] + xs[n // 2]) / 2.0


def reading_of(by_encounter):
    """The fixed reading, the median, and each leave-one-out median."""
    names = sorted(by_encounter)
    values = [by_encounter[name] for name in names]
    med = median(values)
    left = []
    for name in names:
        rest = [by_encounter[other] for other in names if other != name]
        left.append((name, median(rest)))
    if len(values) < 2 or med is None:
        label = "between, not settled by these encounters"
    elif med < 0.5 and all(value is not None and value < 0.5 for _name, value in left):
        label = "Nearer the clock world"
    elif med > 0.5 and all(value is not None and value > 0.5 for _name, value in left):
        label = "nearer hunts locked by number"
    else:
        label = "between, not settled by these encounters"
    return label, med, left


def above_range(share, w0_hi):
    return share is not None and w0_hi is not None and share > w0_hi


def shifts_under_five(n_ge, n_shifts):
    """Fewer than 5% of shifts at or above the real share. No shifts: not counted."""
    if n_shifts is None or n_shifts <= 0 or n_ge is None:
        return False
    return n_ge / n_shifts < 0.05


def hunts_touching(tag, start, end):
    return sum(1 for hs, he in tag.hunts if hs < end and start < he)


def record_ends(tags):
    """Raw (t0, t1) from the audit file. Tag keeps t0 and isec(t1), not t1."""
    audit = bench.EXTRACT / "s2648r_audit_rc_buzz.csv.gz"
    ends = {}
    with gzip.open(audit, "rt", newline="") as handle:
        for row in csv.DictReader(handle):
            name = row["ind"]
            start = float(row["GMTtime"])
            stop = start + float(row["duration"])
            if name not in ends:
                ends[name] = (start, stop)
            else:
                lo, hi = ends[name]
                ends[name] = (min(lo, start), max(hi, stop))
    for name, tag in tags.items():
        t0, t1 = ends[name]
        if t0 != tag.t0 or bench.isec(t1) != tag.g1:
            raise SystemExit("span does not match the bench for " + name)
    return ends


def overlapping_pairs(ends):
    names = sorted(ends)
    pairs = []
    for i, left in enumerate(names):
        a0, a1 = ends[left]
        for right in names[i + 1:]:
            b0, b1 = ends[right]
            if a0 < b1 and b0 < a1:
                pairs.append((left, right))
    return pairs


def listener_of(data):
    owner = {}
    for _t0, listener, members in data["encounters"]:
        for name in members:
            owner[name] = listener
    return owner


def format_header(census):
    parts = ["census"]
    for key in CENSUS_KEYS:
        value = census[key]
        if isinstance(value, float):
            parts.append(f"{key}={value:.2f}")
        else:
            parts.append(f"{key}={value}")
    return " ".join(parts)


def format_pair(a, b, encounter, shared, hunts_a, hunts_b, kept_a, kept_b, marks):
    shown = ",".join(marks) if marks else "none"
    return (
        f"pair {a} {b} encounter={encounter} shared_s={fmt_s(shared)} "
        f"hunts={hunts_a},{hunts_b} kept={kept_a},{kept_b} marks={shown}"
    )


def _events_of(tag):
    return list(tag.events)


def census_lines(census, tags, ends, owner):
    """Pair lines and the extract check. Does not compute a share or a position."""
    lines = [format_header(census)]
    for a, b in overlapping_pairs(ends):
        a0, a1 = ends[a]
        b0, b1 = ends[b]
        start = a0 if a0 > b0 else b0
        end = a1 if a1 < b1 else b1
        g0, g1, _n = grid_of(start, end)
        kept_a, _last = kept_seconds(_events_of(tags[a]), start, end, g0, g1, False)
        kept_b, _last = kept_seconds(_events_of(tags[b]), start, end, g0, g1, False)
        marks = pair_marks(a, b, end - start, len(kept_a), len(kept_b))
        lines.append(format_pair(
            a, b, owner.get(a, "none"), end - start,
            hunts_touching(tags[a], start, end), hunts_touching(tags[b], start, end),
            len(kept_a), len(kept_b), marks,
        ))
    return lines


def prefix_of(start, end, cut_a, cut_b):
    """Shared time before the first exposure of either tag.

    Returns raw end, whether that end is a cut, and whether the raw length
    is at least 3600 s.
    """
    hi = end
    binding = False
    for cut in (cut_a, cut_b):
        if cut is None:
            continue
        if cut < hi:
            hi = cut
            binding = True
        elif cut == hi:
            binding = True
    return hi, binding, (hi - start) >= MIN_SHARED


def _move_events(events, delta):
    return [(raw + delta, second + delta, hunt) for raw, second, hunt in events]


def _ordered(caller_events, listener, start, end, strict_end):
    g0, g1, n = grid_of(start, end)
    if strict_end:
        g1 = int(bench.math.floor(end - 1e-9))
        n = g1 - g0 + 1
    seconds, _last = kept_seconds(caller_events, start, end, g0, g1, strict_end)
    share, total = hunt_share(seconds, listener)
    shifts = shift_summary(seconds, listener, g0, n)
    return {"seconds": total, "share": share, "shifts": shifts, "n_grid": n}


def _fmt_opt(value):
    if value is None:
        return "none"
    return fmt(value)


def format_ordered(caller, listener_name, row):
    shifts = row["shifts"]
    share = "none" if row["share"] is None else fmt(row["share"])
    return (
        f"ordered {caller} -> {listener_name} kept={row['seconds']} in_hunt={share} "
        f"shifts={shifts['n']} shift_mean={_fmt_opt(shifts['mean'])} "
        f"shift_min={_fmt_opt(shifts['lo'])} shift_max={_fmt_opt(shifts['hi'])} "
        f"shifts_at_or_above={shifts['n_ge'] if shifts['n_ge'] is not None else 'none'}"
    )


def format_worlds(name, worlds):
    return (
        f"worlds {name} strangers={worlds['n']} skip_w0={worlds['skip0']} "
        f"skip_w1={worlds['skip1']} w0_mean={_fmt_opt(worlds['w0_mean'])} "
        f"w0_min={_fmt_opt(worlds['w0_lo'])} w0_max={_fmt_opt(worlds['w0_hi'])} "
        f"w1={_fmt_opt(worlds['w1'])} w1_not_1={worlds['w1_not_1'] if worlds['w1_not_1'] is not None else 'none'}"
    )


def format_position(caller, listener_name, pos, den):
    if pos is None:
        shown = "undefined"
        extra = "denominator=none" if den is None else f"denominator={fmt(den)}"
        return f"position {caller} -> {listener_name} {shown} {extra}"
    return f"position {caller} -> {listener_name} {fmt(pos)}"


def summary_lines(title, by_encounter, above, rare):
    """Median, leave-one-out, the reading, and the two counts."""
    label, med, left = reading_of(by_encounter)
    lines = [title]
    for name in sorted(by_encounter):
        lines.append(f"encounter {name} mean={fmt(by_encounter[name])}")
    lines.append("median=" + ("none" if med is None else fmt(med)))
    for name, value in left:
        lines.append(f"leave-out {name} median=" + ("none" if value is None else fmt(value)))
    lines.append("reading=" + label)
    lines.append(f"above_w0={len(above)}" + ((" " + " ".join(above)) if above else ""))
    lines.append(f"shifts_under_5pct={len(rare)}" + ((" " + " ".join(rare)) if rare else ""))
    lines.append(f"encounters_kept={len(by_encounter)}")
    return lines


def beside_t5655(n):
    lines = list(T5655)
    lines.append(f"encounters_with_a_kept_pair={n}")
    if n == 7 or n == 10:
        lines.append(f"this count is a size T-5655 ran: {n}")
    elif n < 7:
        lines.append(
            f"this count {n} is not a size T-5655 ran; it sits outside both; "
            "the nearer size is 7 and the other size on that page is 10"
        )
    elif n > 10:
        lines.append(
            f"this count {n} is not a size T-5655 ran; it sits outside both; "
            "the nearer size is 10 and the other size on that page is 7"
        )
    else:
        lines.append(
            f"this count {n} is not a size T-5655 ran; the sizes around it are 7 and 10"
        )
    return lines


def _pool_for(data, listener_name):
    """Strangers the bench would give any tag of this listener's encounter."""
    for _t0, listener, _members in data["encounters"]:
        if listener == listener_name:
            return list(data["pool"][listener])
    return []


def _analyse(pairs, tags, ends, owner, cuts, worlds_for, event_shift, use_prefix):
    """Ordered figures for one reading. worlds_for(listener, prefix_end) supplies worlds."""
    ordered_rows = []
    by_encounter = {}
    entered = {}
    above = []
    rare = []
    notes = []
    for a, b in pairs:
        a0, a1 = ends[a]
        b0, b1 = ends[b]
        start = a0 if a0 > b0 else b0
        end = a1 if a1 < b1 else b1
        shared = end - start
        page = one_whale_page(a, b)
        too_short = shared < MIN_SHARED
        enc = owner.get(a, "none")
        hi, binding, prefix_ok = prefix_of(start, end, cuts.get(a), cuts.get(b))
        if use_prefix and not prefix_ok:
            notes.append(f"no-such-part {a} {b}")
            continue
        use_end = hi if use_prefix else end
        strict = bool(use_prefix and binding)
        for caller, listener_name in ((a, b), (b, a)):
            events = _events_of(tags[caller])
            if event_shift:
                events = _move_events(events, event_shift)
            listener = tags[listener_name]
            if use_prefix and binding:
                listener = bench.prefix_tag(listener, use_end)
            row = _ordered(events, listener, start, use_end, strict)
            worlds = worlds_for(listener_name, use_end if strict else None)
            pos = position(row["share"], worlds["w0_mean"], worlds["w1"])
            den = denominator(worlds["w0_mean"], worlds["w1"])
            ordered_rows.append((caller, listener_name, row, pos, den, worlds))
            if qualifies(page is not None, too_short or (use_prefix and not prefix_ok), row["seconds"], pos):
                entered.setdefault(enc, []).append(pos)
                if above_range(row["share"], worlds["w0_hi"]):
                    above.append(f"{caller}->{listener_name}")
                if shifts_under_five(row["shifts"]["n_ge"], row["shifts"]["n"]):
                    rare.append(f"{caller}->{listener_name}")
        if use_prefix and prefix_ok:
            notes.append(f"prefix {a} {b} shared_s={fmt_s(hi - start)} cut={binding}")
    for enc, values in entered.items():
        by_encounter[enc] = sum(values) / len(values)
    return ordered_rows, by_encounter, above, rare, notes


def measure_lines(data, ends):
    tags = data["tags"]
    owner = listener_of(data)
    cuts = data["cuts"]
    pairs = overlapping_pairs(ends)
    cache = {}

    def worlds_for(listener_name, prefix_end):
        key = (listener_name, None if prefix_end is None else float(prefix_end))
        if key not in cache:
            listener = tags[listener_name]
            if prefix_end is not None:
                listener = bench.prefix_tag(listener, prefix_end)
            cache[key] = world_summary(listener, _pool_for(data, owner.get(listener_name, listener_name)), tags)
        return cache[key]

    lines = census_lines(data["census"], tags, ends, owner)
    lines.append("")
    main_rows, by_enc, above, rare, _notes = _analyse(
        pairs, tags, ends, owner, cuts, worlds_for, 0, False,
    )
    seen = set()
    for caller, listener_name, row, _pos, _den, _worlds in main_rows:
        lines.append(format_ordered(caller, listener_name, row))
        if listener_name not in seen:
            seen.add(listener_name)
            lines.append(format_worlds(listener_name, worlds_for(listener_name, None)))
    for caller, listener_name, _row, pos, den, _worlds in main_rows:
        lines.append(format_position(caller, listener_name, pos, den))
    abstained = sorted({owner.get(a, "none") for a, _b in pairs} - set(by_enc))
    for enc in abstained:
        lines.append(f"encounter {enc} abstain")
    lines.extend(summary_lines("summary", by_enc, above, rare))
    lines.extend(beside_t5655(len(by_enc)))

    for delta, title in ((-CLOCK_SHIFT, "clock=-300"), (CLOCK_SHIFT, "clock=+300")):
        rows, encs, ab, rr, _notes = _analyse(
            pairs, tags, ends, owner, cuts, worlds_for, delta, False,
        )
        lines.append("")
        lines.append(title)
        for caller, listener_name, row, pos, den, _worlds in rows:
            lines.append(format_ordered(caller, listener_name, row))
            lines.append(format_position(caller, listener_name, pos, den))
        lines.extend(summary_lines(title + " summary", encs, ab, rr))

    lines.append("")
    lines.append("sonar")
    rows, encs, ab, rr, notes = _analyse(
        pairs, tags, ends, owner, cuts, worlds_for, 0, True,
    )
    for note in notes:
        lines.append(note)
    for caller, listener_name, row, pos, den, worlds in rows:
        lines.append(format_ordered(caller, listener_name, row))
        lines.append(format_worlds(listener_name + " prefix", worlds))
        lines.append(format_position(caller, listener_name, pos, den))
    lines.extend(summary_lines("sonar summary", encs, ab, rr))
    return lines


def run_census():
    data = bench.load()
    ends = record_ends(data["tags"])
    sys.stdout.write(text(census_lines(data["census"], data["tags"], ends, listener_of(data))))


def run_measure():
    data = bench.load()
    ends = record_ends(data["tags"])
    OUT.write_text(text(measure_lines(data, ends)), encoding="utf-8")


def main(argv):
    if len(argv) != 2 or argv[1] not in ("census", "measure"):
        raise SystemExit("usage: pairs.py census|measure")
    if argv[1] == "census":
        run_census()
    else:
        run_measure()


if __name__ == "__main__":
    main(sys.argv)
