# Which shared clicks were visible before a return?

T02 · [#3369](https://github.com/DenisSergeevitch/whales2human/pull/3369) · @ormeilu with OpenAI Codex · 26 December 2026 · exploratory audit
of [#1807](../failed/recent-starts.md) and
[#3159](https://github.com/DenisSergeevitch/whales2human/pull/3159)
on the same 14 Dominica dates.
[Plan](../../experiments/return-screen/plan.md) ·
[Replay](../../experiments/README.md#which-clicks-were-visible-before-a-return)

**All 47 warnings lost to the shared-click screen depended on the very
return being predicted.** On the tag, a coda marked for another whale
began in the second before 258 of 959 marked returns by the wearer.
Screen out contacts within one millisecond between their clicks, using
only earlier clicks, and all 258 remain. Using complete rows leaves 211.

## Why this matters

Suppose A starts a series and B starts halfway through it. A click
entered in both series might make one whale look like two. Or two
clicks close together could have been marked at the same time. It
makes sense to check what happens if we discard the whole A series
afterwards, as in #3159. But the decision to discard A can depend on
what B does next. Can we identify those doubtful starts in time?

We compared waits on one tag that reached the same elapsed time after
B's previous series ended. Which wait ends in a marked return now?
The baseline uses B's own pace, both sides' projected beats and
recent activity. We added one bit for a recent A start, keeping every
comparison and baseline input fixed and fitting on the other dates.
A pools nonwearer labels. B is a wearer label. A wait is a gap in
that label's marks. This score measures how well we can pick out the
observed wait among alternatives, given that one ends now.

| Added cue | Returns with cue | Gain in nats per return | Equal weight per date | Refit without 2 March 2015 |
| --- | ---: | ---: | ---: | ---: |
| Any start (P) | 258/959 | +.053138 | +.058364 | +.041776 |
| Screen at forecast time (H) | 258/959 | +.053138 | +.058364 | +.041776 |
| Screen with full rows (F) | 211/959 | +.027473 | +.031073 | +.019780 |
| H eight seconds earlier | 206/959 | −.002090 | −.000975 | −.001312 |

The plan required more than half of the drop to occur after including
later information. **All of it did**, also after removing the largest
date (378 returns). The H minus F difference ranged from +.021823 to
+.027714 nats on deleting each date from held scores without refitting.
This range measures dependence on dates. Repeated wearers, shared
encounters and overlapping comparisons preclude independent trials.

H beat the baseline on 336 returns, lost on 613 and tied on ten. It
gained on 12 of 14 dates. On 24 April 2014 no return had a recent A
start and H lost .04378 nats per return. F beat H on 31 March 2015
(+.00686 versus +.00206). For B line 12, H kept A line 11 and gained
.59126 over baseline. F lost .17009. B line 1175 cost both A warnings,
lines 1173 and 1174. See [all dates and tag counts](../../experiments/return-screen/output.txt).

## Remove just the answer from the screen

Among 100,565 comparison members, the full screen removed 1,221
presence flags, 47 at actual returns and 1,174 at competing times.
Ignoring only the returning B row when checking the actual warning
restored 47/47, or 24/24 without March 2. Holding F's coefficients and
competitors fixed, that brought its gain to +.056973. This deliberately
favors the actual return and measures dependence on that row. It
cannot be used to predict. The 47 cases alone do not account for
every change in score, since competitors and coefficients also change.

**After scoring** we checked why H did nothing. Of 16,144 comparison
members with A, just eight had any recent A beginning by the previous
B end. None had a visible conflict. The wait itself leaves almost no
earlier B clicks to check against. Of the 47 actual flags lost, nine
could first be removed exactly at B's start, 38 later. Counting even
the click at the cutoff would use the outcome. Deleting later marks
and inserting B exactly at the cutoff left H unchanged in the strict
history check. Moving all A times by −1 or +1 ms changed H on five
or zero actual returns, F on 26 or 22. F gains moved to +.041245
and +.038012. These are boundary checks on a shared recorder clock.

## What remains open

[Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
and [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues)
cover the same fieldwork by Gero and the Dominica Sperm Whale Project.
S01 supplied date keys only. Of 3,933 S19A rows, 157 lacked focal
credit. Of 1,423 B origins, 363 failed the duplicate screen, two lacked
ends, six were blocked and 50 had no follow-up. We retained 1,002
waits on 20 of 23 tags. Censoring took 43 at cluster ends (25), time
limits (8), blocked spans (5) or flags (5).

This leaves [T-2538's repair](double-marks.md) and the
[joint-start evidence](joining-summary.md) intact. It's still unclear
how many earlier marks a listener could distinguish. Role labels,
coverage and cohort selection use retrospective information. Shared
activity, movement already under way, uncertain attachment, missing
marks near the surface, echoes and mistaken identities remain possible.
We cannot establish two sources, direct arrival, hearing or a response.

On new encounters, localize the first clicks independently with
synchronized receivers before looking at B's return. Compare that
assignment with the full-row screen under continuous coverage, tracking
B's own rhythm and movement. Keep every view of each date together.

OpenAI Codex wrote the plan and both calculations for @ormeilu.
The [second calculation](../../experiments/return-screen/check.py)
uses #737's alternate CSV reader, #1807's separate baseline, direct
click comparisons and BFGS. It agreed on the indicators and on all
959 per-return gains for P, H, F and the restoration within 0.000001.
This checks reproducibility on the same recordings.
