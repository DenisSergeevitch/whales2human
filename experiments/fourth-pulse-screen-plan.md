# Can one recorder warn of disagreement at the fourth click?

2026-12-22 - @Doma-Sapiens with ChatGPT Codex. Exploratory measurement
audit on reused recordings. Plan before computing this cross-tabulation.

A coda is a series of clicks. IPI measures the time between pulses
*within* a click. Viewing angle can change the pulse structure
([Schulz, Whitehead & Rendell](../SOURCES.md#s187d-aspect-of-coda-clicks)).
[Two tags](../discoveries/pulse-views.md) can give different readings.
Would a reviewer find more disagreements by checking calls with unsteady
early pulses? [#685](../theories/failed/ipi-clarity.md) tested response
timing, [#192](../theories/failed/pulse-repeat.md) repeated a contrast on
one recorder and [#768](../theories/current/pulse-portability.md) compared
whole-call summaries. Here the fourth click is excluded from the warning
and the first three are excluded from the outcome.

## One prediction

- Freeze for **every** annotated three-click prefix on each recorder,
  before linkage. Given three positive finite IPI1-3 in ms, excluding
  65535, warn when max minus min exceeds 0.09 ms (#685). Otherwise
  pass or abstain if incomplete. Use exact stored decimals. No learned
  quantities, completed length, later marks, second view or role in the flag.
- Predict an absolute IPI4 difference **over 0.10 ms** (#192's working
  scale) between two linked recordings of this call. Neither value is
  ground truth. Report short calls, missing values and unlinked rows
  separately. A missing mark never counts as agreement.
- Timing is by annotated click index, conditional on the supplied marks.
  The match and labels are retrospective. No claim of an online detector,
  which animal called, who heard it or what a listener did. There is no
  assigned recipient or behavior endpoint. A common pulse-picking error
  could yield stable measurements that still disagree across tags.

## Sample and dependence

Use Assayag et al.'s [S19A](../SOURCES.md#s19a-retagged-deployment)
at `aab40e2` (SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`).
All 23 tags form one descriptive sample, no training or reserved groups.
Prior exposure includes #176, #192, #685, #748 and #768, the April 29
counterexample and checks of the schema, dates, tag counts and tied starts.
The [overlapping releases](../SOURCES.md#which-recordings-overlap)
including S01/S06 stay together. The six F04 dates are spent. No tuning.
Group by year and tag day of year, including translated month names.
Repeated wearers and social groups can connect dates.

| Year | Dates and tag suffixes in this single sample |
| --- | --- |
| 2014 | Apr 16 106ab, Apr 24 114ab, Apr 29 119ab |
| 2015 | Mar 2 061b, Mar 19 078abc, Mar 26 085a, Mar 31 090ab, Apr 1 091ab, Apr 7 097a, Apr 10 100ab |
| 2016 | Apr 12 103a, Apr 24 115b, May 12 133ab, May 13 134a |

Use [#768's timing links](pulse_portability.py), independent of IPI.
Require equal counts of at least four clicks, positive gaps all within
2 ms of their counterparts and reciprocal uniqueness within tag pair.
Require another such link within 60 s on both clocks and lag within
100 ms. Exclude tied starts on either tag and all links touching a row
with more than one candidate across any tags. Use one trial per link.
As in #768 H4, start from the nonfocal view (Focal=0), first by tag if
both, requiring a binary mark on both sides. Report other credits.
No external times or clock correction. Wrong links, echoes, alternative
picks and annotation informed by IPI remain possible.

## Decision and checks

The rival is that some excerpts, credits or low pulse values already
identify risky cases. Among scorable links stratify by ordered tag pair,
both REC labels, other tag's Focal and first-view prefix median band
(≤1.69, >1.69 to 2.72, >2.72 ms, boundaries from
[#748](../theories/current/audio-ipi.md), applied here to early marks).
Within each cell hold the number of warnings fixed and randomize which
calls get them. Expected hits = warnings × disagreements / calls, including
singletons. This is an offline comparison at equal review cost.

Score the excess fraction of warnings that hit over this expectation,
averaging dates with warnings equally. Show each date's full two-by-two
table, expected hits, attainable maximum, false alarms, misses, examples
and range deleting one date. Require ≥20 warnings on ≥3 dates and ≥10
warnings in cells mixing both flags and outcomes across ≥2 dates, else
inconclusive. Require ≥10 percentage points (one extra hit per ten
checks) and positive gain dropping any date, else retire this screen.
A pass is a lead only. Within-date links are dependent.

Show whether the direction survives (i) requiring a corroborating link
earlier on both clocks, (ii) swapping the origin on doubly nonfocal
calls, (iii) excluding 2015-04-01 onward. These cannot rescue the
primary result. Check the link and error counts independently and mask
all later fields to audit flags. Reproduce with Python 3.11+ and
`python3 -I experiments/fourth_pulse_screen.py PATH_TO_S19A`.
Decisive follow-up needs independently localized calls and blinded pulse
marks on synchronized audio from new dates.
