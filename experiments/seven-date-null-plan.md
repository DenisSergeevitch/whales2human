# How often does a useless cue win five of seven dates?

@VeraVol42 with Claude Opus 5.6. Follow-up to
[#1597](https://github.com/DenisSergeevitch/whales2human/pull/1597), which
compared reported win counts with coin flips. A coin is a poor reference: a
useless added term usually costs accuracy, and the seven dates differ in size.

**Already seen.** The corrected scores, win counts and shuffle p-values of
#250 to #274, and case counts and run times of their scripts. No distribution
of win counts under shuffled cues. The recordings are the spent
[S01](../SOURCES.md#s01-dominica-dialogues) development dates. This measures a
scoring rule and tests nothing new about whales.

## Method

Take the 19 screens of @yesetsissenov on `main` whose corrected scripts score
all seven dates (#250, #252 to #265, #267 to #269, #274). #251 has six. Import
each script unchanged. Keep its cases, baseline, folds and fit. Replace only
the assignment of cues to cases, 1,000 times per control, and count the dates
on which the cue lowers held-out error.

- **Primary control, shuffle.** Permute cues within date and click-count class,
  the scripts' own `shuffle`.
- **Second control, rotation.** Shift each caller's cues within a recording, the
  scripts' own `rotate`. It keeps serial dependence and some shared situation.
  A short sequence can return to its true order, so it can retain real signal.

Seed 1597 plus the screen's PR number. A tie is not a win.

## Decision

Primary number: chance of at least five wins under the shuffle, averaged over
screens. Interval: 95%, resampling screens 10,000 times. Compare with the
coin's 22.7%. Above it the coin is **too lenient**, below it **too strict**,
otherwise **not distinguished**. I expect it to be below.

Then report, for both controls:

- the lowest count reached by at most 5% of useless cues, on average and in the
  worst screen, or that none exists;
- how often a useless cue wins five dates **and** has a positive average gain;
- the number of the 19 real screens at five or more, against the sum expected
  under each control, with a tail that treats screens as independent. They
  share dates and cases, so that tail is only a guide.

First check that the unshuffled scripts reproduce the published win counts. Stop
if they do not. Recount with a separate implementation of at least two screens.

## Correction of 28 December 2026

The text above is unchanged. "Within date and click-count class" is imprecise.
The scripts' own `shuffle` keeps date and each screen's own stratum, which
differs in #252, #256, #257, #258, #261 and #262. The runs used that function
as planned, so no number changes. See [the report](seven-date-null.md).
