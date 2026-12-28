"""Do whales swim the same way without company? A second program for the score in plan.md, written from its text alone.

python3 second.py TABLE                       the score
python3 second.py TABLE --made SEED [--like X]  the same with made-up headings for all tags
python3 second.py TABLE --limits              minutes, made-up days and limits, no score
--whole draws the made-up days over whole records, as norway.py does and plan.md did not say
"""
import argparse
import datetime
from itertools import combinations

import numpy as np

JULY, SEPT12, SEPT16 = "18 July 2005", "12 September 2019", "16 September 2019"
THREE_DAYS = {
    JULY: ["sw05_199a", "sw05_199b", "sw05_199c"],
    SEPT12: ["sw19_255b", "sw19_255c"],
    SEPT16: ["sw19_259a", "sw19_259b"],
}
FAR_DAYS = {
    "1 July 2017": ["sw17_182a", "sw17_182b"],
    "5 July 2017": ["sw17_186a", "sw17_186b"],
    "2 September 2019": ["sw19_244a", "sw19_245a"],
}
TOGETHER = {"29 August 2019": ["sw19_241a", "sw19_241b"]}
NO_VOTE = {SEPT12: "sw19_255d"}

READ_FROM_DRAWINGS = {"sw19_241b", "sw19_250a"}
NO_COMPASS = {"sw16_126a", "sw16_130a", "sw16_131a", "sw16_134a", "sw16_134b", "sw16_135a", "sw16_136a", "sw17_184a"}

DEEP_M = 100
AFTER_TAGGING_S = 30 * 60
AFTER_OTHER_SONAR_S = 60 * 60
LEAST_MINUTES = 30
LEAST_CLOCKS = 10
MOVED_CLOCKS = np.array([sign * m for m in range(30, 181, 5) for sign in (-1, 1)])
WRONG_CLOCKS = np.array([-5, -2, 2, 5])
NO_LIMIT = .05
ABOVE_CHANCE = .15
STUDIES = 10_000
SEED = 20261227

# Only printed beside our own numbers. No rule uses them.
PLAN_MINUTES = {"sw05_199a-b": 76, "sw05_199a-c": 45, "sw05_199b-c": 78, "sw19_255b-c": 130, "sw19_259a-b": 169,
                "sw19_241a-b": 78}
PLAN_LIMITS = {"yes": .227, "yes without " + SEPT12: .258, "yes without " + JULY: .293,
               "yes without " + SEPT16: .263, "opposite ways": -.185, "minute": .149, "far days": .262}


class Tag:
    """One tag on a grid of whole minutes. A minute without a row in the table never counts."""

    def __init__(self, name, rows):
        minute = np.rint(rows["datetime"] / 60).astype(int)
        self.name = name
        self.first = minute[0]
        self.size = minute[-1] - minute[0] + 1
        self.at = minute - self.first
        self.second = self.grid(rows["datetime"], np.nan)
        self.deep = self.grid(rows["depth_min"] > DEEP_M, False)
        self.heading = self.grid(rows["head_mean"], np.nan)
        self.pitch = self.grid(rows["pitch_mean"], np.nan)
        put_on = datetime.datetime.strptime(rows["tagstart_str"][0], "%d-%b-%Y %H:%M:%S")
        self.put_on = put_on.replace(tzinfo=datetime.timezone.utc).timestamp()
        trials = rows["datetime"][rows["Session"] != "Baseline"]
        self.first_trial = trials.min() if trials.size else np.inf
        self.other_sonar = rows["datetime"][~np.isin(rows["UPAS"], ["", "None"])]

    def grid(self, values, empty):
        full = np.full(self.size, empty)
        full[self.at] = values
        return full

    def counts(self, day):
        """The minutes in which this whale is deep and no tag of the day forbids the time."""
        t = self.second
        good = self.deep & np.isfinite(self.heading) & np.isfinite(self.pitch)
        good &= t >= max(tag.put_on for tag in day) + AFTER_TAGGING_S
        good &= t < min(tag.first_trial for tag in day)
        for mark in np.concatenate([tag.other_sonar for tag in day]):
            good &= ~((t >= mark) & (t <= mark + AFTER_OTHER_SONAR_S))
        return good

    def strip(self, good, heading=None):
        heading = self.heading if heading is None else heading
        weight = np.where(good, np.cos(self.pitch), 0)
        return Strip(good.astype(float), weight, np.where(good, weight * np.exp(1j * heading), 0))

    def heading_within_dive(self):
        """Heading less the mean course of its dive. A dive is an unbroken run of minutes deeper than 100 m."""
        edges = np.flatnonzero(np.diff(np.concatenate([[0], self.deep.astype(int), [0]])))
        within = self.heading.copy()
        for start, end in zip(edges[::2], edges[1::2]):
            arrows = np.cos(self.pitch[start:end]) * np.exp(1j * self.heading[start:end])
            within[start:end] -= np.angle(arrows.sum())
        return within


class Strip:
    """Minutes in a row of one whale: 1 where the minute counts, its weight, and weight times heading as an arrow."""

    def __init__(self, count, weight, arrow):
        self.count, self.weight, self.arrow = count, weight, arrow

    def cut(self, start, end):
        return Strip(self.count[start:end], self.weight[start:end], self.arrow[start:end])

    def placed(self, start, size):
        def put(values):
            out = np.zeros(size, values.dtype)
            out[start:start + len(values)] = values
            return out
        return Strip(put(self.count), put(self.weight), put(self.arrow))


def compare(a, b, clocks):
    """Minutes and score of two strips with the clock of the second set later by each of `clocks` minutes."""
    size, pad = len(a.count), np.abs(clocks).max()

    def moved(values):
        padded = np.concatenate([np.zeros(pad, values.dtype), values, np.zeros(pad, values.dtype)])
        return np.lib.stride_tricks.sliding_window_view(padded, size)[pad - clocks]

    minutes = np.rint(moved(b.count) @ a.count).astype(int)
    weights = moved(b.weight) @ a.weight
    cosines = (moved(b.arrow) @ a.arrow.conj()).real
    return minutes, np.divide(cosines, weights, out=np.full(len(clocks), np.nan), where=minutes > 0)


def score_and_rest(a, b):
    """Minutes, score, score less its mean with moved clocks, number of moved clocks that leave enough minutes."""
    minutes, scores = compare(a, b, np.concatenate([[0], MOVED_CLOCKS]))
    enough = minutes[1:] >= LEAST_MINUTES
    clocks = enough.sum()
    rest = scores[0] - scores[1:][enough].mean() if clocks >= LEAST_CLOCKS else np.nan
    return minutes[0], scores[0], rest, clocks


def side_by_side(a, b, day, within_dive=False):
    """The strips of two whales on one clock."""
    first = min(a.first, b.first)
    size = max(a.first + a.size, b.first + b.size) - first
    return [tag.strip(tag.counts(day), tag.heading_within_dive() if within_dive else None)
            .placed(tag.first - first, size) for tag in (a, b)]


def pair_name(a, b):
    same_number = a[:-1] == b[:-1]
    return f"{a}-{b[-1] if same_number else b[5:]}"


def tags_of_day(tags, date, names):
    """All whales tagged that day: their times and marks count for the others, with a vote or not."""
    extra = [NO_VOTE[date]] if date in NO_VOTE else []
    return [tags[name] for name in names + extra]


def minutes_of_days(tags, days):
    wanted = {}
    for date, names in days.items():
        day = tags_of_day(tags, date, names)
        for a, b in combinations(names, 2):
            good_a, good_b = side_by_side(tags[a], tags[b], day)
            minutes, _ = compare(Strip(good_a.count, good_a.count, good_a.count),
                                 Strip(good_b.count, good_b.count, good_b.count),
                                 np.concatenate([[0], MOVED_CLOCKS]))
            wanted.setdefault(date, {})[pair_name(a, b)] = (minutes[0], (minutes[1:] >= LEAST_MINUTES).sum())
    return wanted


# ---------------------------------------------------------------- chance

def pool_of_chance(tags, whole):
    """Every tag of the table with a compass, cut by its own marks, from its first to its last counting minute, or its whole record."""
    pool = []
    for name, tag in tags.items():
        if name in NO_COMPASS or name in READ_FROM_DRAWINGS:
            continue
        good = tag.counts([tag])
        if good.any():
            where = np.array([0, len(good) - 1]) if whole else np.flatnonzero(good)
            pool.append((tag, tag.strip(good).cut(where[0], where[-1] + 1)))
    return pool


def never_together(a, b):
    """Not of one date, and never on two whales at the same time."""
    end_a, end_b = np.nanmax(a.second) + 60, np.nanmax(b.second) + 60
    return a.name[:-1] != b.name[:-1] and (end_a <= b.put_on or end_b <= a.put_on)


def made_up_pair(rng, a, b, offset, wanted, whole):
    """Score and rest of a run of `wanted` counting minutes, with b beginning `offset` minutes after a."""
    start, end = max(0, offset), min(len(a.count), offset + len(b.count))
    if end - start < LEAST_MINUTES:
        return None
    begin, size = min(0, offset), max(len(a.count), offset + len(b.count)) - min(0, offset)
    records = a.placed(-begin, size), b.placed(offset - begin, size)
    a, b = a.cut(start, end), b.cut(start - offset, end - offset)
    both = np.flatnonzero(a.count * b.count)
    if len(both) < LEAST_MINUTES:
        return None
    n = min(wanted, len(both))
    begin = rng.integers(len(both) - n + 1)
    run = both[begin], both[begin + n - 1] + 1
    _, score, rest, clocks = score_and_rest(a.cut(*run), b.cut(*run))
    if whole:
        _, of_records, rest_of_records, clocks = score_and_rest(*records)
        rest = score - of_records + rest_of_records
    return (score, rest) if clocks >= LEAST_CLOCKS else None


def made_up_day(rng, pool, apart, whales, wanted, whole):
    """Scores and rests of the pairs of one made-up day."""
    pairs = list(combinations(range(whales), 2))
    while True:
        chosen = rng.choice(len(pool), whales, replace=False)
        if not all(apart[chosen[i], chosen[j]] for i, j in pairs):
            continue
        strips = [pool[k][1] for k in chosen]
        edge = LEAST_MINUTES if whole else 0
        starts = [0] + [rng.integers(edge + (not whole) - len(s.count), len(strips[0].count) - edge) for s in strips[1:]]
        results = []
        for (i, j), n in zip(pairs, wanted):
            result = made_up_pair(rng, strips[i], strips[j], starts[j] - starts[i], n, whole)
            if result is None:
                break
            results.append(result)
        else:
            return np.array(results)


def made_up_studies(tags, minutes, whole):
    """For each day: the means over pairs of score and rest, and the first pair's score, in every made-up study."""
    rng = np.random.default_rng(SEED)
    pool = pool_of_chance(tags, whole)
    apart = np.array([[never_together(a, b) for b, _ in pool] for a, _ in pool])
    whales = {date: len(names) for date, names in {**THREE_DAYS, **FAR_DAYS, **TOGETHER}.items()}
    wanted = {date: [n for n, _ in pairs.values()] for date, pairs in minutes.items()}
    chance = {date: np.empty((STUDIES, 2)) for date in minutes}
    for k in range(STUDIES):
        for date in minutes:
            chance[date][k] = made_up_day(rng, pool, apart, whales[date], wanted[date], whole).mean(axis=0)
    return pool, chance


def mean_of(chance, dates, column=0):
    return np.mean([chance[date][:, column] for date in dates], axis=0)


def limit_for_yes(means):
    return max(np.quantile(means, .95), means.mean() + ABOVE_CHANCE)


def all_limits(chance):
    three = list(THREE_DAYS)
    limits = {"yes": limit_for_yes(mean_of(chance, three))}
    for left_out in (SEPT12, JULY, SEPT16):
        limits["yes without " + left_out] = limit_for_yes(mean_of(chance, [d for d in three if d != left_out]))
    limits["opposite ways"] = np.quantile(mean_of(chance, three), .05)
    limits["minute"] = limit_for_yes(mean_of(chance, three, column=1))
    limits["far days"] = limit_for_yes(mean_of(chance, FAR_DAYS))
    return limits


# ---------------------------------------------------------------- score

def score_days(tags, days, clock=None, within_dive=False, extra=None):
    """Every pair, then the mean over the pairs of each day: (minutes, score, rest, clocks) and (score, rest)."""
    pairs, day_means = {}, {}
    for date, names in days.items():
        day = tags_of_day(tags, date, names)
        voters = names + [extra[date]] if extra and date in extra else names
        of_day = []
        for a, b in combinations(voters, 2):
            strips = side_by_side(tags[a], tags[b], day, within_dive)
            if clock is None:
                result = score_and_rest(*strips)
            else:
                minutes, scores = compare(*strips, np.array([clock]))
                result = minutes[0], scores[0], np.nan, 0
            pairs[date, pair_name(a, b)] = result
            of_day.append(result[1:3])
        day_means[date] = np.mean(of_day, axis=0)
    return pairs, day_means


def mean_without(day_means, left_out=None, column=0):
    return np.mean([means[column] for date, means in day_means.items() if date != left_out])


def answer(three, without12, together, limits):
    if three > limits["yes"] and without12 > limits["yes without " + SEPT12]:
        word = "YES"
    elif three < NO_LIMIT and without12 < NO_LIMIT:
        word = "NO" if together > limits["yes"] else "UNCLEAR (it would be NO, but 241a-b did not pass)"
    else:
        word = "UNCLEAR"
    return word + (", and OPPOSITE WAYS" if three < limits["opposite ways"] else "")


def print_pairs(pairs, day_means):
    for date, means in day_means.items():
        for (of_date, name), (minutes, score, rest, clocks) in pairs.items():
            if of_date == date:
                print(f"  {name:22} {minutes:4} min  {score:+.4f}" +
                      (f"   less moved clocks {rest:+.4f} ({clocks} of {len(MOVED_CLOCKS)})" if clocks else ""))
        print(f"  {date:22}           {means[0]:+.4f}" +
              (f"   less moved clocks {means[1]:+.4f}" if np.isfinite(means[1]) else ""))


def print_score(tags, chance, limits):
    pairs, days = score_days(tags, THREE_DAYS)
    together_pairs, together_day = score_days(tags, TOGETHER)
    three, without12 = mean_without(days), mean_without(days, SEPT12)
    together = next(iter(together_pairs.values()))[1]

    print("\nTHE SCORE")
    print_pairs(pairs, days)
    print(f"  mean of the three days     {three:+.4f}   limit for yes {limits['yes']:+.4f}, for no {NO_LIMIT:+.2f}")
    print(f"  without 12 September       {without12:+.4f}   limit for yes {limits['yes without ' + SEPT12]:+.4f}, "
          f"for no {NO_LIMIT:+.2f}")
    print("\nThe two that dived together (only for a no)")
    print_pairs(together_pairs, together_day)
    print(f"  {'passes' if together > limits['yes'] else 'does not pass'} {limits['yes']:+.4f}")
    word = answer(three, without12, together, limits)
    print(f"\nANSWER: {word}")

    print("\nREAD ONLY AFTER A YES" + ("" if word == "YES" else " (the answer is not yes, so nothing follows from these)"))
    for date in (JULY, SEPT16):
        value, limit = mean_without(days, date), limits["yes without " + date]
        print(f"  without {date:18} {value:+.4f}   limit {limit:+.4f}   "
              f"{'a yes holds without it' if value > limit else 'a yes would rest on this day'}")
    rest = mean_without(days, column=1)
    print(f"  minute or hours            {rest:+.4f}   limit {limits['minute']:+.4f}   "
          f"{'the minute counts' if rest > limits['minute'] else 'the minute cannot be told from the hours'}")
    far_pairs, far_days = score_days(tags, FAR_DAYS)
    print_pairs(far_pairs, far_days)
    far = mean_without(far_days)
    print(f"  mean of the far days       {far:+.4f}   limit {limits['far days']:+.4f}   "
          f"{'reaches over 15 km' if far > limits['far days'] else 'we say nothing'}")

    print("\nWITHOUT A VOTE")
    print("With 255d")
    with_d, days_with_d = score_days(tags, {SEPT12: THREE_DAYS[SEPT12]}, extra=NO_VOTE)
    print_pairs(with_d, days_with_d)
    print(f"  mean of the three days     {np.mean([days_with_d[SEPT12][0], days[JULY][0], days[SEPT16][0]]):+.4f}")
    print("Clock of the second whale set later by (minutes)")
    wrong = {clock: score_days(tags, THREE_DAYS, clock=clock) for clock in WRONG_CLOCKS}
    print(f"  {'':22}" + "".join(f"{clock:+9d}" for clock in WRONG_CLOCKS))
    for key in pairs:
        print(f"  {key[1]:22}" + "".join(f"{wrong[clock][0][key][1]:+9.4f}" for clock in WRONG_CLOCKS))
    for date in days:
        print(f"  {date:22}" + "".join(f"{wrong[clock][1][date][0]:+9.4f}" for clock in WRONG_CLOCKS))
    for label, left_out in (("mean of three days", None), ("without 12 September", SEPT12)):
        print(f"  {label:22}" + "".join(f"{mean_without(wrong[clock][1], left_out):+9.4f}" for clock in WRONG_CLOCKS))
    print("Without the mean course of each dive (our reading, the plan does not define a dive. This score is above 0 "
          "by itself,\nso only the value less moved clocks tells something)")
    dive_pairs, dive_days = score_days(tags, THREE_DAYS, within_dive=True)
    print_pairs(dive_pairs, dive_days)
    print(f"  mean of the three days     {mean_without(dive_days):+.4f}   "
          f"less moved clocks {mean_without(dive_days, column=1):+.4f}")
    as_high = (mean_of(chance, THREE_DAYS) >= three).sum()
    print(f"p value for three days: {as_high} of {STUDIES} made-up studies are as high, p = "
          f"{(as_high + 1) / (STUDIES + 1):.4f}")


def print_limits(minutes, pool, chance, limits):
    print("MINUTES THAT COUNT, and how many of the 62 moved clocks leave 30 of them")
    for date, pairs in minutes.items():
        for name, (n, clocks) in pairs.items():
            print(f"  {date:18} {name:22} {n:4} min (plan {PLAN_MINUTES.get(name, 'does not say')})   {clocks} clocks")
    print(f"\nCHANCE: {len(pool)} tags, {STUDIES} made-up studies, seed {SEED}")
    print("  own minutes: " + ", ".join(f"{tag.name[2:]} {strip.count.sum():.0f}" for tag, strip in pool))
    three = list(THREE_DAYS)
    rows = [(date, chance[date][:, 0]) for date in chance]
    rows += [("mean of three days", mean_of(chance, three)), ("mean of far days", mean_of(chance, FAR_DAYS)),
             ("three, less moved", mean_of(chance, three, column=1))]
    print(f"  {'':20}{'mean':>8}{'sd':>8}{'5%':>8}{'95%':>8}")
    for name, values in rows:
        numbers = values.mean(), values.std(), *np.quantile(values, [.05, .95])
        print(f"  {name:20}" + "".join(f"{x:+8.3f}" for x in numbers))
    passes = (chance["29 August 2019"][:, 0] > limits["yes"]).mean()
    print(f"  a made-up pair with the minutes of 241a-b passes the limit for yes in {100 * passes:.0f}% (plan 22%)")
    print("\nLIMITS")
    for name, limit in limits.items():
        print(f"  {name:32} {limit:+.4f}   plan {PLAN_LIMITS[name]:+.3f}")


# ---------------------------------------------------------------- headings that are made up

def random_course(rng, size):
    turns = np.convolve(rng.normal(0, np.radians(18), size + 4), np.ones(5) / 5, "valid")
    return rng.uniform(0, 2 * np.pi) + np.cumsum(turns)


def make_up_headings(tags, seed, like):
    """A course of its own for every tag. In a share `like` of the 50-minute blocks of the common clock
    all whales follow one common course, so two whales of a day should score about `like`."""
    rng = np.random.default_rng(seed)
    begin = min(tag.first for tag in tags.values())
    size = max(tag.first + tag.size for tag in tags.values()) - begin
    common = random_course(rng, size)
    follow = np.repeat(rng.random(size // 50 + 1) < like, 50)[:size]
    for tag in tags.values():
        now = slice(tag.first - begin, tag.first - begin + tag.size)
        tag.heading = np.where(follow[now], common[now], random_course(rng, tag.size))


def read_tags(path):
    with np.load(path, allow_pickle=False) as table:
        columns = {name: table[name] for name in
                   ("Deploy", "datetime", "tagstart_str", "depth_min", "head_mean", "pitch_mean", "Session", "UPAS")}
    return {str(name): Tag(str(name), {key: values[columns["Deploy"] == name] for key, values in columns.items()})
            for name in np.unique(columns["Deploy"])}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("table")
    parser.add_argument("--made", type=int, metavar="SEED")
    parser.add_argument("--like", type=float, default=0, metavar="X")
    parser.add_argument("--limits", action="store_true")
    parser.add_argument("--whole", action="store_true")
    options = parser.parse_args()
    if options.like and options.made is None:
        parser.error("--like needs --made")

    tags = read_tags(options.table)
    if options.made is not None:
        make_up_headings(tags, options.made, options.like)
        print(f"MADE-UP HEADINGS, seed {options.made}, whales of one day alike in {options.like:.0%} of the time\n")
    minutes = minutes_of_days(tags, {**THREE_DAYS, **TOGETHER, **FAR_DAYS})
    pool, chance = made_up_studies(tags, minutes, options.whole)
    limits = all_limits(chance)
    print_limits(minutes, pool, chance, limits)
    if not options.limits:
        print_score(tags, chance, limits)


if __name__ == "__main__":
    main()
