# Where a real pair sits between the clock world and hunts locked by number

@OWNER · #XXXX · T-XXXX · 2 January 2027 · Exploratory

Written before any program of this task and before the census. The figure below has not been computed on these tags. This is not a test of a response. No buzz score, no onset test, and no before-and-after difference is defined here. No pair of tags from the same encounter is given to `evaluate`, `_evaluate_score`, or any comparison in [the tag onset bench](../../tools/tag_onset_bench.py).

## What this is

[T-5605](../../tools/tag-onset-bench.md) lays a stranger's buzzes onto a listener in two worlds. W0 keeps the stranger's time of day. W1 maps hunt `k` of the stranger onto hunt `k` of the listener. The plan of that bench says there is no world between those ends, and that measuring how real companions' hunts overlap would be a synchrony figure, which was not done. The open next step of T-5605 in `LOG.md` asks for a world between the clock and hunts locked by number, built from how the hunts of real companions overlap. This task measures that figure. It builds no new world.

The acoustic distinction is none. Nothing here is a sound one whale is claimed to have heard. The quantity is shared timing: when a buzz of tag A starts, is tag B inside a hunt?

There is no prediction time. The figure uses the whole shared record, including minutes after the buzz. It does not forecast what B does next.

The caller is tag A, the tag whose buzz starts supply the times. The recipient is tag B, the tag whose hunts are asked about. The behaviour is whether B's record is inside one of B's hunts at that instant. The horizon is that instant. The 120 s before and after the buzz are a coverage rule, not a scored window. The unit of every summary is the encounter, not the pair and not the buzz. The expected direction is the set of predictions at the end of this file.

## Already examined

Every encounter below was used by earlier pages. This is not an independent test. A result here cannot confirm those pages, and it cannot be read as a new sample.

- [T-1351](../../theories/current/hunt-together.md), output in `experiments/hunt-together/output.txt`. Hunting minutes from other click lists. Three Norwegian pairs: `sw19_241a/b` correlates at +0.41 on all minutes and +0.48 away from shared clicks (p 0.00 on the pair). `sw17_182a/b` correlates at −0.13. `sw17_186a/b` correlates at +0.01. The two far pairs sit in the group "5 to 54 km apart", whose correlation is −0.06 (p .85). Moving one record by 30 minutes leaves +0.12 on the stricter near-group score. Dive-by-dive coordination is not shown.
- [T-1981](../../theories/failed/norway-bout-sync.md). Dive-onset overlap against a rotation, seven deployment dates. Same-time match 0.02235, below the null mean 0.03928 (p 0.65). Only `sw19_241a/b` is above its own null (2 of 29 onsets, 0.13793 against 0.03415). The other six dates are at 0 matches, except 2005 with 1 of 36 on `199a/b` and 0 on the other two pairs.
- [T-401](../../theories/failed/norway-pair-separation.md). Of nine distinct-whale pairs, only `sw19_241a/241b` has field evidence of staying close. `sw19_244a/245a` reaches 22.9–23.6 km during exposure. `sw19_255b/255c` reaches 5.28 km. `sw17_182a/b` is estimated at 5–23 km in baseline and 51–64 km during exposure. `sw17_186a/b` is estimated at 40–54 km and 64–65 km. `sw05_199a/b/c` and `sw19_259a/b` have no verified range. `sw19_254a` against the `255` tags is a different experiment, 52–59 km apart at tag-on. Same-whale controls on that page are `248a/b` and `250a/b`, which are not in the bench's list of 15 overlapping pairs.
- [T-3596](../../theories/current/norway-overlap.md). Across 2,678 simultaneous minutes, 78 show separation of at least 4 km. No new independent near pair was confirmed.
- [T-3818](../../theories/failed/paired-foraging-four.md). Four partner-cue forecasts on the two 2017 dates. All four failed to transport across the dates. The page calls both dates spent. This task does not rescore those forecasts.
- [T-1931](../../theories/failed/two-minutes.md). On `sw19_241a/b`, 3 of 17 departures fall within two minutes of the other whale. Chance gives 1.2 (p .24). From hour 7 to hour 17 the two mostly left some minutes apart.
- [T-95](../../theories/failed/two-tags.md), lines 11–13. `sw19_248a/b` and `sw19_250a/b` are one whale tagged with two tags (cruise report Table 3.1 note 1, Figures 3.8–9). Lines 85–88 give the four distinct pairs used as a comparison: `241a/b`, `244a/245a`, `255b/c`, `259a/b`. Nearest-minute copying loses to each whale's own past on all four.
- [T-buzz-cap](../../theories/failed/buzz-cap.md), lines 106–108. The same cruise report, Table 3.1 note 1 and Figure 3.12, names further double deployments `253a/b` and `255a/b`. The minute table cited there has no rows for either `a` device. The bench's extract does list `sw19_253a` and `sw19_253b` as an overlapping pair.
- [The no-catch amendment](../no-catch-no-stay/amendment.md), line 37. `sw19_253b` and `sw19_253c` are one animal and share one date. The bench says `sw19_253c` joins that encounter by the 12-hour rule, not by overlap.
- `tools/known-faults.csv` rows `norway-attachment`, `norway-baseline-sonar` and `norway-minutes-apart`. The clocks section is below. `norway-lost-buzzes` is a minute-flag fault on `sw19_244a` and `sw19_255b`. This figure uses the extract's buzz rows, which that row says still hold the starts. It does not use `BUZZ_pres`.
- [T-5655](https://github.com/DenisSergeevitch/whales2human/pull/5655), file `sizes.txt`, not on `main`, so it is cited by number. The reference `Rf` at nominal p ≤ .05 finds a planted silence, of 1,000 made-up studies: after one cue in ten, 141 in W0 and 291 in W1 at 7 encounters; after one cue in five, 384 (W0) and 683 (W1) at 7 encounters, 479 and 830 at 10; after one cue in two, 839 (W0) and 994 (W1) at 7. The bar on that page was 800 of 1,000. Those cells are quoted beside the count of encounters below. Nothing is interpolated, and no cell is called the size a field study needs.

## Records and the bench's rules this figure uses

The extract is the one [T-5605](../../experiments/tag-onset-bench/plan.md) fixes: source S2648R in `experiments/dc-blackfish-audit/extract/`. The program calls `load` in `tools/tag_onset_bench.py`. That function checks the two SHA-256 values and the census, and stops on a mismatch. The census that must come back is 37,663 rows, 27,606 regular-click intervals, 10,057 buzzes, 44 tags, 41 with at least 50 buzzes, 33 start dates, 7 years, 701.53 hours, shortest 4.12 hours, longest 31.84 hours, 15 overlapping pairs, 31 encounters, 29 that qualify, 686 hunts, 10,038 buzzes inside a hunt and 19 outside.

Copied from that program, and used by calling it, not by rewriting it:

- A tag is one `ind`. A buzz start is a row with `label` `BUZZ`. Its raw time is `GMTtime`. Its integer second is `floor(GMTtime + 0.5)`, the bench's `isec`.
- The span of a tag is from its earliest `GMTtime` (`t0`) to its latest `GMTtime + duration` (`t1`). Two tags overlap when `a.t0 < b.t1` and `b.t0 < a.t1`. The bench counts 15 such pairs.
- `Tag` keeps `t0` and the integer end `g1 = isec(t1)`. It does not keep raw `t1`. The program therefore reads earliest `GMTtime` and latest `GMTtime + duration` from the same audit file, after `load` has checked the hash, and checks that the earliest time equals `tag.t0` and that `isec` of the latest end equals `tag.g1`. That read is only the two ends. It does not rebuild hunts.
- An encounter is a connected component from `components`: overlap, or earliest times at most 12 hours apart (`START_WITHIN` = 43,200 s), transitive. The listener of a qualifying encounter is `choose_listener`: the tag with the most buzz rows, at least `MIN_BUZZ` = 50, tie broken by name ascending.
- A hunt is `_hunts_of` on the whole record. Overlapping regular-click and buzz intervals are merged, and a zero-length row can bridge a gap. A gap over `HUNT_GAP` = 480 s starts a new run. A run is a hunt when its end minus its start is at least `HUNT_MIN` = 600 s. Hunts are numbered from 0 in time order. The bench stores a hunt on the integer seconds `isec(start)` through `isec(end)` in `hunt_index`.
- The window is `WINDOW` = 120 s. `window_ok` keeps an integer second `c` on a grid from `g0` through `g1` when `c - 120` is at or after `g0` and `c + 120` is at or before `g1`.
- Stranger placement is `cue_indices` with kind `buzz`, which drops a buzz whose hunt index is negative, then `place_clock` for W0 and `place_hunt` for W1, then drops a cue whose window does not fit the listener. `place_clock` tries day steps `k` from −1 through 3, keeps the candidate closest to the middle of the listener's grid, and the earlier one if the distances tie. `place_hunt` keeps the fraction of hunt `k` and drops the cue when the listener has no hunt `k`.
- The stranger pool of an encounter is `pool[listener]` from `load`: every tag with at least 50 buzz rows, sorted by name, outside that encounter's member set. Every tag of the encounter gets that same pool. The listener's own tags are not in it. A tag with fewer than 50 buzzes is never a stranger. It can still be a caller or a listener in a real pair.
- Exposure marks are the `cuts` dict from `load`, and `prefix_tag`. For an audit tag with minute rows, the cut is the tag's clock offset plus the smallest `sfromtot` whose `Session` is not `Baseline`. `prefix_tag` keeps integer seconds that start strictly before that cut (`floor(cut - 1e-9)`). Tags with no minute rows, and tags whose every minute is `Baseline`, have no cut. Combined minute-file ids that are not audit tags are ignored. The extract has no `UPAS` or `SON` column.

## Clocks

The time base is the extract's `GMTtime`, seconds since 1970, UTC, as T-5605 states. The attachment correction is not applied to the main figure.

[Norwegian tag clocks](../README.md#norwegian-tag-clocks) defines the recording origin as `Start_UTC` minus `sfromtot` of the minute table. The offset is that origin minus the published attachment time. For `sw05_199a`, `sw05_199b` and `sw05_199c` the offset is −7,200 s on each tag. The same shift moves the three tags together. It does not move one of them against another, and it does not change which of one tag's buzzes fall in another's hunt. `sw17_182a` is −282 s and `sw17_182b` is 0, so inside that pair the recording clock and the attachment clock disagree by 282 s. `sw17_186a` is 0 and `sw17_186b` is +5 s.

The ±300 s reading below moves the caller's buzzes by 300 s either way, which covers the 282 s. The 7,200 s of 2005 is not applied as a further shift: it is common to all three tags of that year.

## Who is in the figure

A real pair is two tags whose spans overlap by the bench's rule. The unit of every summary is the encounter: the component that contains the pair, named by that component's listener.

Left out of every summary, and still printed:

- One whale tagged twice. The unordered pair is marked `one-whale` when its two names are one of these, and both ordered directions are left out. The page and line are printed with the mark.
  - `sw19_248a` with `sw19_248b`, and `sw19_250a` with `sw19_250b`: [T-95](../../theories/failed/two-tags.md), lines 11–13.
  - `sw19_253a` with `sw19_253b`, and `sw19_255a` with `sw19_255b`: [buzz-cap](../../theories/failed/buzz-cap.md), lines 106–108.
  - `sw19_253b` with `sw19_253c`: [the amendment](../no-catch-no-stay/amendment.md), line 37.
  A listed pair that does not overlap is not a real pair and is not printed. `255a` is not in the bench's overlapping groups. `248` and `250` are not either. They stay on the list so that a pair is not scored if the extract does contain it.
- Shared time under 3,600 s. Mark `too-short`.
- Under 20 kept buzzes of the caller. Mark `few` on that ordered direction. The other direction can still be kept.

An ordered pair whose position is undefined, by the rule below, is printed and left out of the encounter mean.

## Shared time, hunts, and the figure

Shared time runs from the later of the two raw starts to the earlier of the two raw ends: `L = max(t0)`, `R = min(t1)`. Shared seconds are `R - L`. The integer grid of that interval is `gL = isec(L)` through `gR = isec(R)`. Its length `N` is `gR - gL + 1`.

A hunt of a tag touches the shared time when its raw start is strictly before `R` and its raw end is strictly after `L`. The census prints that count for each tag. It is not an overlap of the two tags' hunts.

For an ordered pair, caller A and listener B, take every buzz start of A, including a buzz that falls outside A's own hunts. The 19 buzzes the bench drops are dropped only for strangers, inside `cue_indices`. They are kept here when the window fits. This is the brief's rule. It is not the bench's cue rule, and the difference is small beside 10,057 buzzes.

Keep a buzz whose raw time `t` lies in `[L, R]` and whose integer second `c = isec(t)` satisfies `c - 120 >= gL` and `c + 120 <= gR`. That is the bench's window on the shared grid.

`in_hunt(A -> B)` is the share of those kept integer seconds that lie on a hunt of B, read from `B.hunt_index`. The count of kept buzzes is printed beside every share. The bench's own `buzz_in` count uses the raw test `hunt start <= t <= hunt end`. This figure uses the integer second, so a buzz within half a second of a hunt edge can fall on the other side of that count. The same integer test is used for the real share, for the shifts, and for the two worlds.

## The shift comparison

Move the kept integer seconds of A together, by one shift, around the shared grid as a circle. A shift is a multiple of 600 s. Taken modulo `N` into `{1, ..., N - 1}`, each distinct value is used once. It is kept only when the shorter way back to 0 is at least 1,800 s: `min(s, N - s) >= 1800`. Positive and negative multiples are both included. Two multiples that land on the same second are one shift.

The moved second is `gL + (c - gL + s) mod N`. The share is again the fraction that lie on a hunt of B. Print the number of shifts, the mean of those shares, the minimum, the maximum, and how many are at or above the real share. A tie counts as at or above.

If `N` is so short that no shift qualifies, print zero shifts. A pair already under 3,600 s raw is out of the summary before this.

This keeps A's own pattern of buzz times and B's own pattern of hunts. It breaks only their timing against each other. It cannot tell two whales that answer each other from two whales that dive on the same prey or at the same hour.

## The two worlds, on this same figure

For listener B, and for every stranger S in the encounter's pool, place S's buzz cues with `cue_indices` and the bench's window. The W0 share is the fraction of the placed integer seconds that lie on a hunt of B. The W1 share is the same under `place_hunt`. A stranger that places no cue is left out of the mean and the range, and the number left out is printed.

For B this gives the unweighted mean of the W0 shares, the minimum and the maximum over the strangers that remain, and one W1 value, the unweighted mean of the W1 shares. W1 should be 1 by construction: the image of hunt `k` lies inside the listener's hunt `k` before the integer second is taken. The value is printed anyway. If any stranger's W1 share is not 1, the count of such strangers is printed. The position still uses the mean.

`position(A -> B) = (in_hunt(A -> B) - W0 mean of B) / (W1 value of B - W0 mean of B)`. 0 is the clock world. 1 is hunts locked by number. The value may fall outside 0 to 1. It is undefined, and said so, when the denominator is under 0.05. "Under" is strict: 0.05 itself is defined.

## Per encounter, and how it is read

The encounter value is the unweighted mean of `position` over the ordered pairs of that encounter that are kept and whose position is defined. An encounter with none is left out of the median. It is printed as abstaining.

The summary is the median of the encounter values. Sort them. If the count is odd, the median is the middle value. If the count is even, it is the mean of the two middle values. The same rule is used with each encounter left out in turn. One encounter left gives that encounter's value. Zero encounters give no median.

The reading, fixed now:

- "Nearer the clock world" if the median is under 0.5 and every leave-one-out median is under 0.5.
- "Nearer hunts locked by number" if the median is over 0.5 and every leave-one-out median is over 0.5.
- "Between, not settled by these encounters" otherwise. This includes a median of exactly 0.5, a leave-one-out that crosses 0.5, and fewer than two encounters kept.

Beside that reading, two counts, over kept ordered pairs only:

- How many have `in_hunt` strictly above every W0 share of their listener (above the maximum, not equal to it).
- How many have fewer than 5% of their shifts at or above the real share (`count / n_shifts < 0.05`). A pair with no shift is not in this count, and is printed as having no shift.

No p-value is given. The encounters are few, and earlier pages have already seen all of them.

## Two further readings

These are printed beside the first reading. They do not replace it.

**Clocks.** The same figures, after moving A's buzz starts by −300 s and, separately, by +300 s, then applying the shared-time window again. A buzz that leaves the window is dropped. An ordered pair that then has fewer than 20 kept buzzes is left out of that reading's summary. The reason is `norway-attachment`: inside the 2017 pair the starts differ by up to 282 s. The 7,200 s of 2005 moves `sw05_199a`, `sw05_199b` and `sw05_199c` together, as the clocks section says, so it is not a relative shift.

**Sonar.** The same figures on the part of the shared time before the first exposure of either tag. If a tag has a cut, the prefix ends at the earlier of the two cuts, and at `R` if that is sooner. A tag with no cut does not shorten the interval. Integer seconds are those that start strictly before the cut, as `prefix_tag` does. The window is applied on that shorter interval. Hunts stay the whole-record hunts, which is what `prefix_tag` keeps. The part is used only when its raw length is at least 3,600 s. A pair with no such part is named. `Baseline` can still hold sonar (`norway-baseline-sonar`). This cut does not remove those minutes.

## Beside T-5655

Print the number of encounters that keep at least one ordered pair. Set that number beside the cells quoted above. Do not interpolate between 7 and 10. Do not call either cell the size a field study needs. If the number is not 7 and not 10, quote the two of those sizes that sit around it. If it sits outside both, quote the nearer size and say that the other size is the only other one on that page.

## What would make a prediction fail

The summary prediction fails if the printed reading is not the one named below. An encounter prediction fails if that encounter's mean position is on the other side of 0.5, or if an encounter predicted to abstain has a kept pair. A pair predicted to sit above the W0 range fails that prediction if it does not, and a pair not named fails if it does. No threshold moves after the census or after the measure. A rule found after the census is a dated note at the end of this file.

The strongest competing explanation for a high figure is shared prey, place and hour, and one whale tagged twice. The shift comparison does not remove the first of those. The strongest competing explanation for a low figure is that the tags were kilometres apart, as T-401 finds for most of these pairs. A low figure on a pair that was kilometres apart does not say what a close pair does.

## What is not computed

No buzz score after a cue. No onset test. No before-and-after difference. No claim that a whale responds. The census command prints no share, no overlap of two tags' hunts, and no position.

## Commands

```sh
python3 -I experiments/tag-pair-worlds/test_pairs.py
python3 -I experiments/tag-pair-worlds/pairs.py census
python3 -I experiments/tag-pair-worlds/pairs.py measure
```

`census` prints the extract's checks as `load` makes them, then one line per overlapping pair: the two tags in name order, the encounter's listener, the shared seconds, the number of hunts of each tag that touch the shared time, each tag's count of kept buzz starts, and the marks that apply. The marks are `one-whale` with its page, `too-short`, `few` with the tag that is short of 20, a clock fault, and `exposure-before-cut`.

A clock fault is `norway-attachment` when either tag is named in that row, and `norway-minutes-apart` when both tags are named in that row. The minute-grid fault is 3 to 43 s, which sits inside the ±300 s reading and does not get its own shift. `exposure-before-cut` is marked when either tag is named in `norway-baseline-sonar`, because that row says sonar can sit in minutes the Session cut still calls Baseline.

`measure` writes `experiments/tag-pair-worlds/pairs.txt`. The census lines are the first lines of that file, the same bytes. The rest is every share, shift summary, world summary, position, encounter mean, leave-one-out median, the three readings, the two counts, and the T-5655 comparison. Sorting is by name. Seconds are printed to three decimal places, shares and positions to six. The file does not depend on a seed or on the number of processes.

The tests use made-up records only. They do not read the extract.

## Predictions

Written from the pages above, before the census. Hunting rates on T-1351 run from 46% to 71% of minutes by date. For a correlation near +0.41 and a rate near one half, the share of hunting minutes that match is roughly 0.7, not 1. The bench says many clock-placed cues fall outside a hunt, so the W0 share is not already 1. That is the arithmetic behind the 241 call. It is not a count of these buzzes.

| Encounter, by its listener | Call | Why |
| --- | --- | --- |
| `sw05_199c` (199a, 199b, 199c) | under 0.5 | T-1981: onset overlap 1/36, 0/28, 0/20, below that date's null. T-401: no GPS, seen together once. |
| `sw17_182a` (182a, 182b) | under 0.5 | T-1351: hunt correlation −0.13. T-401: 5–23 km in baseline, 51–64 km in exposure. T-1981: 0/15 onsets. |
| `sw17_186b` (186a, 186b) | under 0.5 | T-1351: hunt correlation +0.01. T-401: 40–54 km, then 64–65 km. T-1981: 0/8. T-3818: the date is spent and the partner cues did not transport. |
| `sw19_241a` (241a, 241b) | over 0.5 | T-1351: +0.41, the only Norwegian pair in the side-by-side set, against a chance level of about 0. T-401: the only pair with evidence of staying close. The share near 0.7, with many W0 cues outside a hunt, sits over the middle of the position scale. T-1931 and T-1981 say the dive starts are minutes apart. That can make this call wrong if the W0 mean for this listener is already near 0.7. |
| `sw19_244a` (244a, 245a) | under 0.5 | T-401: 22.9–23.6 km. T-1981: 0/8 onsets. T-95: median depth gap 574 m. |
| `sw19_253c` (253a, 253b, 253c by the 12-hour rule) | abstain | The overlapping pair 253a/253b is one whale (buzz-cap, lines 106–108). 253b/253c are one animal (amendment, line 37) and are not an overlapping pair on the bench's list. No kept pair. |
| `sw19_254a` (254a, 255b, 255c, 255d) | under 0.5 | T-401: 255b/c at least 5.28 km apart and anti-correlated at the same minute (r0 = −0.40). 254a is another experiment, 52–59 km away, with negative lag-0 depth correlations (−0.67, −0.18, −0.48). A buzz of one then falls outside the other's hunt. The 255d pairs are unmeasured (r0 +0.32 and +0.39) and could sit higher. The encounter mean is still called under, because the far and anti-phased pairs are the ones the page measured. |
| `sw19_259b` (259a, 259b) | under 0.5 | T-1981: 0/8 onsets, below the null. T-401: 4.79 km at tag-on, baseline only, range unverified. The rival call is over 0.5, because the same page gives lag-0 depth correlation +0.51, close to 241's +0.53. The onset count and the missing range are why the call stays under. |

Summary: nearer the clock world. Five encounters under, one over (241), one abstaining (253), and 259 called under. The median of that set is under 0.5. Leaving out 241 leaves only unders. Leaving out any under leaves 241 as the only over, so the median stays under. The call fails if 259 and at least two of the unders come out over, or if 241 is so high and the unders are so close to 0.5 that a leave-one-out crosses.

Above the whole W0 range: the two ordered pairs `sw19_241a -> sw19_241b` and `sw19_241b -> sw19_241a` only. T-1351 puts their hunt overlap far above a chance rotation, and a stranger's clock does not share that day. No other pair on these pages has a hunt correlation above chance. The kilometre-scale pairs are not predicted to clear the range. 259 is not either: a lag-0 depth correlation of +0.51 can sit inside the range of strangers, since T-401 finds cross-day depth correlations above +0.80 at a lag.

## Note, 2 January 2027

Written into the program before the census, and recorded here after it because the method above did not say it. A stranger's W1 share counts as not 1 when it is below `1 - 1e-12`. A value that is exactly 1 does not add to that count. The position still uses the mean. This note uses no census count.

## Note, 2 January 2027, after the measure

The supervisor ran `pairs.py measure` at commit `a0cb98e54f`, twice. Both runs exited 0 and wrote the same bytes of `pairs.txt`. The supervisor also wrote `recount.py` and `recount.txt`, a second count of the kept buzz starts and of those inside a hunt. `table.py`, its tests, `tables.md` and the result page were written afterwards from that output. Nothing about the real pairs was computed again.

Note of 2 January 2027, by the supervisor. When the pull request had its number, the placeholders in the page were replaced by @lari4, #5677 and T-5677; the header of this plan keeps its placeholders. On the page and in `table.py` the column of the prediction table is headed "Plan's call": it names the encounter and gives the call of this plan's table, which are not this plan's words in that form.

Note of 2 January 2027, by the supervisor, after a review of the pull request. Nothing above the notes was changed. (1) The program did not do what "The shift comparison" says: it made the forward multiples of 600 s only, where this plan says "Positive and negative multiples are both included". `shift_offsets` was corrected, a test on a circle of 7,000 s was added, and the measure was run again, twice with the same bytes. The first output is kept as `pairs.first.txt`. The two outputs differ only in the shift fields; no share, world, position, mean, median or reading changed, and the lists of directions under 5% are the same in all four readings. `recount.py` now makes the shift comparison too and agrees in 30 of 30 directions. (2) The clock readings of this plan move the caller's buzzes in both directions of a pair, which are opposite errors of one clock against the other. That is a flaw of the rule as the brief fixed it, found after the results were seen. The two planned readings stay. `clock.py` adds, from the printed positions, the reading with one error inside each pair; the page gives it beside the planned ones. (3) A test of the world summary over three strangers was added.

Note of 2 January 2027, by the supervisor, after a second review. "The shift comparison" above does not say how far the multiples of 600 s go. The program stops before one turn of the circle each way; read with every turn, the set is every multiple of gcd(600, N). The one-turn reading is the one the program, the tables and the page use, and it was written down only now, after the results were seen. `recount.py` prints the count with every turn beside it for the main reading: the same four directions are under 5% of the shifts under either reading (`sw19_259a`/`sw19_259b`: 0 of 34 and 0 of 654).
