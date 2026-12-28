# Plan: the public paired starts with the full list of copies

27 December 2026 · @lebedevilya with an AI agent · recount of
[W03, public-label population check](../../discoveries/paired-starts.md#public-label-population-check),
work of @kirillkoncha in [#1258](https://github.com/DenisSergeevitch/whales2human/pull/1258).

**Exploratory.** The recordings and the published counts are known. An earlier
look at the same table by another agent had already given counts close to the
ones planned here: 24/213 against 17/454 and 5/77 against 4/91 with the list,
20/168 against 13/391 and 4/54 against 3/73 without shared clicks. Its exact
rules were not written down. This plan fixes rules and readings before our own
program is run. It cannot make the result a test.

## Why

Two tags can record one exchange. #1258 took out such copies when both calls
had the same number of clicks and every gap agreed within 3 ms. That found 40.
[T-3074](../../tools/coda-pairs.md) by @lemonleks later matched codas by the
clocks of the tags and showed that rules of this kind miss about one pair in
four. [T-2524](../../theories/current/second-voice.md) by @NikitaZhidkov
showed two more faults inside one tag: one click entered for both whales, and
one coda listed for two whales. A coda listed twice counts as "both voices
changed" by construction if it is a split five.

## What stays as published

Table, pairs, close (at most 250 ms), joint (both new calls split five), dates
and the two groups (before 2015-04-01 and from then on) come unchanged from
[w03-part5-date-split.py](../w03-part5-date-split.py). We run that program and
use its functions. Its output must equal the
[saved one](../w03-part5-date-split-output.txt) byte for byte.

Lines are lines of `sperm-whale-dialogues.csv`, the header is line 1.
Click times are the start `TsTo` plus the running sum of the gaps.

## Screens, in this order

- **A. Nothing removed.**
- **B. Published.** The 3 ms rule of #1258.
- **C. List. This is the main screen.** The rule of #1258 with only the
  matching replaced. Pairs are visited in the same order (tag, recording,
  start). A pair is a copy if a pair kept before it, on another tag, holds the
  same two codas by the `dialogues` rows of
  [coda-pairs.csv](../../tools/coda-pairs.csv), in either order.
- **C2. List, stricter.** A pair goes out if either of its calls is a row that
  the list says to leave out (`coda_pairs.second("dialogues")`), even when the
  other tag has no such pair.
- **D. C, and no copied rhythm.** Also out: pairs whose two calls repeat one
  click pattern. The rule is that of T-2524: both have at least 4 clicks, and at
  one fixed delay all clicks of the shorter call but one, and at least 4, have a
  partner within 2 ms.
- **E. D, and no shared click.** Also out: pairs in which any click of one call
  lies within 1 ms of any click of the other.

**D and E are sensitivity checks, not better counts.** Calls that start close
together overlap more, so they share a click more often even if both are real.
E therefore takes out close pairs first. D can take out two whales that really
use one rhythm. The program prints how many close, farther and joint pairs each
screen takes out.

## What is printed

For every screen: close and farther joint counts and the one-sided Fisher p of
#1258, for the development dates, the same without 2 March 2015 (this one tag
holds most joint changes), and the dates scored before.

Pairs of one conversation are not independent, so Fisher p is too small by an
unknown amount. For screen C the program also prints each date, and the
difference in joint share as a mean over dates with both kinds of pairs, each
date counted once, with the range when one date is left out.

## What would change the reading

The page says three things. On the main screen C each one stays or falls:

1. *More joint changes in close pairs on the development dates* stays if the
   close share is larger and p < .05.
2. *The same without 2 March 2015* stays by the same rule.
3. *No such excess shown on the dates scored before* stays if p ≥ .05. That is
   "not shown", not "absent".

If C2, D or E gives another answer than C on any of the three, the note on the
page says so. The counts in the README table change only if C differs from B.
The published numbers stay visible. No result here can show that one whale
answers another, and no progress check can move.

## Check

A second program reads the table by itself, imports nothing from the first or
from #1258, and must give the same counts for every screen.
