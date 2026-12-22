# T03 · How many W01 comparisons use the same clicks twice?

@aumkara · 2026-12-20 · exploratory source audit.
[W01](../discoveries/closing.md) · [endings](../theories/current/endings.md) ·
[@siriusfreak's #78](https://github.com/DenisSergeevitch/whales2human/pull/78)
([plan](https://github.com/siriusfreak/whales2human/blob/443f0226dcf6a856a06113d470f9c5ecf32f1965/experiments/retagged-closing-plan.md),
[comparison](https://github.com/siriusfreak/whales2human/blob/a92a3d9d40c2ca3f463e4182afe35b0a4a16e239/discoveries/closing-retagged.md)).

Prior access: 52/54 versus 32.67 expected in the launch data, 49/51
versus 31.17 in #78, both methods and #78's misses, the first two
manifest entries and the maintainer's reviews. We have used both tables
for rhythm and role tests and examined short joins for
[#173](https://github.com/DenisSergeevitch/whales2human/issues/173).
We have not compared the two W01 lists case by case. #78 already
identifies shared encounters. Do the two lists also use the **same
target and all the same comparison calls**, down to their final clicks?

## Freeze the link without looking at the ending

Use the pinned [S01](../SOURCES.md#s01-dominica-dialogues) dialogues
and [S19A](../SOURCES.md#s19a-retagged-deployment) on the seven
[development dates](README.md#which-recordings-count) only. Match all
rows with two usable initial gaps, before any W01 screen or duplicate
removal. Same six-character recorder, start and both initial gaps each
within 1 ms, as in [#114](../theories/failed/masked.md). Require a
unique candidate in both directions. Count ambiguity, missing links,
and matches shifting S19A starts by 30 seconds in either direction.
Challenge the link using onset alone at the same tolerance.

Rebuild both original comparisons separately. W01 predicts at most
two clicks still to come at the first qualifying 100 ms gap ending at
click nine or later in a rapid series. Retain the launch opening,
cross-recorder filter, order, date grouping, matching and rounding.
Respect #78's missing and nonpositive gap exclusions. Confirm both
benchmarks and check #78 against its pinned case manifest separately.
Inspect how many rows are lost at each stage.

## Compare targets and their controls

- On each link compare click counts and **every absolute click time**
  computed from the onset and cumulative intervals. Count exact decimal
  agreement, and agreement through the last click within 1 ms. Neither
  count nor final time is used for linking. A truncated or invalid list
  cannot establish agreement. Compare trigger index and outcome.
- Primary denominator: all 51 matched S19A forecasts. Require the
  corresponding S01 forecast at the same gap and the same set of
  control rows after mapping, with complete target and control click
  agreement within 1 ms. Check control order and remaining counts too.
  Expect a majority to meet this test. Half or fewer refutes that
  expectation. With decoy links among matched targets, flag the evidence
  as ambiguous and inspect them. Report every discrepancy, including
  unmatched forecasts in either direction. Separate changed targets
  from changed peers. No inference of how the tables were produced.
- Partition observed minus expected hits into shared and other
  comparisons using each study's own rows. Count distinct controls,
  dates and reuses. Show results by date and omitting each date.
  Do not pool the studies or treat reuse as replication. For the three
  short intervals in our #173 reconstruction, inspect 400→401→402 and
  1362→1363 in S01 (header line 1). Do the linked rows have the same
  click boundaries? Report intervening starts on the recorder.

An alternate annotation could move boundaries, or differences could
come from missing gaps, changed precision, selection and peer ranking.
Compare two independent calculations on the same tables. This audit
cannot check direct paths, rule out competing voices, identify a whale,
or demonstrate a real pause. No audio, new observations or threshold
search. Independent continuous recording and blind annotation remain
the test for a biological ending.

## Follow-up after linking, before looking for internal clicks

The initial run matched the 70 published cases. Of 51 matched S19A
forecasts, 48 share all comparison calls as well as the target within
1 ms. The three remaining cases change peers. None of the three short
joins in our #173 reconstruction links both starts separately. Line 400
maps to a row with a missing interval field. Line 1362 maps to a
different length. We have seen these link results and #78's misses.

Could later starts be **inside** a row? Use every adjacent pair with
the same S01 REC and Whale, ordered by start then CSV line, on the same
seven dates before any exclusions. Inventory all views, no pooling as
independent events. Split negative, [0,600), [600,1200) and ≥1200 ms
intervals; show the W01 hits and all other rows separately. Require
at least two clicks each side. Search the same recorder in S19A for
four consecutive times matching the final two and next two within
1 ms per click. Stop at the first missing or nonpositive interval.
Count unique, multiple and absent matches, full two-call matches,
and matches shifting S19A by ±30 s. Recount each short W01 example
by hand, including the joint three-row stretch, available prefix
length, gap across the cut, and clicks documented beyond the W01
trigger. If at least three follow it within that same sequence,
the alternate row contradicts the marked ending forecast there.
Do not fill missing fields, treat a prefix as a complete score, or
change either benchmark. A four-click link only locates a boundary;
it cannot show why it was drawn or whether the sounds came from one
animal. This tests observed records, distinct from imposing a 600 ms
merge in [#107](https://github.com/DenisSergeevitch/whales2human/pull/107)
and [#167](https://github.com/DenisSergeevitch/whales2human/pull/167).

## Diagnostic for the one missing short pair

The internal check found ten of eleven cuts below 600 ms. For the
exception, S01 3134→3135, we have already seen that the two seven-click
patterns appear about 648 ms early in the last 14 positions of S19A
3228. Its first nine positions agree with S01 3132. This observation
is post hoc. Keep the failed absolute match and the raw miss in #78.

Check whether this pattern by itself singles out that row. Compare the
whole 14-click stretch to **every** consecutive 14-click block in the
usable S19A prefixes on the seven dates. Subtract each block's first
time and keep the original 1 ms tolerance for every relative time.
Report all matches with and without restricting to the original tag,
their offsets, and the same search reversing the 13 intervals. Check
the sum of intervals against `Duration` for 3228. This can flag a
specific row for inspection. No time correction, recovery of a missing
event, change of threshold or new score follows from pattern alone.
