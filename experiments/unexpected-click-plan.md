# T02 · A break in one voice while another is clicking

@artkruglov with OpenAI Codex · 22 December 2026 · [Shared rhythm](../theories/current/shared-rhythm.md)

**Exploratory.** [#1513](https://github.com/DenisSergeevitch/whales2human/pull/1513)
tested copying an interval. [#519](../theories/failed/overdue-beat.md)
tested alignment to projected beats. [#874](../theories/failed/rhythm-disruption.md)
tested movement after whole openings. Here ask whether the *amount
of later clicking by the second voice* changes after an unexpected
gap in the first. Keep cases where B has no more marked clicks.

Prior work has examined these dates and outcomes at other cutoffs.
A feasibility count on [S19A](../SOURCES.md#s19a-retagged-deployment)
found 46 short, 31 long and 814 overdue candidates before ties and
coverage checks. Only 117 of the overdue positions had another A
mark in the series. No comparison of B outcomes by class yet.

## Recognize the event first

- Use every pair of adjacent, valid series with distinct known local
  labels A then B in one REC. Exclude tied onsets. At each click of
  A from its third, time p, require B to have started earlier than p
  and made at least two clicks by p, the last within 350 ms. Stop
  at the next series onset. No B information after p for matching.
- As in #1513, predict A's next gap P from its prefix. Use the median
  continuation among up to 21 nearest log-gap prefixes by Euclidean
  distance at this click number on the seven early S19A dates,
  excluding the entire scored date. Break ties by CSV line. Fall back
  to A's last gap G if necessary. This is the analyst's expectation.
- At a common deadline D = p + 1.6 P, look only at the first next A
  mark *before* D. Fast requires a gap at most 80% of both P and G.
  Slow requires at least 120% of both. No such mark by the cutoff
  means overdue. A control gap is within 10% of P. Set aside the rest.
  Overdue includes endings. Separately flag actual returns with gaps
  of 1.8 to 2.2 P, two preceding gaps and the following one within
  20% of P. These retrospective flags by themselves cannot prove a skip.

## Compare what happens next

Count further marks of B in the same series in [D+50,D+400) ms.
Require REC marks through the right edge, or May audio through it.
Test **more** after a speed-up, **fewer** after slowing or an overdue
mark versus ordinary timing. This counts marked activity only.
Shared endings, B's own phase and missed detections are rivals.

For each exposure use the closest ordinary case on the same tag and
date sharing neither series. Require the same B click number at p,
A click numbers within one, P and the latest B interval each within
a factor of 1.5, and ages of B's last click within 100 ms. Minimize
the sum of absolute log ratios of P, G and B's last gap, age difference
in seconds divided by .1, and absolute A position difference. Break
ties by REC, line and position. Allow reuse and report it. Abstain
without a match. Average differences within A/B pair, then date, then
across dates. All 14 dates are reused. Keep tags of each day together.
Report the [early and later halves](README.md#which-recordings-count)
separately, adding 12 April 2016 to later.

For each of three predictions require at least 20 matched exposed
pairs on five dates including both halves. Below this call it
inconclusive. Otherwise retire unless the predicted difference is
at least 0.1 click, positive in each half and after every date
deletion, with one-sided exact date sign flips including ties at
most .05/3. No new biological claim from these repeated dates.

## Challenges

Compare B counts in the 350 ms ending at p, and after the cue
among continuing Bs compare the first complete gap starting in
the scoring window to their own gap at p. Separate A endings from
returns. Check earlier and later windows, coverage, stricter labels
and competing clicks, one tag per date, no reused rows, same REC,
B timing shifted ±50 ms and a wider match pool. Also inspect the
candidate double gaps outside overlaps. Check May audio for peaks
including at the expected missing slot. Where B has focal credit
inspect prior movement and compare possible two-tag copies.

Independently recount the main events and comparisons. Check
[S01](../SOURCES.md#s01-dominica-dialogues) and
[S81A](../SOURCES.md#s81a-april-annotations) as overlapping views.
Check all 30 May [S04](../SOURCES.md#s04-may-recordings) files,
omitting three launch duplicates and then two disputed clips.
Never infer a listener from unlabelled clips. Seek new synchronized
recordings with unpredictable breaks and verified direct paths.
