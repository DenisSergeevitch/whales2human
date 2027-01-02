# Is the longest interval overrepresented at the edges of a coda?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex · exploratory audit and new robustness test

A coda is a marked sequence of clicks. The first and last gaps are its
edges. If each position is equally likely to receive the longest gap,
the two edges together get it with probability 2/m for m gaps, breaking
ties uniformly. Does a positive excess survive when regularity is defined
without looking at gap order, and any tied maximum can win?

I have seen the five updated results by @kviz781 and their methods,
the source headers, date formats and prior studies on these recordings.
The author has already fixed the problems reading two tables in earlier
versions. I will audit these **updated** analyses from the source tables

[#4080](https://github.com/DenisSergeevitch/whales2human/pull/4080) ([code](https://github.com/kviz781/whales2human/tree/4f38038d5a86d9660b30b017bc1976a726809d9b/experiments/cross-ocean-coda-max-ici-position)),
[#4081](https://github.com/DenisSergeevitch/whales2human/pull/4081) ([code](https://github.com/kviz781/whales2human/tree/09dbdbb9209f89bbfe2cfa8dca0863f8e165c793/experiments/cross-ocean-coda-first-vs-second-ici)),
[#4082](https://github.com/DenisSergeevitch/whales2human/pull/4082) ([code](https://github.com/kviz781/whales2human/tree/72c74506a8e78643773bfea48b9e450de48ec4e2/experiments/cross-ocean-coda-penultimate-vs-final-ici)),
[#4083](https://github.com/DenisSergeevitch/whales2human/pull/4083) ([code](https://github.com/kviz781/whales2human/tree/bec854bbb6abecb191dceec31026ac6f5c83129b/experiments/cross-ocean-coda-interior-step-asymmetry)),
[#4084](https://github.com/DenisSergeevitch/whales2human/pull/4084) ([code](https://github.com/kviz781/whales2human/tree/5e9394a24c252b2b971b351eb4d20ac741b6a59a/experiments/cross-ocean-coda-duration-kurtosis)).

The closest result is #4080 on precisely these recordings. It finds a
positive average excess in all three regions, with just two Mediterranean
dates and one under the tighter rule. Four of the five reports require
significance in a comparison too small to attain it. The new comparison
separates that limit on their decision from a claim about direction.
[#880](../../theories/failed/peak-runner.md) asked about adjacency of the
two longest intervals. See also [chance comparisons](../../theories/current/chance-summary.md)
and [ending forecasts](../../theories/current/ending-guide.md). Here the
whole call is known. There is no forecast time, identified sender,
listener, action or response horizon. No new encounters or progress check.
Codex will implement the analysis and a separate verification. No source
code from the five requests will be run.

## Inputs and dates

Check these SHA-256 digests before reading UTF-8 CSV with optional BOM.
Strip whitespace. Use data from the original archives linked there.
Report aggregate counts only.

| Source | SHA-256 |
| --- | --- |
| [S02](../../SOURCES.md#s02-pacific-codas), Hersh et al., Pacific v2 | `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` |
| [S782M](../../SOURCES.md#s782m-mediterranean-dialects), Hersh et al., Mediterranean | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` |
| [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al., DominicaCodas | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` |
| [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag et al. | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` |
| [pair list](../../tools/coda-pairs.md) by @lemonleks | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` |

These are all previously analysed dates and annotations. Treat the
three regions separately. S19A overlaps S01 and is solely a replay
check. Different labels or recorders never add independent dates.
No order across calls, no use of identity, no inference about
unrecorded calls. A date can contain several recordings. Recurrent
groups can link different dates.

## A. Independent replay of the five gates

Require m = integer click count minus one, m ≥ 2, all ICI1 to ICIm
finite and positive in seconds, date and supplied type nonempty.
Follow the current scorers, including missing-type tokens if nonempty.
Use the following keys.

* S02 uses nclicks, coda_type, clan_name (if blank, NA or #N/A
  use loc, default UNK) and date (ISO or bare year as a string).
* S782M uses nclicks, codatype, loc (default MED), codacontam
  equal to clean ignoring case. Replay date a/b/yyyy as year-b-a
  with two digits per field, even when b exceeds 12. Check the real
  month/day/year against the separate calendar columns. Count invalid
  replay dates and test whether the renaming changes any partition.
* S01 uses nClicks, CodaType, Unit (default DOM), Date in day, month,
  year order with slashes or hyphens, normalised to ISO.
* S19A uses nClicks, guy_coda_type and nonblank Tag, Focal 1 or 1.0.
  Match codaNUM2018 to S01 dates before filtering S01, last match
  wins. Fall back to the most frequent matched day of that tag among
  eligible rows, breaking ties by first occurrence. Drop undated rows.
  Exclude both rows across tags on the same day with equal m and
  every corresponding gap within .002 seconds, as in #4080.
  This heuristic misses copies according to [#3074](../../tools/coda-pairs.md).

Within each archive average cells equally per date, then dates equally.
Cells are date × group × supplied type × m. P1 uses all eligible rows.
G1 first removes any row with a gap ≤ .050 s and rebuilds cells.
G2 starts from P1.

* #4080–83 require at least ten rows per cell. Divide the largest
  position mean by the smallest and retain ratios ≤ 1.5 (G2 ≤ 1.3).
  Average the row scores in a cell. #4080 uses m ≥ 4, indicator of
  first maximum at an edge minus 2/m. #4081 uses m ≥ 3 and
  ln(gap 1 / gap 2). #4082 uses m ≥ 4 and ln(last / preceding).
  #4083 uses m ≥ 4 and ln(penultimate / second)/(m−3), the telescoped
  average of consecutive interior log ratios.
* #4084 uses m ≥ 2, no regularity rule, at least 20 rows (G2 30).
  Linearly interpolate octiles Q of ln(sum of intervals) at zero-based
  indices (n−1)j/8. Exclude cells with Q6−Q2 ≤ 10⁻¹². Score
  ((Q7−Q5)+(Q3−Q1))/(Q6−Q2)−1.2331. This population reference need
  not centre the statistic in small samples.

Reproduce two-sided daily sign flips on dates in sorted replay order,
counting absolute means at least the observed absolute mean minus
10⁻¹⁵. Enumerate all signs through 16 days. Above 16 draw 10,000 rows
of ±1 with NumPy default_rng.choice, adding one hit and one draw.
For all sources draw 5,000 resamples of dates with replacement using
default_rng.integers, report linearly interpolated 2.5/97.5 percentiles.
Restart each generator with 202612286 + (PR−4080) + 100 times source
index + 10 times rule index, zero-based in the order above. Require
same nonzero sign and p < .01 in all nine combinations of the first
three sources and three rules. Report row, cell and date counts,
directions, attainable minimum exact p from sign symmetry and whether
the gate can be passed at all. The replay makes no assumption that
sign symmetry or independent days hold physically.

## B. Dependence on source choices

Run the same gates on the three regions with calendar dates, omitting
rows without one, mismatched years, gaps < .015 s and types blank, NA,
#N/A, i, noise or ending in -noise ignoring case. Exclude these records
before forming cells. Count removed rows at each stage.

* S02 drops the 37 [date exceptions](../../SOURCES.md#which-recordings-overlap)
  and the coarse rows in [#3399](../pacific-steps/README.md).
  These are dates from June 1992 through April 1993 inclusive with
  every measured gap within strictly .051 ms of a multiple of 5 ms.
* S782M requires clean as before. Drop the 33 second copies by codanum
  listed in [the ledger](../../SOURCES.md#s782m-mediterranean-dialects).
* S01 drops the second copies in the pair list for DominicaCodas, header
  line 1. Discard click_twice if present and otherwise the larger line
  number per pair. Also omit 2 March 2015 in full for the missing clicks
  flagged in [#2698](../../theories/current/ending-sound.md).

On the same screened rows compare the supplied groups above against
grpvar for both S02 and S782M (drop blank groups) from
[#3513](../cross-ocean-coda-final-lengthening/plan.md). S01 retains Unit.
Check how many cells, dates and score directions change and whether
the gate changes. Do not select a grouping from the results.

## C. Is a positive edge excess built into the selection rule?

Call type and position means can select particular shapes. Instead
use the screened records from B **before** requiring any type or group.
Require 4–9 measured gaps in all regions because S01 stops at ten clicks.
Use all such rows with minimum gap > .050 s and max/min ≤ 1.5 within
that row. Both tests are invariant to any permutation of the gaps.
Keep every date with at least one such row. Average rows equally per
date, then dates equally. This changes the target sample.

Subtract 2/m from the fraction of tied maximum positions at the edges.
Also take the least and greatest possible scores over all tie-breaks.
Under exchangeable positions the expected fractional score is zero
conditional on each multiset, even if rows are dependent.
Report counts of ties, the first-maximum score, the range after deleting
each date or each year in turn, and signs by m. A positive excess in all
three archives under every tie-break, also after any single date or year
deletion, is the directional prediction. An empty comparison is unresolved.
If a bound includes zero the guarantee fails. A positive result could
still reflect dialect mixtures, annotation boundaries or motor dynamics.

As a stricter measurement check, allow every retained input gap before
the two within-row tests to vary independently by ±.5 ms, a sensitivity
scenario, not an instrument specification. Keep prior cleaning and m
fixed. For each row form intervals [L,U]. It is mandatory if every
L > .050 and max U ≤ 1.5 min L. Exclude it if min U ≤ .050 or
max L > 1.5 min U. Otherwise allow either inclusion or omission.
Count an edge win as forced if max edge L > max interior U, possible
if max edge U ≥ max interior L. This gives conservative bounds.

To minimise a daily mean use all mandatory lower scores and each prefix
of the optional lower scores sorted ascending. Keep the smallest
nonempty mean. Reverse the order with upper scores for the maximum.
Repeat across dates, allowing dates with no mandatory rows to disappear.
If no date is mandatory flag possible complete abstention. Report the
bound separately from the primary directional test. Verify by exhaustive
small examples and a second implementation on the original tables.
Keep the source checks and all five original negative verdicts visible.
