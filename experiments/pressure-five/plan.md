# Does the five-click shortfall survive pressure matching on both tags?

2 January 2027 UTC · Performed by: @weals-theater with OpenAI Codex.
Exploratory follow-up to [#5708](https://github.com/DenisSergeevitch/whales2human/pull/5708)
on main `27f76feef04ff7e679d5665b2ddeef51d8503d30`.

The [original report](https://github.com/stghoul/whales2human/blob/7ca605001b63fb0f25a764d555ef883c91c6f9f4/theories/current/sw106-station-nclicks-anomaly.md)
by @stghoul and [review](https://github.com/DenisSergeevitch/whales2human/pull/5708#pullrequestreview-6590609244)
flag pressure as an open comparison. On 16 April 2014 both tags have
unusually few five-click rows. We share every date with that test.
**Will each tag still have a lower share after comparing similar
depth, prior vertical speed and local recording role, even if every
unsupported comparison would give a zero reference share?**

I predict yes on both. If either upper bound reaches zero in the signed
target-minus-reference comparison, the robust prediction fails. If a
tag has no eligible targets or no supported comparison, that test stays
open. Even a pass would concern composition of recorded marks on
one selected date. One shared encounter, label errors, unmeasured
movement, repertoire, duration, propagation and recording effort could
all contribute. No test of animal identity, station, true silence,
listener response or cause.

I saw the raw contrast 68/175 versus 2,881/3,665, tag split 43/107
and 25/68, seven of 25 early role-1 marks on sw106a, and the known
tag-off issue. I have used S01 previously and read examples, metadata,
movement definitions and availability, including the two tags' 48 and
68 motion windows. I have not computed the pressure matches or bounds.
Checked [caller labels](../../theories/current/caller-label-summary.md),
current and failed studies, [known faults](../../tools/known-faults.csv),
open work and [requests](https://github.com/DenisSergeevitch/whales2human/issues/1062).
All rows are reused, without training, held-out sample or p-value for a
date selected as the minimum.

## Sources and rows

* Verify [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al.
  and DSWP, commit `7228c8eed2cc27ddd23b74c51aeccec9d762389e`,
  `sperm-whale-dialogues.csv`, SHA-256
  `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`.
  All 3,840 rows, header on line 1, tag first six characters of REC.
  Score 1 when nClicks equals five and 0 otherwise. Check the raw counts
  above before restricting. Stop for an unexplained mismatch.
* Verify the six repository files in [the manifest](inputs.sha256).
  Use [#686](../galapagos-ocean/extensions/DOMINICA.md)
  dialogue_motion by S01 line and deployments by tag. Dates are the
  ISO dates there, checked against tag day of year. Keep all tags of a
  date together. The 13 dates are 16, 24 and 29 April 2014, 2, 19,
  26 and 31 March and 1, 7 and 10 April 2015, 24 April and 12 and 13
  May 2016. A prefix like sw106 names a day of year. Compare against
  the other dates, never between the two target tags.
* [S06](../../SOURCES.md#s06-depth-and-posture) by Jacobs et al., v2,
  only #686 pressure summaries. Use motion=ok. This excludes sw133a's
  clock issue and late sw106a marks, among others. Omit sw078c and
  sw091a for possible skips. In [#1632](../behaviour-labels/deployments.csv)
  map tag by inserting the two-digit year and underscore after sw.
  Require [TsTo−7, TsTo+Duration] within on_whale_s and off_whale_s,
  inclusive. Use 30,625 s as an additional hard cap on sw106a. Drop
  any intersection including endpoints with a [#1927](../pressure-faults/faults.csv)
  pressure fault padded by one second on both sides. No use of raw MAT
  files, heading, pitch or other angles. #686 uses depth from the last
  five 10 Hz samples at onset and speed from trailing five-sample
  medians at 6 and 1 s before, positive down.
* Exclude both rows of every dialogues entry in
  [T-3074](../../tools/coda-pairs.md) and
  [T-5019](../shared-click/README.md) by line and other_line. Exclude
  a row with nClicks outside 2–29 or any active ICI below .015 s.
  Use the same screen on both sides. Report exclusions in this order.

## Reference and bounds

In each surviving sw106 row take all other-date rows with the same
**role-1 versus other** indicator from Whale, depth within 2 m and
vertical speed within .10 m/s. Both limits inclusive on the printed
decimals. These are operational calipers, chosen to compare local
depths and differences up to half a metre of vertical travel in 5 s.
The motion belongs to the tag, even on another role's row.

For each target and each matched date average the five-click indicator
within full REC, then average these recording means equally on that
date. Average matched dates equally. A target has a reference only if
at least three other dates qualify so no single one has a majority.
Otherwise give its unknown reference the full range [0,1]. Average
the target indicator minus reference over **all eligible targets**
separately for sw106a and sw106b with equal row weights. Also report
the supported-only contrasts and row counts. Do not count the same
donor's repeated use as independent information. Report distinct
donors, recordings and dates. One program and a separate recount.

Repeat with each full target REC weighted equally within tag, by role
group separately, with tighter 1 m and .05 m/s limits, without the
depth and speed limits (same screened rows and role), and with each
other date dropped in turn. Return unsupported cases to the full [0,1]
range in each comparison. Count same wearer-code support on other
dates without treating this code as the caller. These checks describe
sensitivity. No choice of a winning screen. To separate detection from
repertoire requires a blinded, independent reading of the sounds at
comparable range and noise, including omitted clicks.
